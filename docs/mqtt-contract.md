# Kontrak Data & Topik MQTT — TaggIoT RFID Gate Tracker

Dokumen ini mengacu pada **PRD Bagian 7** dan **README Bagian 7.1**.

## 1. Daftar Reader RFID

| Kode Reader | Zona | Lokasi |
| :--- | :--- | :--- |
| `RDR-IN-01` | `dock_inbound` | Dock Inbound |
| `RDR-OUT-01` | `dock_outbound` | Dock Outbound |
| `RDR-ZA-01` | `gudang_a` | Pintu Ruang Gudang A (Produk Beku) |
| `RDR-ZB-01` | `gudang_b` | Pintu Ruang Gudang B (Produk Segar) |

## 2. Topik Pembacaan Tag

- **Topik:** `taggiot/rfid/{reader_id}/reads`
- **QoS:** `1`
- **Payload JSON:**
```json
{
  "reader_id": "RDR-OUT-01",
  "epc": "E28011700000020A1B2C3D07",
  "rssi": -54,
  "antenna": 1,
  "ts": "2026-12-14T09:00:10.250+07:00"
}
```

## 3. Topik Heartbeat Reader

- **Topik:** `taggiot/rfid/{reader_id}/heartbeat`
- **Interval:** Setiap **10 detik**
- **Batas Offline:** Tidak ada heartbeat selama **30 detik**
- **Payload JSON:**
```json
{
  "reader_id": "RDR-ZB-01",
  "status": "ONLINE",
  "ts": "2026-12-14T09:00:10.000+07:00"
}
```
