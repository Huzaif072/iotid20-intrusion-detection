<?php

declare(strict_types=1);

namespace App;

use App\Http\AuthController;
use App\Http\AuthMiddleware;
use App\Http\CorsMiddleware;
use App\Http\Json;
use App\Http\PredictionController;
use App\Ml\MlClient;
use App\Repository\PredictionRepository;
use App\Repository\TokenRepository;
use App\Repository\UserRepository;
use PDO;
use Psr\Http\Message\ResponseInterface as Response;
use Psr\Http\Message\ServerRequestInterface as Request;
use Slim\Exception\HttpException;
use Slim\Factory\AppFactory;
use Psr\Container\ContainerInterface;
use Slim\App as SlimApp;
use Slim\Routing\RouteCollectorProxy;

/** Wires the dependencies and routes. Tests call this with an in-memory database and a fake MlClient. */
final class App
{
    /** @return SlimApp<ContainerInterface|null> */
    public static function create(Config $config, PDO $pdo, MlClient $ml): SlimApp
    {
        $users = new UserRepository($pdo);
        $tokens = new TokenRepository($pdo);
        $predictions = new PredictionRepository($pdo);
        $auth = new AuthController($users, $tokens, $config->tokenTtlSeconds);
        $pred = new PredictionController($ml, $predictions);

        $app = AppFactory::create();

        $app->get('/health', static fn (Request $q, Response $r): Response => Json::respond($r, ['status' => 'ok']));
        $app->post('/auth/register', [$auth, 'register']);
        $app->post('/auth/login', [$auth, 'login']);

        $app->group('', function (RouteCollectorProxy $g) use ($auth, $pred): void {
            $g->get('/auth/me', [$auth, 'me']);
            $g->post('/auth/logout', [$auth, 'logout']);
            $g->get('/schema', [$pred, 'schema']);
            $g->get('/sample', [$pred, 'sample']);
            $g->post('/predictions', [$pred, 'create']);
            $g->get('/predictions', [$pred, 'list']);
            $g->get('/predictions/{id}', [$pred, 'show']);
        })->add(new AuthMiddleware($tokens));

        $app->addRoutingMiddleware();
        $errors = $app->addErrorMiddleware(false, false, false);
        $errors->setDefaultErrorHandler(
            static function (Request $request, \Throwable $e) use ($app): Response {
                $status = $e instanceof HttpException ? $e->getCode() : 500;
                $message = $e instanceof HttpException ? $e->getMessage() : 'Internal server error.';

                return Json::error($app->getResponseFactory()->createResponse(), $status, $message);
            }
        );
        $app->add(new CorsMiddleware($config->allowedOrigins)); // added last = outermost

        return $app;
    }
}
