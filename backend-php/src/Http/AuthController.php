<?php

declare(strict_types=1);

namespace App\Http;

use App\Repository\TokenRepository;
use App\Repository\UserRepository;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;

final class AuthController
{
    private const MIN_PASSWORD = 8;
    private const MAX_PASSWORD = 72; // bcrypt ignores bytes beyond 72
    /** Hash of a random string nobody knows; verified when the email is unknown, to equalise timing. */
    private const DUMMY_HASH = '$2y$10$7Ut2sIeN7tRdvyMrmpEb8ezBzBYkh4OzbDsoxVvcBMBcMwwKdffLW';

    public function __construct(
        private readonly UserRepository $users,
        private readonly TokenRepository $tokens,
        private readonly int $tokenTtlSeconds,
    ) {
    }

    public function register(Request $request, Response $response): Response
    {
        [$email, $password] = $this->credentials($request);
        if ($email === null || $password === null || filter_var($email, FILTER_VALIDATE_EMAIL) === false || strlen($email) > 254) {
            return Json::error($response, 422, 'A valid email and a password are required.');
        }
        if (strlen($password) < self::MIN_PASSWORD || strlen($password) > self::MAX_PASSWORD) {
            return Json::error($response, 422, sprintf('Password must be %d to %d characters.', self::MIN_PASSWORD, self::MAX_PASSWORD));
        }
        $id = $this->users->create($email, password_hash($password, PASSWORD_DEFAULT));
        if ($id === null) {
            return Json::error($response, 409, 'An account with this email already exists.');
        }

        return Json::respond($response, ['id' => $id, 'email' => $email], 201);
    }

    public function login(Request $request, Response $response): Response
    {
        [$email, $password] = $this->credentials($request);
        if ($email === null || $password === null) {
            return Json::error($response, 422, 'Email and password are required.');
        }
        $user = $this->users->findByEmail($email);
        // Always run one hash verification so "unknown email" and "wrong password" take similar time.
        $ok = password_verify($password, $user['password_hash'] ?? self::DUMMY_HASH);
        if (!$ok || $user === null) {
            return Json::error($response, 401, 'Invalid email or password.');
        }
        $token = bin2hex(random_bytes(32));
        $this->tokens->store($user['id'], $token, $this->tokenTtlSeconds);

        return Json::respond($response, [
            'token' => $token,
            'token_type' => 'Bearer',
            'expires_in' => $this->tokenTtlSeconds,
            'user' => ['id' => $user['id'], 'email' => $user['email']],
        ]);
    }

    public function me(Request $request, Response $response): Response
    {
        return Json::respond($response, ['user' => $request->getAttribute('user')]);
    }

    public function logout(Request $request, Response $response): Response
    {
        $token = $request->getAttribute('token');
        if (is_string($token)) {
            $this->tokens->revoke($token);
        }

        return $response->withStatus(204);
    }

    /** @return array{0: string|null, 1: string|null} */
    private function credentials(Request $request): array
    {
        $body = Json::body($request) ?? [];
        $email = $body['email'] ?? null;
        $password = $body['password'] ?? null;

        return [
            is_string($email) ? strtolower(trim($email)) : null,
            is_string($password) && $password !== '' ? $password : null,
        ];
    }
}
