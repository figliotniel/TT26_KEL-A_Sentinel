# Product Requirements Document (PRD)
## TaggIoT RFID Gate Tracker — Pelacakan Pergerakan Palet Real-time di Gate & Zona Gudang

---

## 1. Informasi Dokumen & Proyek

| Atribut | Detail |
| :--- | :--- |
| **Nama Produk** | TaggIoT RFID Gate Tracker |
| **Kode Proyek** | `TT26-KEL-A` |
| **Kelompok / Tim** | Kelompok A — Tim Sentinel *(nama tim boleh diganti oleh anggota)* |
| **Program** | Program Magang TaggIoT 2026 |
| **Klien (Fiktif)** | PT Dingin Segar Logistik (*Cold Storage*, Semarang) |
| **Mentor Pendamping** | Hendriansyah — Direktur Utama PT Teknologi Tata Data (TaggIoT) |
| **Durasi Proyek** | 1 bulan (4 minggu / 20 hari kerja) |
| **Tanggal Mulai** | _____ Desember 2026 |
| **Batas Pengumpulan** | Kamis, 14 Januari 2027 pukul 23.59 WIB |
| **Presentasi Akhir** | Jumat, 15 Januari 2027 |
| **Repositori GitHub** | `figliotniel/tt26_kel-a_sentinel` (Format: `TT26_KEL-A_Sentinel`) |
| **Versi Dokumen** | 1.0 (Acuan Implementasi & Milestone M1) |

---

## 2. Latar Belakang & Tujuan Proyek

### 2.1 Latar Belakang Masalah
PT Dingin Segar Logistik (klien fiktif, fasilitas *cold storage* di Semarang) ingin mengganti pencatatan palet manual dengan teknologi RFID. Setiap palet diberi tag RFID (kode EPC unik) yang terhubung ke data palet meliputi: **produk, jumlah, gudang tujuan, dan tanggal kedaluwarsa**. Fasilitas klien terdiri dari dua ruang dingin utama:
* **Gudang A:** Menyimpan produk beku.
* **Gudang B:** Menyimpan produk segar.

Masalah operasional klien saat ini:
1. *Stock opname* manual memakan waktu 2 hari dan sering terjadi selisih data.
2. Palet yang keluar tanpa dokumen pengiriman (*Delivery Order*) tidak terdeteksi.
3. Palet sering tertahan terlalu lama di area *dock* (di luar ruang dingin) sehingga produk berisiko rusak.

> **Catatan Batasan Modul:** Modul Kelompok B (*TaggIoT RFID Inventory Portal*: registrasi tag, *stock opname* RFID, dan laporan) dikerjakan terpisah. Kelompok A tidak bergantung pada hasil kelompok lain; seluruh data yang dibutuhkan disimulasikan secara mandiri sesuai ketentuan Kontrak Data (Bagian 7).

### 2.2 Tujuan Proyek
1. Membuktikan alur data RFID *end-to-end* (`reader` $\rightarrow$ `broker` $\rightarrow$ `backend` $\rightarrow$ `dashboard` $\rightarrow$ `notifikasi`) berjalan stabil.
2. Memberikan visibilitas lokasi setiap palet secara *real-time* kepada supervisor beserta peringatan dini atas pergerakan yang tidak sah atau berisiko.
3. Melatih kerja tim lintas peran: perencanaan, integrasi perangkat–perangkat lunak, dan pengujian *end-to-end*.

---

## 3. Tim Pelaksana, Peran & Tanggung Jawab

| Nama | Posisi Magang | Peran dalam Proyek | Deliverable Individu Wajib |
| :--- | :--- | :--- | :--- |
| **Figlio Otniel Suliktyono** | Junior Project Manager | Ketua Kelompok & Project Manager | Sprint plan, board tugas aktif, risk/issue log, 4 laporan progres mingguan (setiap Jumat), naskah skenario demo. |
| **Muhammad Babassamasi** | Junior IoT Architect | IoT Engineer — Reader RFID, Simulator & Broker | Kode simulator 4 reader (Python) + panel kendali demo, konfigurasi broker MQTT, dokumen topik & payload, diagram arsitektur final. *(Opsional: 1 reader fisik ESP32 + RC522 / UHF).* |
| **Muhammad Dzaky Hamid** | Junior Fullstack Engineer | Fullstack Engineer — Backend, Database & Dashboard | Backend + API, skema database & migrasi, dashboard web *real-time*, integrasi notifikasi (email/Telegram), dokumentasi API. |
| **Nisaul Khoiriyah Multazam** | Junior QA & QC System | QA Engineer — Pengujian & Mutu | Test plan, minimal 30 test case & hasil eksekusi, bug report, checklist QC tag & reader, release checklist demo, laporan hasil uji akhir. |

*Setiap anggota diperbolehkan membantu pekerjaan anggota lain, namun penanggung jawab utama setiap bagian tetap sesuai tabel di atas.*

---

## 4. Ruang Lingkup (Scope)

### 4.1 Termasuk dalam Ruang Lingkup (*In-Scope*)
* Simulator 4 *reader* RFID (Python) + panel/perintah kendali demo + broker MQTT.
* *Backend* penerima pembacaan RFID via MQTT, penyaring pembacaan ganda (*deduplication*), pencatatan riwayat pergerakan, pelacakan lokasi palet, serta aturan peringatan & eskalasi.
* *Dashboard* web: *feed* aktivitas gate *real-time* (tanpa *reload*), pelacakan lokasi & riwayat palet, daftar & penanganan peringatan, serta manajemen *reader*, tag/palet, dan *Delivery Order* (DO).
* Integrasi notifikasi melalui **email atau bot Telegram**.
* *Test plan*, pengujian *end-to-end*, *checklist* QC tag & *reader*, dan *release checklist*.
* *Deployment* produk ke server demo/staging (VPS/cloud gratis seperti Railway, Render, Fly.io, atau server mentor) dengan URL publik yang dapat diakses.

### 4.2 Di Luar Ruang Lingkup (*Out-of-Scope*)
* *Reader* RFID fisik *(opsional sebagai nilai tambah)*.
* *Stock opname* & laporan inventaris *(dikerjakan oleh Kelompok B)*.
* Integrasi dengan ERP/WMS klien.
* *Deployment* ke server *production* klien *(cukup server demo/staging)*.

### 4.3 Nilai Tambah (*Opsional*)
*Dikerjakan hanya setelah seluruh kebutuhan wajib dan 7 skenario demo berjalan 100% stabil:*
1. *Reader* fisik (ESP32 + RC522 13,56 MHz atau *reader* UHF) ikut mengirim data saat demo.
2. Denah gudang interaktif yang menampilkan jumlah palet per zona.
3. Uji otomatis *end-to-end* (misalnya menggunakan Playwright) untuk skenario peringatan.

---

## 5. Aktor & Hak Akses (Role-Based Access Control)

Akun demo untuk setiap peran wajib disiapkan dan dicantumkan di `README.md`.

| Aktor / Role | Peran & Hak Akses dalam Sistem |
| :--- | :--- |
| **Reader RFID / Simulator** | Mengirim data pembacaan tag (EPC, reader, RSSI, antenna, waktu) dan *heartbeat* melalui protokol MQTT. |
| **Sistem** | Menyaring pembacaan ganda (*dedup*), memperbarui lokasi palet, mencatat riwayat, memantau *heartbeat* & durasi *dock*, memicu peringatan, menjalankan timer eskalasi, dan mengirim notifikasi. |
| **Operator Gudang** | Melihat *feed* aktivitas gate *real-time*, mencari palet (ID/EPC/produk), melihat lokasi terkini dan riwayat pergerakan palet. |
| **Supervisor Gudang** | Semua akses Operator Gudang + menerima notifikasi peringatan, membuka detail peringatan, dan menandai peringatan "Sudah Ditangani" dengan catatan tindakan wajib. |
| **Kepala Operasional** | Menerima notifikasi eskalasi apabila peringatan tidak ditangani dalam batas waktu eskalasi, serta memantau status dan riwayat penanganan peringatan. |
| **Admin IT** | Mendaftarkan *reader* beserta lokasinya dan memantau status koneksi *reader* (*Online/Offline*). |
| **Admin Logistik** | Memasangkan kode EPC ke data palet dan membuat/mengelola *Delivery Order* (DO) yang mengizinkan palet keluar. |

---

## 6. Kebutuhan Fungsional (Daftar Use Case Wajib)

Seluruh 5 *use case* berikut bersifat **wajib**. Spesifikasi lengkap untuk `UC-A01`, `UC-A02`, `UC-A04`, dan `UC-A05` wajib dilengkapi tim paling lambat Hari 5 (Milestone M1).

| ID | Nama Use Case | Aktor | Deskripsi Singkat |
| :--- | :--- | :--- | :--- |
| **UC-A01** | Membaca tag RFID | Reader RFID / Simulator | *Reader* di gate dan pintu gudang mengirim setiap pembacaan tag (EPC, reader, RSSI, waktu) dan *heartbeat* melalui MQTT. |
| **UC-A02** | Mencatat pergerakan palet | Sistem, Operator Gudang | Sistem menyaring pembacaan ganda, mencatat pergerakan palet, dan memperbarui lokasi terkininya. |
| **UC-A03** | Menangani peringatan RFID | Supervisor Gudang, Kepala Operasional, Sistem | Peringatan dibuat untuk pergerakan tidak sah/berisiko; supervisor menangani dan mencatat tindakan; bila tidak ditangani, peringatan dieskalasi. |
| **UC-A04** | Melacak lokasi palet real-time | Supervisor, Operator Gudang | Pengguna mencari palet (ID/EPC/produk) dan melihat lokasi terkini serta riwayat pergerakannya; *dashboard* ter-update tanpa *reload*. |
| **UC-A05** | Mengelola reader, tag & Delivery Order | Admin IT, Admin Logistik | Admin mendaftarkan *reader* dan lokasinya, memasangkan EPC ke palet, serta membuat *Delivery Order* yang mengizinkan palet keluar. |

### 6.1 Spesifikasi Detail Use Case Utama (UC-A03: Menangani Peringatan RFID)
* **Prasyarat:**
  * Simulator *reader* dan *backend* berjalan; palet, tag, dan *Delivery Order* contoh sudah terdaftar.
  * Supervisor sudah login ke *dashboard*.
* **Alur Utama:**
  1. Sistem mendeteksi salah satu kondisi berikut:
     * **(a)** Palet terbaca di *dock outbound* tanpa *Delivery Order* aktif.
     * **(b)** Palet berada di *dock* lebih dari batas waktu tanpa masuk ruang dingin.
     * **(c)** Tag tidak terdaftar terbaca.
     * **(d)** *Reader* tidak mengirim *heartbeat* selama 30 detik.
  2. Sistem membuat peringatan berstatus **"Baru"** sesuai jenisnya (**satu peringatan aktif per palet/reader per jenis**) dan memulai timer eskalasi.
  3. Sistem mengirim notifikasi ke supervisor gudang terkait dan menampilkan peringatan di *dashboard*.
  4. Supervisor membuka detail peringatan (palet, produk, *reader*, waktu, riwayat pergerakan terakhir).
  5. Supervisor menandai peringatan **"Sudah Ditangani"** dan **wajib mengisi catatan tindakan**.
  6. Sistem menyimpan penanganan, menghentikan timer eskalasi, dan mencatat riwayat.
* **Alur Alternatif:**
  * **A1 — Catatan tindakan kosong:** Sistem menolak penyimpanan dan meminta catatan tindakan diisi.
  * **A2 — Tidak ditangani dalam batas waktu eskalasi** (*mode demo:* **2 menit**; *mode produksi:* **15 menit**, dapat dikonfigurasi): Status peringatan berubah menjadi **"Dieskalasi"** dan notifikasi dikirim ke Kepala Operasional.
  * **A3 — Palet yang tertahan di *dock* akhirnya masuk ruang dingin sebelum ditangani:** Peringatan **tetap terbuka** sampai ditangani, dengan tambahan penanda **"palet sudah masuk gudang"** dan informasi **total durasi di *dock***.
* **Kondisi Akhir:** Setiap peringatan memiliki status akhir, waktu penanganan, dan catatan tindakan yang dapat ditelusuri ke riwayat pergerakan palet.

---

## 7. Data, Aturan Bisnis & Kontrak Data

Kontrak data wajib disepakati paling lambat **Hari 5 (M1)** dan didokumentasikan di repositori.

### 7.1 Ketentuan Data Minimal
* **4 Reader RFID:**
  1. `RDR-IN-01` — Dock Inbound
  2. `RDR-OUT-01` — Dock Outbound
  3. `RDR-ZA-01` — Pintu Ruang Gudang A (Produk Beku)
  4. `RDR-ZB-01` — Pintu Ruang Gudang B (Produk Segar)
* **Data Palet & Tag:**
  * Minimal **30 palet terdaftar** (`PLT-A-0001` dst.) dengan kode **EPC 24 karakter heksadesimal**, dilengkapi data: produk, jumlah, gudang tujuan, dan tanggal kedaluwarsa.
  * Minimal **3 tag tidak terdaftar** (untuk simulasi skenario tag tidak dikenal).

### 7.2 Aturan Bisnis & Parameter Waktu
Seluruh batas waktu wajib dapat dikonfigurasi (misalnya melalui *environment variables*):

| Aturan | Nilai Mode Demo | Nilai Mode Produksi | Keterangan |
| :--- | :--- | :--- | :--- |
| **Pembacaan Ganda (Dedup)** | 5 detik | 5 detik | Satu tag dapat terbaca 3–10 kali dalam 2 detik; pembacaan EPC sama di *reader* sama dalam jendela 5 detik dihitung 1 kejadian. |
| **Lokasi Palet** | *Real-time* | *Real-time* | Ditentukan oleh *reader* terakhir yang membacanya (`Dock Inbound`, `Gudang A`, `Gudang B`, `Dock Outbound/Keluar`). |
| **Batas Waktu di Dock** | 2 menit | 30 menit | Palet di Dock Inbound/Outbound melebihi batas tanpa masuk ruang dingin memicu peringatan "Tertahan di dock". |
| **Interval Heartbeat** | 10 detik | 10 detik | Frekuensi pengiriman sinyal status dari setiap *reader*. |
| **Batas Reader Offline** | 30 detik | 30 detik | *Reader* dianggap Offline bila tidak mengirim *heartbeat* selama 30 detik. |
| **Batas Eskalasi Peringatan** | 2 menit | 15 menit | Peringatan berstatus "Baru" yang belum ditangani akan berubah menjadi "Dieskalasi". |

### 7.3 Kontrak Topik & Payload MQTT
* **Topik Pembacaan Tag:**
  `taggiot/rfid/{reader_id}/reads`
  ```json
  {
    "reader_id": "RDR-OUT-01",
    "epc": "E28011700000020A1B2C3D07",
    "rssi": -54,
    "antenna": 1,
    "ts": "2026-12-14T09:00:10.250+07:00"
  }
  ```
* **Topik Heartbeat Reader:**
  `taggiot/rfid/{reader_id}/heartbeat` *(dikirim setiap 10 detik)*

---

## 8. Rekomendasi Arsitektur & Tech Stack (Acuan Implementasi)

*Bagian ini merupakan acuan teknis yang direkomendasikan untuk mempercepat pengembangan dalam waktu 20 hari kerja dengan 1 Fullstack Engineer dan 1 IoT Engineer (dapat disesuaikan pada M1).*

* **Backend, API & Dashboard Web:** Laravel 12 (PHP 8.4) + Livewire 3 + Blade + Tailwind CSS + Laravel Reverb (WebSocket untuk pembaruan *real-time* tanpa *reload*).
* **Database & Cache/Queue:** MySQL 8.0 / PostgreSQL 16 (data relasional) + Redis (*deduplication* 5 detik & *queue* notifikasi).
* **MQTT Consumer & Broker:** Laravel Artisan Worker (`php-mqtt/client`) + Eclipse Mosquitto (lokal via Docker) & HiveMQ Cloud / EMQX Serverless (untuk *staging* online).
* **Simulator IoT:** Python 3 (`paho-mqtt`) dilengkapi panel kendali demo sederhana.
* **Notifikasi:** Bot Telegram (dan/atau Email).
* **Dokumentasi API & Instalasi Lokal:** OpenAPI/Swagger + Docker Compose (satu perintah untuk instalasi lokal).

---

## 9. Skenario Demo Wajib (Kriteria Penerimaan Utama)

Saat presentasi akhir (Hari 20), sistem wajib mampu menjalankan **7 skenario berikut secara berurutan dan langsung (*live*)** dari URL demo online:

1. Palet `PLT-A-0007` terbaca di Dock Inbound $\rightarrow$ muncul di *feed gate* dengan status **"Di Dock Inbound"**.
2. Palet dipindah ke Gudang A $\rightarrow$ lokasi berubah menjadi **"Di Gudang A"**; pembacaan ganda hanya tercatat **satu kali**.
3. Palet lain dibiarkan di Dock Inbound lebih dari 2 menit $\rightarrow$ muncul peringatan **"Tertahan di dock"**.
4. Palet tanpa *Delivery Order* terbaca di Dock Outbound $\rightarrow$ muncul peringatan **"Keluar tanpa DO"**; supervisor menanganinya dengan catatan tindakan.
5. Satu peringatan dibiarkan $\rightarrow$ setelah 2 menit status berubah menjadi **"Dieskalasi"** dan Kepala Operasional menerima notifikasi.
6. Tag tidak terdaftar terbaca $\rightarrow$ muncul peringatan **"Tag tidak dikenal"**; *reader* Gudang B dimatikan $\rightarrow$ status *reader* berubah menjadi **Offline**.
7. Admin memasangkan EPC baru ke palet dan membuat *Delivery Order* $\rightarrow$ palet tersebut keluar di Dock Outbound **tanpa peringatan**.

---

## 10. Timeline, Milestone & Daftar Pengumpulan

### 10.1 Jadwal Kerja (20 Hari Kerja)
| Minggu | Hari | Kegiatan Utama | Milestone / Target |
| :--- | :--- | :--- | :--- |
| **Minggu 1** | Hari 1 | Kick-off: baca dokumen, konfirmasi peran, setup repo, board tugas, & Drive. | Board & repo siap |
| | Hari 2–5 | Analisis & desain: spesifikasi 5 use case, kontrak data/API, wireframe, arsitektur, test plan awal. | **M1** — Desain disetujui mentor (Hari 5) |
| **Minggu 2** | Hari 6–10 | Sprint 1: pengembangan fitur inti & alur utama use case prioritas. | **M2** — Demo internal fitur inti (Hari 10) |
| **Minggu 3** | Hari 11–15 | Sprint 2: fitur lanjutan, alur alternatif, integrasi penuh, & deploy ke server demo/staging. | **M3** — Semua use case terintegrasi & online (Hari 15) |
| **Minggu 4** | Hari 16–18 | Pengujian E2E, UAT internal, perbaikan bug, panduan pengguna. | **Feature Freeze** (Hari 18, 17.00 WIB) |
| | Hari 19 | Finalisasi dokumentasi, video demo (maks. 7 menit), slide (12–20 hal.), gladi presentasi. | **Pengumpulan Akhir** (14 Jan 2027, 23.59 WIB) |
| | Hari 20 | Presentasi akhir (45 menit: 25 mnt presentasi+demo, 20 mnt Q&A) & *peer review* anonim. | **M4** — Presentasi Akhir (15 Jan 2027) |

### 10.2 Daftar Pengumpulan (Hari 19)
* **Deliverable Kelompok:**
  1. Produk RFID Gate Tracker online (URL demo) + repositori GitHub publik (`TT26_KEL-A_Sentinel`) dengan `README.md` lengkap (arsitektur, instalasi lokal via Docker Compose, cara deploy, daftar akun demo).
  2. Dokumen kontrak data/topik MQTT & diagram arsitektur final.
  3. *Test plan*, hasil uji, *checklist* QC tag & *reader*, dan *release checklist*.
  4. Panduan pengguna (*user manual*) singkat per role (PDF atau halaman bantuan di produk).
  5. Slide presentasi akhir (12–20 halaman) dan video rekaman demo cadangan (maks. 7 menit).
* **Deliverable Individu:** Dikumpulkan di Google Drive kelompok pada subfolder dengan nama masing-masing anggota (akses: *"Siapa saja yang memiliki link — Pelihat"*).

---

## 11. Ringkasan Aspek Penilaian

Nilai akhir peserta = **Nilai Kelompok (60%)** + **Nilai Individu (40%)** (skala 1–5 per aspek):
* **Nilai Kelompok (60%):** Kualitas produk akhir (20%), Integrasi & kualitas teknis (15%), Dokumentasi & manajemen proyek (10%), Presentasi akhir (15%).
* **Nilai Individu (40%):** Kontribusi sesuai peran melalui *commit*, *board*, & dokumen (20%), Kolaborasi & komunikasi termasuk *peer review* anonim (10%), Pemahaman sistem saat tanya jawab (10%).