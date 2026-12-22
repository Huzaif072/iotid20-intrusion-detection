<?php

declare(strict_types=1);

namespace App\Ml;

/** Port to the Python inference service. Tests replace it with a fake. */
interface MlClient
{
    /** @return array<string, mixed> */
    public function schema(): array;

    /** @return array<string, mixed> */
    public function sample(): array;

    /**
     * @param array<string, mixed> $features
     * @return array<string, mixed>
     * @throws MlRejectedException when the service rejects the input (HTTP 4xx)
     * @throws MlUnavailableException when the service is unreachable or fails (HTTP 5xx)
     */
    public function predict(array $features): array;
}
