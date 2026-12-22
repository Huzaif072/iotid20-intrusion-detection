<?php

declare(strict_types=1);

namespace App\Tests\Support;

use App\Ml\MlClient;
use App\Ml\MlRejectedException;
use App\Ml\MlUnavailableException;

final class FakeMlClient implements MlClient
{
    public bool $down = false;
    /** @var array<string, mixed>|null */
    public ?array $lastFeatures = null;

    public function schema(): array
    {
        $this->guard();

        return ['features' => [['name' => 'Dur', 'kind' => 'number', 'options' => []]], 'classes' => ['Anomaly', 'Normal']];
    }

    public function sample(): array
    {
        $this->guard();

        return ['Dur' => 1.5];
    }

    public function predict(array $features): array
    {
        $this->guard();
        $this->lastFeatures = $features;
        if (!array_key_exists('Dur', $features) || count($features) !== 1) {
            throw new MlRejectedException('Input schema mismatch.', ['error' => 'Input schema mismatch.', 'missing' => ['Dur'], 'extra' => []]);
        }

        return [
            'prediction' => 'Anomaly',
            'prediction_index' => 0,
            'model_version' => 'test-1',
            'probabilities' => ['Anomaly' => 0.9, 'Normal' => 0.1],
            'disclaimer' => 'Research/teaching prototype only.',
        ];
    }

    private function guard(): void
    {
        if ($this->down) {
            throw new MlUnavailableException('ML service is unreachable.');
        }
    }
}
