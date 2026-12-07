# Instruksi & Aturan Pengembangan Project MinyaKu (Jelantah Berkah)

File ini wajib dibaca dan dipatuhi oleh semua AI coding assistant (Gemini, Claude, Codex, dll.) sebelum melakukan perubahan apa pun pada repository ini.

## 1. Alur Wajib: Sinkronisasi dengan PRD (`prd.md`)
1. **Cek PRD Sebelum Mengubah Kode:**
   - Sebelum menambah fitur, mengubah alur bisnis, mengubah hak akses, atau mengedit endpoint/halaman, baca bagian terkait di `prd.md` terlebih dahulu.
   - Pastikan implementasi mematuhi **Aturan Bisnis Wajib** (Bab 4), **Hak Akses per Role** (Bab 5), dan **Functional Requirements** (`FR-01` s/d `FR-16`).
2. **Perbarui PRD Setelah Mengubah Kode:**
   - Setiap kali ada perubahan fitur, alur autentikasi, hak akses, struktur navigasi, endpoint backend, atau skema data yang berdampak pada spesifikasi produk, **wajib memperbarui `prd.md`** (termasuk Bab 5, 6, 7, 8, dan Acceptance Criteria di Bab 13) pada sesi yang sama agar dokumentasi dan kode selalu *on track*.

## 2. Arsitektur & Konvensi Kode
- **Frontend (`frontend/`):** Next.js App Router + TypeScript + Tailwind CSS.
  - Gunakan `API_BASE_URL` dari `frontend/src/lib/api.ts` untuk memanggil backend.
  - Gunakan bahasa Indonesia yang konsisten pada label dan pesan antarmuka.
- **Backend (`backend/`):** FastAPI dengan struktur modular:
  - `backend/core/` — Konfigurasi (`.env`), koneksi Supabase, dan keamanan JWT.
  - `backend/schemas/` — Model Pydantic request/response.
  - `backend/services/` — Logika query dan bisnis ke Supabase.
  - `backend/routers/` — Definisi endpoint API.
  - `backend/main.py` — Hanya untuk inisialisasi `FastAPI`, CORS, dan registrasi router.
- **Database (`Supabase`):**
  - Jangan mengubah struktur tabel inti (`public.users`) atau menjalankan operasi destruktif tanpa berdiskusi dan mendapat persetujuan pengguna terlebih dahulu.
  - Hak akses berbasis peran (`WARGA`, `ADMIN_RT`, `SUPER_ADMIN_RW`) wajib ditegakkan di backend melalui validasi token JWT (`get_current_user`), bukan hanya menyembunyikan menu di frontend.

## 3. Verifikasi Sebelum Selesai
- Pastikan perubahan backend diverifikasi (endpoint & status HTTP) dan frontend lolos pengecekan TypeScript (`npx tsc --noEmit`).
- Jangan pernah meng-commit atau mem-push file sensitif (`.env`, `venv/`, `node_modules/`, dll.) yang tercantum di `.gitignore`.

