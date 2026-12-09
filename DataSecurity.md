# Analisis Keamanan Data, Web (Cyber Security) & Revisi Struktur Database — MinyaKu (Jelantah Berkah)

Dokumen ini merupakan panduan resmi **keamanan aplikasi web (Cyber Security)** sekaligus **cetak biru revisi struktur database (Supabase PostgreSQL & Storage)** untuk aplikasi **MinyaKu** (**Next.js App Router + FastAPI + Supabase**) sebelum dirilis ke publik.

---

## 1. Ringkasan Eksekutif & Status Kesiapan Launch

> **Status Saat Ini:** 🔴 **BELUM AMAN untuk Launch Publik / Produksi**  
> Aplikasi saat ini sudah layak untuk **uji coba / prototipe tertutup**, namun **wajib menyelesaikan seluruh temuan `CRITICAL`** dan **revisi struktur database** (khususnya penguncian RLS & penambahan tabel transaksi permanen) sebelum dibuka kepada warga secara luas.

| Tingkat Keparahan | Jumlah Temuan | Dampak Utama Jika Diabaikan |
| :--- | :---: | :--- |
| **CRITICAL** | **4** | Pengambilalihan akun `SUPER_ADMIN_RW`, akses penuh ke tabel database langsung lewat API publik Supabase, dan kebocoran data warga. |
| **HIGH** | **4** | Serangan *brute-force* PIN 6 digit, penyalahgunaan *wildcard* query login, dan akses lintas domain tidak terkendali. |
| **MEDIUM** | **4** | Pencurian sesi token jika terjadi XSS, ketiadaan *security headers*, tereksposnya struktur API di `/docs`, dan hilangnya data setoran saat server restart. |
| **LOW** | **2** | Kerentanan paket dependensi pihak ketiga dan jejak audit insiden keamanan yang belum permanen. |

---

## 2. Temuan Kerentanan Keamanan Web & Data

### A. Temuan Tingkat CRITICAL (Wajib Diperbaiki Sebelum Launch)

#### 1. Hardcoded `JWT_SECRET_KEY` & Kredensial Fallback di Kode Sumber
- **Lokasi:** `backend/core/config.py` (baris 11–13)
- **Masalah:** `JWT_SECRET_KEY`, `SUPABASE_URL`, dan `SUPABASE_KEY` memiliki nilai *fallback* tertulis langsung di dalam kode (*hardcoded*). Jika kode terbuka atau variabel lingkungan server gagal terbaca, pihak luar dapat memalsukan token JWT dengan role `SUPER_ADMIN_RW`.
- **Solusi Wajib:**
  - Hapus seluruh nilai *default/fallback* rahasia pada `JWT_SECRET_KEY`. Buat aplikasi **gagal startup (`RuntimeError`)** apabila `JWT_SECRET_KEY` kosong atau masih memakai nilai contoh.
  - Gunakan kunci acak minimal 32–64 byte (`openssl rand -hex 32`) di `.env` dan Vercel Environment Variables, lalu rotasi berkala.

#### 2. Kebijakan Row-Level Security (RLS) Supabase Terbuka Penuh untuk `anon`
- **Lokasi:** Database Supabase (`public.users` — policy `"Allow read and update users for app"`)
- **Masalah:** RLS memang aktif, namun policy yang terpasang mengizinkan peran publik `anon` melakukan seluruh operasi (`FOR ALL TO anon, authenticated USING (true) WITH CHECK (true)`). Siapa saja yang mengetahui *publishable/anon key* dapat menembak REST API Supabase secara langsung tanpa melewati FastAPI untuk membaca seluruh PIN/password, mengubah `role` menjadi `SUPER_ADMIN_RW`, atau menghapus data.
- **Solusi Wajib:**
  - Hapus policy permisif `USING (true)` untuk role `anon`.
  - Kunci seluruh tabel di schema `public` agar **tidak bisa dibaca/ditulis oleh `anon`** melalui Data API.
  - Pada backend FastAPI (`backend/core/config.py` & `database.py`), gunakan **`SUPABASE_SERVICE_ROLE_KEY` / Secret Key** yang **hanya disimpan di server backend** (tidak pernah dikirim ke browser).

#### 3. Password & PIN Disimpan dan Dibandingkan dalam Bentuk Plain Text
- **Lokasi:** Tabel `public.users`, `backend/routers/auth_router.py`, `backend/services/user_service.py`
- **Masalah:** Kolom `password` (Nama Depan KK) dan `pin` (6 digit) tersimpan sebagai teks biasa (*plain text*). Jika database bocor atau dilihat oleh pihak tidak berwenang, seluruh PIN warga dan Super Admin langsung terbongkar. Perbandingan string langsung (`==`) juga rentan *timing attack*.
- **Solusi Wajib:**
  - Hash `pin` (dan `password`) menggunakan **`bcrypt`** atau **`argon2`** (`pwdlib`/`passlib`) dengan *salt* unik sebelum disimpan ke database.
  - Gunakan verifikasi konstan (*constant-time comparison* / fungsi `verify()` bawaan library hashing).

#### 4. Endpoint `GET /api/users` Terbuka Tanpa Autentikasi (Kebocoran Data PII)
- **Lokasi:** `backend/routers/user_router.py` (baris 15–21)
- **Masalah:** Endpoint `GET /api/users` tidak memakai `Depends(get_current_user)` dan tidak membatasi role. Siapa saja dapat memanggil endpoint ini untuk mengunduh seluruh daftar akun warga (`username`, `nama_lengkap`, `rt`, `no_hp`, `total_liter`, `is_first_login`).
- **Solusi Wajib:**
  - Wajibkan `Depends(get_current_user)` pada `GET /api/users`.
  - Batasi akses hanya untuk `SUPER_ADMIN_RW` (seluruh RW) dan `ADMIN_RT` (hanya `rt` miliknya saja). Role `WARGA` wajib ditolak (`403 Forbidden`).

---

### B. Temuan Tingkat HIGH (Risiko Eksploitasi Tinggi)

#### 5. Konfigurasi CORS Terlalu Terbuka (`allow_origins=["*"]`)
- **Lokasi:** `backend/main.py` (baris 23–29)
- **Masalah:** `allow_origins=["*"]` bersama `allow_credentials=True` mengizinkan situs pihak ketiga mana pun melakukan permintaan ke backend menggunakan browser korban.
- **Solusi Wajib:** Batasi `allow_origins` hanya pada domain resmi Frontend (misal `https://minya-ku.vercel.app` dan `http://localhost:3000` untuk pengembangan) lewat environment variable `ALLOWED_ORIGINS`.

#### 6. Tidak Ada Rate Limiting & Proteksi Brute-Force Login
- **Lokasi:** `backend/routers/auth_router.py` (`POST /api/auth/login`, `POST /api/auth/setup-pin`)
- **Masalah:** PIN warga hanya 6 digit angka (1.000.000 kombinasi). Tanpa pembatasan percobaan, skrip otomatis dapat menebak PIN dalam hitungan menit.
- **Solusi Wajib:** Terapkan *rate limiting* (`slowapi` / Redis) dan mekanisme penguncian akun sementara di database (`failed_login_attempts >= 5` $\rightarrow$ kunci 15 menit via `locked_until`).

#### 7. Username Enumeration & Kebocoran Status Aktivasi Akun
- **Lokasi:** `backend/routers/auth_router.py` (`GET /api/auth/check-username/{username}`, baris 24–40)
- **Masalah:** Endpoint publik ini mengembalikan `nama_lengkap` sekaligus `is_first_login`. Karena password awal warga adalah Nama Depan KK, penyerang dapat menebak nomor rumah yang masih `is_first_login: true` dan langsung memperoleh namanya dari respons yang sama untuk membajak akun.
- **Solusi Wajib:** Hapus `nama_lengkap` dari respons endpoint publik sebelum login berhasil, dan samakan pesan error login (`"Username atau kredensial tidak valid"`).

#### 8. PostgREST Wildcard Injection pada Pencarian Username
- **Lokasi:** `backend/services/user_service.py` (`fetch_user_by_username`, baris 12)
- **Masalah:** Query `"username": f"ilike.{clean}"` rawan terhadap input karakter *wildcard* (`*` atau `%`).
- **Solusi Wajib:** Validasi `username` dengan *regex* ketat (`^[A-Za-z0-9_]+$`), normalkan ke huruf besar (`upper()`), dan gunakan operator eksak `eq.{clean}`.

---

### C. Temuan Tingkat MEDIUM

#### 9. Penyimpanan JWT di `localStorage` & Ketiadaan Token Revocation
- **Lokasi:** `frontend/src/context/AppContext.tsx`, `frontend/src/app/login/page.tsx`
- **Masalah:** JWT di `localStorage` berisiko dicuri jika terjadi celah XSS, dan token lama tetap berlaku hingga masa `exp` habis meskipun pengguna sudah *Log Out* atau mengganti PIN.
- **Solusi Disarankan:** Pindahkan sesi ke **`HttpOnly; Secure; SameSite=Lax` Cookie** dan tambahkan kolom `token_version` pada tabel `public.users` untuk membatalkan token lama ketika PIN diganti atau akun dinonaktifkan.

#### 10. Ketiadaan Security HTTP Headers
- **Lokasi:** `frontend/next.config.mjs` dan `backend/main.py`
- **Solusi Disarankan:** Pasang header `Strict-Transport-Security`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, dan `Content-Security-Policy` (CSP).

#### 11. Dokumentasi API (`/docs`, `/openapi.json`) Terbuka di Produksi
- **Lokasi:** `backend/main.py` (baris 17–21)
- **Solusi Disarankan:** Nonaktifkan `docs_url=None, redoc_url=None, openapi_url=None` saat `ENV=production`.

#### 12. Eksposur Detail Error Internal & Validasi Upload Bukti (`proof_url`)
- **Lokasi:** `backend/services/user_service.py`, `backend/routers/deposit_router.py`
- **Solusi Disarankan:** Sembunyikan `resp.text` mentah Supabase dari respons klien, dan wajibkan unggah foto ke **Supabase Storage** (bucket private) dengan validasi tipe MIME & batas ukuran file.

---

### D. Temuan Tingkat LOW & Operasional

#### 13. Kerentanan Dependensi & Versi Paket Belum Dikunci (*Pinned*)
- **Lokasi:** `frontend/package.json` (`npm audit` melaporkan 1 high, 1 critical) dan `backend/requirements.txt` (masih memakai `>=`).
- **Solusi:** Perbarui patch `next` yang aman dan kunci versi eksak (`==`) di `backend/requirements.txt`.

#### 14. Jejak Audit Keamanan (*Security Audit Trail*) Belum Permanen
- **Solusi:** Simpan aktivitas sensitif (login gagal berulang, setup/ganti PIN, verifikasi/koreksi setoran, manajemen akun) ke tabel `public.audit_logs`.

---

## 3. Evaluasi & Revisi Struktur Database (Supabase PostgreSQL + Storage)

### 3.1 Evaluasi Kondisi Database Saat Ini
Saat ini database Supabase baru memiliki **1 tabel** (`public.users`, 27 baris). Kondisi ini memiliki beberapa keterbatasan mendasar terhadap `prd.md`:
1. **Data Transaksi Setoran Belum Persisten:** Di `backend/services/deposit_service.py`, pengajuan setoran warga masih disimpan di memori sementara (`_IN_MEMORY_DEPOSITS`), sehingga **hilang setiap kali server Vercel *restart* atau *idle***.
2. **Konflik Kolom `saldo_rupiah` dengan PRD:** Kolom `saldo_rupiah` pada `public.users` bertentangan dengan **Aturan Bisnis #2 `prd.md`** (minyak jelantah adalah **sedekah murni**; warga tidak menerima saldo atau imbalan uang).
3. **Belum Ada Penelusuran Historis & Grafik Tren (`FR-15`):** `total_liter` di `public.users` tidak terhubung ke catatan riwayat setoran, penyerahan dinas, dana program, dan distribusi sembako.
4. **File Foto Bukti:** Foto tidak boleh disimpan di tabel database (kuota gratis DB 500 MB cepat penuh), melainkan harus disimpan di **Supabase Storage**.

### 3.2 Arsitektur Database Revisi (6 Kelompok Fungsi — 7 Tabel Inti + 1 Bucket Storage)

Dirancang ramping tanpa tabel inventaris sembako per item (sesuai **Bab 9.3 `prd.md`**) namun tetap memenuhi seluruh **FR-01 s/d FR-16**:

```mermaid
erDiagram
    users ||--o{ setoran : "warga mengajukan"
    users ||--o{ setoran : "admin_rt mengonfirmasi"
    users ||--o{ penyerahan_dinas : "super_admin mencatat"
    users ||--o{ dana_program : "super_admin mencatat"
    users ||--o{ pembelian_sembako : "super_admin mencatat"
    users ||--o{ distribusi_sembako : "super_admin mencatat"
    users ||--o{ audit_logs : "pelaku aktivitas"
    penyerahan_dinas ||--o{ dana_program : "referensi dana masuk"
    pembelian_sembako ||--o{ dana_program : "referensi pengeluaran"
```

#### Tabel 1: `public.users` (Revisi dari Tabel Saat Ini)
Menyimpan akun Warga, 7 Admin RT, dan 1 Super Admin RW dengan penguatan keamanan:

| Kolom | Tipe Data & Constraint | Perubahan dari Skema Lama |
| :--- | :--- | :--- |
| `id` | `integer GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY` | Tetap |
| `username` | `varchar(30) UNIQUE NOT NULL` | Tetap (normalkan uppercase) |
| `password` | `varchar(255) NOT NULL` | Diperlebar ke 255 untuk mendukung hash `bcrypt`/`argon2` |
| `pin` | `varchar(255) NULL` | Diperlebar ke 255 untuk menyimpan hash PIN 6 digit |
| `is_first_login` | `boolean NOT NULL DEFAULT true` | Tetap |
| `nama_lengkap` | `varchar(100) NOT NULL` | Tetap |
| `role` | `varchar(20) NOT NULL CHECK (role IN ('WARGA','ADMIN_RT','SUPER_ADMIN_RW'))` | Tetap |
| `rt` | `varchar(10) NULL CHECK (rt IN ('RT 01'..'RT 07'))` | Tetap |
| `no_hp` | `varchar(20) NULL` | Tetap |
| `total_liter` | `numeric(10,2) NOT NULL DEFAULT 0.00 CHECK (total_liter >= 0)` | Tetap (disinkronkan saat `setoran` terverifikasi) |
| `privacy_show_name` | `boolean NOT NULL DEFAULT true` | **Baru:** Kontrol privasi nama di leaderboard warga (`FR-05`) |
| `failed_login_attempts` | `integer NOT NULL DEFAULT 0` | **Baru:** Penghitung gagal login untuk *rate-limit/lockout* |
| `locked_until` | `timestamptz NULL` | **Baru:** Waktu buka kunci akun otomatis setelah gagal berulang |
| `token_version` | `integer NOT NULL DEFAULT 1` | **Baru:** Untuk membatalkan JWT lama saat ganti PIN / logout / suspend |
| `active` | `boolean NOT NULL DEFAULT true` | Tetap |
| `created_at` | `timestamptz NOT NULL DEFAULT now()` | Tetap |
| `updated_at` | `timestamptz NOT NULL DEFAULT now()` | **Baru:** Waktu pembaruan akun terakhir |
| ~~`saldo_rupiah`~~ | *Dihapus* | **Dihapus:** Agar selaras dengan Aturan Bisnis #2 (sedekah murni, tanpa saldo uang) |

#### Tabel 2: `public.setoran` (Baru — Menggantikan `_IN_MEMORY_DEPOSITS`)
Menyimpan seluruh pengajuan setoran warga dan hasil konfirmasi Admin RT (`FR-03`, `FR-04`, `FR-15`):
- **Kolom utama:** `id` (`varchar(30) PK`, contoh `SET-2026-001`), `resident_id` (`FK -> users.id`), `rt` (`RT 01`–`RT 07`), `estimated_volume_liters` (`numeric(10,2) NULL`), `volume_liters` (`numeric(10,2) NOT NULL DEFAULT 0.00`), `status` (`Menunggu konfirmasi` | `Terverifikasi` | `Perlu diperiksa`), `proof_file_name`, `proof_path` (path di Supabase Storage), `resident_notes`, `admin_notes`, `submitted_at`, `confirmed_at`, `confirmed_by_id` (`FK -> users.id NULL`).
- **Index:** `(rt, status, submitted_at DESC)` dan `(resident_id, submitted_at DESC)`.

#### Tabel 3: `public.penyerahan_dinas` (Baru — `FR-08`)
Mencatat serah terima minyak dari RW ke Dinas Kebersihan Kota Bekasi agar stok terkumpul vs diserahkan terpisah serta penerimaan dananya dapat dicatat menyusul:
- **Kolom utama:** `id` (`PK`), `handover_date` (`date`), `agency_name`, `volume_liters` (`numeric(10,2) > 0`), `fund_status` (`Belum Diterima` | `Sudah Diterima`), `fund_received_rp` (`bigint >= 0`), `fund_received_date` (`date NULL`), `proof_path`, `notes`, `recorded_by_id` (`FK -> users.id`), `created_at`.

#### Tabel 4: `public.dana_program` (Baru — `FR-09` & `Bab 9.2`)
Mencatat transaksi **Dana Masuk** (hanya jika benar-benar diterima) dan **Pengeluaran** program RW untuk menghitung *Saldo Dana Tercatat*:
- **Kolom utama:** `id` (`PK`), `transaction_date` (`date`), `type` (`DANA_MASUK` | `PENGELUARAN`), `category` (`Penerimaan Dinas Kebersihan` | `Pembelian Sembako` | `Operasional Penunjang` | `Koreksi Tercatat`), `amount_rp` (`bigint > 0`), `description`, `reference_id`, `proof_path`, `correction_reason`, `recorded_by_id` (`FK -> users.id`), `created_at`.

#### Tabel 5: `public.pembelian_sembako` (Baru — `FR-10`)
Mencatat pembelian sembako untuk program satpam (tanpa tabel inventaris per item):
- **Kolom utama:** `id` (`PK`), `purchase_date` (`date`), `supplier_name`, `items` (`jsonb NOT NULL` — array berisi nama item, kuantitas, satuan, harga satuan, total per item), `total_transaction_rp` (`bigint >= 0`), `received_confirmed` (`boolean`), `proof_path`, `notes`, `recorded_by_id` (`FK -> users.id`), `created_at`.

#### Tabel 6: `public.distribusi_sembako` (Baru — `FR-11` & `FR-12`)
Mencatat pembagian paket sembako seragam kepada satpam dengan menyimpan *snapshot* komposisi saat distribusi:
- **Kolom utama:** `id` (`PK`), `distribution_date` (`date`), `location`, `package_count` (`integer > 0`), `recipient_count` (`integer > 0`), `recipient_note`, `composition_snapshot` (`jsonb NOT NULL`), `proof_path`, `notes`, `recorded_by_id` (`FK -> users.id`), `created_at`.

#### Tabel 7: `public.audit_logs` (Baru — `Bab 11 PRD` & Keamanan)
Mencatat setiap aksi penting dan kejadian keamanan:
- **Kolom utama:** `id` (`bigint GENERATED ALWAYS AS IDENTITY PK`), `created_at` (`timestamptz`), `actor_id` (`FK -> users.id NULL`), `actor_role`, `action`, `target_table`, `target_id`, `reason`, `ip_address` (`inet NULL`).

#### Penyimpanan File Foto: Supabase Storage (Bucket `bukti-setoran`)
- **Konfigurasi:** Bucket **Private** (bukan Public), batas ukuran **maks. 2 MB/file**, tipe file diizinkan hanya `image/jpeg`, `image/png`, `image/webp`.
- **Struktur Path:** `<RT>/<tahun>/<bulan>/<id_transaksi>.<ext>` (contoh: `RT01/2026/12/SET-2026-001.jpg`).
- **Keamanan Akses:** Di database hanya disimpan `proof_path` (teks), bukan gambar mentah. Frontend menampilkan gambar melalui *Signed URL* berdurasi pendek yang diterbitkan oleh backend setelah memverifikasi hak akses JWT.

---

### 3.3 Kebijakan RLS Wajib di Semua Tabel
Untuk seluruh 7 tabel di atas:
1. Aktifkan `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;`.
2. **Hapus** seluruh policy yang memberi izin ke role `anon`.
3. Jangan membuat policy terbuka (`USING (true)`) untuk `authenticated` jika seluruh akses data melewati **FastAPI Backend** menggunakan **`service_role` key** (secara default di Supabase, jika RLS aktif tanpa policy untuk `anon`/`authenticated`, maka akses Data API publik otomatis tertolak 100%, sementara `service_role` backend tetap dapat mengakses dengan aman sesuai otorisasi JWT).

---

### 3.4 Perbandingan Dampak: Dibiarkan vs Diubah

| Aspek | Jika Dibiarkan | Jika Diubah Sesuai Rancangan |
| :--- | :--- | :--- |
| **Persistensi Setoran** | Data pengajuan setoran di RAM hilang tiap server restart/idle di Vercel. | Semua setoran, bukti foto, dan verifikasi tersimpan permanen di Postgres + Storage. |
| **Keamanan Data Warga** | Siapa saja bisa membaca/mengubah `public.users` via REST API Supabase (`anon` terbuka) & `GET /api/users`. | Akses publik ke tabel ditutup total; seluruh permintaan wajib melewati FastAPI + JWT + validasi role. |
| **Keamanan PIN/Password** | PIN & Password terlihat sebagai teks polos; rentan *brute-force*. | PIN ter-hash (`bcrypt`/`argon2`), disertai proteksi salah PIN berulang (`locked_until`). |
| **Kepatuhan PRD** | Masih ada `saldo_rupiah` yang menyalahi aturan sedekah murni. | Struktur 100% selaras dengan aturan bisnis `prd.md` dan dapat diaudit (`audit_logs`). |

---

## 4. Roadmap Prioritas Eksekusi

### Tahap 1 — Migrasi Database & Perbaikan Blocker Keamanan (Wajib Sebelum Launch)
1. [ ] Hapus data pengujian `DUMMY_%` di `public.users` ketika beralih ke data riil warga, serta ganti password/PIN default `SUPERADMIN_RW` dengan kredensial kuat.
2. [ ] Jalankan migrasi SQL revisi `public.users` (hapus `saldo_rupiah`, tambah `failed_login_attempts`, `locked_until`, `token_version`, `privacy_show_name`, `updated_at`, dan hapus policy `anon` permisif).
3. [ ] Buat tabel `setoran`, `penyerahan_dinas`, `dana_program`, `pembelian_sembako`, `distribusi_sembako`, dan `audit_logs` dengan RLS aktif tanpa policy `anon`.
4. [ ] Buat bucket Supabase Storage `bukti-setoran` (Private, maks 2 MB, hanya gambar).
5. [ ] Pindahkan backend dari `SUPABASE_KEY` publik ke `SUPABASE_SERVICE_ROLE_KEY` (khusus server), dan hapus fallback `JWT_SECRET_KEY` di `backend/core/config.py`.
6. [ ] Implementasikan hashing `bcrypt`/`argon2` untuk PIN & password, validasi ketat `username` (`eq` bukan `ilike`), pembatasan `GET /api/users`, pembatasan CORS, dan *rate limiting* login.

### Tahap 2 — Penguatan Produksi & Pemeliharaan
1. [ ] Migrasi penyimpanan JWT dari `localStorage` ke `HttpOnly` cookie dan cek `token_version` di `get_current_user`.
2. [ ] Pasang Security Headers di `frontend/next.config.mjs` dan matikan `/docs` di produksi.
3. [ ] Hubungkan `deposit_service.py` dan modul RW/RT lainnya ke tabel Postgres & Storage yang baru (hapus `_IN_MEMORY_DEPOSITS`).
4. [ ] Jalankan `npm audit fix` pada frontend dan kunci versi paket di `backend/requirements.txt`.

---

## 5. Pre-Launch Security & Database Checklist

- [ ] Tidak ada file `.env` / `.env.*` di git history (jika pernah ter-commit, segera rotasi seluruh key Supabase & JWT).
- [ ] Uji akses langsung ke `https://<project-ref>.supabase.co/rest/v1/users` dengan *publishable/anon key* mengembalikan `0 rows` atau `401/403`.
- [ ] Endpoint `GET /api/users`, `GET /api/leaderboard/rt`, dan `GET /api/deposits` menolak request tanpa JWT atau dengan role tidak berwenang (`401`/`403`).
- [ ] Login gagal 5 kali berturut-turut memicu penguncian sementara (`429 Too Many Requests`).
- [ ] Seluruh transaksi setoran tersimpan di tabel `public.setoran` (bukan lagi di RAM) dan foto bukti berada di bucket private Supabase Storage.

---

## 6. Kebijakan Pelaporan Kerentanan

Jika ditemukan celah keamanan pada aplikasi **MinyaKu (Jelantah Berkah)**:
- Jangan mengeksploitasi data warga atau memublikasikan celah sebelum perbaikan selesai.
- Laporkan secara langsung kepada **Pengelola / Pengurus RW** atau tim pengembang resmi beserta langkah reproduksinya untuk segera ditangani.
