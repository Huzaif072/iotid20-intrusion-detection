<?php

declare(strict_types=1);

namespace App\Repository;

use PDO;

/** @phpstan-type PredictionRow array{id: int, prediction: string, probabilities: array<string, float>|null, model_version: string, created_at: int, input?: array<string, mixed>} */
final class PredictionRepository
{
    public function __construct(private readonly PDO $pdo)
    {
    }

    /**
     * @param array<string, mixed> $input
     * @param array<string, float>|null $probabilities
     */
    public function create(int $userId, string $prediction, ?array $probabilities, string $modelVersion, array $input): int
    {
        $stmt = $this->pdo->prepare(
            'INSERT INTO predictions (user_id, prediction, probabilities, model_version, input_json, created_at)
             VALUES (:u, :p, :pr, :m, :i, :t)'
        );
        $stmt->execute([
            ':u' => $userId,
            ':p' => $prediction,
            ':pr' => $probabilities === null ? null : json_encode($probabilities, JSON_THROW_ON_ERROR),
            ':m' => $modelVersion,
            ':i' => json_encode($input, JSON_THROW_ON_ERROR),
            ':t' => time(),
        ]);

        return (int) $this->pdo->lastInsertId();
    }

    /** @return array{items: list<PredictionRow>, total: int} newest first, only the given user's rows */
    public function listForUser(int $userId, int $page, int $perPage): array
    {
        $count = $this->pdo->prepare('SELECT COUNT(*) FROM predictions WHERE user_id = :u');
        $count->execute([':u' => $userId]);
        $total = (int) $count->fetchColumn();

        $stmt = $this->pdo->prepare(
            'SELECT id, prediction, probabilities, model_version, created_at FROM predictions
             WHERE user_id = :u ORDER BY id DESC LIMIT :l OFFSET :o'
        );
        $stmt->bindValue(':u', $userId, PDO::PARAM_INT);
        $stmt->bindValue(':l', $perPage, PDO::PARAM_INT);
        $stmt->bindValue(':o', ($page - 1) * $perPage, PDO::PARAM_INT);
        $stmt->execute();

        $items = [];
        foreach ($stmt->fetchAll() as $row) {
            $items[] = self::map($row, false);
        }

        return ['items' => $items, 'total' => $total];
    }

    /** @return PredictionRow|null null when missing or owned by someone else */
    public function findForUser(int $userId, int $id): ?array
    {
        $stmt = $this->pdo->prepare('SELECT * FROM predictions WHERE id = :id AND user_id = :u');
        $stmt->execute([':id' => $id, ':u' => $userId]);
        $row = $stmt->fetch();

        return is_array($row) ? self::map($row, true) : null;
    }

    /**
     * @param array<mixed> $row
     * @return PredictionRow
     */
    private static function map(array $row, bool $withInput): array
    {
        $probabilities = is_string($row['probabilities'] ?? null) ? json_decode($row['probabilities'], true) : null;
        $out = [
            'id' => (int) $row['id'],
            'prediction' => (string) $row['prediction'],
            'probabilities' => is_array($probabilities) ? $probabilities : null,
            'model_version' => (string) $row['model_version'],
            'created_at' => (int) $row['created_at'],
        ];
        if ($withInput) {
            $input = json_decode((string) $row['input_json'], true);
            $out['input'] = is_array($input) ? $input : [];
        }

        return $out;
    }
}
