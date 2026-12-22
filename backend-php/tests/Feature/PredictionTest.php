<?php

declare(strict_types=1);

namespace App\Tests\Feature;

use App\Tests\Support\ApiTestCase;

final class PredictionTest extends ApiTestCase
{
    public function testEndpointsRequireAuthentication(): void
    {
        foreach ([['GET', '/predictions'], ['POST', '/predictions'], ['GET', '/predictions/1'], ['GET', '/schema'], ['GET', '/sample']] as [$m, $p]) {
            self::assertSame(401, $this->call($m, $p)->getStatusCode(), "$m $p");
        }
    }

    public function testSchemaAndSampleAreProxied(): void
    {
        $h = $this->login();
        $schema = $this->json($this->call('GET', '/schema', null, $h));
        self::assertSame(['Anomaly', 'Normal'], $schema['classes']);
        self::assertSame(['Dur' => 1.5], $this->json($this->call('GET', '/sample', null, $h)));
    }

    public function testPredictStoresAndReturnsResult(): void
    {
        $h = $this->login();
        $r = $this->call('POST', '/predictions', ['Dur' => 2.5], $h);
        self::assertSame(201, $r->getStatusCode());
        $data = $this->json($r);
        self::assertSame('Anomaly', $data['prediction']);
        self::assertSame(['Dur' => 2.5], $this->ml->lastFeatures);

        $detail = $this->json($this->call('GET', '/predictions/' . $data['id'], null, $h));
        self::assertSame(['Dur' => 2.5], $detail['input']);
        self::assertSame('test-1', $detail['model_version']);
    }

    public function testMlRejectionBecomes422AndIsNotStored(): void
    {
        $h = $this->login();
        $r = $this->call('POST', '/predictions', ['Wrong' => 1], $h);
        self::assertSame(422, $r->getStatusCode());
        self::assertSame(['Dur'], $this->json($r)['missing']);
        self::assertSame(0, (int) $this->scalar('SELECT COUNT(*) FROM predictions'));
    }

    public function testMlOutageBecomes503(): void
    {
        $h = $this->login();
        $this->ml->down = true;
        self::assertSame(503, $this->call('POST', '/predictions', ['Dur' => 1], $h)->getStatusCode());
        self::assertSame(503, $this->call('GET', '/schema', null, $h)->getStatusCode());
    }

    public function testNonObjectBodyIsRejected(): void
    {
        $h = $this->login();
        self::assertSame(422, $this->call('POST', '/predictions', [1, 2], $h)->getStatusCode());
        self::assertSame(422, $this->call('POST', '/predictions', [], $h)->getStatusCode());
    }

    public function testHistoryIsListedNewestFirstWithPagination(): void
    {
        $h = $this->login();
        for ($i = 0; $i < 3; $i++) {
            $this->call('POST', '/predictions', ['Dur' => $i], $h);
        }
        $page = $this->json($this->call('GET', '/predictions?per_page=2&page=1', null, $h));
        self::assertSame(3, $page['total']);
        self::assertIsArray($page['items']);
        self::assertCount(2, $page['items']);
        self::assertSame(3, $page['items'][0]['id']);
        self::assertArrayNotHasKey('input', $page['items'][0]);
        $second = $this->json($this->call('GET', '/predictions?per_page=2&page=2', null, $h));
        self::assertIsArray($second['items']);
        self::assertCount(1, $second['items']);
    }

    public function testUsersCannotSeeEachOthersRecords(): void
    {
        $alice = $this->login('alice@example.com');
        $bob = $this->login('bob@example.com');
        $id = $this->json($this->call('POST', '/predictions', ['Dur' => 1], $alice))['id'];
        self::assertSame(404, $this->call('GET', "/predictions/$id", null, $bob)->getStatusCode());
        $list = $this->json($this->call('GET', '/predictions', null, $bob));
        self::assertSame(0, $list['total']);
        self::assertSame(200, $this->call('GET', "/predictions/$id", null, $alice)->getStatusCode());
    }

    public function testUnknownAndMalformedIdsAre404(): void
    {
        $h = $this->login();
        self::assertSame(404, $this->call('GET', '/predictions/999', null, $h)->getStatusCode());
        self::assertSame(404, $this->call('GET', '/predictions/abc', null, $h)->getStatusCode());
    }

    public function testSqlInjectionAttemptIsHarmless(): void
    {
        $r = $this->call('POST', '/auth/login', ['email' => "' OR 1=1 --", 'password' => 'whatever1']);
        self::assertSame(401, $r->getStatusCode());
    }
}
