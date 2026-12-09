# Analisis Keamanan Data & Web (Cyber Security) — MinyaKu (Jelantah Berkah)

Dokumen ini berisi hasil audit keamanan menyeluruh (*pre-launch security assessment*) terhadap arsitektur aplikasi **MinyaKu** (**Next.js App Router + FastAPI + Supabase PostgreSQL**) beserta rencana perbaikan (*hardening*) sebelum rilis ke publik.

---

## 1. Ringkasan Eksekutif & Status Kesiapan Launch

> **Status Saat Ini:** 🔴 **BELUM AMAN untuk Launch Publik / Produksi**  
> Aplikasi saat ini sudah layak untuk **uji coba / prototipe tertutup**, namun **wajib menyelesaikan seluruh temuan tingkat `CRITICAL`** (dan sangat disarankan menyelesaikan tingkat `HIGH`) sebelum dibuka kepada warga secara luas.

| Tingkat Keparahan | Jumlah Temuan | Dampak Utama Jika Diabaikan |
| :--- | :---: | :--- |
| **CRITICAL** | **4** | Pengambilalihan akun `SUPER_ADMIN_RW`, akses penuh ke tabel database langsung lewat API publik Supabase, dan kebocoran data warga. |
| **HIGH** | **4** | Serangan *brute-force* PIN 6 digit, penyalahgunaan *wildcard* query login, dan akses lintas domain tidak terkendali. |
| **MEDIUM** | **4** | Pencurian sesi token jika terjadi XSS, ketiadaan *security headers*, dan tereksposnya struktur API di `/docs`. |
| **LOW** | **2** | Kerentanan paket dependensi pihak ketiga dan jejak audit insiden keamanan yang belum permanen. |

---

## 2. Temuan Kerentanan Detail (Berdasarkan Audit Kode)

### A. Temuan Tingkat CRITICAL (Wajib Diperbaiki Sebelum Launch)

#### 1. Hardcoded `JWT_SECRET_KEY` & Kredensial Fallback di Kode Sumber
- **Lokasi:** `backend/core/config.py` (baris 11–13)
- **Masalah:** `JWT_SECRET_KEY`, `SUPABASE_URL`, dan `SUPABASE_KEY` memiliki nilai *fallback* tertulis langsung di dalam kode (*hardcoded*). Jika kode berada di repository (atau *env* server gagal terbaca), siapa pun yang melihat kode bisa memalsukan token JWT dengan role `SUPER_ADMIN_RW`.
- **Solusi Wajib:**
  - Hapus seluruh nilai *default/fallback* rahasia pada `JWT_SECRET_KEY`. Buat aplikasi **gagal startup (`RuntimeError`)** apabila `JWT_SECRET_KEY` kosong atau menggunakan string contoh.
  - Gunakan kunci acak minimal 32–64 byte (misal: `openssl rand -hex 32`) di `.env` dan Vercel Environment Variables, lalu **rotasi** secret secara berkala.

#### 2. Kebijakan Row-Level Security (RLS) Supabase Terbuka Penuh untuk `anon`
- **Lokasi:** Database Supabase (`public.users`)
- **Masalah:** RLS memang aktif, namun *policy* yang terpasang mengizinkan peran publik `anon` melakukan seluruh operasi (`FOR ALL TO anon USING (true) WITH CHECK (true)`). Karena *publishable/anon key* diketahui klien atau ada di kode, penyerang dapat langsung menembak REST API Supabase (`https://<ref>.supabase.co/rest/v1/users`) tanpa melewati FastAPI untuk membaca seluruh PIN/password, mengubah `saldo_rupiah` / `role`, atau menghapus data.
- **Solusi Wajib:**
  - Hapus *policy* permisif `USING (true)` untuk role `anon`.
  - Kunci tabel `public.users` (dan tabel transaksi ke depan) agar **tidak bisa diakses oleh `anon` melalui Data API**.
  - Pada backend FastAPI (`backend/core/config.py` & `database.py`), gunakan **`SUPABASE_SERVICE_ROLE_KEY` / Secret Key** yang **hanya disimpan di server backend** (tidak pernah dikirim ke frontend/browser).

#### 3. Password & PIN Disimpan dan Dibandingkan dalam Bentuk Plain Text
- **Lokasi:** Tabel `public.users`, `backend/routers/auth_router.py`, `backend/services/user_service.py`
- **Masalah:** Kolom `password` (Nama Depan KK) dan `pin` (6 digit) masih tersimpan sebagai teks biasa. Jika terjadi kebocoran *dump* database atau akses pembacaan tabel, seluruh PIN warga dan Super Admin langsung terbongkar. Selain itu, perbandingan string langsung (`==`) rentan terhadap *timing attack*.
- **Solusi Wajib:**
  - Hash `pin` (dan `password` jika relevan) menggunakan algoritma **Argon2** atau **`bcrypt`** (`passlib` / `pwdlib`) dengan *salt* unik per pengguna sebelum disimpan ke database.
  - Gunakan verifikasi konstan (*constant-time comparison* seperti `hmac.compare_digest` atau fungsi `verify()` bawaan `bcrypt`/`argon2`).

#### 4. Endpoint `GET /api/users` Terbuka Tanpa Autentikasi (Kebocoran Data PII)
- **Lokasi:** `backend/routers/user_router.py` (baris 15–21)
- **Masalah:** Endpoint `GET /api/users` tidak menggunakan `Depends(get_current_user)` dan tidak membatasi role. Siapa saja di internet dapat memanggil endpoint ini dan mengunduh seluruh daftar akun warga beserta `username` (nomor rumah), `nama_lengkap`, `rt`, `no_hp`, `saldo_rupiah`, `total_liter`, dan `is_first_login`.
- **Solusi Wajib:**
  - Wajibkan `Depends(get_current_user)` pada `GET /api/users`.
  - Batasi akses hanya untuk `SUPER_ADMIN_RW` (untuk seluruh RW) dan `ADMIN_RT` (hanya difilter untuk `rt` miliknya, tanpa field sensitif yang tidak diperlukan). Role `WARGA` harus ditolak (`403 Forbidden`).

---

### B. Temuan Tingkat HIGH (Risiko Eksploitasi Tinggi)

#### 5. Konfigurasi CORS Terlalu Terbuka (`allow_origins=["*"]`)
- **Lokasi:** `backend/main.py` (baris 23–29)
- **Masalah:** `allow_origins=["*"]` digabung dengan `allow_credentials=True` mengizinkan situs web pihak ketiga mana pun melakukan permintaan lintas situs ke API backend menggunakan browser korban.
- **Solusi Wajib:**
  - Batasi `allow_origins` hanya pada domain resmi Frontend (misal `https://minya-ku.vercel.app` dan `http://localhost:3000` saat pengembangan) melalui environment variable `ALLOWED_ORIGINS`.

#### 6. Tidak Ada Rate Limiting & Proteksi Brute-Force Login
- **Lokasi:** `backend/routers/auth_router.py` (`POST /api/auth/login`, `POST /api/auth/setup-pin`)
- **Masalah:** PIN warga terdiri dari **6 digit angka** (1.000.000 kemungkinan). Tanpa pembatasan percobaan (*rate limiting* / *account lockout*), penyerang dapat menebak PIN akun secara otomatis dalam hitungan menit.
- **Solusi Wajib:**
  - Terapkan *rate limiting* berbasis IP + `username` (misal menggunakan `slowapi` atau Redis/Upstash): maksimal 5 percobaan gagal dalam 5 menit, lalu kunci sementara (*cooldown* 15 menit) dan catat ke log keamanan.

#### 7. Username Enumeration & Kebocoran Informasi Aktivasi Akun
- **Lokasi:** `backend/routers/auth_router.py` (`GET /api/auth/check-username/{username}`, baris 24–40)
- **Masalah:** Endpoint publik ini mengembalikan `nama_lengkap`, `role`, `rt`, dan `is_first_login` hanya dengan menebak nomor rumah (`B713`, `B714`, dll.). Karena password login pertama kali adalah **Nama Depan Kepala Keluarga**, penyerang yang tahu sebuah rumah berstatus `is_first_login: true` langsung memperoleh nama lengkapnya dari respons API yang sama untuk membajak akun sebelum warga asli login!
- **Solusi Wajib:**
  - Hapus `nama_lengkap` dari respons endpoint publik sebelum login berhasil, atau hapus ketergantungan pada endpoint pengecekan publik tersebut.
  - Samakan pesan error login (gunakan pesan generik seperti `"Username atau kredensial tidak valid"` daripada membedakan `"Akun tidak ditemukan"` vs `"PIN salah"`).

#### 8. PostgREST Wildcard Injection pada Query Pencarian Username
- **Lokasi:** `backend/services/user_service.py` (`fetch_user_by_username`, baris 12)
- **Masalah:** Query menggunakan `"username": f"ilike.{clean}"`. Jika input `username` berisi karakter *wildcard* seperti `*` atau `%`, PostgREST akan mencocokkan baris pertama yang ditemukan di database.
- **Solusi Wajib:**
  - Terapkan validasi *regex* ketat pada `LoginRequest.username` (hanya huruf, angka, dan underscore `^[A-Za-z0-9_]+$`), atau normalkan seluruh `username` menjadi huruf besar (*uppercase*) lalu gunakan operator eksak `eq.{clean.upper()}` menggantikan `ilike`.

---

### C. Temuan Tingkat MEDIUM (Penguatan Pertahanan Web)

#### 9. Penyimpanan JWT di `localStorage` & Tidak Ada Mekanisme Pencabutan Token
- **Lokasi:** `frontend/src/context/AppContext.tsx`, `frontend/src/app/login/page.tsx`
- **Masalah:** Token JWT disimpan di `localStorage` sehingga rentan dicuri apabila ada celah *Cross-Site Scripting (XSS)*. Selain itu, saat pengguna klik *Log Out*, token lama sebenarnya masih berlaku sampai masa `exp` habis (12 jam) jika token sempat disalin pihak lain.
- **Solusi Disarankan:**
  - Pindahkan penyimpanan sesi ke **`HttpOnly; Secure; SameSite=Lax` Cookie** yang diset oleh server.
  - Pertimbangkan masa berlaku token yang lebih pendek (*short-lived access token*) atau mekanisme daftar blokir (*token revocation* / `token_version` di tabel `users`) saat ganti PIN / logout / akun dinonaktifkan.

#### 10. Ketiadaan Security HTTP Headers
- **Lokasi:** `frontend/next.config.mjs` dan `backend/main.py`
- **Masalah:** Belum ada header keamanan standar untuk melindungi browser pengguna dari *clickjacking*, *MIME-sniffing*, maupun injeksi skrip.
- **Solusi Disarankan:** Tambahkan header berikut di `next.config.mjs` (`headers()`) dan middleware FastAPI:
  - `Strict-Transport-Security: max-age=31536000; includeSubDomains` (HSTS)
  - `X-Frame-Options: DENY`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Content-Security-Policy` (CSP) yang membatasi sumber skrip dan koneksi (`connect-src` hanya ke domain frontend & backend resmi).

#### 11. Dokumentasi API (`/docs`, `/redoc`, `/openapi.json`) Terbuka di Produksi
- **Lokasi:** `backend/main.py` (baris 17–21)
- **Masalah:** Swagger UI (`/docs`) aktif secara publik di Vercel sehingga memetakan seluruh *endpoint*, parameter, dan skema validasi aplikasi untuk penyerang.
- **Solusi Disarankan:** Nonaktifkan `docs_url=None, redoc_url=None, openapi_url=None` ketika `ENV=production`.

#### 12. Eksposur Detail Error Database & Validasi Upload Bukti (`proof_url`)
- **Lokasi:** `backend/services/user_service.py`, `backend/routers/deposit_router.py`
- **Masalah:**
  - Pesan error mentah dari Supabase (`resp.text`) diteruskan langsung ke klien dalam `HTTPException(detail=...)`.
  - Input `proof_url` belum divalidasi skema URL-nya (risiko skema berbahaya seperti `javascript:` atau URL eksternal tidak terpercaya saat nanti dirender di frontend).
- **Solusi Disarankan:**
  - Catat error detail Supabase hanya di *server log*, kembalikan pesan error generik ke klien.
  - Gunakan Supabase Storage resmi dengan validasi tipe MIME (`image/jpeg`, `image/png`), batas ukuran file, dan sanitasi nama file serta validasi protokol `https://`.

---

### D. Temuan Tingkat LOW & Kebersihan Operasional

#### 13. Kerentanan Dependensi & Versi Paket Belum Dikunci (*Pinned*)
- **Lokasi:** `frontend/package.json` & `backend/requirements.txt`
- **Masalah:** Hasil `npm install` mencatat `2 vulnerabilities (1 high, 1 critical)` pada dependensi frontend, dan `backend/requirements.txt` masih memakai `>=` sehingga pembaruan otomatis paket berisiko membawa *breaking change* atau celah baru.
- **Solusi:** Jalankan `npm audit` / perbarui `next` ke patch versi 14 terbaru yang aman, serta kunci versi eksak (`==`) di `backend/requirements.txt` setelah diuji.

#### 14. Jejak Audit Keamanan (*Security Audit Trail*)
- **Masalah:** Percobaan login gagal berulang, pembuatan PIN pertama, perubahan PIN, dan perubahan data akun belum tercatat permanen di tabel audit database.
- **Solusi:** Siapkan tabel `audit_logs` (khusus penulisan dari backend) untuk merekam kejadian sensitif beserta aktor, waktu, dan alasan perubahan.

---

## 3. Roadmap Prioritas Pengerjaan

### Tahap 1 — Wajib Sebelum Go-Live ke Warga (Blocker)
1. [ ] Hapus *hardcoded fallback* `JWT_SECRET_KEY` & kunci Supabase dari `backend/core/config.py`.
2. [ ] Kunci RLS tabel `public.users` (tolak akses `anon` di Supabase Data API) dan gunakan `service_role` key hanya di Backend.
3. [ ] Terapkan hashing `bcrypt` / `argon2` untuk kolom `pin` (dan `password`).
4. [ ] Pasang `Depends(get_current_user)` dan batasan role pada `GET /api/users`.
5. [ ] Perbaiki `GET /api/auth/check-username` agar tidak membocorkan `nama_lengkap` & status login awal ke publik.
6. [ ] Ganti filter `ilike` menjadi pencarian eksak `eq` dengan validasi karakter `username`.
7. [ ] Tambahkan *rate limiting* pada endpoint login & setup PIN.
8. [ ] Batasi `allow_origins` CORS hanya ke domain Frontend resmi.

### Tahap 2 — Penguatan Tambahan (Post-Blocker / Produksi Stabil)
1. [ ] Migrasi penyimpanan JWT dari `localStorage` ke `HttpOnly` cookie (atau tambah `token_version` untuk pembatalan sesi).
2. [ ] Tambahkan Security Headers di `frontend/next.config.mjs` dan `backend/main.py`.
3. [ ] Matikan `/docs` & `/openapi.json` di lingkungan produksi.
4. [ ] Sanitasi pesan error eksternal dan amankan alur unggah foto bukti ke Supabase Storage.
5. [ ] Perbarui dependensi dengan `npm audit` dan kunci versi di `backend/requirements.txt`.
6. [ ] Hapus seluruh akun pengujian `DUMMY_%` dan pastikan kredensial `SUPERADMIN_RW` memakai password/PIN kuat yang baru sebelum peluncuran.

---

## 4. Checklist Verifikasi Keamanan Sebelum Launch

- [ ] File `.env` / `.env.*` tidak pernah di-commit ke Git (periksa riwayat `git log` dan pastikan tidak ada kredensial tertinggal; jika pernah ter-commit, segera rotasi semua key).
- [ ] Akses langsung ke `https://<project-ref>.supabase.co/rest/v1/users` menggunakan *publishable/anon key* mengembalikan `0 rows` atau `401/403`.
- [ ] Mengakses `GET /api/users`, `GET /api/leaderboard/rt`, dan `GET /api/deposits` tanpa token atau dengan role yang salah ditolak backend (`401`/`403`).
- [ ] Login gagal 5 kali berturut-turut diblokir sementara oleh *rate limiter*.
- [ ] Data dummy (`DUMMY_*`) sudah dibersihkan dari `public.users`.

---

## 5. Kebijakan Pelaporan Kerentanan

Jika ditemukan celah keamanan pada aplikasi **MinyaKu (Jelantah Berkah)**:
- Jangan mengeksploitasi celah pada data warga atau memublikasikan detail kerentanan secara terbuka sebelum perbaikan selesai.
- Laporkan temuan secara langsung kepada **Pengelola / Pengurus RW** atau tim pengembang resmi dengan menyertakan langkah reproduksi agar dapat segera ditindaklanjuti.

