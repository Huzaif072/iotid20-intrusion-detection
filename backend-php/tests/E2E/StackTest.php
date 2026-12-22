<?php

declare(strict_types=1);

namespace App\Tests\E2E;

use PHPUnit\Framework\TestCase;

/**
 * Black-box tests against the full Docker Compose stack (nginx UI -> PHP API -> Flask ML service),
 * using plain curl. The UI URL goes through nginx's /api proxy, exactly like the browser does.
 * A failing assertion here fails the integration-e2e pipeline and blocks deployment.
 */
final class StackTest extends TestCase
{
    private const ORIGIN = 'http://localhost:4200';

    private string $ui;
    private string $api;

    protected function setUp(): void
    {
        $this->ui = rtrim((string) getenv('E2E_UI_URL'), '/');
        $this->api = rtrim((string) getenv('E2E_API_URL'), '/');
    }

    /**
     * @param non-empty-string $method
     * @param array<mixed>|null $body
     * @param list<string> $headers
     * @return array{status: int, headers: string, json: array<string, mixed>, raw: string}
     */
    private function http(string $method, string $url, ?array $body = null, array $headers = []): array
    {
        $ch = curl_init($url);
        self::assertNotFalse($ch);
        $headers[] = 'Accept: application/json';
        if ($body !== null) {
            $headers[] = 'Content-Type: application/json';
            curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_THROW_ON_ERROR));
        }
        curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
        curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_HEADER, true);
        curl_setopt($ch, CURLOPT_TIMEOUT, 30);
        $out = curl_exec($ch);
        self::assertIsString($out, "curl failed for $method $url: " . curl_error($ch));
        $status = (int) curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
        $headerSize = (int) curl_getinfo($ch, CURLINFO_HEADER_SIZE);
        curl_close($ch);

        $raw = substr($out, $headerSize);
        $decoded = json_decode($raw, true);

        /** @var array<string, mixed> $json */
        $json = is_array($decoded) ? $decoded : [];

        return ['status' => $status, 'headers' => substr($out, 0, $headerSize), 'json' => $json, 'raw' => $raw];
    }

    /** @return array{0: string, 1: list<string>} email and Authorization header list */
    private function newUser(): array
    {
        $email = sprintf('e2e-%s@example.com', bin2hex(random_bytes(6)));
        $creds = ['email' => $email, 'password' => 'correct-horse-battery'];
        self::assertSame(201, $this->http('POST', "$this->ui/api/auth/register", $creds)['status']);
        $login = $this->http('POST', "$this->ui/api/auth/login", $creds);
        self::assertSame(200, $login['status']);
        self::assertIsString($login['json']['token']);

        return [$email, ['Authorization: Bearer ' . $login['json']['token']]];
    }

    /**
     * @param list<string> $auth
     * @return array<string, mixed>
     */
    private function sample(array $auth): array
    {
        $r = $this->http('GET', "$this->ui/api/sample", null, $auth);
        self::assertSame(200, $r['status']);

        return $r['json'];
    }

    public function testFrontendServesAppAndRoutesFallBackToIndex(): void
    {
        foreach (['/', '/history/1', '/login'] as $path) {
            $r = $this->http('GET', $this->ui . $path);
            self::assertSame(200, $r['status'], $path);
            self::assertStringContainsString('<app-root', $r['raw'], $path);
        }
    }

    public function testApiIsReachableDirectlyAndThroughFrontendProxy(): void
    {
        self::assertSame('ok', $this->http('GET', "$this->api/health")['json']['status'] ?? null);
        self::assertSame('ok', $this->http('GET', "$this->ui/api/health")['json']['status'] ?? null);
    }

    public function testProtectedEndpointsRejectAnonymousRequests(): void
    {
        foreach ([['GET', '/predictions'], ['POST', '/predictions'], ['GET', '/schema'], ['GET', '/sample'], ['GET', '/auth/me']] as [$m, $p]) {
            self::assertSame(401, $this->http($m, "$this->ui/api$p", $m === 'POST' ? ['x' => 1] : null)['status'], "$m $p");
        }
    }

    public function testRegistrationAndLoginFlow(): void
    {
        [$email, $auth] = $this->newUser();
        $me = $this->http('GET', "$this->ui/api/auth/me", null, $auth);
        self::assertSame(200, $me['status']);
        self::assertSame($email, ($me['json']['user'] ?? [])['email'] ?? null);

        self::assertSame(409, $this->http('POST', "$this->ui/api/auth/register", ['email' => $email, 'password' => 'correct-horse-battery'])['status']);
        self::assertSame(401, $this->http('POST', "$this->ui/api/auth/login", ['email' => $email, 'password' => 'wrong-password-1'])['status']);
        self::assertSame(422, $this->http('POST', "$this->ui/api/auth/register", ['email' => 'not-an-email', 'password' => 'correct-horse-battery'])['status']);
    }

    public function testSchemaAndSampleComeFromTheMlService(): void
    {
        [, $auth] = $this->newUser();
        $schema = $this->http('GET', "$this->ui/api/schema", null, $auth);
        self::assertSame(200, $schema['status']);
        self::assertIsArray($schema['json']['features']);
        self::assertNotEmpty($schema['json']['features']);
        self::assertCount(2, $schema['json']['classes']);

        $names = array_column($schema['json']['features'], 'name');
        $sample = $this->sample($auth);
        sort($names);
        $keys = array_keys($sample);
        sort($keys);
        self::assertSame($names, $keys, 'sample record must cover exactly the model features');
    }

    public function testResearchFlowPredictThenListThenDetail(): void
    {
        [, $auth] = $this->newUser();
        $sample = $this->sample($auth);
        $classes = $this->http('GET', "$this->ui/api/schema", null, $auth)['json']['classes'];

        $created = $this->http('POST', "$this->ui/api/predictions", $sample, $auth);
        self::assertSame(201, $created['status'], $created['raw']);
        self::assertContains($created['json']['prediction'], $classes);
        self::assertIsArray($created['json']['probabilities']);
        self::assertEqualsWithDelta(1.0, array_sum($created['json']['probabilities']), 1e-6);
        $id = $created['json']['id'];
        self::assertIsInt($id);

        $list = $this->http('GET', "$this->ui/api/predictions", null, $auth);
        self::assertSame(1, $list['json']['total']);
        self::assertSame($id, $list['json']['items'][0]['id']);

        $detail = $this->http('GET', "$this->ui/api/predictions/$id", null, $auth);
        self::assertSame(200, $detail['status']);
        self::assertEquals($sample, $detail['json']['input']);
        self::assertSame($created['json']['prediction'], $detail['json']['prediction']);
    }

    public function testInvalidInputIsRejectedAndNotStored(): void
    {
        [, $auth] = $this->newUser();
        $bad = $this->http('POST', "$this->ui/api/predictions", ['not_a_feature' => 1], $auth);
        self::assertSame(422, $bad['status']);
        self::assertNotEmpty($bad['json']['missing'] ?? []);
        self::assertSame(0, $this->http('GET', "$this->ui/api/predictions", null, $auth)['json']['total']);
    }

    public function testUsersAreIsolatedFromEachOther(): void
    {
        [, $alice] = $this->newUser();
        [, $bob] = $this->newUser();
        $id = $this->http('POST', "$this->ui/api/predictions", $this->sample($alice), $alice)['json']['id'];
        self::assertIsInt($id);
        self::assertSame(404, $this->http('GET', "$this->ui/api/predictions/$id", null, $bob)['status']);
        self::assertSame(0, $this->http('GET', "$this->ui/api/predictions", null, $bob)['json']['total']);
    }

    public function testCorsPreflightAllowsOnlyConfiguredOrigin(): void
    {
        $ok = $this->http('OPTIONS', "$this->api/predictions", null, ['Origin: ' . self::ORIGIN, 'Access-Control-Request-Method: POST']);
        self::assertSame(204, $ok['status']);
        self::assertStringContainsString('Access-Control-Allow-Origin: ' . self::ORIGIN, $ok['headers']);

        $bad = $this->http('GET', "$this->api/health", null, ['Origin: http://evil.example']);
        self::assertSame(200, $bad['status']);
        self::assertStringNotContainsStringIgnoringCase('Access-Control-Allow-Origin', $bad['headers']);
    }

    public function testLogoutRevokesTheToken(): void
    {
        [, $auth] = $this->newUser();
        self::assertSame(204, $this->http('POST', "$this->ui/api/auth/logout", null, $auth)['status']);
        self::assertSame(401, $this->http('GET', "$this->ui/api/auth/me", null, $auth)['status']);
    }
}
