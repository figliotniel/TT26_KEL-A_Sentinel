<?php

return [
    /*
    |--------------------------------------------------------------------------
    | Mode Operasi RFID ("demo" atau "production")
    |--------------------------------------------------------------------------
    | Mode demo     : Dock timeout 120s (2 mnt), Eskalasi 120s (2 mnt)
    | Mode produksi : Dock timeout 1800s (30 mnt), Eskalasi 900s (15 mnt)
    */
    'mode' => env('RFID_MODE', 'demo'),

    /*
    |--------------------------------------------------------------------------
    | Parameter Aturan Bisnis & Timer (PRD Bagian 7.2)
    |--------------------------------------------------------------------------
    */
    'dedup_window_seconds' => (int) env('RFID_DEDUP_WINDOW_SECONDS', 5),
    'dock_timeout_seconds' => (int) env('RFID_DOCK_TIMEOUT_SECONDS', 120),
    'alert_escalation_seconds' => (int) env('RFID_ALERT_ESCALATION_SECONDS', 120),
    'heartbeat_interval_seconds' => (int) env('RFID_HEARTBEAT_INTERVAL_SECONDS', 10),
    'reader_offline_seconds' => (int) env('RFID_READER_OFFLINE_SECONDS', 30),

    /*
    |--------------------------------------------------------------------------
    | Zona Gudang Valid (PRD Bagian 7.1 & README Bagian 8.1)
    |--------------------------------------------------------------------------
    */
    'zones' => [
        'dock_inbound' => 'Di Dock Inbound',
        'gudang_a' => 'Di Gudang A',
        'gudang_b' => 'Di Gudang B',
        'dock_outbound' => 'Di Dock Outbound',
    ],

    /*
    |--------------------------------------------------------------------------
    | Konfigurasi Broker MQTT
    |--------------------------------------------------------------------------
    */
    'mqtt' => [
        'host' => env('MQTT_HOST', 'mosquitto'),
        'port' => (int) env('MQTT_PORT', 1883),
        'username' => env('MQTT_USERNAME'),
        'password' => env('MQTT_PASSWORD'),
        'client_id' => env('MQTT_CLIENT_ID', 'taggiot-backend-consumer'),
        'use_tls' => filter_var(env('MQTT_USE_TLS', false), FILTER_VALIDATE_BOOLEAN),
        'topic_prefix' => env('MQTT_TOPIC_PREFIX', 'taggiot/rfid'),
    ],

    /*
    |--------------------------------------------------------------------------
    | Konfigurasi Notifikasi Telegram
    |--------------------------------------------------------------------------
    */
    'telegram' => [
        'enabled' => filter_var(env('TELEGRAM_ENABLED', false), FILTER_VALIDATE_BOOLEAN),
        'bot_token' => env('TELEGRAM_BOT_TOKEN'),
        'supervisor_chat_id' => env('TELEGRAM_SUPERVISOR_CHAT_ID'),
        'ops_head_chat_id' => env('TELEGRAM_OPS_HEAD_CHAT_ID'),
    ],
];
