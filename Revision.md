# Laporan Audit Teknis & Daftar Revisi (`Revision.md`)

**Tanggal Audit:** 11 Desember 2026  
**Cakupan Audit:** Seluruh modul backend (`backend/`), keamanan konfigurasi & JWT, keselarasan dengan `prd.md`, serta kesiapan integrasi tim frontend.  
**Catatan:** Dokumen ini berisi temuan objektif hasil peninjauan kode aktual dan belum mengubah perilaku kode yang sudah terverifikasi lulus uji regresi.

---

## Ringkasan Eksekutif

Secara fungsional dan modularitas, seluruh **32 endpoint OpenAPI** (dari 8 router: `auth`, `user`, `leaderboard`, `deposit`, `handover`, `finance`, `grocery`, dan `report`) sudah berjalan, terhubung ke Supabase, menegakkan RBAC berbasis JWT, dan lulus seluruh 5 suite pengujian *end-to-end* serta `npx tsc --noEmit` di frontend.

Namun dari audit mendalam ditemukan **10 celah penyempurnaan** (3 prioritas tinggi, 4 prioritas menengah, dan 3 prioritas rendah/dokumentasi) yang sebaiknya dirapikan agar aman dan tangguh saat dipakai di *production*.

---

## 1. Prioritas Tinggi (Keamanan, Integritas Data, & Kesiapan Production)

### [REV-01] Validasi `proof_path` Modul RW Masih Terlalu Permisif & Guard Signed URL Belum Seragam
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

### [REV-02] Belum Ada Kompensasi Rollback pada `handover_service.py` Saat Sinkronisasi ke `dana_program` Gagal
- **Lokasi:** `backend/services/handover_service.py` (`create_handover_record` baris 253–264 dan `confirm_handover_fund_received` baris 305–336).
- **Temuan:**
  - Modul pembelian sembako (`backend/services/grocery_service.py` baris 258–269) sudah menerapkan kompensasi penghapusan baris `pembelian_sembako` bila `POST` ke `dana_program` gagal.
  - Sebaliknya, pada `handover_service.py`:
    1. Jika `POST penyerahan_dinas` dengan status `"Sudah Diterima"` sukses tetapi `_insert_handover_income_to_dana_program` gagal (`502`), baris `penyerahan_dinas` tetap tertinggal sebagai `"Sudah Diterima"` tanpa ada entri `DANA_MASUK` di `dana_program`.
    2. Jika `confirm_handover_fund_received` sukses mengubah `penyerahan_dinas` ke `"Sudah Diterima"` lalu `_insert_handover_income_to_dana_program` gagal, percobaan ulang (*retry*) akan langsung tertolak **`409 Conflict`** karena status sudah terlanjur berubah, sehingga dana masuk tidak pernah tercatat di `dana_program`.
- **Rekomendasi Perbaikan:**
  - Tambahkan kompensasi rollback pada `create_handover_record` (`DELETE penyerahan_dinas` bila insert ke `dana_program` gagal) dan pada `confirm_handover_fund_received` (kembalikan `fund_status="Belum Diterima"`, `fund_received_rp=0`, `fund_received_date=None`, dan `notes` semula bila insert ke `dana_program` gagal).

### [REV-03] Pengalaman Sesi Setelah `PUT /api/auth/change-pin` (`token_version` Naik Tanpa Token Baru)
- **Lokasi:**
  - `backend/routers/auth_router.py` (`change_pin`, baris 268–291)
  - `backend/services/user_service.py` (`update_user_pin`, baris 88–115)
- **Temuan:**
  - `change_pin` memanggil `update_user_pin(...)` yang menaikkan `token_version` (`+1`). Namun endpoint ini hanya mengembalikan `{"ok": True, "message": "..."}` tanpa menerbitkan `access_token` baru.
  - Akibatnya, request frontend berikutnya dari perangkat yang sama menggunakan token lama langsung ditolak `401 Unauthorized` oleh `get_current_user` (`security.py` baris 99–103), sehingga pengguna bisa terlempar mendadak bila frontend tidak langsung memaksa logout.
- **Rekomendasi Perbaikan:**
  - Kembalikan `access_token` baru (menggunakan `updated_user` dengan `token_version` terbaru) pada response `PUT /api/auth/change-pin` agar sesi perangkat aktif tetap berjalan mulus sementara sesi di perangkat lain tetap hangus, **atau** tegaskan di `prd.md` agar frontend langsung menghapus sesi dan mengarahkan ke `/login` setelah `200 OK`.

### [REV-04] Deteksi Environment Production di Vercel (`ENV` vs `VERCEL_ENV`) Masih Membiarkan `/docs` Terbuka
- **Lokasi:** `backend/core/config.py` (baris 33) & `backend/main.py` (baris 22, 28–30).
- **Temuan:**
  - `config.py` membaca `ENV = os.getenv("ENV", "development")`. Di Vercel, platform secara bawaan menyuntikkan `VERCEL_ENV="production"` (bukan `ENV="production"`).
  - Apabila variabel `ENV=production` lupa diisi manual di Vercel Environment Variables, `is_production` bernilai `False` sehingga Swagger `/docs`, `/redoc`, dan `/openapi.json` tetap terbuka ke publik di server *production*.
- **Rekomendasi Perbaikan:**
  - Ubah logika pembacaan environment di `config.py` menjadi:  
    `ENV = (os.getenv("ENV") or os.getenv("VERCEL_ENV") or "development").strip().lower()`

---

## 2. Prioritas Menengah (Skalabilitas, Zona Waktu WIB, & Konsistensi Bisnis)

### [REV-05] Batas Default 1.000 Baris PostgREST Supabase pada Seluruh Query Agregasi
- **Lokasi:** `handover_service.py` (`get_oil_stock_summary`), `finance_service.py` (`_query_finance_rows`), `grocery_service.py` (`list_purchases_with_summary`, `list_distributions_with_summary`), `report_service.py` (`_fetch_setoran_breakdown_rows`, `get_rw_report_overview`), dan `leaderboard_service.py`.
- **Temuan:**
  - Permintaan `GET /rest/v1/...` tanpa paginasi `Range` atau agregasi SQL RPC tunduk pada batas bawaan PostgREST Supabase (**1.000 baris per request**).
  - Jika jumlah transaksi setoran atau dana program melampaui 1.000 baris, kalkulasi total liter, sisa stok RW, saldo dana, dan statistik laporan akan terpotong diam-diam.
- **Rekomendasi Perbaikan:**
  - Buat helper paginasi bertahap (menggunakan `limit`/`offset` hingga seluruh halaman terbaca) atau RPC PostgreSQL `SUM`/`COUNT` khusus untuk agregasi neraca minyak & keuangan agar akurat dan ringan.

### [REV-06] Duplikasi Query DB & Filter Tanggal UTC vs WIB (`Asia/Jakarta`) pada `report_service.py`
- **Lokasi:** `backend/services/report_service.py` (`get_rw_report_overview` baris 75–96 & `list_audit_logs` baris 189–193).
- **Temuan:**
  1. `get_rw_report_overview` memanggil `get_oil_stock_summary()` dan `_fetch_setoran_breakdown_rows()` secara bersamaan — menyebabkan tabel `public.setoran` dibaca **2 kali**, serta `public.users` dibaca berulang kali (oleh `_fetch_active_residents_by_rt` dan `_fetch_user_names_map` di tiap service).
  2. Filter `start_date`/`end_date` pada `list_audit_logs` menggunakan batas `T00:00:00Z` s/d `T23:59:59.999999Z` (UTC). Untuk pengguna di WIB (UTC+7), aktivitas antara pukul `00:00–06:59 WIB` akan tercatat di tanggal UTC hari sebelumnya sehingga bisa luput dari filter tanggal lokal.
  3. `AuditLogListResponse` baru mengembalikan `total_returned` (`len(items)` pada halaman aktif), belum mengembalikan `total_count` total baris yang cocok (`Prefer: count=exact` / header `Content-Range`) untuk kebutuhan tombol pagination UI.
- **Rekomendasi Perbaikan:**
  - Gunakan offset `+07:00` (`T00:00:00+07:00` s/d `T23:59:59.999999+07:00`) atau konversi batas hari Asia/Jakarta ke UTC pada filter `created_at` audit log.
  - Konsolidasikan query `setoran` & `users` di `get_rw_report_overview`, dan tambahkan field `total_count` pada `AuditLogListResponse`.

### [REV-07] In-Memory Rate Limiter di Lingkungan Serverless & Inkonsistensi Respons Upload
- **Lokasi:**
  - `backend/core/security.py` (`_RATE_LIMIT_BUCKETS`, baris 16–30)
  - `backend/routers/grocery_router.py` (baris 41–67, 115–116, 166–167) vs `handover_router.py` & `finance_router.py`.
- **Temuan:**
  1. `_RATE_LIMIT_BUCKETS` disimpan di memori proses Python. Pada deployment Vercel Serverless Functions, *cold start* atau banyak instance lambda membuat counter rate-limit tidak sinkron antar-instance (hanya efektif pada satu container hangat).
  2. Response `GET .../proof-url` pada `grocery_router.py` mengembalikan `{"signed_url": ..., "expires_in": 3600}`, sedangkan `deposit_router.py`, `handover_router.py`, dan `finance_router.py` mengembalikan `{"signed_url": ...}` tanpa `expires_in`.
  3. Di `prd.md` baris 649, response `POST /api/groceries/upload-proof` hanya tertulis `{ "proof_path": ... }`, padahal endpoint mengembalikan `{"proof_file_name": ..., "proof_path": ...}`.
- **Rekomendasi Perbaikan:**
  - Samakan format JSON response `/upload-proof` dan `/proof-url` (bisa pakai schema Pydantic bersama `UploadProofResponse` dan `SignedProofUrlResponse`), perbaiki catatan `prd.md` baris 649, dan pertimbangkan rate limit berbasis database/Upstash jika aplikasi masuk fase skala publik besar.

### [REV-08] Validasi Bisnis Tambahan pada `grocery_service.py` & `user_service.py`
- **Lokasi:**
  - `backend/schemas/grocery_schema.py` & `backend/services/grocery_service.py` (`_generate_record_id`, `received_confirmed`)
  - `backend/schemas/user_schema.py` & `backend/services/user_service.py` (`admin_update_user_account`, `AdminUpdateUserRequest`)
- **Temuan:**
  1. Pada `grocery_service.py` baris 240, ID transaksi dana yang disinkronkan memakai prefix `"DANA"` (`DANA-YYYYMMDD-...`), berbeda dari `handover_service.py` dan `finance_service.py` yang memakai `"FIN-YYYY-..."`. Selain itu, kolom `quantity` & `unit_price_rp` pada `GroceryPurchaseItemInput` belum memiliki batas atas wajar (misal `le=100_000` / `le=1_000_000_000`) seperti pada `handover_schema.py`, serta perlu penegasan apakah pembelian dengan `received_confirmed: false` memang langsung dicatat sebagai pengeluaran di `dana_program`.
  2. Pada `user_router.py` (`PATCH /api/users/{user_id}`), jika admin melakukan `reset_first_login: true` namun nama depan KK pada kolom `password` sebelumnya salah input saat dibuat, admin belum punya opsi memperbarui `initial_password` melalui payload PATCH.

---

## 3. Prioritas Rendah / Kebersihan & Kelengkapan Produk (`prd.md` & Repo)

### [REV-09] Fitur Frontend yang Belum Memiliki Persistence Backend (Menunggu Konfirmasi Tim di Bab 14 PRD)
- **Lokasi:** `prd.md` (FR-02, FR-11, FR-15, dan Bab 9.4).
- **Temuan:**
  1. **7 Titik Pengumpulan RT (`FR-02`):** Halaman `/rt/profil` dan `/rw/pengguna` memiliki tab edit alamat & jam operasional 7 titik RT (`collectionPoints`), namun belum ada tabel Supabase maupun endpoint backend karena Bab 9.4 hanya menetapkan 7 tabel inti.
  2. **Master Komposisi Paket Standar (`FR-11`):** Halaman `/rw/distribusi` memiliki fitur penetapan/riwayat komposisi paket standar aktif; saat ini backend baru menyediakan `latest_unit_prices` dan menyimpan `composition_snapshot` pada setiap distribusi tanpa tabel master komposisi terpisah di DB.
  3. **Field Legacy `saldo_rupiah`:** `UserPublicResponse` (`backend/schemas/user_schema.py` baris 14) masih mencantumkan `saldo_rupiah: int = 0` walau konsep saldo rupiah warga sudah ditiadakan sesuai Aturan Bisnis #2.

### [REV-10] Pembersihan File Historis Workspace
- **Lokasi:** Root workspace (`c:\Users\User\Desktop\MinyaKu\`).
- **Temuan:**
  - Masih terdapat dokumen historis seperti `DataSecurity.md` dan `gemini-code-1794742050903.md` yang dapat dirapikan/diarsipkan apabila tim sudah tidak memerlukannya agar struktur root repository lebih bersih.
  - Pastikan variabel environment `ALLOWED_ORIGINS` dan `ENV=production` di dashboard Vercel Backend sudah disesuaikan dengan domain final frontend sebelum *go-live*.

---

## Langkah Selanjutnya (Menunggu Arahan Anda)
Apakah Anda ingin saya langsung mengeksekusi perbaikan **Prioritas Tinggi (`REV-01` s/d `REV-04`)** dan **Prioritas Menengah (`REV-05` s/d `REV-08`)** sekarang (termasuk memperbarui `prd.md` bila ada penyesuaian kontrak), atau Anda ingin memilih poin mana saja yang perlu dikerjakan terlebih dahulu?

