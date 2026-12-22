<?php

declare(strict_types=1);

namespace App\Repository;

use PDO;

final class UserRepository
{
    public function __construct(private readonly PDO $pdo)
    {
    }

    /** @return int|null new user id, or null when the email already exists */
    public function create(string $email, string $passwordHash): ?int
    {
        try {
            $stmt = $this->pdo->prepare('INSERT INTO users (email, password_hash, created_at) VALUES (:e, :p, :t)');
            $stmt->execute([':e' => $email, ':p' => $passwordHash, ':t' => time()]);
        } catch (\PDOException $e) {
            if ($e->getCode() === '23000') { // UNIQUE constraint
                return null;
            }
            throw $e;
        }

        return (int) $this->pdo->lastInsertId();
    }

    /** @return array{id: int, email: string, password_hash: string}|null */
    public function findByEmail(string $email): ?array
    {
        $stmt = $this->pdo->prepare('SELECT id, email, password_hash FROM users WHERE email = :e');
        $stmt->execute([':e' => $email]);
        $row = $stmt->fetch();

        return is_array($row)
            ? ['id' => (int) $row['id'], 'email' => (string) $row['email'], 'password_hash' => (string) $row['password_hash']]
            : null;
    }
}
