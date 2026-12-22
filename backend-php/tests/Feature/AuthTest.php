<?php

declare(strict_types=1);

namespace App\Tests\Feature;

use App\Repository\TokenRepository;
use App\Tests\Support\ApiTestCase;

final class AuthTest extends ApiTestCase
{
    public function testHealthIsPublic(): void
    {
        $r = $this->call('GET', '/health');
        self::assertSame(200, $r->getStatusCode());
        self::assertSame('ok', $this->json($r)['status']);
    }

    public function testRegisterCreatesUserWithoutLeakingHash(): void
    {
        $r = $this->call('POST', '/auth/register', ['email' => 'New@Example.com', 'password' => 'correct-horse']);
        self::assertSame(201, $r->getStatusCode());
        $data = $this->json($r);
        self::assertSame('new@example.com', $data['email']);
        self::assertArrayNotHasKey('password_hash', $data);
        $stored = $this->scalar('SELECT password_hash FROM users');
        self::assertIsString($stored);
        self::assertNotSame('correct-horse', $stored);
        self::assertTrue(password_verify('correct-horse', $stored));
    }

    /** @return array<string, array{array<string, mixed>}> */
    public static function invalidRegistrations(): array
    {
        return [
            'bad email' => [['email' => 'nope', 'password' => 'correct-horse']],
            'short password' => [['email' => 'a@example.com', 'password' => 'short']],
            'long password' => [['email' => 'a@example.com', 'password' => str_repeat('x', 73)]],
            'missing password' => [['email' => 'a@example.com']],
            'non-string email' => [['email' => ['a@example.com'], 'password' => 'correct-horse']],
        ];
    }

    /** @param array<string, mixed> $body */
    #[\PHPUnit\Framework\Attributes\DataProvider('invalidRegistrations')]
    public function testRegisterRejectsInvalidInput(array $body): void
    {
        self::assertSame(422, $this->call('POST', '/auth/register', $body)->getStatusCode());
    }

    public function testDuplicateEmailIsConflict(): void
    {
        $body = ['email' => 'a@example.com', 'password' => 'correct-horse'];
        $this->call('POST', '/auth/register', $body);
        self::assertSame(409, $this->call('POST', '/auth/register', $body)->getStatusCode());
    }

    public function testLoginReturnsTokenAndStoresOnlyItsHash(): void
    {
        $headers = $this->login();
        $token = substr($headers['Authorization'], 7);
        self::assertSame(64, strlen($token));
        $stored = $this->scalar('SELECT token_hash FROM api_tokens');
        self::assertSame(TokenRepository::hash($token), $stored);
        self::assertNotSame($token, $stored);
    }

    public function testLoginFailuresAreIndistinguishable(): void
    {
        $this->call('POST', '/auth/register', ['email' => 'a@example.com', 'password' => 'correct-horse']);
        $wrong = $this->call('POST', '/auth/login', ['email' => 'a@example.com', 'password' => 'wrong-password']);
        $unknown = $this->call('POST', '/auth/login', ['email' => 'b@example.com', 'password' => 'wrong-password']);
        self::assertSame(401, $wrong->getStatusCode());
        self::assertSame(401, $unknown->getStatusCode());
        self::assertSame((string) $wrong->getBody(), (string) $unknown->getBody());
    }

    public function testMeRequiresValidToken(): void
    {
        self::assertSame(401, $this->call('GET', '/auth/me')->getStatusCode());
        self::assertSame(401, $this->call('GET', '/auth/me', null, ['Authorization' => 'Bearer ' . str_repeat('a', 64)])->getStatusCode());
        $r = $this->call('GET', '/auth/me', null, $this->login());
        self::assertSame(200, $r->getStatusCode());
        self::assertIsArray($this->json($r)['user']);
    }

    public function testExpiredTokenIsRejected(): void
    {
        $headers = $this->login();
        $this->pdo->exec('UPDATE api_tokens SET expires_at = ' . (time() - 1));
        self::assertSame(401, $this->call('GET', '/auth/me', null, $headers)->getStatusCode());
    }

    public function testLogoutRevokesToken(): void
    {
        $headers = $this->login();
        self::assertSame(204, $this->call('POST', '/auth/logout', null, $headers)->getStatusCode());
        self::assertSame(401, $this->call('GET', '/auth/me', null, $headers)->getStatusCode());
    }
}
