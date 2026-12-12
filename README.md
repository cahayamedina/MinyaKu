# MinyaKu (Jelantah Berkah) — Platform Pengelolaan Minyak Jelantah & Program Sosial RW

![Next.js](https://img.shields.io/badge/Next.js-14.2.16-black?logo=next.js)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6.3-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4.14-06B6D4?logo=tailwindcss&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.163.1-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL_%2B_Storage-3ECF8E?logo=supabase&logoColor=white)
![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel)

**MinyaKu** adalah platform web *full-stack* (**Next.js App Router + TypeScript** pada frontend, **FastAPI Modular** pada backend, dan **Supabase PostgreSQL + Private Storage** pada lapisan data) untuk mengelola program sosial **sedekah minyak jelantah warga tingkat RW** (mencakup **7 RT: `RT 01` s/d `RT 07`** dan **1 Super Admin RW**).

Minyak jelantah yang disedekahkan warga dikumpulkan melalui titik pengumpulan di masing-masing RT, diserahkan oleh pengurus RW ke **Dinas Kebersihan Kota Bekasi**, dan dana program yang diterima digunakan untuk membeli serta menyalurkan **paket sembako standar seragam bagi petugas keamanan (satpam)** lingkungan — secara transparan, terpisah antar-neraca, dan memiliki jejak audit permanen.

---

## Tautan Layanan & Dokumentasi Terkait

- **Aplikasi Web (Production):** [https://minya-ku.vercel.app/](https://minya-ku.vercel.app/)
- **Halaman Login:** [https://minya-ku.vercel.app/login](https://minya-ku.vercel.app/login)
- **Backend API (Production):** [https://minya-ku-myua.vercel.app/api/health](https://minya-ku-myua.vercel.app/api/health) *(Swagger `/docs` & `/openapi.json` otomatis dinonaktifkan saat `ENV`/`VERCEL_ENV=production` demi keamanan)*
- **Spesifikasi Produk & Kontrak Integrasi Lengkap:** [`prd.md`](./prd.md)
- **Aturan Pengembangan & Sinkronisasi AI/Tim:** [`AGENTS.md`](./AGENTS.md)
- **Catatan Audit & Revisi Teknis:** [`Revision.md`](./Revision.md)

---

## Daftar Isi

1. [Prinsip & Aturan Bisnis Inti](#1-prinsip--aturan-bisnis-inti)
2. [Arsitektur Sistem & Alur Kerja End-to-End](#2-arsitektur-sistem--alur-kerja-end-to-end)
3. [Tech Stack & Struktur Direktori](#3-tech-stack--struktur-direktori)
4. [Peran Pengguna, Matriks Hak Akses & Alur Login](#4-peran-pengguna-matriks-hak-akses--alur-login)
5. [Skema Database & Penyimpanan (Supabase)](#5-skema-database--penyimpanan-supabase)
6. [Referensi Lengkap REST API (32 Endpoint / 8 Modul)](#6-referensi-lengkap-rest-api-32-endpoint--8-modul)
7. [Arsitektur Keamanan & Cyber Security](#7-arsitektur-keamanan--cyber-security)
8. [Panduan Instalasi & Menjalankan di Lokal](#8-panduan-instalasi--menjalankan-di-lokal)
9. [Panduan Deployment ke Vercel](#9-panduan-deployment-ke-vercel)
10. [Konvensi Tim, Verifikasi & Troubleshooting](#10-konvensi-tim-verifikasi--troubleshooting)

---

## 1. Prinsip & Aturan Bisnis Inti

Sesuai [`prd.md`](./prd.md) (Bab 4 & Bab 9), seluruh kode backend dan frontend wajib mematuhi prinsip berikut:

- **Khusus Minyak Jelantah & Non-Komersial untuk Warga:** Satu-satunya kategori yang dikumpulkan adalah minyak jelantah. Tidak ada pembayaran uang maupun saldo rupiah (`saldo_rupiah`) bagi warga atas minyak yang disedekahkan.
- **1 Rumah = 1 Akun & Tanpa Booking Jadwal:** Akun warga/Admin RT sudah terdaftar di database (`public.users`). Warga datang langsung ke titik pengumpulan RT sesuai wilayah akunnya tanpa fitur pemesanan jadwal atau antrean.
- **Pemisahan Tegas Neraca Minyak (Liter):**
  - **Volume Terverifikasi:** akumulasi setoran warga berstatus `Terverifikasi` (dikonfirmasi volume aktual oleh Admin RT/RW).
  - **Volume Diserahkan:** akumulasi penyerahan aktual ke Dinas Kebersihan Kota Bekasi.
  - **Sisa Volume Tercatat:** `Volume Terverifikasi − Volume Diserahkan`.
- **Pemisahan Tegas Neraca Dana Program (Rupiah):**
  - Dana masuk hanya dihitung apabila penerimaan benar-benar tercatat (`Sudah Diterima`).
  - **Saldo Dana Tercatat** = `Total Dana Masuk Tercatat − Total Pengeluaran Tercatat` (bukan keuntungan dan bukan pengganti rekonsiliasi kas/rekening nyata).
- **Sembako Tanpa Inventaris Stok per Item:** Pembelian sembako multi-item otomatis tercatat sebagai `PENGELUARAN` pada `dana_program`. Penyaluran ke satpam menggunakan **1 paket standar seragam per penerima** dan menyimpan *immutable* `composition_snapshot` tanpa validasi atau pengurangan stok inventaris per item.
- **Keterlacakan & Audit Trail:** Setiap aksi penting (autentikasi gagal, setup/ganti PIN, konfirmasi/koreksi setoran, penyerahan dinas, koreksi dana, pembelian/distribusi sembako, serta manajemen akun) dicatat permanen ke `public.audit_logs`.

---

## 2. Arsitektur Sistem & Alur Kerja End-to-End

### Arsitektur Teknis

```mermaid
flowchart LR
    U["Perangkat Warga / Admin RT / Super Admin RW"] --> FE["Frontend Next.js 14 (Vercel)"]
    FE -->|"HTTPS + Bearer JWT"| BE["FastAPI Modular Backend (Vercel Python)"]
    BE -->|"REST API + service_role key (RLS bypass server-side)"| DB["Supabase PostgreSQL (7 Tabel Inti + RLS Default-Deny)"]
    BE -->|"Upload & Signed URL (1 Jam)"| ST["Supabase Storage Private Bucket (bukti-setoran)"]
```

### Alur Bisnis Operasional & Keuangan

```mermaid
flowchart TD
    A["1. Warga unggah foto bukti & ajukan setoran (Menunggu konfirmasi)"] --> B["2. Admin RT periksa foto & konfirmasi volume aktual (Liter)"]
    B -->|"RPC Atomik confirm_setoran"| C["3. Status Terverifikasi + users.total_liter bertambah (Leaderboard 7 RT)"]
    C --> D["4. Super Admin RW catat serah terima ke Dinas Kebersihan"]
    D -->|"Status Dana: Sudah Diterima / Susulan"| E["5. Otomatis masuk DANA_MASUK di dana_program"]
    E --> F["6. Super Admin RW catat pembelian sembako multi-item"]
    F -->|"Otomatis PENGELUARAN di dana_program"| G["7. Super Admin RW catat distribusi paket seragam ke Satpam + snapshot komposisi"]
    G --> H["8. Dashboard Overview, 5 Laporan Terpisah (CSV), & Jejak Audit"]
```

---

## 3. Tech Stack & Struktur Direktori

### Tech Stack Utama

| Lapisan | Teknologi & Versi | Keterangan |
| :--- | :--- | :--- |
| **Frontend** | Next.js `14.2.16` (App Router), React `18.3.1`, TypeScript `5.6.3`, Tailwind CSS `3.4.14`, `lucide-react` `0.460.0` | Ringan dan responsif untuk perangkat mobile warga; tanpa library animasi berat. |
| **Backend** | FastAPI `0.163.1`, Uvicorn `0.54.0`, Pydantic `2.14.3`, `httpx` `0.28.1`, `PyJWT` `2.15.1`, `bcrypt` `5.1.0`, `python-multipart` `0.0.33`, `dnspython` `2.9.2`, `python-dotenv` `1.2.4` | Arsitektur modular (`core/`, `schemas/`, `services/`, `routers/`). |
| **Database & Storage** | Supabase PostgreSQL (7 tabel inti + RPC `confirm_setoran`) & Supabase Storage (`bukti-setoran` Private Bucket) | Row-Level Security (RLS) aktif pada seluruh tabel. |
| **Deployment** | Vercel (2 project terpisah: `frontend/` dan `backend/` via `@vercel/python`) | Konfigurasi `backend/vercel.json` dan environment variable terpisah. |

### Struktur Direktori Repository

```text
MinyaKu/
├── AGENTS.md                           # Aturan wajib sinkronisasi PRD, arsitektur & verifikasi
├── prd.md                              # Product Requirements Document & kontrak API integrasi FE
├── Revision.md                         # Log audit teknis & keamanan (REV-01 s/d REV-15 tuntas)
├── README.md                           # Dokumentasi utama proyek
├── backend/                            # Backend REST API (FastAPI Modular)
│   ├── main.py                         # Inisialisasi FastAPI, CORS, security headers, & registrasi 8 router
│   ├── requirements.txt                # Dependensi Python (pinned)
│   ├── vercel.json                     # Konfigurasi deployment @vercel/python
│   ├── core/
│   │   ├── config.py                   # Loader .env, SUPABASE_URL/KEY, JWT, ENV/VERCEL_ENV, ALLOWED_ORIGINS
│   │   ├── database.py                 # Client httpx Supabase, fallback DNS Windows, & paginasi supabase_fetch_all
│   │   └── security.py                 # JWT encode/decode, bcrypt verify/hash, get_current_user, rate limiter
│   ├── routers/
│   │   ├── auth_router.py              # /api/auth/* (check-username, login, setup-pin, me, change-pin)
│   │   ├── user_router.py              # /api/users/* (list, create, update profil mandiri, admin patch user)
│   │   ├── deposit_router.py           # /api/deposits/* (list, upload-proof, proof-url, submit, confirm, status)
│   │   ├── leaderboard_router.py       # /api/leaderboard/rt (peringkat 7 RT khusus Admin RT & RW)
│   │   ├── handover_router.py          # /api/handovers/* (serah terima dinas, stock warning 409, confirm-fund)
│   │   ├── finance_router.py           # /api/finance/* (summary transparan & rincian transaksi RW)
│   │   ├── grocery_router.py           # /api/groceries/* (pembelian multi-item & distribusi snapshot paket)
│   │   └── report_router.py            # /api/reports/* (overview dashboard RW & audit logs WIB + pagination)
│   ├── schemas/
│   │   ├── common_schema.py            # UploadProofResponse & SignedProofUrlResponse seragam
│   │   ├── user_schema.py              # Skema autentikasi, profil mandiri, & manajemen akun
│   │   ├── deposit_schema.py           # Skema pengajuan, konfirmasi, & koreksi audit setoran
│   │   ├── leaderboard_schema.py       # Skema peringkat 7 RT
│   │   ├── handover_schema.py          # Skema penyerahan dinas & konfirmasi dana susulan
│   │   ├── finance_schema.py           # Skema ringkasan & transaksi dana program
│   │   ├── grocery_schema.py           # Skema pembelian & distribusi sembako
│   │   └── report_schema.py            # Skema KPI overview RW & daftar audit log
│   └── services/
│       ├── user_service.py             # Query users, PIN/token_version, lockout login, & write_audit_log
│       ├── deposit_service.py          # Upload bukti magic-bytes, Signed URL, & RPC confirm_setoran
│       ├── leaderboard_service.py      # Agregasi liter aktif 7 RT
│       ├── handover_service.py         # Neraca stok minyak, sanitize_proof_path, & rollback dana_program
│       ├── finance_service.py          # Agregasi neraca dana program & filter periode/kategori
│       ├── grocery_service.py          # Pembelian (auto-sync PENGELUARAN FIN-...) & distribusi paket
│       └── report_service.py           # Agregasi 6 tabel paralel tanpa scan ganda & audit logs WIB
└── frontend/                           # Frontend Web (Next.js 14 App Router + Tailwind CSS)
    ├── package.json
    └── src/
        ├── app/
        │   ├── page.tsx                # Redirect otomatis ke beranda sesuai role / halaman login
        │   ├── login/page.tsx          # Login 1 rumah 1 akun, setup PIN 6 digit, & Numpad Mobile ala Bank Jago
        │   ├── warga/                  # /warga, /setor, /riwayat, /kontribusi, /leaderboard, /dana, /profil
        │   ├── rt/                     # /rt, /catat, /riwayat, /rekap, /leaderboard, /dana, /profil
        │   └── rw/                     # /rw, /pengumpulan, /leaderboard, /penyerahan, /dana, /pembelian, /paket-inventaris, /distribusi, /pengguna, /laporan
        ├── components/                 # AppShell, grafik tren/perbandingan, komponen UI & transparansi dana
        ├── context/                    # AppContext (manajemen state & sesi JWT)
        └── lib/
            ├── api.ts                  # Definisi API_BASE_URL (NEXT_PUBLIC_API_URL)
            ├── types.ts                # Tipe data TypeScript
            └── mockData.ts             # Konstanta RT_LIST & data struktur lokal
```

---

## 4. Peran Pengguna, Matriks Hak Akses & Alur Login

### Matriks Hak Akses (Ditegakkan di Backend via JWT)

| Fitur / Modul | `WARGA` | `ADMIN_RT` (7 RT) | `SUPER_ADMIN_RW` (1 Akun) |
| :--- | :---: | :---: | :---: |
| Ajukan setoran & unggah foto bukti (`FR-03`) | ✅ (milik sendiri) | ❌ (`403`) | ❌ (`403`) |
| Lihat riwayat & grafik tren setoran (`FR-04`, `FR-15`) | ✅ (pribadi) | ✅ (khusus RT tugasnya) | ✅ (seluruh 7 RT) |
| Konfirmasi volume aktual & koreksi audit (`FR-03`) | ❌ (`403`) | ✅ (khusus RT tugasnya) | ✅ (seluruh 7 RT) |
| Leaderboard pengumpulan antar-7 RT (`FR-16`) | ❌ (`403`) | ✅ | ✅ |
| Ringkasan neraca Dana Program (`FR-09`) | ✅ (*read-only*) | ✅ (*read-only*) | ✅ |
| Rincian transaksi & pencatatan Dana Program (`FR-09`) | ❌ (`403`) | ❌ (`403`) | ✅ |
| Serah terima ke Dinas Kebersihan (`FR-08`) | ❌ (`403`) | ❌ (`403`) | ✅ |
| Pembelian & distribusi sembako satpam (`FR-10`–`FR-12`) | ❌ (`403`) | ❌ (`403`) | ✅ |
| Lihat daftar pengguna (`FR-13`) | ❌ (`403`) | ✅ (khusus RT tugasnya) | ✅ (seluruh akun) |
| Tambah / edit / nonaktifkan / reset akun (`FR-13`) | ❌ (`403`) | ❌ (`403`) | ✅ |
| Pembaruan profil mandiri & ganti PIN (`FR-01`, `FR-13`) | ✅ | ✅ | ✅ |
| Dashboard Overview RW & Jejak Audit (`FR-07`, `FR-14`) | ❌ (`403`) | ❌ (`403`) | ✅ |

### Alur Autentikasi & Kredensial
1. **Warga & Admin RT (`is_first_login = true`):**
   - Login pertama kali menggunakan **Nomor Rumah / Username** (contoh format: `B713`, `ADMIN_RT01`) dan **Password Awal (Nama Depan Kepala Keluarga**, *case-insensitive*).
   - Backend menerbitkan `setup_token` (berlaku 15 menit, **sekali pakai / anti-replay**). Pengguna lalu menetapkan **PIN 6 digit angka** pribadi melalui `POST /api/auth/setup-pin`.
   - Login berikutnya cukup menggunakan Username + PIN 6 digit.
2. **Super Admin RW (`SUPER_ADMIN_RW`):**
   - Langsung login menggunakan Username + kredensial tetap tanpa melalui tahap pembuatan PIN perdana.
3. **Pengalaman Perangkat:**
   - **Mobile (`< md`):** Numpad 6 bulatan ala Bank Jago (*auto-submit* saat 6 digit terisi).
   - **Desktop (`>= md`):** Input form standar dengan tombol tampil/sembunyikan PIN.
   - **Pengingat Perangkat (*Bound Account*):** Menyimpan sesi selama pengguna tidak menekan **Keluar / Logout**.

> **Catatan Keamanan Kredensial:** Demi keamanan akun *production* (seluruh password & PIN di `public.users` sudah ter-hash `bcrypt`), kredensial uji coba aktual tidak dicantumkan secara terbuka di README publik. Hubungi pengurus RW atau koordinator tim untuk mendapatkan akun pengujian lokal/staging.

---

## 5. Skema Database & Penyimpanan (Supabase)

Aplikasi menggunakan **7 tabel inti PostgreSQL** dan **1 Private Storage Bucket** (seluruh tabel mengaktifkan RLS tanpa policy publik/`anon`):

| No | Tabel / Komponen | Fungsi Utama |
| :-: | :--- | :--- |
| 1 | `public.users` | Data akun Warga, 7 Admin RT, dan 1 Super Admin RW (`password` & `pin` 100% ter-hash `bcrypt`, `is_first_login`, `rt`, `total_liter`, `privacy_show_name`, `failed_login_attempts`, `locked_until`, `token_version`, `active`). Tidak memiliki kolom `saldo_rupiah`. |
| 2 | `public.setoran` | Pengajuan setoran warga (`estimated_volume_liters`, `proof_file_name`, `proof_path`, `status`) serta konfirmasi volume aktual oleh Admin RT/RW (`volume_liters`, `confirmed_by_id`, `confirmed_at`). |
| 3 | `public.penyerahan_dinas` | Catatan serah terima minyak ke Dinas Kebersihan (`volume_liters`, `fund_status`: `Belum Diterima` / `Sudah Diterima`, `fund_received_rp`, `fund_received_date`, `proof_path`). |
| 4 | `public.dana_program` | Arus `DANA_MASUK` dan `PENGELUARAN` (`Penerimaan Dinas Kebersihan`, `Pembelian Sembako`, `Operasional Penunjang`, `Koreksi Tercatat` dengan `correction_reason` & `reference_id`). |
| 5 | `public.pembelian_sembako` | Pembelian sembako multi-item (`items` JSONB, `total_transaction_rp`, `received_confirmed`, `proof_path`) yang otomatis sinkron `PENGELUARAN` ke `dana_program`. |
| 6 | `public.distribusi_sembako` | Penyaluran paket sembako seragam kepada satpam (`package_count`, `recipient_count`, `location`, `recipient_note`, `composition_snapshot` JSONB, `proof_path`) tanpa fitur pengurangan stok. |
| 7 | `public.audit_logs` | Jejak audit permanen (`actor_id`, `actor_role`, `action`, `target_table`, `target_id`, `reason`, `ip_address`, `created_at`). |
| — | **RPC `public.confirm_setoran`** | Fungsi PostgreSQL atomik untuk memperbarui status/volume setoran sekaligus menghitung selisih kontribusi ke `users.total_liter` secara akurat (akses `EXECUTE` hanya untuk `postgres` & `service_role`, `search_path=""`). |
| — | **Bucket `bukti-setoran`** | Bucket **Private** (maks. `2 MB`, hanya `image/jpeg`, `image/png`, `image/webp`). Folder dipisah otomatis: `RT01..RT07/YYYY/MM/`, `DINAS/YYYY/MM/`, `FINANCE/YYYY/MM/`, `SEMBAKO/YYYY/MM/`. Database hanya menyimpan `proof_path`; pratinjau memakai **Signed URL** (berlaku 3600 detik). |

---

## 6. Referensi Lengkap REST API (32 Endpoint / 8 Modul)

Seluruh endpoint terproteksi mewajibkan header `Authorization: Bearer <access_token>`.  
Format respons unggah bukti seragam (`UploadProofResponse`): `{ "proof_file_name", "proof_path" }`.  
Format respons tautan foto seragam (`SignedProofUrlResponse`): `{ "signed_url", "expires_in": 3600, "proof_file_name" }`.

### A. Health Check
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Publik | Pemeriksaan status layanan API |
| `GET` | `/api/health` | Publik | Endpoint health check standar |

### B. Autentikasi & PIN (`auth_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/auth/check-username/{username}` | Publik *(rate-limited)* | Mengembalikan `{ use_pin_pad }` tanpa membocorkan profil/role |
| `POST` | `/api/auth/login` | Publik *(rate-limited + lockout)* | Login dengan Password awal (menghasilkan `setup_token`) atau PIN (`access_token`) |
| `POST` | `/api/auth/setup-pin` | `setup_token` *(sekali pakai)* | Buat PIN 6 digit perdana, validasi `active`/`is_first_login`/`tv`, terbitkan `access_token` |
| `GET` | `/api/auth/me` | Semua Role | Mengambil profil akun aktif dari JWT |
| `PUT` | `/api/auth/change-pin` | Semua Role *(rate-limited)* | Ganti PIN pribadi, naikkan `token_version`, dan kembalikan `access_token` baru |

### C. Manajemen Pengguna & Profil (`user_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/users` | `ADMIN_RT`, `SUPER_ADMIN_RW` | Daftar akun (Admin RT hanya melihat wilayah RT-nya) |
| `POST` | `/api/users` | `SUPER_ADMIN_RW` | Tambah akun Warga/Admin RT baru (`is_first_login = true`, password awal ter-hash `bcrypt`) |
| `PATCH` | `/api/users/me/profile` | Semua Role *(rate-limited)* | Pembaruan mandiri `nama_lengkap`, `no_hp`, dan `privacy_show_name` |
| `PATCH` | `/api/users/{user_id}` | `SUPER_ADMIN_RW` | Edit akun/RT/role, nonaktifkan akun (invalidasi JWT), atau `reset_first_login` (+ `initial_password` opsional) dengan alasan audit wajib |

### D. Setoran Minyak Jelantah (`deposit_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/deposits` | Semua Role | Daftar setoran (`?rt=`, `?status=` difilter otomatis sesuai hak akses role) |
| `POST` | `/api/deposits/upload-proof` | `WARGA` *(rate-limited)* | Unggah foto bukti ke folder `RT01..RT07/` |
| `POST` | `/api/deposits/submit` | `WARGA` | Ajukan setoran baru (status `Menunggu konfirmasi`, validasi kepemilikan `proof_path`) |
| `GET` | `/api/deposits/{deposit_id}/proof-url` | Pemilik / Admin RT terkait / RW | Terbitkan Signed URL foto bukti setoran |
| `PUT` | `/api/deposits/{deposit_id}/confirm` | `ADMIN_RT` (RT terkait), `SUPER_ADMIN_RW` | Konfirmasi volume aktual (`Terverifikasi` / `Perlu diperiksa`) via RPC atomik `confirm_setoran` |
| `PATCH` | `/api/deposits/{deposit_id}/status` | `ADMIN_RT` (RT terkait), `SUPER_ADMIN_RW` | Koreksi status/volume pasca verifikasi dengan alasan audit wajib |

### E. Leaderboard antar-RT (`leaderboard_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/leaderboard/rt` | `ADMIN_RT`, `SUPER_ADMIN_RW` | Peringkat 7 RT (`RT 01`–`RT 07`), total liter, partisipasi warga, & persentase kontribusi RW |

### F. Penyerahan ke Dinas Kebersihan (`handover_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/handovers` | `SUPER_ADMIN_RW` | Ringkasan neraca stok minyak RW + daftar serah terima dinas |
| `POST` | `/api/handovers/upload-proof` | `SUPER_ADMIN_RW` *(rate-limited)* | Unggah berita acara / bukti transfer ke folder `DINAS/` |
| `POST` | `/api/handovers` | `SUPER_ADMIN_RW` | Catat serah terima (`409` stock warning jika melebihi sisa stok tanpa `force_override_stock_warning=true`; auto-sync `DANA_MASUK` + rollback) |
| `PATCH` | `/api/handovers/{handover_id}/confirm-fund` | `SUPER_ADMIN_RW` | Catat penerimaan dana susulan (anti double-confirm `409`, auto-sync `DANA_MASUK` + rollback) |
| `GET` | `/api/handovers/{handover_id}/proof-url` | `SUPER_ADMIN_RW` | Terbitkan Signed URL bukti penyerahan/transfer |

### G. Dana Program (`finance_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/finance/summary` | Semua Role | Ringkasan neraca transparan (`?period=YYYY-MM`, `?start_date=`, `?end_date=`) tanpa rincian sensitif |
| `GET` | `/api/finance/transactions` | `SUPER_ADMIN_RW` | Riwayat transaksi terperinci dengan filter `type`, `category`, `period`, `start_date`, `end_date` |
| `POST` | `/api/finance/upload-proof` | `SUPER_ADMIN_RW` *(rate-limited)* | Unggah nota/bukti transaksi dana ke folder `FINANCE/` |
| `POST` | `/api/finance/transactions` | `SUPER_ADMIN_RW` | Catat transaksi manual atau `Koreksi Tercatat` (wajib `correction_reason` min. 3 karakter) |
| `GET` | `/api/finance/transactions/{tx_id}/proof-url` | `SUPER_ADMIN_RW` | Terbitkan Signed URL bukti transaksi dana |

### H. Pembelian & Distribusi Sembako (`grocery_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/groceries/upload-proof` | `SUPER_ADMIN_RW` *(rate-limited)* | Unggah nota pembelian / foto distribusi ke folder `SEMBAKO/` |
| `GET` | `/api/groceries/purchases` | `SUPER_ADMIN_RW` | Daftar pembelian sembako + `summary.latest_unit_prices` untuk estimasi biaya paket standar |
| `POST` | `/api/groceries/purchases` | `SUPER_ADMIN_RW` | Catat pembelian multi-item (total dihitung server, auto-sync `PENGELUARAN` ID `FIN-...` + rollback) |
| `GET` | `/api/groceries/purchases/{purchase_id}/proof-url` | `SUPER_ADMIN_RW` | Terbitkan Signed URL nota pembelian sembako |
| `GET` | `/api/groceries/distributions` | `SUPER_ADMIN_RW` | Daftar riwayat penyaluran paket sembako + ringkasan total paket & penerima |
| `POST` | `/api/groceries/distributions` | `SUPER_ADMIN_RW` | Catat distribusi paket seragam + *immutable* `composition_snapshot` (tanpa pengurangan stok) |
| `GET` | `/api/groceries/distributions/{distribution_id}/proof-url` | `SUPER_ADMIN_RW` | Terbitkan Signed URL foto dokumentasi distribusi |

### I. Ringkasan Dashboard RW & Jejak Audit (`report_router.py`)
| Method | Endpoint | Akses | Deskripsi |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/reports/overview` | `SUPER_ADMIN_RW` | Agregasi KPI lengkap Dashboard RW (neraca minyak 7 RT, neraca dana, ringkasan sembako, breakdown per RT) dalam 1x scan paralel per tabel |
| `GET` | `/api/reports/audit-logs` | `SUPER_ADMIN_RW` | Daftar jejak audit dengan filter `action`, `target_table`, `actor_role`, `start_date`/`end_date` (WIB `+07:00`), `limit`, `offset`, serta `total_count` |

---

## 7. Arsitektur Keamanan & Cyber Security

Seluruh poin audit keamanan Tahap 1 (`REV-01` s/d `REV-10`) dan Tahap 2 (`REV-11` s/d `REV-15`) telah diterapkan dan terverifikasi:

- **Enkripsi Kredensial 100% `bcrypt`:** Seluruh kolom `password` dan `pin` di `public.users` tersimpan dalam hash `bcrypt` (`0` kredensial plaintext).
- **Revokasi Sesi Instan (`token_version`):** Setiap perubahan PIN, perubahan `role`/`rt`, reset akun, atau penonaktifan akun otomatis menaikkan `token_version` sehingga seluruh JWT lama langsung tertolak (`401`). Khusus `PUT /api/auth/change-pin`, backend menerbitkan `access_token` baru untuk perangkat aktif sambil menghanguskan sesi di perangkat lain.
- **Anti-Replay & Anti-Brute-Force:** `POST /api/auth/setup-pin` memvalidasi `active`, `is_first_login`, dan `tv` agar `setup_token` hanya berlaku satu kali. Akun terkunci otomatis 15 menit setelah 5 kali login gagal, dan seluruh endpoint autentikasi/upload dilindungi *rate limiting* (`429 Too Many Requests`).
- **Keamanan File & Storage:** Validasi *magic bytes* (`JPG`/`PNG`/`WEBP`, maks. 2 MB), validasi regex ketat `proof_path` per prefix folder (`RT01..RT07`, `DINAS`, `FINANCE`, `SEMBAKO`) yang menolak `..`, `\`, dan akses lintas folder, serta distribusi pratinjau eksklusif via Signed URL sementara.
- **Integritas Transaksi Lintas Tabel:** Pencatatan penyerahan dinas (`create` & `confirm-fund`) dan pembelian sembako dilengkapi kompensasi *rollback* otomatis bila sinkronisasi ke `public.dana_program` gagal.
- **Hardening Production & HTTP:** RLS *default-deny* di seluruh 7 tabel Supabase, header keamanan (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`), sanitasi error jaringan agar hostname internal tidak bocor ke client, CORS berbasis daftar `ALLOWED_ORIGINS`, serta penutupan otomatis `/docs`, `/redoc`, dan `/openapi.json` saat `ENV`/`VERCEL_ENV=production`.
- **Skalabilitas Agregasi:** Helper `supabase_fetch_all` melakukan paginasi otomatis `limit`/`offset` sehingga perhitungan neraca tidak terpotong batas bawaan 1.000 baris PostgREST.

---

## 8. Panduan Instalasi & Menjalankan di Lokal

### Prasyarat
- **Python 3.12** (atau minimal 3.10+)
- **Node.js 18+** & `npm`
- Project **Supabase** yang telah memiliki 7 tabel inti, RPC `confirm_setoran`, dan private bucket `bukti-setoran`

### Konfigurasi Environment Variables

#### 1. Backend (`backend/.env`)
Buat file `backend/.env` *(jangan pernah di-commit ke Git)*:

```env
SUPABASE_URL=https://<project-ref>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<supabase-service-role-key>
JWT_SECRET_KEY=<kunci-acak-minimal-32-karakter>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=720
SETUP_TOKEN_EXPIRE_MINUTES=15
ENV=development
ALLOWED_ORIGINS=https://minya-ku.vercel.app,http://localhost:3000,http://127.0.0.1:3000
```

#### 2. Frontend (`frontend/.env.local`)
Buat file `frontend/.env.local` *(opsional jika memakai default `http://localhost:8000`)*:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Menjalankan Backend API (Port `8000`)

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- Health check lokal: `http://localhost:8000/api/health`
- Dokumentasi Swagger lokal: `http://localhost:8000/docs` *(hanya aktif saat `ENV=development`)*

### Menjalankan Frontend Web (Port `3000`)

Buka terminal baru:
```bash
cd frontend
npm install
npm run dev
```

- Aplikasi web lokal: `http://localhost:3000`

---

## 9. Panduan Deployment ke Vercel

Proyek ini dideploy sebagai **2 project Vercel terpisah** dari repository GitHub yang sama:

| Project Vercel | Root Directory | Framework / Runtime | Environment Variables Wajib |
| :--- | :--- | :--- | :--- |
| **Backend API** | `backend` | `@vercel/python` (otomatis dari `backend/vercel.json`) | `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `JWT_SECRET_KEY`, `ALLOWED_ORIGINS` (isi domain final frontend tanpa trailing slash), `ENV=production` *(atau otomatis dari `VERCEL_ENV=production`)* |
| **Frontend Web** | `frontend` | Next.js (`next build`) | `NEXT_PUBLIC_API_URL` (isi URL production Backend API, misal `https://minya-ku-myua.vercel.app`) |

> **Penting:** Setelah mengubah environment variable di Vercel (khususnya `NEXT_PUBLIC_API_URL` atau `ALLOWED_ORIGINS`), lakukan **Redeploy** agar perubahan langsung aktif.

---

## 10. Konvensi Tim, Verifikasi & Troubleshooting

### Alur Kerja & Sinkronisasi Tim
- Sebelum mengubah alur bisnis, endpoint, atau hak akses, selalu baca [`prd.md`](./prd.md) dan [`AGENTS.md`](./AGENTS.md).
- Setiap perubahan kontrak API atau fitur wajib disertai pembaruan pada [`prd.md`](./prd.md) di sesi yang sama.
- Tim Frontend dapat merujuk langsung ke **Bab 13.1 [`prd.md`](./prd.md)** untuk panduan lengkap integrasi halaman (`/warga/*`, `/rt/*`, `/rw/*`) terhadap 32 endpoint backend.
- Jangan pernah meng-commit file sensitif (`.env`, `.env.local`, `venv/`, `node_modules/`).

### Perintah Verifikasi Sebelum Commit / Push
```powershell
# 1. Cek kompilasi TypeScript Frontend (wajib 0 error)
cd frontend
npx tsc --noEmit

# 2. Verifikasi seluruh rute OpenAPI Backend memuat bersih (dari root folder MinyaKu)
cd ..
.\backend\venv\Scripts\python.exe -c "import sys; sys.path.insert(0, 'backend'); import main; print('Total paths:', len(main.app.openapi()['paths']))"
```

### Troubleshooting Umum
- **Frontend menampilkan *"Tidak dapat terhubung ke server"*:** Pastikan backend berjalan di port `8000` (lokal) atau cek nilai `NEXT_PUBLIC_API_URL` di frontend serta pastikan origin frontend sudah tercantum pada `ALLOWED_ORIGINS` di backend.
- **Error `401 Unauthorized` mendadak saat sedang aktif:** Terjadi jika `token_version` berubah (misalnya akun baru mengganti PIN di perangkat lain, role/RT diubah RW, atau akun dinonaktifkan). Arahkan pengguna kembali ke `/login` atau simpan `access_token` baru yang dikembalikan `PUT /api/auth/change-pin`.
- **Error `409 Conflict` pada `POST /api/handovers`:** Volume penyerahan melebihi sisa stok tercatat. Tampilkan modal konfirmasi peringatan stok kepada Super Admin RW, lalu kirim ulang dengan `force_override_stock_warning: true`.
- **Gangguan DNS ISP di Windows lokal (`getaddrinfo failed`):** `backend/core/database.py` sudah menyertakan mekanisme *fallback* DNS otomatis ke Cloudflare (`1.1.1.1`) & Google (`8.8.8.8`) via `dnspython` khusus lingkungan Windows.
