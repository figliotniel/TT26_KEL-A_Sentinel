"""
TaggIoT RFID Gate Tracker — IoT Simulator (4 Reader RFID + Panel Kendali Demo)
Mengacu pada PRD Bagian 7 (Kontrak Data & Topik MQTT) dan UC-A01.
"""

import json
import os
import random
import threading
import time
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request
import paho.mqtt.client as mqtt

load_dotenv()

WIB = timezone(timedelta(hours=7))

MQTT_HOST = os.getenv("SIMULATOR_MQTT_HOST", os.getenv("MQTT_HOST", "127.0.0.1"))
MQTT_PORT = int(os.getenv("SIMULATOR_MQTT_PORT", os.getenv("MQTT_PORT", "1883")))
MQTT_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "taggiot/rfid")
HEARTBEAT_INTERVAL = int(os.getenv("RFID_HEARTBEAT_INTERVAL_SECONDS", "10"))
SIMULATOR_PORT = int(os.getenv("SIMULATOR_PORT", "8501"))

READERS = {
    "RDR-IN-01": {"name": "Dock Inbound", "zone": "dock_inbound", "online": True},
    "RDR-OUT-01": {"name": "Dock Outbound", "zone": "dock_outbound", "online": True},
    "RDR-ZA-01": {"name": "Pintu Ruang Gudang A (Beku)", "zone": "gudang_a", "online": True},
    "RDR-ZB-01": {"name": "Pintu Ruang Gudang B (Segar)", "zone": "gudang_b", "online": True},
}

app = Flask(__name__)
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="taggiot-rfid-simulator")
mqtt_connected = False


def now_wib_iso() -> str:
    return datetime.now(WIB).isoformat(timespec="milliseconds")


def on_connect(client, userdata, flags, reason_code, properties):
    global mqtt_connected
    mqtt_connected = (reason_code == 0)


def on_disconnect(client, userdata, flags, reason_code, properties):
    global mqtt_connected
    mqtt_connected = False


mqtt_client.on_connect = on_connect
mqtt_client.on_disconnect = on_disconnect


def connect_mqtt():
    try:
        mqtt_client.connect_async(MQTT_HOST, MQTT_PORT, keepalive=60)
        mqtt_client.loop_start()
    except Exception as exc:
        print(f"[Simulator] Gagal inisialisasi koneksi MQTT ({MQTT_HOST}:{MQTT_PORT}): {exc}")


def heartbeat_loop():
    while True:
        if mqtt_connected:
            for reader_id, info in READERS.items():
                if info["online"]:
                    topic = f"{MQTT_PREFIX}/{reader_id}/heartbeat"
                    payload = {
                        "reader_id": reader_id,
                        "status": "ONLINE",
                        "ts": now_wib_iso(),
                    }
                    mqtt_client.publish(topic, json.dumps(payload), qos=1)
        time.sleep(HEARTBEAT_INTERVAL)


@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "mqtt_host": MQTT_HOST,
        "mqtt_port": MQTT_PORT,
        "mqtt_connected": mqtt_connected,
        "readers": READERS,
    })


@app.post("/api/read")
def simulate_read():
    data = request.get_json(silent=True) or {}
    reader_id = data.get("reader_id", "RDR-IN-01")
    epc = data.get("epc", "E28011700000020A1B2C3D07")
    burst_count = max(1, min(10, int(data.get("burst", 1))))

    if reader_id not in READERS:
        return jsonify({"error": f"Reader {reader_id} tidak dikenal"}), 400
    if not READERS[reader_id]["online"]:
        return jsonify({"error": f"Reader {reader_id} sedang offline"}), 409

    published = []
    topic = f"{MQTT_PREFIX}/{reader_id}/reads"
    for _ in range(burst_count):
        payload = {
            "reader_id": reader_id,
            "epc": epc.upper(),
            "rssi": random.randint(-68, -42),
            "antenna": random.randint(1, 4),
            "ts": now_wib_iso(),
        }
        if mqtt_connected:
            mqtt_client.publish(topic, json.dumps(payload), qos=1)
        published.append(payload)

    return jsonify({"topic": topic, "count": len(published), "reads": published})


@app.get("/")
def index():
    return jsonify({
        "service": "TaggIoT RFID Simulator",
        "readers": READERS,
        "mqtt_connected": mqtt_connected,
        "note": "Panel kendali demo interaktif akan dilengkapi pada tahap simulator.",
    })


if __name__ == "__main__":
    connect_mqtt()
    threading.Thread(target=heartbeat_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=SIMULATOR_PORT, debug=False)
