# Laporan Audit Teknis & Daftar Revisi (`Revision.md`)

**Tanggal Audit:** 11 Desember 2026  
**Terakhir Diperbarui:** 12 Desember 2026 (Seluruh **15/15 poin** Tahap 1 `REV-01` s/d `REV-10` & Tahap 2 `REV-11` s/d `REV-15` selesai & terverifikasi)  
**Cakupan Audit:** Seluruh modul backend (`backend/`), keamanan konfigurasi & JWT, keselarasan dengan `prd.md`, serta kesiapan integrasi tim frontend.

---

## Ringkasan Eksekutif

Secara fungsional dan modularitas, seluruh **32 endpoint OpenAPI** (dari 8 router: `auth`, `user`, `leaderboard`, `deposit`, `handover`, `finance`, `grocery`, dan `report`) sudah berjalan, terhubung ke Supabase, menegakkan RBAC berbasis JWT, dan lulus seluruh 5 suite pengujian *end-to-end* serta `npx tsc --noEmit` di frontend.

Namun dari audit mendalam ditemukan **10 celah penyempurnaan** pada Tahap 1 (`REV-01` s/d `REV-10`) dan **5 celah keamanan tambahan** pada **Audit Keamanan Final (Tahap 2 — `REV-11` s/d `REV-15`)**. Seluruh **15 poin (`REV-01` s/d `REV-15`)** kini telah tuntas, seluruh infrastruktur Supabase terverifikasi aman (7/7 tabel RLS aktif tanpa policy publik, bucket `bukti-setoran` private 2 MB, RPC `confirm_setoran` khusus `postgres`/`service_role`, `0` password plaintext, `0` PIN plaintext), dan lulus seluruh **8 suite pengujian backend + `npx tsc --noEmit`**.

---

## 1. Prioritas Tinggi (Keamanan, Integritas Data, & Kesiapan Production)

### [x] [REV-01] Validasi `proof_path` Modul RW Masih Terlalu Permisif & Guard Signed URL Belum Seragam
- **Status:** **SELESAI** — `sanitize_proof_path` di `backend/services/handover_service.py` kini memblokir `..`, `\`, karakter kontrol, protokol berbahaya, dan memvalidasi ketat regex folder bucket per modul (`DINAS`, `FINANCE`, `SEMBAKO`) atau nama berkas polos aman tanpa `/`. Guard `startswith("SEMBAKO/")` juga telah ditambahkan pada kedua endpoint `proof-url` di `backend/routers/grocery_router.py`.
- **Lokasi:**
  - `backend/services/handover_service.py` (`sanitize_proof_path`, baris 20–28) — dipakai bersama oleh `handover_service.py`, `finance_service.py`, dan `grocery_service.py`.
  - `backend/routers/grocery_router.py` (`get_grocery_purchase_proof_url` baris 98–116 & `get_grocery_distribution_proof_url` baris 149–167).
- **Temuan:**
  - Pada modul warga (`backend/services/deposit_service.py`, `validate_proof_path` baris 66–84), format `proof_path` dikunci ketat menggunakan regex `^RT\d{2}/\d{4}/\d{2}/USR{user_id}_...\.(jpg|png|webp)$`.
  - Sebaliknya, `sanitize_proof_path` hanya menolak string kosong dan prefix `javascript:`/`vbscript:`/`data:text/html`. Karakter `..` (*path traversal*) maupun path lintas folder (misal `RT01/...` atau path sembarang) belum ditolak.
  - Selain itu, `handover_router.py` (baris 98) dan `finance_router.py` (baris 131) memiliki pengecekan prefix folder bucket (`startswith("DINAS/")` / `startswith(("FINANCE/", "DINAS/", "SEMBAKO/"))`) sebelum memanggil `create_signed_proof_url`, sedangkan `grocery_router.py` langsung meneruskan `proof_path` apa pun ke Supabase Storage API.
- **Rekomendasi Perbaikan:**
  - Perketat `sanitize_proof_path` agar memblokir `..`, karakter kontrol, dan hanya menerima format folder bucket resmi (`^(DINAS|FINANCE|SEMBAKO)/\d{4}/\d{2}/USR\d+_\d{8}_\d{6}_\d{6}\.(jpg|png|webp)$`) atau nama berkas teks aman tanpa `/` jika fallback non-storage masih diperlukan.
  - Tambahkan guard `if not proof_path.startswith("SEMBAKO/"): return {"signed_url": None, "proof_file_name": proof_path}` pada `grocery_router.py`.

### [x] [REV-02] Belum Ada Kompensasi Rollback pada `handover_service.py` Saat Sinkronisasi ke `dana_program` Gagal
- **Status:** **SELESAI** — Kompensasi rollback telah ditambahkan pada `create_handover_record` (`DELETE penyerahan_dinas`) dan `confirm_handover_fund_received` (`PATCH` balik ke `fund_status="Belum Diterima"`, `fund_received_rp=0`, `fund_received_date=None`, serta `proof_path` & `notes` semula) bila insert ke `dana_program` gagal.
- **Lokasi:** `backend/services/handover_service.py` (`create_handover_record` baris 253–264 dan `confirm_handover_fund_received` baris 305–336).
- **Temuan:**
  - Modul pembelian sembako (`backend/services/grocery_service.py` baris 258–269) sudah menerapkan kompensasi penghapusan baris `pembelian_sembako` bila `POST` ke `dana_program` gagal.
  - Sebaliknya, pada `handover_service.py`:
    1. Jika `POST penyerahan_dinas` dengan status `"Sudah Diterima"` sukses tetapi `_insert_handover_income_to_dana_program` gagal (`502`), baris `penyerahan_dinas` tetap tertinggal sebagai `"Sudah Diterima"` tanpa ada entri `DANA_MASUK` di `dana_program`.
    2. Jika `confirm_handover_fund_received` sukses mengubah `penyerahan_dinas` ke `"Sudah Diterima"` lalu `_insert_handover_income_to_dana_program` gagal, percobaan ulang (*retry*) akan langsung tertolak **`409 Conflict`** karena status sudah terlanjur berubah, sehingga dana masuk tidak pernah tercatat di `dana_program`.
- **Rekomendasi Perbaikan:**
  - Tambahkan kompensasi rollback pada `create_handover_record` (`DELETE penyerahan_dinas` bila insert ke `dana_program` gagal) dan pada `confirm_handover_fund_received` (kembalikan `fund_status="Belum Diterima"`, `fund_received_rp=0`, `fund_received_date=None`, dan `notes` semula bila insert ke `dana_program` gagal).

### [x] [REV-03] Pengalaman Sesi Setelah `PUT /api/auth/change-pin` (`token_version` Naik Tanpa Token Baru)
- **Status:** **SELESAI** — `PUT /api/auth/change-pin` di `backend/routers/auth_router.py` kini menerbitkan `access_token` baru (`token_type: "bearer"`) berdasarkan `token_version` terbaru agar sesi perangkat aktif tetap berjalan mulus sambil menghanguskan sesi perangkat lain (`401`). Kontrak diperbarui di `prd.md`.
- **Lokasi:**
  - `backend/routers/auth_router.py` (`change_pin`, baris 268–291)
  - `backend/services/user_service.py` (`update_user_pin`, baris 88–115)
- **Temuan:**
  - `change_pin` memanggil `update_user_pin(...)` yang menaikkan `token_version` (`+1`). Namun endpoint ini hanya mengembalikan `{"ok": True, "message": "..."}` tanpa menerbitkan `access_token` baru.
  - Akibatnya, request frontend berikutnya dari perangkat yang sama menggunakan token lama langsung ditolak `401 Unauthorized` oleh `get_current_user` (`security.py` baris 99–103), sehingga pengguna bisa terlempar mendadak bila frontend tidak langsung memaksa logout.
- **Rekomendasi Perbaikan:**
  - Kembalikan `access_token` baru (menggunakan `updated_user` dengan `token_version` terbaru) pada response `PUT /api/auth/change-pin` agar sesi perangkat aktif tetap berjalan mulus sementara sesi di perangkat lain tetap hangus, **atau** tegaskan di `prd.md` agar frontend langsung menghapus sesi dan mengarahkan ke `/login` setelah `200 OK`.

### [x] [REV-04] Deteksi Environment Production di Vercel (`ENV` vs `VERCEL_ENV`) Masih Membiarkan `/docs` Terbuka
- **Status:** **SELESAI** — `backend/core/config.py` kini membaca `ENV = (os.getenv("ENV") or os.getenv("VERCEL_ENV") or "development").strip().lower()` sehingga `/docs`, `/redoc`, dan `/openapi.json` otomatis tertutup saat `VERCEL_ENV=production`.
- **Lokasi:** `backend/core/config.py` (baris 33) & `backend/main.py` (baris 22, 28–30).
- **Temuan:**
  - `config.py` membaca `ENV = os.getenv("ENV", "development")`. Di Vercel, platform secara bawaan menyuntikkan `VERCEL_ENV="production"` (bukan `ENV="production"`).
  - Apabila variabel `ENV=production` lupa diisi manual di Vercel Environment Variables, `is_production` bernilai `False` sehingga Swagger `/docs`, `/redoc`, dan `/openapi.json` tetap terbuka ke publik di server *production*.
- **Rekomendasi Perbaikan:**
  - Ubah logika pembacaan environment di `config.py` menjadi:  
    `ENV = (os.getenv("ENV") or os.getenv("VERCEL_ENV") or "development").strip().lower()`

---

## 2. Prioritas Menengah (Skalabilitas, Zona Waktu WIB, & Konsistensi Bisnis)

### [x] [REV-05] Batas Default 1.000 Baris PostgREST Supabase pada Seluruh Query Agregasi
- **Status:** **SELESAI** — Helper `supabase_fetch_all` (`backend/core/database.py`) telah ditambahkan dan diterapkan pada seluruh query agregasi/daftar penuh (`handover_service.py`, `finance_service.py`, `grocery_service.py`, `report_service.py`, `leaderboard_service.py`, `deposit_service.py`, dan `user_service.py`) dengan paginasi bertahap `limit`/`offset` tanpa overhead tambahan bila baris `< 1.000`.
- **Lokasi:** `handover_service.py` (`get_oil_stock_summary`), `finance_service.py` (`_query_finance_rows`), `grocery_service.py` (`list_purchases_with_summary`, `list_distributions_with_summary`), `report_service.py` (`_fetch_setoran_breakdown_rows`, `get_rw_report_overview`), dan `leaderboard_service.py`.
- **Temuan:**
  - Permintaan `GET /rest/v1/...` tanpa paginasi `Range` atau agregasi SQL RPC tunduk pada batas bawaan PostgREST Supabase (**1.000 baris per request**).
  - Jika jumlah transaksi setoran atau dana program melampaui 1.000 baris, kalkulasi total liter, sisa stok RW, saldo dana, dan statistik laporan akan terpotong diam-diam.
- **Rekomendasi Perbaikan:**
  - Buat helper paginasi bertahap (menggunakan `limit`/`offset` hingga seluruh halaman terbaca) atau RPC PostgreSQL `SUM`/`COUNT` khusus untuk agregasi neraca minyak & keuangan agar akurat dan ringan.

### [x] [REV-06] Duplikasi Query DB & Filter Tanggal UTC vs WIB (`Asia/Jakarta`) pada `report_service.py`
- **Status:** **SELESAI** — `get_rw_report_overview` dikonsolidasikan menjadi tepat 1x query ringan per tabel secara paralel (0 duplikasi scan `setoran`/`users`), filter tanggal `list_audit_logs` kini memakai offset WIB (`+07:00`), dan `AuditLogListResponse` menyertakan `total_count` hasil header `Prefer: count=exact` (`Content-Range`).
- **Lokasi:** `backend/services/report_service.py` (`get_rw_report_overview` baris 75–96 & `list_audit_logs` baris 189–193).
- **Temuan:**
  1. `get_rw_report_overview` memanggil `get_oil_stock_summary()` dan `_fetch_setoran_breakdown_rows()` secara bersamaan — menyebabkan tabel `public.setoran` dibaca **2 kali**, serta `public.users` dibaca berulang kali (oleh `_fetch_active_residents_by_rt` dan `_fetch_user_names_map` di tiap service).
  2. Filter `start_date`/`end_date` pada `list_audit_logs` menggunakan batas `T00:00:00Z` s/d `T23:59:59.999999Z` (UTC). Untuk pengguna di WIB (UTC+7), aktivitas antara pukul `00:00–06:59 WIB` akan tercatat di tanggal UTC hari sebelumnya sehingga bisa luput dari filter tanggal lokal.
  3. `AuditLogListResponse` baru mengembalikan `total_returned` (`len(items)` pada halaman aktif), belum mengembalikan `total_count` total baris yang cocok (`Prefer: count=exact` / header `Content-Range`) untuk kebutuhan tombol pagination UI.
- **Rekomendasi Perbaikan:**
  - Gunakan offset `+07:00` (`T00:00:00+07:00` s/d `T23:59:59.999999+07:00`) atau konversi batas hari Asia/Jakarta ke UTC pada filter `created_at` audit log.
  - Konsolidasikan query `setoran` & `users` di `get_rw_report_overview`, dan tambahkan field `total_count` pada `AuditLogListResponse`.

### [x] [REV-07] In-Memory Rate Limiter di Lingkungan Serverless & Inkonsistensi Respons Upload
- **Status:** **SELESAI** — Skema bersama `UploadProofResponse` dan `SignedProofUrlResponse` (`backend/schemas/common_schema.py`) diterapkan seragam di seluruh 4 endpoint `upload-proof` & 5 endpoint `proof-url`, rate limit upload diseragamkan (`20 req/5 menit`), docstring keterbatasan serverless ditambahkan pada `check_rate_limit`, dan dokumentasi `prd.md` telah diselaraskan.
- **Lokasi:**
  - `backend/core/security.py` (`_RATE_LIMIT_BUCKETS`, baris 16–30)
  - `backend/routers/grocery_router.py` (baris 41–67, 115–116, 166–167) vs `handover_router.py` & `finance_router.py`.
- **Temuan:**
  1. `_RATE_LIMIT_BUCKETS` disimpan di memori proses Python. Pada deployment Vercel Serverless Functions, *cold start* atau banyak instance lambda membuat counter rate-limit tidak sinkron antar-instance (hanya efektif pada satu container hangat).
  2. Response `GET .../proof-url` pada `grocery_router.py` mengembalikan `{"signed_url": ..., "expires_in": 3600}`, sedangkan `deposit_router.py`, `handover_router.py`, dan `finance_router.py` mengembalikan `{"signed_url": ...}` tanpa `expires_in`.
  3. Di `prd.md` baris 649, response `POST /api/groceries/upload-proof` hanya tertulis `{ "proof_path": ... }`, padahal endpoint mengembalikan `{"proof_file_name": ..., "proof_path": ...}`.
- **Rekomendasi Perbaikan:**
  - Samakan format JSON response `/upload-proof` dan `/proof-url` (bisa pakai schema Pydantic bersama `UploadProofResponse` dan `SignedProofUrlResponse`), perbaiki catatan `prd.md` baris 649, dan pertimbangkan rate limit berbasis database/Upstash jika aplikasi masuk fase skala publik besar.

### [x] [REV-08] Validasi Bisnis Tambahan pada `grocery_service.py` & `user_service.py`
- **Status:** **SELESAI** — Prefix ID sinkronisasi `dana_program` di `grocery_service.py` diseragamkan menjadi `FIN-YYYY-...`, batas atas wajar ditambahkan di `grocery_schema.py` (`quantity <= 100.000`, `unit_price_rp <= 1.000.000.000`, `package_count <= 100.000`), dan `AdminUpdateUserRequest` mendukung `initial_password` opsional (wajib bersama `reset_first_login=true`).
- **Lokasi:**
  - `backend/schemas/grocery_schema.py` & `backend/services/grocery_service.py` (`_generate_record_id`, `received_confirmed`)
  - `backend/schemas/user_schema.py` & `backend/services/user_service.py` (`admin_update_user_account`, `AdminUpdateUserRequest`)
- **Temuan:**
  1. Pada `grocery_service.py` baris 240, ID transaksi dana yang disinkronkan memakai prefix `"DANA"` (`DANA-YYYYMMDD-...`), berbeda dari `handover_service.py` dan `finance_service.py` yang memakai `"FIN-YYYY-..."`. Selain itu, kolom `quantity` & `unit_price_rp` pada `GroceryPurchaseItemInput` belum memiliki batas atas wajar (misal `le=100_000` / `le=1_000_000_000`) seperti pada `handover_schema.py`, serta perlu penegasan apakah pembelian dengan `received_confirmed: false` memang langsung dicatat sebagai pengeluaran di `dana_program`.
  2. Pada `user_router.py` (`PATCH /api/users/{user_id}`), jika admin melakukan `reset_first_login: true` namun nama depan KK pada kolom `password` sebelumnya salah input saat dibuat, admin belum punya opsi memperbarui `initial_password` melalui payload PATCH.

---

## 3. Prioritas Rendah / Kebersihan & Kelengkapan Produk (`prd.md` & Repo)

### [x] [REV-09] Fitur Frontend yang Belum Memiliki Persistence Backend (Menunggu Konfirmasi Tim di Bab 14 PRD)
- **Status:** **SELESAI** — Sesuai keputusan pengguna, database tetap dipertahankan pada **7 tabel inti** (Bab 9.4 PRD) dengan catatan eksplisit di `prd.md` Bab 13.1 untuk `FR-02` (7 titik RT) dan `FR-11` (master komposisi paket standar). Field legacy `saldo_rupiah` telah dihapus sepenuhnya dari `UserPublicResponse` dan `to_public_user` di `backend/schemas/user_schema.py` sesuai Aturan Bisnis #2.
- **Lokasi:** `prd.md` (FR-02, FR-11, FR-15, dan Bab 9.4).
- **Temuan:**
  1. **7 Titik Pengumpulan RT (`FR-02`):** Halaman `/rt/profil` dan `/rw/pengguna` memiliki tab edit alamat & jam operasional 7 titik RT (`collectionPoints`), namun belum ada tabel Supabase maupun endpoint backend karena Bab 9.4 hanya menetapkan 7 tabel inti.
  2. **Master Komposisi Paket Standar (`FR-11`):** Halaman `/rw/distribusi` memiliki fitur penetapan/riwayat komposisi paket standar aktif; saat ini backend baru menyediakan `latest_unit_prices` dan menyimpan `composition_snapshot` pada setiap distribusi tanpa tabel master komposisi terpisah di DB.
  3. **Field Legacy `saldo_rupiah`:** `UserPublicResponse` (`backend/schemas/user_schema.py` baris 14) masih mencantumkan `saldo_rupiah: int = 0` walau konsep saldo rupiah warga sudah ditiadakan sesuai Aturan Bisnis #2.

### [x] [REV-10] Pembersihan File Historis Workspace
- **Status:** **SELESAI** — File historis `gemini-code-1794742050903.md` telah dihapus dari root repository (`DataSecurity.md` sudah tidak ada), dan checklist konfigurasi environment production Vercel (`SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `JWT_SECRET_KEY`, `ALLOWED_ORIGINS`, `ENV`/`VERCEL_ENV`) telah dicantumkan di `prd.md` Bab 13.1.
- **Lokasi:** Root workspace (`c:\Users\User\Desktop\MinyaKu\`).
- **Temuan:**
  - Masih terdapat dokumen historis seperti `DataSecurity.md` dan `gemini-code-1794742050903.md` yang dapat dirapikan/diarsipkan apabila tim sudah tidak memerlukannya agar struktur root repository lebih bersih.
  - Pastikan variabel environment `ALLOWED_ORIGINS` dan `ENV=production` di dashboard Vercel Backend sudah disesuaikan dengan domain final frontend sebelum *go-live*.

---

## 4. Audit Keamanan Final (Tahap 2 — Pra-Rilis Production)

### [x] [REV-11] Celah Token Replay & Ketiadaan Validasi `active`/`is_first_login`/`tv` pada `POST /api/auth/setup-pin` *(Prioritas Tinggi)*
- **Status:** **SELESAI** — `setup_first_pin` (`backend/routers/auth_router.py`) kini memvalidasi `active` (`403`), kecocokan `tv == token_version` (`401`), dan `is_first_login` (`409`) sehingga `setup_token` hanya berlaku satu kali dan ditolak bagi akun nonaktif.
- **Lokasi:** `backend/routers/auth_router.py` (`setup_first_pin`, baris 209–239).
- **Temuan:**
  - `setup_first_pin` hanya memeriksa `scope == "setup_pin"` dan `role != "SUPER_ADMIN_RW"`, namun belum memeriksa `user["active"]`, `user["is_first_login"]`, serta kesesuaian `payload["tv"] == user["token_version"]`.
  - Akibatnya, `setup_token` (berlaku 15 menit) dapat dipakai berulang kali (*token replay*) untuk menimpa PIN meskipun aktivasi sudah selesai (`is_first_login = False`), atau tetap bisa dipakai meski akun baru dinonaktifkan oleh Super Admin RW.
- **Rekomendasi Perbaikan:**
  - Tolak dengan `403` jika `not user.get("active", True)`.
  - Tolak dengan `401` jika `int(payload.get("tv", 1)) != int(user.get("token_version") or 1)`.
  - Tolak dengan `409 Conflict` (atau `400`) jika `not user.get("is_first_login", False)` karena PIN perdana sudah dibuat sebelumnya.

### [x] [REV-12] Bypass Verifikasi Saat Kolom `pin` Kosong & Tanpa Rate Limit pada `PUT /api/auth/change-pin` *(Prioritas Tinggi)*
- **Status:** **SELESAI** — `change_pin` (`backend/routers/auth_router.py`) kini dilindungi `check_rate_limit` (`10 req/5 menit`), mewajibkan verifikasi terhadap `pin` atau fallback `password` bila `pin` kosong (tanpa celah bypass), serta mencatat kegagalan (`CHANGE_PIN_FAILED`) ke `public.audit_logs`.
- **Lokasi:** `backend/routers/auth_router.py` (`change_pin`, baris 268–291).
- **Temuan:**
  1. Kondisi `if current_pin and not verify_secret(req.current_pin.strip(), current_pin):` melewatkan verifikasi kredensial lama sepenuhnya apabila `user.pin` bernilai `NULL`/kosong (tidak memeriksa `user.password` sebagai fallback).
  2. Endpoint belum memiliki `check_rate_limit`, sehingga pemegang token JWT yang bocor dapat mencoba menebak `current_pin` berulang kali (*brute-force*).
- **Rekomendasi Perbaikan:**
  - Tambahkan `check_rate_limit(f"change-pin:{current_user['id']}:{client_ip}", max_attempts=10, window_seconds=300)`.
  - Wajibkan kecocokan `req.current_pin` terhadap `pin` (jika ada) atau terhadap `password` (jika `pin` kosong — misal untuk `SUPER_ADMIN_RW`), dan tolak `400` apabila keduanya tidak cocok atau kosong.

### [x] [REV-13] 27 Baris Kolom `password` Lama di `public.users` Masih Plaintext *(Prioritas Tinggi — Database)*
- **Status:** **SELESAI** — Migrasi hash `bcrypt` berhasil dijalankan untuk seluruh 27 akun di `public.users` (`plaintext_passwords = 0`, `plaintext_pins = 0`) dan login seluruh role (`WARGA`, `ADMIN_RT`, `SUPER_ADMIN_RW`) terverifikasi sukses.
- **Lokasi:** Tabel Supabase `public.users` (kolom `password`).
- **Temuan:**
  - Audit langsung pada database live (`dcydwhlrpgoquvklbtbr`) menunjukkan `total_users = 27`, `plaintext_pins = 0`, tetapi **`plaintext_passwords = 27`** (akun *seed* awal masih menyimpan password awal plaintext, berbeda dengan akun baru lewat `POST /api/users` yang sudah otomatis di-hash `bcrypt`).
  - Kode autentikasi di `backend/routers/auth_router.py` (baris 105–108 & 148) sudah mendukung penuh hash `bcrypt` (*case-insensitive* untuk warga/Admin RT saat login pertama, dan exact/bcrypt untuk `SUPER_ADMIN_RW`).
- **Rekomendasi Perbaikan:**
  - Jalankan migrasi hashing `bcrypt` satu kali untuk seluruh baris `public.users` yang kolom `password`-nya belum diawali `$2a$`/`$2b$`/`$2y$` *(hanya setelah mendapat persetujuan pengguna sesuai `AGENTS.md`)*.

### [x] [REV-14] Kebocoran Detail Error Jaringan/Host Internal di `backend/core/database.py` *(Prioritas Menengah)*
- **Status:** **SELESAI** — `supabase_request` (`backend/core/database.py`) kini hanya mencetak `{exc}` ke `sys.stderr` dan mengembalikan pesan generik aman ke client tanpa mengekspos hostname Supabase.
- **Lokasi:** `backend/core/database.py` (`supabase_request`, baris 67–71).
- **Temuan:**
  - Blok `except httpx.RequestError as exc:` langsung menyisipkan `{exc}` ke dalam pesan `HTTPException(detail=...)` yang dikirim ke client. Di lingkungan production, pesan error jaringan bisa membocorkan hostname internal Supabase (`*.supabase.co`) atau detail DNS/socket server.
- **Rekomendasi Perbaikan:**
  - Cetak `{exc}` hanya ke `sys.stderr` (log server internal), dan kembalikan pesan generik yang aman ke client (`"Layanan database sedang tidak dapat dijangkau. Silakan coba beberapa saat lagi."`).

### [x] [REV-15] Endpoint Publik `GET /api/auth/check-username/{username}` Belum Memiliki Rate Limit *(Prioritas Rendah/Menengah)*
- **Status:** **SELESAI** — `check_username_status` (`backend/routers/auth_router.py`) kini dibatasi `check_rate_limit` (`60 req/5 menit` per IP) dan terverifikasi mengembalikan `429` saat melebihi batas.
- **Lokasi:** `backend/routers/auth_router.py` (`check_username_status`, baris 50–68).
- **Temuan:**
  - Endpoint tanpa autentikasi ini belum dibatasi `check_rate_limit`, sehingga memungkinkan pemindaian massal daftar nomor rumah/username untuk mengetahui akun mana saja yang sudah mengaktifkan PIN (`use_pin_pad: true`).
- **Rekomendasi Perbaikan:**
  - Tambahkan `request: Request` dan `check_rate_limit(f"check-username:{client_ip}", max_attempts=60, window_seconds=300)` agar tetap nyaman bagi pengguna normal namun menahan pemindaian massal otomatis.

---

## Ringkasan Status Akhir
- **Tahap 1 — Prioritas Tinggi (`REV-01` s/d `REV-04`):** `[x]` Selesai & terverifikasi.
- **Tahap 1 — Prioritas Menengah (`REV-05` s/d `REV-08`):** `[x]` Selesai & terverifikasi.
- **Tahap 1 — Prioritas Rendah (`REV-09` s/d `REV-10`):** `[x]` Selesai & terverifikasi.
- **Tahap 2 — Audit Keamanan Final (`REV-11` s/d `REV-15`):** `[x]` Selesai & terverifikasi lulus 8 suite pengujian backend + `npx tsc --noEmit`.

Seluruh 15 catatan audit telah tuntas tanpa celah keamanan kritis tersisa; repository bersih dan siap untuk `git commit`, merge ke `main`, dan rilis production.

