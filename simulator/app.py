"""
TaggIoT RFID Gate Tracker — IoT Simulator (4 Reader RFID + Panel Kendali Web)
Mengacu pada docs/mqtt-contract.md, PRD Bagian 7, dan UC-A01.
"""
import json
import os
import random
import threading
import time
from datetime import datetime, timezone, timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request, render_template
import paho.mqtt.client as mqtt

load_dotenv()

WIB = timezone(timedelta(hours=7))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- Konfigurasi MQTT ---
MQTT_HOST = os.getenv("SIMULATOR_MQTT_HOST", os.getenv("MQTT_HOST", "127.0.0.1"))
MQTT_PORT = int(os.getenv("SIMULATOR_MQTT_PORT", os.getenv("MQTT_PORT", "1883")))
MQTT_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "taggiot/rfid")
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")
MQTT_USE_TLS = os.getenv("MQTT_USE_TLS", "false").lower() == "true"

HEARTBEAT_INTERVAL = int(os.getenv("RFID_HEARTBEAT_INTERVAL_SECONDS", "10"))
SIMULATOR_PORT = int(os.getenv("SIMULATOR_PORT", "8501"))

READERS = {
    "RDR-IN-01":  {"name": "Dock Inbound",  "zone": "dock_inbound",  "online": True, "held": False},
    "RDR-OUT-01": {"name": "Dock Outbound", "zone": "dock_outbound", "online": True, "held": False},
    "RDR-ZA-01":  {"name": "Gudang A",      "zone": "gudang_a",      "online": True, "held": False},
    "RDR-ZB-01":  {"name": "Gudang B",      "zone": "gudang_b",      "online": True, "held": False},
}


def load_seed(name, default):
    path = os.path.join(BASE_DIR, name)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        print(f"[Simulator] Gagal load seed {name}: {exc}")
        return default


PALLETS = load_seed("pallets.json", [])
UNREGISTERED = load_seed("unregistered_tags.json", {"unknown_tags": [], "demo7_reserved_epc": ""})

app = Flask(__name__)

mqtt_client = mqtt.Client(
    mqtt.CallbackAPIVersion.VERSION2,
    client_id="taggiot-rfid-simulator",
)
mqtt_connected = False


def now_wib_iso() -> str:
    return datetime.now(WIB).isoformat(timespec="milliseconds")


def on_connect(client, userdata, flags, reason_code, properties):
    global mqtt_connected
    mqtt_connected = (reason_code == 0)
    print(f"[Simulator] MQTT connect: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties):
    global mqtt_connected
    mqtt_connected = False
    print(f"[Simulator] MQTT disconnect: {reason_code}")


mqtt_client.on_connect = on_connect
mqtt_client.on_disconnect = on_disconnect


def connect_mqtt():
    if MQTT_USERNAME:
        mqtt_client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    if MQTT_USE_TLS:
        mqtt_client.tls_set()
    try:
        mqtt_client.connect_async(MQTT_HOST, MQTT_PORT, keepalive=60)
        mqtt_client.loop_start()
        print(f"[Simulator] Inisialisasi MQTT ke {MQTT_HOST}:{MQTT_PORT} (tls={MQTT_USE_TLS})")
    except Exception as exc:
        print(f"[Simulator] Gagal inisialisasi MQTT: {exc}")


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


def publish_read(reader_id: str, epc: str, burst_count: int):
    published = []
    if reader_id not in READERS:
        raise ValueError(f"Reader {reader_id} tidak dikenal")
    if not READERS[reader_id]["online"]:
        raise RuntimeError(f"Reader {reader_id} sedang offline")
    if READERS[reader_id]["held"]:
        raise RuntimeError(f"Reader {reader_id} sedang ditahan (held)")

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
    return published


# ---------------- REST API ----------------

@app.get("/health")
def health():
    return jsonify({
        "status": "ok",
        "mqtt_host": MQTT_HOST,
        "mqtt_port": MQTT_PORT,
        "mqtt_connected": mqtt_connected,
        "readers": READERS,
        "pallets_count": len(PALLETS),
    })


@app.get("/api/pallets")
def api_pallets():
    return jsonify(PALLETS)


@app.get("/api/unregistered")
def api_unregistered():
    return jsonify(UNREGISTERED)


@app.post("/api/read")
def api_read():
    data = request.get_json(silent=True) or {}
    reader_id = data.get("reader_id", "RDR-IN-01")
    epc = data.get("epc", "E28011700000020A00000007")
    burst = max(1, min(10, int(data.get("burst", 3))))
    try:
        published = publish_read(reader_id, epc, burst)
    except (ValueError, RuntimeError) as exc:
        return jsonify({"error": str(exc)}), 400
    topic = f"{MQTT_PREFIX}/{reader_id}/reads"
    return jsonify({"topic": topic, "count": len(published), "reads": published})


@app.post("/api/readers/<reader_id>/off")
def api_reader_off(reader_id):
    if reader_id not in READERS:
        return jsonify({"error": "Reader tidak dikenal"}), 404
    READERS[reader_id]["online"] = False
    return jsonify({"reader_id": reader_id, "online": False})


@app.post("/api/readers/<reader_id>/on")
def api_reader_on(reader_id):
    if reader_id not in READERS:
        return jsonify({"error": "Reader tidak dikenal"}), 404
    READERS[reader_id]["online"] = True
    return jsonify({"reader_id": reader_id, "online": True})


@app.post("/api/readers/<reader_id>/hold")
def api_reader_hold(reader_id):
    if reader_id not in READERS:
        return jsonify({"error": "Reader tidak dikenal"}), 404
    READERS[reader_id]["held"] = True
    return jsonify({"reader_id": reader_id, "held": True})


@app.post("/api/readers/<reader_id>/release")
def api_reader_release(reader_id):
    if reader_id not in READERS:
        return jsonify({"error": "Reader tidak dikenal"}), 404
    READERS[reader_id]["held"] = False
    return jsonify({"reader_id": reader_id, "held": False})


@app.post("/api/inject")
def api_inject():
    data = request.get_json(silent=True) or {}
    reader_id = data.get("reader_id", "RDR-OUT-01")
    epc = data.get("epc", "")
    burst = max(1, min(10, int(data.get("burst", 3))))
    if not epc or len(epc) != 24:
        return jsonify({"error": "EPC harus 24 karakter heksadesimal"}), 400
    try:
        published = publish_read(reader_id, epc, burst)
    except (ValueError, RuntimeError) as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify({"topic": f"{MQTT_PREFIX}/{reader_id}/reads", "count": len(published), "reads": published})


# ---------------- Panel HTML ----------------

@app.get("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    connect_mqtt()
    threading.Thread(target=heartbeat_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=SIMULATOR_PORT, debug=False)