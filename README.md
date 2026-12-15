# TaggIoT RFID Gate Tracker (`TT26-KEL-A`)

Sistem pelacakan pergerakan palet berbasis RFID secara *real-time* di area *gate* (*dock inbound/outbound*) dan zona ruang dingin (*Gudang A & Gudang B*) untuk **PT Dingin Segar Logistik (Semarang)**.

> **Program Magang TaggIoT 2026** — Kelompok A (**Tim Sentinel**)  
> **Repositori:** `figliotniel/tt26_kel-a_sentinel`  
> **URL Demo (Staging):** `[Akan diisi setelah deploy M3]`

---

## Daftar Isi

1. [Latar Belakang](#1-latar-belakang)
2. [Tech Stack](#2-tech-stack)
3. [Fitur](#3-fitur)
4. [Struktur Proyek](#4-struktur-proyek)
5. [Panduan Menjalankan Proyek](#5-panduan-menjalankan-proyek)
6. [Desain Database](#6-desain-database)
7. [Dokumentasi API & Kontrak MQTT](#7-dokumentasi-api--kontrak-mqtt)
8. [Aturan Validasi & Bisnis](#8-aturan-validasi--bisnis)
9. [Contoh Request](#9-contoh-request)
10. [Daftar Akun Demo](#10-daftar-akun-demo)
11. [Skenario Demo Wajib](#11-skenario-demo-wajib)
12. [Tim Pelaksana](#12-tim-pelaksana)

---

## 1. Latar Belakang

PT Dingin Segar Logistik (klien fiktif, fasilitas *cold storage* di Semarang) mengelola dua ruang penyimpanan dingin utama—**Gudang A** (produk beku) dan **Gudang B** (produk segar)—yang saat ini masih menggunakan pencatatan manual. Kondisi tersebut menimbulkan tiga masalah operasional:

1. *Stock opname* manual memakan waktu 2 hari dan sering mengalami selisih.
2. Palet yang keluar tanpa dokumen pengiriman (*Delivery Order*) tidak terdeteksi.
3. Palet sering tertahan terlalu lama di area *dock* (di luar ruang dingin) sehingga produk berisiko rusak.

**TaggIoT RFID Gate Tracker** dibangun untuk membuktikan alur data RFID *end-to-end* (`Reader` $\rightarrow$ `MQTT Broker` $\rightarrow$ `Backend` $\rightarrow$ `Dashboard Real-time` $\rightarrow$ `Notifikasi`) agar supervisor memiliki visibilitas lokasi palet secara *real-time* beserta peringatan dini atas pergerakan yang tidak sah atau berisiko.

---

## 2. Tech Stack

| Layer | Teknologi | Keterangan |
| :--- | :--- | :--- |
| **Backend & API** | Laravel 12 (PHP 8.4) | REST API, logika bisnis, *scheduler*, autentikasi RBAC. |
| **Frontend & Real-time UI** | Livewire 3 + Blade + Tailwind CSS + Laravel Reverb | *Dashboard* web *real-time* tanpa *reload* via WebSocket. |
| **Database** | MySQL 8.0 / PostgreSQL 16 | Penyimpanan data master, riwayat pergerakan, dan peringatan. |
| **Cache & Queue** | Redis | *Deduplication* pembacaan tag (TTL 5 detik) & antrean notifikasi. |
| **MQTT Consumer** | Laravel Artisan Worker (`php-mqtt/client`) | *Daemon* penerima data pembacaan tag dan *heartbeat* *reader*. |
| **MQTT Broker** | Eclipse Mosquitto (Lokal) / HiveMQ Cloud (Staging) | Broker komunikasi antara simulator/*reader* dan *backend*. |
| **IoT Simulator** | Python 3 (`paho-mqtt`) + Panel Kendali Demo | Simulasi 4 *reader* RFID, pembacaan ganda, variasi RSSI, & tag asing. |
| **Notifikasi** | Bot Telegram / Email | Pengiriman peringatan instan ke Supervisor & Kepala Operasional. |
| **Dokumentasi API** | OpenAPI / Swagger (Dedoc Scramble) | Dokumentasi interaktif *endpoint* REST API. |
| **DevOps & Pengujian** | Docker Compose, Pest/PHPUnit, Postman, Playwright *(opsional)* | Instalasi lokal satu perintah & pengujian *end-to-end*. |

---

## 3. Fitur

Seluruh fitur mengacu pada 5 *Use Case* wajib dalam PRD:

* **UC-A01 — Pembacaan Tag & Heartbeat RFID:** Simulator 4 *reader* (`RDR-IN-01`, `RDR-OUT-01`, `RDR-ZA-01`, `RDR-ZB-01`) mengirim pembacaan tag (EPC, RSSI, antenna, waktu) dan *heartbeat* setiap 10 detik melalui MQTT, dilengkapi panel kendali untuk skenario demo.
* **UC-A02 — Pencatatan Pergerakan & Deduplication:** Menyaring pembacaan ganda (EPC sama di *reader* sama dalam 5 detik dihitung 1 kejadian), memperbarui lokasi terkini palet, dan mencatat riwayat pergerakan.
* **UC-A03 — Manajemen Peringatan & Eskalasi:**
  * Deteksi otomatis 4 kondisi: **Keluar tanpa DO**, **Tertahan di dock**, **Tag tidak dikenal**, dan **Reader offline**.
  * Notifikasi instan ke Supervisor Gudang dan penanganan dengan catatan tindakan wajib.
  * Eskalasi otomatis ke Kepala Operasional jika tidak ditangani dalam batas waktu.
  * Penandaan otomatis *"Palet sudah masuk gudang"* beserta total durasi *dock* jika palet tertahan akhirnya masuk ruang dingin sebelum ditangani.
* **UC-A04 — Pelacakan Lokasi Palet Real-time:** *Live feed* aktivitas *gate* tanpa *reload* halaman, pencarian palet berdasarkan ID/EPC/produk, serta detail riwayat pergerakan.
* **UC-A05 — Manajemen Reader, Tag & Delivery Order:** Pengelolaan data *reader* & status koneksi (Admin IT), penautan kode EPC 24 karakter heksadesimal ke palet, serta pembuatan & manajemen status *Delivery Order* (Admin Logistik).

---

## 4. Struktur Proyek

```text
TT26_KEL-A_Sentinel/
├── docs/                     # PRD, Kontrak MQTT, Spesifikasi Use Case, Diagram Arsitektur, User Manual
├── simulator/                # Simulator 4 reader RFID (Python) + panel kendali demo
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── backend/                  # Aplikasi Laravel 12 (API, MQTT Worker, Livewire Dashboard, Reverb)
│   ├── app/
│   ├── database/
│   ├── resources/
│   ├── routes/
│   └── Dockerfile
├── qa/                       # Test plan, 30+ test cases, koleksi Postman, checklist QC, Playwright
├── mosquitto/                # Konfigurasi broker MQTT lokal
│   └── config/
│       └── mosquitto.conf
├── docker-compose.yml        # Orkestrasi seluruh layanan lokal (1 perintah)
├── .env.example              # Template konfigurasi & parameter timer (mode demo/produksi)
└── README.md
```

---

## 5. Panduan Menjalankan Proyek

### 5.1 Prasyarat
* Docker & Docker Compose terpasang di perangkat.
* Git untuk mengkloning repositori.

### 5.2 Instalasi Lokal (Satu Perintah via Docker Compose)

1. **Clone repositori:**
   ```bash
   git clone https://github.com/figliotniel/tt26_kel-a_sentinel.git
   cd tt26_kel-a_sentinel
   ```

2. **Salin file konfigurasi lingkungan:**
   ```bash
   cp .env.example .env
   ```
   *(Sesuaikan `TELEGRAM_BOT_TOKEN`, `TELEGRAM_SUPERVISOR_CHAT_ID`, dan `TELEGRAM_OPS_HEAD_CHAT_ID` di `.env` jika ingin mengaktifkan notifikasi Telegram).*

3. **Jalankan seluruh layanan (Backend, Database, Redis, Mosquitto, MQTT Worker, Reverb, Simulator):**
   ```bash
   docker compose up -d --build
   ```

4. **Jalankan migrasi database dan *seeder* data awal (4 reader, 30+ palet, akun demo, contoh DO):**
   ```bash
   docker compose exec backend php artisan migrate --seed
   ```

5. **Akses aplikasi:**
   * **Dashboard Web:** `http://localhost:8000`
   * **Dokumentasi API:** `http://localhost:8000/docs/api`
   * **Panel Kendali Simulator:** `http://localhost:8501`

### 5.3 Panduan Deploy (Staging / Demo Online)
* **Broker MQTT:** Gunakan *cloud broker* gratis (HiveMQ Cloud / EMQX Serverless) dan masukkan kredensial host/port/user/password ke variabel lingkungan `MQTT_*`.
* **Aplikasi Web & Worker:** Deploy folder `backend/` ke **Railway / Render / Fly.io / VPS** dengan menjalankan 3 proses:
  1. Web Server (`php artisan serve` / Nginx + PHP-FPM)
  2. MQTT Consumer Worker (`php artisan rfid:mqtt-listen`)
  3. Scheduler & Queue Worker (`php artisan schedule:work` & `php artisan queue:work`)

---

## 6. Desain Database

### Ringkasan Tabel Utama

| Tabel | Kolom Utama | Fungsi |
| :--- | :--- | :--- |
| **`users`** | `id`, `name`, `email`, `password`, `role`, `telegram_chat_id` | Menyimpan akun pengguna & hak akses RBAC. |
| **`readers`** | `id`, `reader_code` (unik), `name`, `zone`, `status`, `last_heartbeat_at` | Master 4 *reader* RFID dan status koneksi (*Online/Offline*). |
| **`pallets`** | `id`, `pallet_code` (unik), `epc` (unik, 24 hex), `product_name`, `quantity`, `target_warehouse`, `expiry_date`, `current_zone`, `zone_entered_at`, `last_seen_at` | Master minimal 30 palet beserta lokasi terkini. |
| **`delivery_orders`** | `id`, `do_number` (unik), `destination`, `status`, `created_by`, `created_at` | Dokumen pengiriman yang mengizinkan palet keluar. |
| **`delivery_order_items`** | `id`, `delivery_order_id`, `pallet_id` | Relasi *many-to-many* antara DO dan palet. |
| **`rfid_movements`** | `id`, `pallet_id`, `epc`, `reader_id`, `from_zone`, `to_zone`, `rssi`, `antenna`, `read_at` | Riwayat pergerakan palet yang sudah lolos *deduplication*. |
| **`alerts`** | `id`, `type`, `pallet_id`, `reader_id`, `epc`, `status`, `metadata` (JSON), `triggered_at`, `escalated_at`, `resolved_at`, `resolved_by`, `resolution_note` | Daftar peringatan, status eskalasi, dan log penanganan. |

### Relasi Utama
* `readers` **1 — N** `rfid_movements`
* `pallets` **1 — N** `rfid_movements`
* `pallets` **1 — N** `alerts`
* `delivery_orders` **N — M** `pallets` (melalui `delivery_order_items`)
* `users` **1 — N** `alerts` (sebagai `resolved_by`)

---

## 7. Dokumentasi API & Kontrak MQTT

### 7.1 Kontrak Topik & Payload MQTT

* **Pembacaan Tag (`taggiot/rfid/{reader_id}/reads`)**
  ```json
  {
    "reader_id": "RDR-OUT-01",
    "epc": "E28011700000020A1B2C3D07",
    "rssi": -54,
    "antenna": 1,
    "ts": "2026-12-14T09:00:10.250+07:00"
  }
  ```
* **Heartbeat Reader (`taggiot/rfid/{reader_id}/heartbeat`) — setiap 10 detik**
  ```json
  {
    "reader_id": "RDR-ZB-01",
    "status": "ONLINE",
    "ts": "2026-12-14T09:00:10.000+07:00"
  }
  ```

### 7.2 Ringkasan Endpoint REST API (`/api/v1`)

| Method | Endpoint | Role | Deskripsi |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/login` | Publik | Autentikasi dan mendapatkan Bearer Token. |
| `GET` | `/pallets` | Semua Role | Daftar palet, pencarian (`q` = ID/EPC/produk), filter `zone`. |
| `GET` | `/pallets/{id}` | Semua Role | Detail palet beserta riwayat pergerakan. |
| `POST` | `/pallets` | Admin Logistik | Menambah palet baru & memasangkan kode EPC. |
| `PATCH` | `/pallets/{id}/epc` | Admin Logistik | Memasangkan atau mengubah kode EPC pada palet. |
| `GET` | `/movements` | Semua Role | *Feed* riwayat pergerakan *gate* terbaru. |
| `GET` | `/alerts` | Semua Role | Daftar peringatan (filter `status`: `new`, `escalated`, `resolved`). |
| `POST` | `/alerts/{id}/resolve` | Supervisor / Kepala Ops | Menandai peringatan "Sudah Ditangani" dengan catatan wajib. |
| `GET` | `/readers` | Admin IT / Semua | Daftar *reader* beserta status *Online/Offline*. |
| `POST` | `/readers` | Admin IT | Mendaftarkan *reader* baru dan zonanya. |
| `GET` | `/delivery-orders` | Admin Logistik / Supervisor | Daftar *Delivery Order*. |
| `POST` | `/delivery-orders` | Admin Logistik | Membuat *Delivery Order* baru beserta daftar palet. |

---

## 8. Aturan Validasi & Bisnis

### 8.1 Validasi Input
* **Kode EPC:** Wajib tepat **24 karakter heksadesimal** (`regex:/^[0-9A-Fa-f]{24}$/`) dan **unik** di tabel `pallets`.
* **Kode Reader:** Wajib unik dan terhubung ke salah satu zona valid (`dock_inbound`, `gudang_a`, `gudang_b`, `dock_outbound`).
* **Penanganan Peringatan (Alur Alternatif A1):** Kolom `resolution_note` (catatan tindakan) **wajib diisi** (minimal 5 karakter). Sistem menolak permintaan (`422 Unprocessable Entity`) jika kosong.
* **Delivery Order:** Nomor DO wajib unik; minimal memuat 1 `pallet_id` yang valid.

### 8.2 Aturan Bisnis & Timer (Dapat Dikonfigurasi via `.env`)
* **Deduplication:** Pembacaan `reader_id` + `epc` yang sama dalam **5 detik** dihitung 1 kejadian.
* **Batas Waktu di Dock:** **2 menit** (mode demo) / **30 menit** (mode produksi).
* **Batas Eskalasi Peringatan:** **2 menit** (mode demo) / **15 menit** (mode produksi).
* **Batas Reader Offline:** Tidak ada *heartbeat* selama **30 detik**.
* **Unik Peringatan Aktif:** Maksimal **1 peringatan aktif** per kombinasi palet/*reader* dan jenis peringatan.
* **Alur Alternatif A3:** Jika palet yang tertahan di *dock* masuk ke Gudang A/B sebelum peringatan ditangani, peringatan tetap terbuka dengan penanda `"palet sudah masuk gudang"` dan total durasi di *dock*.

---

## 9. Contoh Request

### 9.1 Menangani Peringatan (`POST /api/v1/alerts/12/resolve`)
```bash
curl -X POST http://localhost:8000/api/v1/alerts/12/resolve \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "resolution_note": "Palet sudah dicek bersama operator, dikembalikan ke area staging menunggu DO diterbitkan."
  }'
```
**Contoh Response Sukses (`200 OK`):**
```json
{
  "message": "Peringatan berhasil ditangani.",
  "data": {
    "id": 12,
    "status": "resolved",
    "resolved_at": "2026-12-15T10:15:00+07:00",
    "resolution_note": "Palet sudah dicek bersama operator, dikembalikan ke area staging menunggu DO diterbitkan."
  }
}
```

### 9.2 Membuat Delivery Order (`POST /api/v1/delivery-orders`)
```bash
curl -X POST http://localhost:8000/api/v1/delivery-orders \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "do_number": "DO-2026-0001",
    "destination": "PT Retail Dingin Jaya - Jakarta",
    "status": "active",
    "pallet_ids": [7]
  }'
```

### 9.3 Memasangkan EPC Baru ke Palet (`PATCH /api/v1/pallets/7/epc`)
```bash
curl -X PATCH http://localhost:8000/api/v1/pallets/7/epc \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "epc": "E28011700000020A1B2C3D07"
  }'
```

---

## 10. Daftar Akun Demo

Akun berikut otomatis dibuat saat menjalankan `php artisan migrate --seed`:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin IT** | `admin.it@dinginsegar.test` | `password123` |
| **Admin Logistik** | `admin.logistik@dinginsegar.test` | `password123` |
| **Operator Gudang** | `operator@dinginsegar.test` | `password123` |
| **Supervisor Gudang** | `supervisor@dinginsegar.test` | `password123` |
| **Kepala Operasional** | `kepala.ops@dinginsegar.test` | `password123` |

---

## 11. Skenario Demo Wajib

1. Palet `PLT-A-0007` terbaca di Dock Inbound $\rightarrow$ muncul di *feed gate* dengan status **"Di Dock Inbound"**.
2. Palet dipindah ke Gudang A $\rightarrow$ lokasi berubah **"Di Gudang A"**; pembacaan ganda hanya tercatat **1 kali**.
3. Palet lain dibiarkan di Dock Inbound > 2 menit $\rightarrow$ peringatan **"Tertahan di dock"**.
4. Palet tanpa DO terbaca di Dock Outbound $\rightarrow$ peringatan **"Keluar tanpa DO"**; supervisor menangani dengan catatan tindakan.
5. Satu peringatan dibiarkan > 2 menit $\rightarrow$ status **"Dieskalasi"** dan Kepala Operasional menerima notifikasi.
6. Tag tidak terdaftar terbaca $\rightarrow$ peringatan **"Tag tidak dikenal"**; *reader* Gudang B dimatikan $\rightarrow$ status *reader* **Offline**.
7. Admin memasangkan EPC baru ke palet dan membuat DO aktif $\rightarrow$ palet keluar di Dock Outbound **tanpa peringatan**.

---

## 12. Tim Pelaksana

| Nama | Peran dalam Proyek |
| :--- | :--- |
| **Figlio Otniel Suliktyono** | Ketua Kelompok & Project Manager |
| **Muhammad Babassamasi** | IoT Engineer — Reader RFID, Simulator & Broker |
| **Muhammad Dzaky Hamid** | Fullstack Engineer — Backend, Database & Dashboard |
| **Nisaul Khoiriyah Multazam** | QA Engineer — Pengujian & Mutu |

**Mentor Pendamping:** Hendriansyah — Direktur Utama PT Teknologi Tata Data (TaggIoT)