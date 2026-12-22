<?php

declare(strict_types=1);

namespace App\Tests\Unit;

use App\Config;
use PHPUnit\Framework\TestCase;

final class ConfigTest extends TestCase
{
    protected function tearDown(): void
    {
        putenv('CORS_ALLOWED_ORIGINS');
        putenv('ML_SERVICE_URL');
    }

    public function testDefaults(): void
    {
        $c = Config::fromEnv();
        self::assertSame(['http://localhost:4200'], $c->allowedOrigins);
        self::assertSame(86400, $c->tokenTtlSeconds);
    }

    public function testEnvOverridesAndOriginParsing(): void
    {
        putenv('CORS_ALLOWED_ORIGINS=http://a.test, http://b.test ,');
        putenv('ML_SERVICE_URL=http://ml-service:5000');
        $c = Config::fromEnv();
        self::assertSame(['http://a.test', 'http://b.test'], $c->allowedOrigins);
        self::assertSame('http://ml-service:5000', $c->mlServiceUrl);
    }
}
