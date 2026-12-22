<?php

declare(strict_types=1);

namespace App\Http;

use App\Ml\MlClient;
use App\Ml\MlRejectedException;
use App\Ml\MlUnavailableException;
use App\Repository\PredictionRepository;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;

final class PredictionController
{
    public function __construct(private readonly MlClient $ml, private readonly PredictionRepository $predictions)
    {
    }

    public function schema(Request $request, Response $response): Response
    {
        return $this->proxy($response, fn (): array => $this->ml->schema());
    }

    public function sample(Request $request, Response $response): Response
    {
        return $this->proxy($response, fn (): array => $this->ml->sample());
    }

    /** Orchestration: forward features to the ML service, store the outcome, return it. */
    public function create(Request $request, Response $response): Response
    {
        $features = Json::body($request);
        if ($features === null || $features === []) {
            return Json::error($response, 422, 'Expected a JSON object of input features.');
        }
        try {
            /** @var array<string, mixed> $features */
            $result = $this->ml->predict($features);
        } catch (MlRejectedException $e) {
            return Json::respond($response, ['error' => $e->getMessage()] + array_intersect_key($e->details, ['missing' => 1, 'extra' => 1]), 422);
        } catch (MlUnavailableException $e) {
            return Json::error($response, 503, $e->getMessage());
        }

        $label = $result['prediction'] ?? null;
        if (!is_string($label)) {
            return Json::error($response, 502, 'ML service returned an unexpected response.');
        }
        $probabilities = $this->probabilities($result['probabilities'] ?? null);
        $version = is_string($result['model_version'] ?? null) ? $result['model_version'] : 'unknown';
        $user = $request->getAttribute('user');
        $userId = is_array($user) ? (int) $user['id'] : 0;

        $id = $this->predictions->create($userId, $label, $probabilities, $version, $features);

        return Json::respond($response, [
            'id' => $id,
            'prediction' => $label,
            'probabilities' => $probabilities,
            'model_version' => $version,
            'disclaimer' => is_string($result['disclaimer'] ?? null) ? $result['disclaimer'] : '',
        ], 201);
    }

    public function list(Request $request, Response $response): Response
    {
        $query = $request->getQueryParams();
        $page = max(1, (int) ($query['page'] ?? 1));
        $perPage = min(100, max(1, (int) ($query['per_page'] ?? 20)));
        $data = $this->predictions->listForUser($this->userId($request), $page, $perPage);

        return Json::respond($response, [
            'items' => $data['items'],
            'page' => $page,
            'per_page' => $perPage,
            'total' => $data['total'],
        ]);
    }

    /** @param array<string, string> $args */
    public function show(Request $request, Response $response, array $args): Response
    {
        $id = ctype_digit($args['id'] ?? '') ? (int) $args['id'] : 0;
        // Someone else's record and a missing record both give 404, so ids cannot be probed.
        $row = $id > 0 ? $this->predictions->findForUser($this->userId($request), $id) : null;

        return $row === null ? Json::error($response, 404, 'Prediction not found.') : Json::respond($response, $row);
    }

    private function userId(Request $request): int
    {
        $user = $request->getAttribute('user');

        return is_array($user) ? (int) $user['id'] : 0;
    }

    /** @return array<string, float>|null */
    private function probabilities(mixed $raw): ?array
    {
        if (!is_array($raw)) {
            return null;
        }
        $out = [];
        foreach ($raw as $label => $p) {
            if (is_int($p) || is_float($p)) {
                $out[(string) $label] = (float) $p;
            }
        }

        return $out === [] ? null : $out;
    }

    /** @param callable(): array<string, mixed> $call */
    private function proxy(Response $response, callable $call): Response
    {
        try {
            return Json::respond($response, $call());
        } catch (MlRejectedException | MlUnavailableException $e) {
            return Json::error($response, 503, 'ML service unavailable.');
        }
    }
}
