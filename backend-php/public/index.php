<?php

declare(strict_types=1);

use App\App;
use App\Config;
use App\Database;
use App\Ml\HttpMlClient;

require __DIR__ . '/../vendor/autoload.php';

$config = Config::fromEnv();
$pdo = Database::connect($config->dbPath);
Database::migrate($pdo);

App::create($config, $pdo, new HttpMlClient($config->mlServiceUrl, $config->mlTimeoutSeconds))->run();
