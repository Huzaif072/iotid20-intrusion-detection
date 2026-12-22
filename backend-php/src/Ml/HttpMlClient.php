<?php

declare(strict_types=1);

namespace App\Ml;

/** Calls the Flask service over HTTP (inside Docker: http://ml-service:5000). */
final class HttpMlClient implements MlClient
{
    public function __construct(private readonly string $baseUrl, private readonly int $timeoutSeconds = 10)
    {
    }

    public function schema(): array
    {
        return $this->request('GET', '/schema');
    }

    public function sample(): array
    {
        return $this->request('GET', '/sample');
    }

    public function predict(array $features): array
    {
        return $this->request('POST', '/predict', $features);
    }

    /**
     * @param non-empty-string $method
     * @param array<string, mixed>|null $body
     * @return array<string, mixed>
     */
    private function request(string $method, string $path, ?array $body = null): array
    {
        $ch = curl_init(rtrim($this->baseUrl, '/') . $path);
        if ($ch === false) {
            throw new MlUnavailableException('Unable to initialise HTTP client.');
        }
        curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
        curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 3);
        curl_setopt($ch, CURLOPT_TIMEOUT, $this->timeoutSeconds);
        curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
        curl_setopt($ch, CURLOPT_HTTPHEADER, ['Accept: application/json', 'Content-Type: application/json']);
        if ($body !== null) {
            curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($body, JSON_THROW_ON_ERROR));
        }

        $raw = curl_exec($ch);
        $status = (int) curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
        curl_close($ch);

        if (!is_string($raw)) {
            throw new MlUnavailableException('ML service is unreachable.');
        }
        $decoded = json_decode($raw, true);
        if (!is_array($decoded)) {
            throw new MlUnavailableException('ML service returned an invalid response.');
        }
        /** @var array<string, mixed> $decoded */
        if ($status >= 500) {
            throw new MlUnavailableException('ML service is not ready.');
        }
        if ($status >= 400) {
            $message = is_string($decoded['error'] ?? null) ? $decoded['error'] : 'Input rejected by the ML service.';
            throw new MlRejectedException($message, $decoded);
        }

        return $decoded;
    }
}
