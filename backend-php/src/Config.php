<?php

declare(strict_types=1);

namespace App;

/** Runtime configuration. Every value comes from an environment variable (see .env.example). */
final class Config
{
    /**
     * @param list<string> $allowedOrigins
     */
    public function __construct(
        public readonly string $dbPath,
        public readonly string $mlServiceUrl,
        public readonly array $allowedOrigins,
        public readonly int $tokenTtlSeconds = 86400,
        public readonly int $mlTimeoutSeconds = 10,
    ) {
    }

    public static function fromEnv(): self
    {
        $origins = array_values(array_filter(array_map(
            'trim',
            explode(',', self::env('CORS_ALLOWED_ORIGINS', 'http://localhost:4200'))
        ), static fn (string $o): bool => $o !== ''));

        return new self(
            self::env('DB_PATH', dirname(__DIR__) . '/var/app.sqlite'),
            self::env('ML_SERVICE_URL', 'http://127.0.0.1:5000'),
            $origins,
            (int) self::env('TOKEN_TTL_SECONDS', '86400'),
            (int) self::env('ML_TIMEOUT_SECONDS', '10'),
        );
    }

    private static function env(string $name, string $default): string
    {
        $value = getenv($name);

        return $value === false || $value === '' ? $default : $value;
    }
}
