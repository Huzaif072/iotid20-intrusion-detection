<?php

declare(strict_types=1);

namespace App\Tests\Unit;

use App\Ml\HttpMlClient;
use App\Ml\MlUnavailableException;
use PHPUnit\Framework\TestCase;

final class HttpMlClientTest extends TestCase
{
    public function testUnreachableServiceRaisesUnavailable(): void
    {
        $this->expectException(MlUnavailableException::class);
        (new HttpMlClient('http://127.0.0.1:1', 2))->predict(['a' => 1]);
    }
}
