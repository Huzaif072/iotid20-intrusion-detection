<?php

declare(strict_types=1);

namespace App\Repository;

use PDO;

/** Stores only the SHA-256 hash of each token, so a database leak does not expose usable tokens. */
final class TokenRepository
{
    public function __construct(private readonly PDO $pdo)
    {
    }

    public static function hash(string $token): string
    {
        return hash('sha256', $token);
    }

    public function store(int $userId, string $token, int $ttlSeconds): void
    {
        $stmt = $this->pdo->prepare(
            'INSERT INTO api_tokens (user_id, token_hash, expires_at, created_at) VALUES (:u, :h, :x, :c)'
        );
        $stmt->execute([':u' => $userId, ':h' => self::hash($token), ':x' => time() + $ttlSeconds, ':c' => time()]);
    }

    /** @return array{id: int, email: string}|null the owner of a valid, unexpired token */
    public function findUser(string $token): ?array
    {
        $stmt = $this->pdo->prepare(
            'SELECT u.id, u.email FROM api_tokens t JOIN users u ON u.id = t.user_id
             WHERE t.token_hash = :h AND t.expires_at > :now'
        );
        $stmt->execute([':h' => self::hash($token), ':now' => time()]);
        $row = $stmt->fetch();

        return is_array($row) ? ['id' => (int) $row['id'], 'email' => (string) $row['email']] : null;
    }

    public function revoke(string $token): void
    {
        $stmt = $this->pdo->prepare('DELETE FROM api_tokens WHERE token_hash = :h');
        $stmt->execute([':h' => self::hash($token)]);
    }
}
