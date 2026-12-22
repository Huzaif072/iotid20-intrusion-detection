<?php

declare(strict_types=1);

namespace App\Http;

use App\Repository\TokenRepository;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Psr\Http\Server\MiddlewareInterface;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Slim\Psr7\Response as SlimResponse;

/** Requires "Authorization: Bearer <token>"; stores the user and token as request attributes. */
final class AuthMiddleware implements MiddlewareInterface
{
    public function __construct(private readonly TokenRepository $tokens)
    {
    }

    public function process(Request $request, Handler $handler): Response
    {
        $token = null;
        if (preg_match('/^Bearer\s+([A-Za-z0-9]{64})$/', $request->getHeaderLine('Authorization'), $m) === 1) {
            $token = $m[1];
        }
        $user = $token === null ? null : $this->tokens->findUser($token);
        if ($token === null || $user === null) {
            return Json::error(new SlimResponse(), 401, 'Authentication required.')
                ->withHeader('WWW-Authenticate', 'Bearer');
        }

        return $handler->handle($request->withAttribute('user', $user)->withAttribute('token', $token));
    }
}
