<?php

use Illuminate\Support\Facades\Route;

Route::prefix('v1')->group(function (): void {
    Route::get('/health', function () {
        return response()->json([
            'status' => 'ok',
            'app' => config('app.name'),
            'mode' => config('rfid.mode'),
            'timestamp' => now()->toIso8601String(),
        ]);
    });
});
