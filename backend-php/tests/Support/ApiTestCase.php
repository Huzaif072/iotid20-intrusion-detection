<?php

declare(strict_types=1);

namespace App\Tests\Support;

use App\App;
use App\Config;
use App\Database;
use PDO;
use PHPUnit\Framework\TestCase;
use Psr\Http\Message\ResponseInterface;
use Slim\Psr7\Factory\ServerRequestFactory;

abstract class ApiTestCase extends TestCase
{
    protected PDO $pdo;
    protected FakeMlClient $ml;
    /** @var \Slim\App<\Psr\Container\ContainerInterface|null> */
    protected \Slim\App $app;

    protected function setUp(): void
    {
        $this->pdo = Database::connect(':memory:');
        Database::migrate($this->pdo);
        $this->ml = new FakeMlClient();
        $this->app = App::create(new Config(':memory:', 'http://ml.invalid', ['http://localhost:4200']), $this->pdo, $this->ml);
    }

    /**
     * @param array<mixed>|null $body
     * @param array<string, string> $headers
     */
    protected function call(string $method, string $path, ?array $body = null, array $headers = []): ResponseInterface
    {
        $request = (new ServerRequestFactory())->createServerRequest($method, 'http://localhost' . $path);
        foreach ($headers as $name => $value) {
            $request = $request->withHeader($name, $value);
        }
        if ($body !== null) {
            $request = $request->withHeader('Content-Type', 'application/json');
            $request->getBody()->write(json_encode($body, JSON_THROW_ON_ERROR));
            $request->getBody()->rewind();
        }

        return $this->app->handle($request);
    }

    /** @return array<string, mixed> */
    protected function json(ResponseInterface $response): array
    {
        $data = json_decode((string) $response->getBody(), true);
        self::assertIsArray($data);
        /** @var array<string, mixed> $data */
        return $data;
    }

    protected function scalar(string $sql): mixed
    {
        $stmt = $this->pdo->query($sql);
        self::assertNotFalse($stmt);

        return $stmt->fetchColumn();
    }

    /**
     * Registers and logs in; returns the Authorization header.
     *
     * @return array<string, string>
     */
    protected function login(string $email = 'a@example.com', string $password = 'correct-horse'): array
    {
        $this->call('POST', '/auth/register', ['email' => $email, 'password' => $password]);
        $data = $this->json($this->call('POST', '/auth/login', ['email' => $email, 'password' => $password]));
        self::assertIsString($data['token']);

        return ['Authorization' => 'Bearer ' . $data['token']];
    }
}
