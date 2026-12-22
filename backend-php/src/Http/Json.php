<?php

declare(strict_types=1);

namespace App\Http;

use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;

final class Json
{
    public static function respond(Response $response, mixed $data, int $status = 200): Response
    {
        $response->getBody()->write(json_encode($data, JSON_THROW_ON_ERROR | JSON_UNESCAPED_SLASHES));

        return $response->withHeader('Content-Type', 'application/json')->withStatus($status);
    }

    public static function error(Response $response, int $status, string $message): Response
    {
        return self::respond($response, ['error' => $message], $status);
    }

    /** @return array<mixed>|null decoded JSON object, or null if the body is not a JSON object */
    public static function body(Request $request): ?array
    {
        $decoded = json_decode((string) $request->getBody(), true);

        return is_array($decoded) && !array_is_list($decoded) ? $decoded : null;
    }
}
