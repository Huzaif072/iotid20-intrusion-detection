<?php

declare(strict_types=1);

namespace App\Tests\Feature;

use App\Tests\Support\ApiTestCase;

final class CorsAndErrorsTest extends ApiTestCase
{
    public function testPreflightFromAllowedOrigin(): void
    {
        $r = $this->call('OPTIONS', '/predictions', null, ['Origin' => 'http://localhost:4200', 'Access-Control-Request-Method' => 'POST']);
        self::assertSame(204, $r->getStatusCode());
        self::assertSame('http://localhost:4200', $r->getHeaderLine('Access-Control-Allow-Origin'));
        self::assertStringContainsString('Authorization', $r->getHeaderLine('Access-Control-Allow-Headers'));
    }

    public function testDisallowedOriginGetsNoCorsHeaders(): void
    {
        $r = $this->call('GET', '/health', null, ['Origin' => 'http://evil.example']);
        self::assertSame(200, $r->getStatusCode());
        self::assertFalse($r->hasHeader('Access-Control-Allow-Origin'));
    }

    public function testActualResponsesCarryCorsHeaders(): void
    {
        $r = $this->call('GET', '/auth/me', null, ['Origin' => 'http://localhost:4200']);
        self::assertSame(401, $r->getStatusCode());
        self::assertSame('http://localhost:4200', $r->getHeaderLine('Access-Control-Allow-Origin'));
    }

    public function testUnknownRouteIsJson404(): void
    {
        $r = $this->call('GET', '/nope');
        self::assertSame(404, $r->getStatusCode());
        self::assertSame('application/json', $r->getHeaderLine('Content-Type'));
    }

    public function testWrongMethodIsJson405(): void
    {
        self::assertSame(405, $this->call('DELETE', '/health')->getStatusCode());
    }
}
