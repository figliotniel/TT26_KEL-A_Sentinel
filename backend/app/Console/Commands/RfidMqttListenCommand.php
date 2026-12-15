<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;

class RfidMqttListenCommand extends Command
{
    protected $signature = 'rfid:mqtt-listen';

    protected $description = 'Mendengarkan pembacaan tag RFID dan heartbeat reader dari MQTT Broker';

    public function handle(): int
    {
        $host = config('rfid.mqtt.host');
        $port = config('rfid.mqtt.port');
        $prefix = config('rfid.mqtt.topic_prefix');

        $this->info("MQTT Worker siap terhubung ke {$host}:{$port} (topik: {$prefix}/+/reads & {$prefix}/+/heartbeat).");
        $this->comment('Logika pemrosesan penuh (deduplication, movement, alert) akan diimplementasikan pada tahap backend.');

        return self::SUCCESS;
    }
}
