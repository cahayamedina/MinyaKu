# Product Requirements Document (PRD)

## MinyaKu --- Platform Pengelolaan Minyak Jelantah dan Program Sosial RW

**Status:** Draft untuk desain UI/UX dan perencanaan pengembangan\

**Versi:** 1.0\

**Bahasa antarmuka:** Bahasa Indonesia\

**Lingkup:** RW dengan 7 RT dan 1 Super Admin RW

------------------------------------------------------------------------

## 1. Ringkasan Produk

MinyaKu adalah aplikasi web untuk mengelola pengumpulan minyak

jelantah sebagai sedekah warga, pencatatan volume minyak di tingkat RT,

penyerahan minyak kepada Dinas Kebersihan Kota Bekasi, pencatatan dana

yang diterima, pembelian sembako, dan distribusi paket sembako yang

seragam kepada satpam.

Aplikasi menyediakan pengalaman berbeda berdasarkan tiga jenis pengguna:

1.  **Warga** --- melihat informasi titik pengumpulan, riwayat setoran,

    dan kontribusi minyak jelantah.

2.  **Admin RT** --- relawan yang mencatat setoran dan volume aktual di

    titik pengumpulan RT masing-masing.

3.  **Super Admin RW** --- mengawasi seluruh RT dan mengelola penyerahan

    minyak, dana program, pembelian sembako, distribusi, pengguna, serta

    laporan.

Tujuan utama produk adalah mempermudah pencatatan operasional dan

meningkatkan transparansi pengelolaan program sosial di lingkungan RW.

## 2. Latar Belakang dan Masalah

Pengumpulan minyak jelantah dan pengelolaan hasilnya memerlukan

pencatatan yang konsisten dari beberapa RT. Tanpa sistem terpusat, data

volume pengumpulan, serah terima ke dinas, dana yang diterima, pembelian

sembako, dan distribusi bantuan berisiko tersebar atau sulit ditelusuri.

Aplikasi ini dirancang untuk: - Memusatkan data setoran minyak dari

tujuh RT. - Mencatat volume aktual yang diterima oleh relawan. -

Memisahkan volume minyak yang terkumpul dari volume yang telah

diserahkan. - Memisahkan dana yang diterima, pengeluaran sembako, dan

saldo dana tercatat. - Menyediakan riwayat transaksi dan bukti pendukung

untuk akuntabilitas. - Membatasi akses berdasarkan peran dan tanggung

jawab pengguna.

## 3. Tujuan Produk

### 3.1 Tujuan utama

-   Mempermudah warga mengetahui cara dan lokasi menyerahkan minyak

    jelantah.

-   Mempermudah relawan RT mencatat setoran secara cepat dan akurat.

-   Memungkinkan Super Admin memantau seluruh pengumpulan di tingkat RW.

-   Mencatat penyerahan minyak ke Dinas Kebersihan Kota Bekasi dan dana

    yang benar-benar diterima.

-   Mengelola pembelian sembako dan distribusi paket seragam kepada

    satpam.

-   Menyediakan laporan operasional dan keuangan yang dapat ditelusuri.

### 3.2 Indikator keberhasilan

-   Setiap setoran yang dicatat memiliki ID unik, waktu, volume aktual,

    RT, dan pencatat.

-   Admin RT hanya dapat mengakses data operasional RT yang ditugaskan.

-   Super Admin dapat membandingkan pengumpulan, serah terima,

    penerimaan dana, pembelian, dan distribusi.

-   Saldo dana serta stok minyak dihitung dari catatan transaksi yang

    relevan.

-   Setiap pembelian dan serah terima dapat dilengkapi bukti pendukung.

-   Warga dapat melihat kontribusi berdasarkan setoran yang

    terverifikasi.

## 4. Aturan Bisnis Wajib

Aturan berikut tidak boleh dilanggar oleh desain maupun implementasi:

1.  Aplikasi **hanya mengelola minyak jelantah**. Kertas, plastik,

    kardus, besi, dan kategori barang daur ulang lain berada di luar

    lingkup.

2.  Minyak jelantah dari warga merupakan **sedekah**. Pada Fase 1 (implementasi saat ini), warga tidak menerima uang, saldo, atau imbalan finansial dari setoran minyak. *(Catatan Roadmap Fase 2 — `FR-17`, eksekusi ditunda: disiapkan rancangan sistem **Poin Apresiasi Non-Tunai** berbasis 30% dana masuk terverifikasi tanpa mengubah larangan pembayaran tunai langsung saat setor).*

3.  Setiap RT memiliki titik pengumpulan tetap.

4.  Warga membawa minyak sendiri ke titik pengumpulan RT. Warga dapat

    datang kapan saja; aplikasi tidak membutuhkan pemesanan jadwal atau

    permintaan penjemputan.

5.  Terdapat tujuh Admin RT, masing-masing bertanggung jawab pada RT

    yang ditugaskan.

6.  Admin RT hanya menangani pengumpulan: mencatat identitas warga,

    volume aktual, waktu, dan informasi terkait setoran.

7.  Satu Super Admin RW mengelola seluruh data lintas RT serta seluruh

    proses keuangan dan program sembako.

8.  Super Admin mencatat penyerahan minyak ke Dinas Kebersihan Kota

    Bekasi dan dana yang benar-benar diterima dari penyerahan tersebut.

9.  Dana yang diterima digunakan untuk membeli sembako yang kemudian

    dibagikan kepada satpam. Dana tidak dicatat sebagai uang tunai yang

    diberikan langsung kepada satpam.

10. Setiap satpam menerima satu paket sembako dengan komposisi yang

    sama.

11. Volume minyak terkumpul harus dibedakan dari volume minyak yang

    telah diserahkan ke dinas.

12. Dana diterima, total pengeluaran, dan saldo dana tercatat harus

    ditampilkan secara terpisah. Saldo bukan label "keuntungan".

13. Total kontribusi dan leaderboard warga hanya menggunakan setoran

    yang terverifikasi.

14. Data contoh dalam mockup harus diberi label sebagai data ilustratif.

    Jangan mengarang alamat, harga, nilai transaksi, atau statistik

    operasional nyata.

15. Hak akses harus diterapkan di backend, bukan hanya dengan

    menyembunyikan menu di antarmuka.

## 5. Pengguna dan Hak Akses

### 5.1 Warga

Kebutuhan: mengetahui lokasi pengumpulan, mengajukan setoran minyak jelantah dengan mengunggah foto bukti, melihat riwayat, dan memantau kontribusi.

Hak akses:
- Melihat informasi titik pengumpulan RT yang terkait dengan akun.
- Melihat panduan penyerahan minyak.
- Mengajukan setoran minyak jelantah melalui aplikasi dengan mengisi informasi setoran dan mengunggah foto bukti minyak yang akan/diserahkan.
- Melihat status pengajuan setoran, termasuk status menunggu konfirmasi, terverifikasi, atau perlu diperiksa.
- Melihat riwayat setoran sendiri.
- Melihat total liter terverifikasi dan tren kontribusi sendiri.
- Melihat leaderboard kontribusi sesuai kebijakan privasi.
- Mengelola informasi profil yang diizinkan.
Tidak boleh:
- Mengubah volume aktual yang telah dikonfirmasi Admin RT.
- Mengubah status verifikasi setoran sendiri.
- Melihat data pribadi atau riwayat lengkap warga lain.
- Melihat data keuangan program internal.
- Menerima tampilan saldo atau pembayaran dari setoran minyak.
- Melihat leaderboard pengumpulan minyak antar-RT (khusus Admin RT dan Super Admin RW).
### 5.2 Admin RT

Jumlah: 7 akun, satu akun untuk masing-masing RT.

Kebutuhan: memeriksa pengajuan setoran dari warga, mengonfirmasi volume aktual, dan memantau pengumpulan RT sendiri.

Hak akses:
- Melihat dashboard dan riwayat pengumpulan RT yang ditugaskan.
- Melihat daftar pengajuan setoran warga yang menunggu konfirmasi.
- Melihat informasi setoran dan foto bukti yang diunggah warga.
- Memeriksa setoran secara langsung di titik pengumpulan.
- Mengonfirmasi identitas warga dan volume aktual dalam liter.
- Menyetujui dan memverifikasi setoran, atau menandainya perlu diperiksa dengan alasan/catatan.
- Melihat rekap pengumpulan RT.
- Melihat leaderboard pengumpulan minyak antar-RT (RT 01 s/d RT 07) berupa total liter dan partisipasi per RT tanpa mengakses rincian transaksi pribadi RT lain.
Admin RT tidak perlu dan tidak memiliki kewajiban mengunggah foto bukti penyetoran. Foto bukti setoran berasal dari unggahan warga.

Tidak boleh:
- Mengakses data pengumpulan RT lain tanpa otorisasi.
- Mengelola dana, penerimaan uang dari dinas, pembelian sembako, atau distribusi.
- Mengubah catatan keuangan Super Admin.
### 5.3 Super Admin RW

**Jumlah:** 1 akun dengan akses tingkat RW.

Hak akses: - Melihat data pengumpulan seluruh tujuh RT. - Melihat leaderboard pengumpulan minyak antar-7 RT. - Mengelola

catatan penyerahan minyak kepada dinas. - Mencatat dana yang diterima. -

Mengelola transaksi dana program. - Mencatat pembelian sembako dan bukti

transaksi. - Mengatur komposisi paket sembako standar. - Mencatat distribusi

paket kepada satpam. - Mengelola akun warga dan Admin RT. - Melihat dan

mengekspor laporan.

## 6. Ruang Lingkup Fitur

### 6.1 Termasuk dalam MVP

-   Autentikasi dan akses berbasis peran.

-   Dashboard warga.

-   Informasi titik pengumpulan.

-   Riwayat setoran warga.

-   Total kontribusi dan leaderboard berbasis liter terverifikasi.

-   Dashboard Admin RT.

-   Form pencatatan setoran minyak.

-   Riwayat dan rekap pengumpulan per RT.

-   Dashboard Super Admin RW.

-   Pengelolaan catatan pengumpulan lintas RT.

-   Pencatatan penyerahan minyak ke dinas.

-   Pencatatan dana masuk dan pengeluaran program.

-   Pencatatan pembelian sembako.

-   Definisi paket sembako standar.

-   Pencatatan distribusi paket.

-   Manajemen akun dan laporan dasar.

-   Grafik tren pengumpulan minyak berdasarkan periode harian, mingguan, dan bulanan.

-   Grafik perbandingan volume pengumpulan antar RT.

-   Leaderboard pengumpulan minyak antar-RT (khusus Admin RT dan Super Admin RW).

-   Filter grafik berdasarkan rentang tanggal dan RT.

### 6.2 Di luar lingkup

-   Pengumpulan plastik, kertas, kardus, besi, atau barang lain.

-   Pembayaran atau imbalan uang tunai langsung kepada warga *(rancangan poin apresiasi non-tunai masuk dalam Roadmap Fase 2 pada `FR-17` — eksekusi ditunda)*.

-   Penjemputan minyak dari rumah warga.

-   Pemesanan slot atau jadwal penyerahan.

-   Pembagian uang tunai kepada satpam.

-   Paket sembako dengan komposisi berbeda per penerima.

-   Manajemen stok atau inventaris sembako per item (termasuk perhitungan otomatis sisa stok barang sembako).

-   Marketplace atau penjualan langsung kepada warga.

-   Integrasi pembayaran otomatis, kecuali ditambahkan sebagai kebutuhan

    baru.

-   Integrasi peta atau geolokasi langsung sebelum alamat titik

    pengumpulan tersedia.

## 7. Struktur Navigasi

### 7.1 Warga

-   Beranda

-   Setor Minyak Jelantah (informasi titik pengumpulan dan formulir pengajuan dengan foto bukti)

-   Riwayat Setoran

-   Kontribusi Saya

-   Leaderboard

-   Profil

-   Dana Program

"Setor Minyak Jelantah" menampilkan informasi titik pengumpulan dan panduan penyerahan langsung, serta menyediakan formulir pengajuan setoran dengan unggah foto bukti. Fitur ini bukan formulir pemesanan jadwal.

### 7.2 Admin RT

-   Dashboard RT

-   Konfirmasi Setoran

-   Riwayat Pengumpulan

-   Rekap RT

-   Leaderboard RT

-   Profil

-   Dana Program

### 7.3 Super Admin RW

-   Dashboard RW

-   Pengumpulan

-   Leaderboard RT

-   Penyerahan ke Dinas

-   Dana Program

-   Pembelian Sembako

-   Distribusi Sembako

-   Data Warga & Admin

-   Laporan

## 8. Persyaratan Fungsional

### FR-01 --- Autentikasi dan otorisasi

Seluruh akun pengguna (Warga, Admin RT, dan Super Admin RW) telah terdaftar di dalam database (`public.users`). Pengguna tidak perlu melakukan registrasi akun melalui aplikasi. Proses autentikasi dan otorisasi dilakukan menggunakan **JWT (JSON Web Token)** sesuai ketentuan masing-masing role:

Ketentuan Autentikasi & PIN:

**- Warga & Admin RT**

- Login pertama kali menggunakan **Nomor Rumah / Username** yang telah terdaftar serta **Password awal (Nama Depan Kepala Keluarga**, *case-insensitive*).
- Setelah berhasil login pertama kali, pengguna wajib membuat **PIN 6 digit angka** pribadi (tampilan numpad 6 bulatan ala Bank Jago pada layar HP, kotak input standar pada layar laptop/desktop).
- Login berikutnya cukup menggunakan Nomor Rumah / Username dan PIN 6 digit yang telah dibuat.

**- Super Admin RW**

- Langsung login menggunakan kredensial tetap tanpa melalui tahap pembuatan PIN perdana.
- Token JWT digunakan untuk mengakses seluruh fitur pengelolaan RW.

**Ketentuan Umum:**

- Pengguna login menggunakan identitas akun yang telah terdaftar dan Password awal / PIN.
- Sistem memvalidasi kredensial berdasarkan akun dan role pengguna di database serta menerbitkan JWT.
- Sesi login tetap tersimpan selama pengguna tidak menekan Log Out, dan dibersihkan sepenuhnya saat Log Out.
- Sistem menyediakan fitur untuk mengganti PIN (`PUT /api/auth/change-pin`) dengan *rate limiting*, verifikasi kredensial lama wajib, pencatatan audit log, dan penerbitan `access_token` baru.
- Token pembuatan PIN perdana (`POST /api/auth/setup-pin`) bersifat sekali pakai (*anti-replay* via validasi `active`, `is_first_login`, dan `token_version`), dan seluruh endpoint autentikasi (`check-username`, `login`, `setup-pin`, `change-pin`) dilindungi *rate limiting*.
- Menu, halaman, dan data yang dapat diakses menyesuaikan role.
- Akses langsung ke endpoint yang tidak berwenang harus ditolak oleh backend (`401`/`403`).

### FR-02 --- Informasi titik pengumpulan

-   Warga dapat melihat titik pengumpulan RT yang terkait dengan

    akunnya.

-   Informasi mendukung nama titik, alamat, petunjuk, dan jam

    operasional jika ditetapkan.

-   Karena warga dapat datang kapan saja, tidak ada kalender booking

    atau antrean terjadwal.

-   Alamat sebenarnya harus diisi oleh pengelola; jangan membuat alamat

    fiktif.

### FR-03 --- Pengajuan dan konfirmasi setoran

Setiap pengajuan setoran sekurang-kurangnya memuat:
- ID pengajuan/setoran unik.
- Warga penyetor.
- RT pengumpulan yang mengikuti RT pada akun warga.
- Foto bukti setoran yang diunggah warga.
- Tanggal dan waktu pengajuan yang diisi sistem secara otomatis.
- Informasi volume perkiraan dari warga, bila diperlukan.
- Volume aktual dalam liter yang diisi/dikonfirmasi oleh Admin RT.
- Admin RT yang melakukan konfirmasi.
- Status verifikasi.
- Catatan warga dan/atau catatan Admin RT sesuai kebutuhan.
Alur pengajuan oleh Warga:
1. Warga membuka menu "Setor Minyak Jelantah".
2. Warga melihat informasi titik pengumpulan RT yang terkait dengan akunnya.
3. Warga mengisi informasi setoran yang diminta.
4. Warga mengunggah foto bukti minyak jelantah sebagai bagian dari pengajuan setoran.
5. Warga meninjau lalu mengirim pengajuan.
6. Sistem menyimpan pengajuan dengan status "Menunggu konfirmasi" dan menampilkan bukti serta ringkasan pengajuan kepada warga.
7. Warga membawa minyak secara langsung ke titik pengumpulan RT. Pengajuan di aplikasi tidak menggantikan penyerahan fisik dan tidak membuat jadwal/booking.
Alur konfirmasi oleh Admin RT:
1. Admin RT membuka daftar pengajuan yang menunggu konfirmasi pada RT yang menjadi tanggung jawabnya.
2. Admin RT memilih pengajuan dan memeriksa identitas warga serta foto bukti yang telah diunggah warga.
3. Admin RT memeriksa minyak yang diserahkan secara langsung di titik pengumpulan.
4. Admin RT memasukkan atau mengonfirmasi volume aktual dalam liter. Volume perkiraan yang diisi warga, jika ada, tidak otomatis menjadi volume resmi.
5. Admin RT dapat menyetujui dan memverifikasi setoran, atau menandainya "Perlu diperiksa" disertai alasan/catatan.
6. Sistem mencatat identitas Admin RT dan waktu konfirmasi secara otomatis, lalu memperbarui status dan riwayat setoran warga.
Ketentuan:
- Warga bertanggung jawab mengunggah foto bukti pada saat mengajukan setoran.
- Admin RT hanya memeriksa foto yang diunggah warga dan mengonfirmasi setoran; Admin RT tidak perlu mengunggah foto penyetoran.
- Volume yang dihitung sebagai kontribusi adalah volume aktual yang telah dikonfirmasi dan berstatus terverifikasi.
- Sistem perlu mencegah pengiriman formulir ganda yang tidak disengaja.
- Catatan yang telah diverifikasi tidak boleh diubah tanpa jejak audit.
- Pengajuan yang belum dikonfirmasi tidak boleh menambah total volume terverifikasi, stok minyak, atau leaderboard.
### FR-04 --- Riwayat dan verifikasi
- Warga hanya melihat riwayat dan status pengajuan/setoran miliknya sendiri, termasuk foto bukti yang diunggah.
- Admin RT hanya melihat pengajuan dan catatan setoran pada RT yang ditugaskan.
- Admin RT dapat membuka foto bukti yang diunggah warga untuk keperluan pemeriksaan.
- Admin RT berwenang mengonfirmasi volume aktual dan status setoran sesuai alur FR-03.
- Super Admin dapat melihat semua RT.
- Daftar mendukung pencarian, filter tanggal, filter RT untuk Super Admin, dan filter status.
- Status harus memiliki label teks, bukan hanya warna.
- Sistem menyimpan waktu pengajuan, waktu konfirmasi, dan identitas Admin RT yang melakukan konfirmasi.
- Perubahan status atau koreksi setelah verifikasi harus memiliki alasan dan jejak audit.
Status setoran:
- Menunggu konfirmasi
- Terverifikasi
- Perlu diperiksa
Setoran berstatus "Menunggu konfirmasi" atau "Perlu diperiksa" tidak dihitung sebagai kontribusi terverifikasi dan tidak menambah volume stok resmi.

### FR-05 --- Kontribusi dan leaderboard

-   Total kontribusi adalah penjumlahan volume setoran yang

    terverifikasi.

-   Setoran yang belum terverifikasi tidak dihitung sebagai kontribusi

    final.

-   Warga dapat melihat tren kontribusi per periode.

-   Leaderboard menggunakan total liter terverifikasi, dengan filter

    periode bila diperlukan.

-   Tampilkan hanya informasi warga yang diperbolehkan oleh kebijakan

    privasi.

### FR-06 --- Dashboard Admin RT
- Menampilkan total volume terverifikasi untuk RT terkait.
- Menampilkan jumlah pengajuan setoran yang menunggu konfirmasi.
- Menampilkan jumlah catatan setoran hari ini.
- Menampilkan pengajuan terbaru beserta akses untuk melihat foto bukti yang diunggah warga.
- Menampilkan setoran yang perlu diperiksa.
- Menyediakan aksi utama "Konfirmasi Setoran".
- Admin RT dapat mengonfirmasi volume aktual dan status setoran tanpa mengunggah foto.
- Menyediakan rekap harian atau bulanan.
- Tidak menampilkan fitur dana, pembelian, atau distribusi.
### FR-07 --- Dashboard Super Admin RW

-   Menampilkan total volume terverifikasi seluruh RT.

-   Menampilkan volume yang sudah diserahkan ke dinas.

-   Menampilkan sisa volume tercatat.

-   Menampilkan dana yang benar-benar diterima.

-   Menampilkan pengeluaran pembelian sembako.

-   Menampilkan saldo dana program tercatat.

-   Menampilkan jumlah paket yang telah didistribusikan.

-   Menampilkan perbandingan pengumpulan antar-RT dan tren periode.

-   Menyediakan tautan ke catatan atau transaksi pendukung.

### FR-08 --- Penyerahan minyak ke dinas

Setiap transaksi penyerahan mencakup: - ID transaksi. - Tanggal

penyerahan. - Volume aktual yang diserahkan dalam liter. - Dana yang

benar-benar diterima, bila sudah diterima. - Status penerimaan dana. -

Bukti serah terima atau bukti transaksi. - Catatan.

Volume penyerahan tidak boleh melebihi volume minyak yang tersedia

menurut catatan stok. Jika pencatatan stok belum mendukung validasi

otomatis, sistem harus memberi peringatan dan meminta konfirmasi yang

berwenang.

Penyerahan minyak dan penerimaan dana perlu dapat dicatat secara terpisah jika dana belum diterima pada saat minyak diserahkan.

**Kontrak API Backend & Panduan Integrasi Frontend (`FR-08` — Khusus `SUPER_ADMIN_RW`):**

Seluruh endpoint di bawah mewajibkan header `Authorization: Bearer <access_token>` milik `SUPER_ADMIN_RW` (`WARGA` & `ADMIN_RT` otomatis ditolak backend dengan `403 Forbidden`):

1. **`GET /api/handovers`** — Mengambil ringkasan stok minyak RW & daftar penyerahan:
   - Response: `{ summary: { total_verified_volume_liters, total_handed_over_volume_liters, remaining_recorded_volume_liters }, items: [...] }`.
   - Frontend (`/rw/penyerahan`) memakai `summary` untuk KPI terpisah (Terkumpul vs Diserahkan vs Sisa Stok) dan `items` untuk tabel riwayat.
2. **`POST /api/handovers/upload-proof`** — Unggah foto bukti serah terima / transfer (`multipart/form-data`, field `file`, JPG/PNG/WEBP maks. 2 MB) ke bucket private `bukti-setoran` folder `DINAS/`:
   - Response: `{ proof_file_name, proof_path }`. Simpan `proof_path` untuk dikirim ke `POST /api/handovers` atau `PATCH /confirm-fund`.
3. **`GET /api/handovers/{handover_id}/proof-url`** — Mengambil *Signed URL* sementara (`{ signed_url }`) untuk menampilkan pratinjau foto berita acara/transfer di modal Frontend.
4. **`POST /api/handovers`** — Mencatat penyerahan minyak ke dinas:
   - Body JSON: `{ handover_date: "YYYY-MM-DD", agency_name?: string, volume_liters: number (>0), fund_status: "Belum Diterima" | "Sudah Diterima", fund_received_rp: number (>=0), fund_received_date?: "YYYY-MM-DD", proof_path: string, notes?: string, force_override_stock_warning: boolean }`.
   - **Handling `409 Conflict` di Frontend:** Jika `volume_liters > remaining_recorded_volume_liters` dan `force_override_stock_warning` masih `false`, backend membalas `409`. Frontend harus menampilkan modal konfirmasi peringatan stok kepada Super Admin RW, lalu mengirim ulang request yang sama dengan `force_override_stock_warning: true`.
   - Jika `fund_status === "Sudah Diterima"` (`fund_received_rp > 0`), backend otomatis mencatat `DANA_MASUK` ke `public.dana_program` dan `public.audit_logs`.
5. **`PATCH /api/handovers/{handover_id}/confirm-fund`** — Mencatat dana susulan untuk penyerahan yang sebelumnya berstatus `"Belum Diterima"`:
   - Body JSON: `{ fund_received_rp: number (>0), fund_received_date: "YYYY-MM-DD", proof_path: string, notes?: string }`.
   - Backend memperbarui status menjadi `"Sudah Diterima"`, otomatis mencatat `DANA_MASUK` ke `public.dana_program` + `public.audit_logs`, dan menolak pengajuan ganda dengan `409 Conflict`.

### FR-09 --- Dana program

-   Catat setiap dana masuk yang benar-benar diterima.

-   Catat setiap pengeluaran program dengan tanggal, kategori, nominal,

    deskripsi, dan bukti bila tersedia.

-   Hitung saldo berdasarkan transaksi yang tercatat.

-   Jangan menyebut saldo sebagai keuntungan.

-   Tampilkan riwayat transaksi dan filter periode.

-   Koreksi transaksi harus memiliki alasan dan jejak audit.

Rumus dasar: **Saldo dana tercatat = total dana masuk yang tercatat −

total pengeluaran yang tercatat.**

Saldo ini bukan pengganti rekonsiliasi dengan rekening atau kas nyata.

**Ketentuan akses berdasarkan role:**

**- Warga:** Dapat melihat ringkasan neraca dana program sebagai bentuk transparansi pengelolaan dana.

**- Admin RT:** Dapat melihat ringkasan neraca dana program sebagai bentuk transparansi pengelolaan dana.

**- Super Admin:** Dapat melihat seluruh rincian transaksi, mencatat pemasukan dan pengeluaran dana program serta mengelola data dana program

**Kontrak API Backend & Panduan Integrasi Frontend (`FR-09` — Dana Program):**

Seluruh endpoint wajib menyertakan header `Authorization: Bearer <access_token>`:

1. **`GET /api/finance/summary`** *(Akses: `WARGA`, `ADMIN_RT`, dan `SUPER_ADMIN_RW`)*:
   - Query opsional: `period=YYYY-MM` (misal `2026-12`), atau `start_date=YYYY-MM-DD` & `end_date=YYYY-MM-DD`.
   - Response: `{ total_dana_masuk_rp, total_pengeluaran_rp, saldo_dana_tercatat_rp, income_transactions_count, expense_transactions_count, expense_by_category: [{ category, total_rp, tx_count, percentage }], note }`.
   - Frontend (`/warga/dana`, `/rt/dana`, dan `ProgramFinanceSummaryView.tsx`) **wajib** mengambil data ringkasan neraca dari endpoint ini (bukan menghitung dari data lokal) tanpa menampilkan daftar transaksi individual.
2. **`GET /api/finance/transactions`** *(Khusus `SUPER_ADMIN_RW`; `WARGA` & `ADMIN_RT` ditolak `403 Forbidden`)*:
   - Query opsional: `type=DANA_MASUK|PENGELUARAN`, `category=...`, `period=YYYY-MM`, `start_date`, `end_date`.
   - Response: `{ summary: {...}, items: [...] }`.
   - Frontend (`/rw/dana`) memakai `summary` untuk KPI dan `items` untuk tabel riwayat transaksi terperinci.
3. **`POST /api/finance/upload-proof`** *(Khusus `SUPER_ADMIN_RW`)*:
   - Unggah foto nota/bukti (`multipart/form-data`, field `file`, JPG/PNG/WEBP maks. 2 MB) ke bucket private `bukti-setoran` folder `FINANCE/`. Mengembalikan `{ proof_file_name, proof_path }`.
4. **`GET /api/finance/transactions/{tx_id}/proof-url`** *(Khusus `SUPER_ADMIN_RW`)*:
   - Mengambil *Signed URL* sementara (`{ signed_url }`) untuk menampilkan pratinjau foto bukti transaksi di modal Frontend.
5. **`POST /api/finance/transactions`** *(Khusus `SUPER_ADMIN_RW`)*:
   - Body JSON: `{ transaction_date: "YYYY-MM-DD", type: "DANA_MASUK" | "PENGELUARAN", category: "Penerimaan Dinas Kebersihan" | "Pembelian Sembako" | "Operasional Penunjang" | "Koreksi Tercatat", amount_rp: number (>0), description: string, reference_id?: string, proof_path: string, correction_reason?: string }`.
   - **Validasi Koreksi:** Jika `category === "Koreksi Tercatat"`, Frontend wajib menyediakan input `correction_reason` (min. 3 karakter; backend menolak `400` jika kosong). Backend otomatis mencatat ke `public.audit_logs`.

### FR-10 --- Pembelian sembako

Setiap pembelian dapat berisi beberapa item dan mencatat: - ID

pembelian. - Tanggal pembelian. - Nama pemasok/toko jika diketahui. -

Nama barang. - Kuantitas dan satuan. - Harga satuan. - Total per item. -

Total transaksi. - Nota atau foto bukti. - Catatan.

Setiap pembelian sembako yang dicatat otomatis tercatat sebagai pengeluaran pada Dana Program dan dapat ditelusuri melalui riwayat transaksi serta nota bukti. Aplikasi tidak mengelola pencatatan stok atau inventaris sembako per item.

### FR-11 --- Paket sembako standar

-   Super Admin menetapkan satu komposisi paket standar.

-   Komposisi berlaku sama bagi setiap penerima.

-   Setiap item memiliki kuantitas per paket dan satuan.

-   Estimasi biaya per paket dihitung dari harga pembelian yang tercatat

    jika data cukup tersedia.

-   Perubahan komposisi paket harus memiliki riwayat dan tidak boleh

    mengubah catatan distribusi historis.

### FR-12 --- Distribusi sembako

Setiap distribusi mencatat: - ID distribusi. - Tanggal. - Lokasi. -

Jumlah paket. - Penerima atau daftar penerima sesuai kebijakan

pencatatan. - Bukti foto/dokumen bila tersedia. - Catatan.

Ketentuan: - Jumlah paket yang didistribusikan harus lebih dari 0 dan menggunakan komposisi paket standar yang aktif saat distribusi dicatat. - Sistem menyimpan snapshot komposisi paket standar pada setiap catatan distribusi. - Sistem menampilkan total paket yang telah didistribusikan beserta riwayat penyaluran kepada satpam. - Data historis distribusi harus tetap dapat ditelusuri tanpa validasi atau pengurangan stok inventaris per item.

#### Kontrak API Backend & Panduan Integrasi Frontend (`FR-10` s/d `FR-12`)

Seluruh endpoint di bawah ini sudah diimplementasikan pada backend (`backend/routers/grocery_router.py`) dan **hanya dapat diakses oleh role `SUPER_ADMIN_RW`** (`403 Forbidden` untuk `WARGA` & `ADMIN_RT`):

1. **Upload Bukti Nota Pembelian / Foto Distribusi (`POST /api/groceries/upload-proof`)**
   - `multipart/form-data` dengan field `file` (JPEG/PNG/WEBP, maks. 2 MB; tersimpan di folder `SEMBAKO/` pada bucket `bukti-setoran`).
   - Response `200`: `{ "proof_file_name": "...", "proof_path": "SEMBAKO/YYYY/MM/USR<id>_<timestamp>_<hex>.<ext>" }`.
2. **Daftar Pembelian & Ringkasan Harga (`GET /api/groceries/purchases`)**
   - Response `200`: `{ "summary": { "total_transactions", "total_spent_rp", "latest_unit_prices": [{ "item_name", "unit", "unit_price_rp", "purchase_date" }] }, "purchases": [...] }`.
   - Frontend dapat memanfaatkan `summary.latest_unit_prices` untuk menghitung estimasi biaya per paket standar di UI (`FR-11`).
3. **Catat Pembelian Sembako (`POST /api/groceries/purchases` -> `201`)**
   - Body JSON: `{ "purchase_date": "YYYY-MM-DD", "supplier_name": "...", "items": [{ "item_name", "quantity" (<= 100000), "unit", "unit_price_rp" (<= 1000000000) }], "received_confirmed": true, "proof_path": "...", "notes": "..." }`.
   - Backend menghitung ulang `total_price_rp` per item & `total_transaction_rp`, menyimpan ke `public.pembelian_sembako`, **otomatis menambahkan transaksi `PENGELUARAN` (`id: "FIN-..."`, `category: "Pembelian Sembako"`, `reference_id: <purchase_id>`) ke `public.dana_program`** (pengeluaran langsung tercatat saat transaksi dibayar; `received_confirmed` menandai status penerimaan fisik barang), dan mencatat ke `public.audit_logs`.
4. **Signed URL Bukti Pembelian (`GET /api/groceries/purchases/{purchase_id}/proof-url`)**
   - Response `200`: `{ "signed_url": "...", "expires_in": 3600 }` (atau `{ "signed_url": null, "proof_file_name": "..." }` bila bukti berupa nama berkas teks non-storage). Path bukti pada `POST /purchases` & `POST /distributions` divalidasi ketat harus berformat folder `SEMBAKO/YYYY/MM/USR...` atau nama berkas polos aman tanpa `/` maupun `..`.
5. **Daftar Distribusi & Ringkasan Penyaluran (`GET /api/groceries/distributions`)**
   - Response `200`: `{ "summary": { "total_sessions", "total_packages_distributed", "total_recipients" }, "distributions": [...] }`.
6. **Catat Distribusi Sembako (`POST /api/groceries/distributions` -> `201`)**
   - Body JSON: `{ "distribution_date": "YYYY-MM-DD", "location": "...", "package_count": <int > 0>, "recipient_count": <opsional, default = package_count>, "recipient_note": "...", "composition_snapshot": [{ "item_name", "quantity_per_package", "unit" }], "proof_path": "...", "notes": "..." }`.
   - Backend menyimpan *immutable* `composition_snapshot` pada `public.distribusi_sembako` **tanpa validasi atau pengurangan stok inventaris per item** (sesuai Bab 9.3), dan mencatat ke `public.audit_logs`.
7. **Signed URL Bukti Distribusi (`GET /api/groceries/distributions/{distribution_id}/proof-url`)**
   - Response `200`: `{ "signed_url": "...", "expires_in": 3600 }`.
- **Catatan Integrasi Frontend (`frontend/src/app/rw/pembelian/page.tsx` & `frontend/src/app/rw/distribusi/page.tsx`):** Ganti mock data/state lokal menjadi panggilan API di atas menggunakan `API_BASE_URL` & header `Authorization: Bearer <token>`. Alur form tambah: panggil `POST /api/groceries/upload-proof` terlebih dahulu untuk mendapatkan `proof_path`, lalu kirim payload JSON ke `POST /api/groceries/purchases` atau `POST /api/groceries/distributions`. Untuk menampilkan estimasi biaya paket standar (`FR-11`), cocokkan item komposisi aktif dengan `summary.latest_unit_prices` dari `GET /api/groceries/purchases`.

### FR-13 --- Manajemen pengguna

-   Super Admin dapat mengelola akun warga dan tujuh Admin RT.

-   Setiap Admin RT memiliki penugasan RT yang jelas.

-   Perubahan penugasan atau status akun dicatat dalam audit log.

-   Warga dikaitkan dengan RT untuk menentukan titik pengumpulan

    default.

#### Kontrak API Backend & Panduan Integrasi Frontend (`FR-13` & Profil Mandiri)

Seluruh endpoint manajemen pengguna dan profil mandiri berada di `backend/routers/user_router.py` (ditambah `PUT /api/auth/change-pin` di `auth_router.py`):

1. **Daftar Akun (`GET /api/users`)**
   - `SUPER_ADMIN_RW` melihat seluruh akun; `ADMIN_RT` hanya melihat akun di RT tugasnya; `WARGA` ditolak (`403`).
   - Setiap objek `UserPublicResponse` menyertakan `id`, `username`, `nama_lengkap`, `role`, `rt`, `no_hp`, `is_first_login`, `privacy_show_name` (`boolean`), `total_liter`, dan `active`. Field legacy `saldo_rupiah` telah dihapus sepenuhnya dari response backend sesuai Aturan Bisnis #2 *(tim frontend dapat menghapus deklarasi `saldo_rupiah` yang tidak terpakai pada `DbUserPublic` di `frontend/src/app/login/page.tsx`)*.
2. **Tambah Akun Baru (`POST /api/users` -> `201`)** *(Khusus `SUPER_ADMIN_RW`)*
   - Body JSON: `{ "username", "password", "nama_lengkap", "role": "WARGA" | "ADMIN_RT", "rt": "RT 01".."RT 07", "no_hp" }`.
   - Otomatis membuat akun dengan `is_first_login: true`, `pin: null`, dan mencatat `CREATE_USER` ke `public.audit_logs`.
3. **Edit / Nonaktifkan / Reset Akun (`PATCH /api/users/{user_id}` -> `200`)** *(Khusus `SUPER_ADMIN_RW`)*
   - Body JSON: `{ "nama_lengkap"?, "role"?, "rt"?, "no_hp"?, "active"?, "reset_first_login"?, "initial_password"?, "reason": "<min 3 karakter, WAJIB>" }`.
   - Ketentuan keamanan:
     - Akun `SUPER_ADMIN_RW` dilindungi agar tidak bisa dinonaktifkan/diubah role-nya melalui endpoint ini (`400`).
     - Jika `initial_password` (Nama Depan KK baru) dikirim, **wajib disertai `reset_first_login: true`** (`400` jika tidak), sehingga akun di-hash ulang dengan `bcrypt` dan diwajibkan aktivasi PIN perdana lagi.
     - Jika `active` diubah menjadi `false`, atau `role`/`rt` berubah, atau `reset_first_login: true` (lupa PIN), backend otomatis menaikkan `token_version` sehingga sesi JWT lama pengguna langsung hangus (`401`).
     - Wajib alasan (`reason`) yang tercatat ke `public.audit_logs` (`UPDATE_USER_ACCOUNT`, `DEACTIVATE_USER`, `REACTIVATE_USER`, atau `RESET_USER_PIN`).
4. **Pembaruan Profil Mandiri (`PATCH /api/users/me/profile` -> `200`)** *(Semua Role: `WARGA`, `ADMIN_RT`, `SUPER_ADMIN_RW`)*
   - Body JSON: `{ "nama_lengkap"?, "no_hp"?, "privacy_show_name"? }` (minimal 1 kolom diisi).
   - Ketentuan keamanan: pengguna hanya dapat memperbarui informasi pribadi/privasi dirinya sendiri dan tidak dapat mengubah `role`, `rt`, `active`, atau `total_liter`. Tercatat ke `public.audit_logs` (`UPDATE_OWN_PROFILE`).
5. **Ganti PIN Mandiri (`PUT /api/auth/change-pin` -> `200`)** *(Semua Role)*
   - Body JSON: `{ "current_pin", "new_pin" }` (6 digit angka).
   - Response `200`: `{ "ok": true, "message": "...", "access_token": "<jwt_baru>", "token_type": "bearer" }`.
   - Karena `token_version` otomatis bertambah (menghanguskan sesi lama di perangkat lain dengan `401`), **frontend wajib mengganti token tersimpan dengan `access_token` baru dari response ini** agar sesi pengguna pada perangkat aktif tetap berjalan mulus tanpa terlempar ke halaman login.
- **Catatan Integrasi Frontend (`frontend/src/app/rw/pengguna/page.tsx`, `frontend/src/app/warga/profil/page.tsx`, `frontend/src/app/rt/profil/page.tsx`):**
  - Gunakan `API_BASE_URL` dan header `Authorization: Bearer <token>` untuk menghubungkan daftar/tambah/edit/toggle-aktif akun di `/rw/pengguna` (`GET/POST /api/users`, `PATCH /api/users/{id}` — tampilkan prompt alasan sebelum submit toggle aktif atau ubah RT/role).
  - Pada `/warga/profil` dan `/rt/profil`, hubungkan form profil ke `PATCH /api/users/me/profile` dan form ganti PIN ke `PUT /api/auth/change-pin`.
  - Khusus tab/form *Alamat Titik Pengumpulan RT* (`collectionPoints`), karena belum ada tabel khusus di `Bab 9.4` (daftar 7 tabel inti), datanya masih bersifat lokal/statis hingga struktur penyimpanan titik RT dikonfirmasi tim (Bab 14).

### FR-14 --- Laporan

Sediakan laporan terpisah untuk: - Pengumpulan per RT dan periode. -

Penyerahan minyak ke dinas. - Dana masuk dan pengeluaran program. -

Pembelian sembako. - Distribusi paket.

Laporan harus memiliki filter dan dapat diekspor bila fitur ekspor

diimplementasikan.

#### Kontrak API Backend & Panduan Integrasi Frontend (`FR-07` & `FR-14`)

Seluruh endpoint di bawah ini berada di `backend/routers/report_router.py` dan **hanya dapat diakses oleh role `SUPER_ADMIN_RW`** (`WARGA` & `ADMIN_RT` ditolak `403 Forbidden`):

1. **Ringkasan Dashboard & Laporan RW (`GET /api/reports/overview` -> `200`)**
   - Mengembalikan agregasi KPI lengkap untuk Dashboard RW (`frontend/src/app/rw/page.tsx`) tanpa mencampur stok minyak dan dana program:
     - `oil_balance`: `{ total_verified_volume_liters, total_handed_over_volume_liters, remaining_recorded_volume_liters, verified_deposits_count, pending_deposits_count }`.
     - `finance_balance`: `{ total_dana_masuk_rp, total_pengeluaran_rp, total_grocery_expense_rp, saldo_dana_tercatat_rp }`.
     - `grocery_summary`: `{ total_purchase_transactions, total_spent_rp, total_distribution_sessions, total_packages_distributed, total_recipients }`.
     - `rt_collection_breakdown`: daftar 7 RT (`RT 01`..`RT 07`) berisi `{ rt, verified_volume_liters, verified_deposits_count, pending_deposits_count, active_residents_count, percentage_of_rw_volume }`.
2. **Jejak Audit Permanen (`GET /api/reports/audit-logs` -> `200`)**
   - Query opsional: `action`, `target_table`, `actor_role` (`WARGA`|`ADMIN_RT`|`SUPER_ADMIN_RW`), `start_date` (`YYYY-MM-DD`, WIB `+07:00`), `end_date` (`YYYY-MM-DD`, WIB `+07:00`), `limit` (default `100`, maks `500`), `offset` (default `0`).
   - Response: `{ total_count, total_returned, limit, offset, items: [{ id, created_at, actor_id, actor_name, actor_username, actor_role, action, target_table, target_id, reason, ip_address }] }`. Gunakan `total_count` untuk menampilkan total halaman pagination di UI.
- **Catatan Integrasi Frontend (`frontend/src/app/rw/page.tsx`, `frontend/src/app/rw/laporan/page.tsx`, & tab Audit di `frontend/src/app/rw/pengguna/page.tsx`):**
  - **Dashboard RW (`/rw`):** Panggil `GET /api/reports/overview` untuk mengisi 3 blok KPI (`StatCard`), dan gunakan `GET /api/deposits` untuk komponen `OilTrendChart` / `RTComparisonChart`.
  - **Tab Audit Log (`/rw/pengguna` tab `AUDIT` & `/rw/laporan`):** Panggil `GET /api/reports/audit-logs` dengan filter yang tersedia; tampilkan `actor_name`, `actor_role`, `action`, `target_table`, `reason`, dan `created_at`.
  - **5 Tab Laporan Terpisah (`/rw/laporan` + Ekspor CSV):** Hubungkan masing-masing tab langsung ke endpoint sumber nyata backend (`API_BASE_URL` + Bearer JWT):
    1. *Pengumpulan per RT:* `GET /api/deposits` (mendukung filter `?rt=RT 01` & `?status=Terverifikasi|Menunggu konfirmasi|Perlu diperiksa`).
    2. *Penyerahan ke Dinas:* `GET /api/handovers` (`items`).
    3. *Dana Masuk & Pengeluaran:* `GET /api/finance/transactions` (mendukung `?type=...`, `?category=...`, `?period=YYYY-MM`, `?start_date=...`, `?end_date=...`).
    4. *Pembelian Sembako:* `GET /api/groceries/purchases` (`purchases`).
    5. *Distribusi Paket:* `GET /api/groceries/distributions` (`distributions`).
  - Fungsi `downloadCsv(...)` di frontend tetap dapat mengekspor baris hasil fetch API di atas ke file `.csv`.

### FR-15 --- Grafik Tren Pengumpulan Minyak Jelantah

Sistem harus menyediakan grafik visual untuk memantau perkembangan pengumpulan minyak jelantah.

Ketentuan:

-   Grafik menampilkan volume minyak jelantah dalam satuan liter (L).

-   Data grafik menggunakan catatan setoran yang telah terverifikasi.

-   Super Admin dapat melihat tren pengumpulan seluruh RW maupun membandingkan masing-masing dari tujuh RT.

-   Admin RT hanya dapat melihat tren pengumpulan RT yang menjadi tanggung jawabnya.

-   Warga dapat melihat tren kontribusi miliknya sendiri.

-   Grafik harus dapat menyesuaikan data berdasarkan rentang tanggal yang dipilih.

-   Tampilkan kondisi ketika belum ada data yang tersedia.

-   Gunakan line chart untuk menampilkan trend pengumpulan minyak jelantah.

### FR-16 --- Leaderboard Pengumpulan Minyak antar-RT

Sistem menyediakan papan peringkat pengumpulan minyak jelantah untuk memantau kontribusi masing-masing dari tujuh RT (`RT 01` s/d `RT 07`).

Ketentuan:

- Menampilkan peringkat 7 RT (`#1` s/d `#7`) diurutkan dari total volume (Liter) tertinggi ke terendah.
- Total liter per RT dihitung dari penjumlahan `total_liter` akun warga aktif pada tabel `public.users`.
- Informasi yang ditampilkan per RT meliputi peringkat, nama RT, total volume (Liter), jumlah warga yang berpartisipasi dibanding total akun warga terdaftar, persentase kontribusi terhadap total RW, serta penanda `"RT Anda"` bagi Admin RT.
- **Pembatasan akses:** Fitur ini hanya dapat diakses oleh **Admin RT** dan **Super Admin RW**. Endpoint backend (`GET /api/leaderboard/rt`) wajib memvalidasi JWT dan menolak peran **Warga** (`403 Forbidden`).

### FR-17 --- Sistem Poin Apresiasi Warga & Alokasi Dana Berkelanjutan *(Roadmap Fase 2 — Eksekusi Ditunda)*

> **Status Implementasi:** **Rancangan / Ditunda (*Delayed*).** Fitur ini belum dieksekusi pada database maupun kode backend/frontend Fase 1 (database tetap pada 7 tabel inti Bab 9.4 sampai tim menyetujui dimulainya Fase 2).

#### 1. Skema Alokasi Dana Masuk (Harga Acuan: `Rp 8.000 / Liter`)

Untuk memastikan program sosial tetap dominan, warga mendapat apresiasi terukur, dan biaya operasional/server *production* tertutup secara mandiri tanpa membebani kas RW, setiap penerimaan dana dari Dinas Kebersihan (`DANA_MASUK` berstatus `Sudah Diterima`) dialokasikan ke 3 pos terpisah:

| Pos Alokasi | Persentase | Nilai per Liter (`Rp 8.000`) | Keterangan & Aturan |
| :--- | :---: | :---: | :--- |
| **Pos Sedekah Sembako Satpam** | **65%** | Rp 5.200 | Prioritas utama untuk pembelian & distribusi paket sembako seragam satpam. |
| **Pos Pool Poin Warga** | **30%** | Rp 2.400 | Dana cadangan khusus untuk penukaran poin apresiasi non-tunai warga. |
| **Pos Operasional & Infrastruktur IT** | **Maks. 5%** | Rp 400 | Bersifat *fixed cap* (sesuai biaya aktual domain, hosting, & perlengkapan titik RT). **100% surplus akhir periode otomatis dikembalikan ke Pos Sedekah.** |

#### 2. Analisis Titik Impas (*Break-Even Point*) Biaya IT dari Pos 5% (`Rp 400 / Liter`)

| Level Infrastruktur Production | Estimasi Biaya / Bulan | Volume Minimal (BEP) | Rata-rata per RT (7 RT) |
| :--- | :---: | :---: | :---: |
| **Mode Hemat** *(Vercel Free + Supabase Free + Domain)* | Rp 20.000 | **50 Liter / bulan** | ~7,2 L / RT |
| **Mode Hemat + Cadangan Perlengkapan RT** | Rp 50.000 | **125 Liter / bulan** | ~18 L / RT |
| **Mode Stabil 24/7** *(Supabase Pro + Vercel Free + Domain)* | Rp 420.000 | **1.050 Liter / bulan** | 150 L / RT *(~3–4 RW)* |
| **Mode Full Pro / Multi-RW** *(Supabase Pro + Vercel Pro + Domain)* | Rp 740.000 | **1.850 Liter / bulan** | ~265 L / RT *(~6 RW)* |

#### 3. Aturan Perolehan, Penukaran & Anti-Defisit Poin
- **Sumber Poin:** Poin hanya bertambah ketika setoran warga dikonfirmasi berstatus **`Terverifikasi`** oleh Admin RT/RW (bukan saat `Menunggu konfirmasi` atau `Perlu diperiksa`). Koreksi audit volume otomatis menyesuaikan selisih poin secara atomik.
- **Formula Konversi Standar:** **`1 Liter terverifikasi = 240 Poin`** (setara nilai acuan **`1 Poin = Rp 10`**, mengikuti porsi 30% = Rp 2.400/L). Apabila harga beli Dinas berubah, nilai tukar katalog per periode disesuaikan terhadap saldo aktual **Pos Pool Poin Warga** agar kas RW tidak pernah defisit.
- **Syarat Ketersediaan Dana (*Anti-Defisit*):** Penukaran poin hanya dapat diproses apabila saldo **Pos Pool Poin Warga** dari dana Dinas yang benar-benar sudah diterima (`Sudah Diterima`) mencukupi.
- **Bentuk Penukaran Non-Tunai:** Untuk menghindari biaya administrasi transfer mikro dan menjaga semangat sosial, penukaran poin diarahkan ke:
  1. **Katalog Kebutuhan Dapur** *(misal 1.200 Poin / 5 L setara Rp 12.000, atau 2.400 Poin / 10 L setara Rp 24.000 untuk minyak goreng kemasan baru / gula / sembako)*.
  2. **Potongan Iuran RT** *(iuran kebersihan / keamanan RT)*.
  3. **Fitur "Sedekahkan Poin Saya":** Warga dapat secara sukarela mengalihkan sebagian/seluruh poinnya kembali ke **Pos Sedekah Sembako Satpam**.
- **Verifikasi & Audit:** Seluruh transaksi penambahan (`EARN`), penukaran (`REDEEM`), pengalihan sedekah (`DONATE_BACK`), dan koreksi poin wajib tercatat permanen di `public.audit_logs`.

#### 4. Rancangan Skema Database Tambahan *(Belum Diterapkan — Menunggu Eksekusi Fase 2)*
Apabila Fase 2 disetujui untuk dieksekusi, penambahan yang direncanakan tanpa merusak 7 tabel inti adalah:
1. **`public.riwayat_poin` (*append-only ledger*):** `id`, `user_id` (FK `users.id`), `deposit_id` (FK opsional `setoran.id`), `redemption_id` (FK opsional `penukaran_poin.id`), `type` (`EARN` | `REDEEM` | `DONATE_BACK` | `ADJUSTMENT`), `points_delta` (`integer`), `balance_after` (`integer`), `notes`, `created_by_id`, `created_at`. *(Opsional kolom ringkasan `total_points` pada `public.users` yang disinkronkan secara atomik via RPC).*
2. **`public.penukaran_poin`:** `id`, `user_id`, `rt`, `points_used` (`> 0`), `reward_type` (`BARANG` | `POTONGAN_IURAN` | `SEDEKAH_KEMBALI`), `reward_description`, `estimated_value_rp`, `status` (`Diajukan` | `Disetujui` | `Selesai` | `Ditolak`), `processed_by_id`, `proof_path`, `notes`, `created_at`, `processed_at`.
3. **Alokasi pada `public.dana_program`:** Menambahkan metadata `pool_allocation` (`jsonb`) pada entri `DANA_MASUK` untuk mencatat pembagian otomatis `sedekah_rp` (65%), `poin_warga_rp` (30%), dan `operasional_it_rp` (5%) beserta catatan pengalihan surplus operasional ke sedekah.

#### 5. Rancangan Kontrak API Backend *(Fase 2 — Belum Diimplementasikan)*
- `GET /api/points/me` *(Khusus `WARGA`)* — Melihat saldo poin aktif, estimasi nilai tukar, dan riwayat mutasi `EARN`/`REDEEM`/`DONATE_BACK`.
- `POST /api/points/redeem` *(Khusus `WARGA`)* — Mengajukan penukaran poin (validasi saldo poin cukup & status akun aktif).
- `POST /api/points/donate-back` *(Khusus `WARGA`)* — Menyedekahkan poin kembali ke Pos Sedekah Sembako Satpam.
- `GET /api/points/redemptions` & `PATCH /api/points/redemptions/{id}` *(`ADMIN_RT` khusus RT-nya & `SUPER_ADMIN_RW`)* — Meninjau, menyetujui/menyelesaikan, atau menolak pengajuan penukaran poin dengan bukti serah terima & catatan audit log.

## 9. Persyaratan Data dan Perhitungan

### 9.1 Volume minyak

-   Semua volume disimpan dengan satuan liter.

-   Gunakan presisi desimal yang memadai untuk hasil pengukuran.

-   Jangan menjumlahkan volume yang sama berulang kali karena muncul di

    beberapa status atau laporan.

-   Tetapkan definisi yang konsisten untuk total volume terverifikasi,

    volume diserahkan, dan sisa volume tercatat.

Rumus operasional dasar: **Sisa volume tercatat = volume minyak masuk

yang diakui sebagai stok − volume yang tercatat keluar melalui

penyerahan atau penyesuaian yang sah.**

Implementasi harus menentukan bagaimana koreksi, tumpahan, selisih

pengukuran, dan penyesuaian stok dicatat. Jangan menganggap semua

perbedaan sebagai penjualan.

### 9.2 Dana program

-   Semua nilai uang menggunakan Rupiah (Rp).

-   Dana masuk hanya dihitung jika penerimaan benar-benar tercatat.

-   Pengeluaran harus merujuk pada transaksi pembelian atau pengeluaran

    program.

-   Hindari menghitung transaksi yang sama dua kali.

-   Dana yang belum diterima tidak boleh dihitung sebagai dana masuk.

-   *(Roadmap Fase 2 — `FR-17`, ditunda):* Setiap `DANA_MASUK` terverifikasi dialokasikan ke 3 pos terpisah: **65% Sedekah Sembako**, **30% Pool Poin Warga**, dan **Maks. 5% Operasional & IT** (*fixed cap*, surplus dikembalikan ke Pos Sedekah).

### 9.3 Paket sembako standar dan distribusi

-   Aplikasi tidak mengelola pencatatan stok atau inventaris sembako per item.

-   Setiap paket sembako mengikuti satu komposisi standar yang ditetapkan Super Admin RW agar seragam bagi setiap satpam penerima.

-   Setiap catatan distribusi menyimpan snapshot komposisi paket standar pada saat penyaluran sehingga riwayat historis tidak berubah ketika komposisi diperbarui.

-   Sistem perlu menangani pembatalan atau koreksi catatan pembelian dan distribusi dengan jejak audit.

### 9.4 Skema Database & Penyimpanan (Supabase)

Aplikasi menggunakan **7 tabel inti PostgreSQL** dan **1 bucket Supabase Storage** dengan kebijakan keamanan yang mengacu pada `DataSecurity.md`:

1. **`public.users`:** Data akun Warga, 7 Admin RT, dan 1 Super Admin RW (`id`, `username`, `password` & `pin` 100% ter-hash `bcrypt` tanpa plaintext, `is_first_login`, `nama_lengkap`, `role`, `rt`, `no_hp`, `total_liter`, `privacy_show_name`, `failed_login_attempts`, `locked_until`, `token_version`, `active`, `created_at`, `updated_at`). Tidak menyimpan saldo uang warga (`saldo_rupiah`) sesuai Aturan Bisnis #2.
2. **`public.setoran`:** Pengajuan setoran warga (`estimated_volume_liters`, `proof_file_name`, `proof_path`, `status`) serta hasil konfirmasi volume aktual oleh Admin RT (`volume_liters`, `confirmed_by_id`, `confirmed_at`).
3. **`public.penyerahan_dinas`:** Catatan serah terima minyak ke Dinas Kebersihan Kota Bekasi, memisahkan stok minyak masuk vs diserahkan, dan mencatat status dana terpisah (`Belum Diterima` / `Sudah Diterima`).
4. **`public.dana_program`:** Catatan arus `DANA_MASUK` dan `PENGELUARAN` program RW.
5. **`public.pembelian_sembako`:** Catatan pembelian sembako dengan rincian item tersimpan pada kolom `items` (`jsonb`).
6. **`public.distribusi_sembako`:** Catatan penyaluran paket sembako seragam kepada satpam beserta *snapshot* komposisi standar (`composition_snapshot` `jsonb`).
7. **`public.audit_logs`:** Jejak audit aktivitas penting dan keamanan (pembuatan/perubahan PIN, login gagal, manajemen akun, dan koreksi transaksi).
8. **Supabase Storage (`bukti-setoran`):** Bucket **Private** (maks. 2 MB/file, hanya JPG/PNG/WEBP) untuk menyimpan foto bukti; database hanya menyimpan path-nya (`proof_path`).
9. **Keamanan & RLS:** Seluruh tabel mengaktifkan Row-Level Security (RLS) dengan menolak akses langsung publik (`anon`); seluruh komunikasi data melalui FastAPI Backend menggunakan validasi JWT dan `service_role` key.

## 10. Persyaratan UI/UX

### 10.1 Identitas visual

-   Forest Green: `#244D38`

-   Natural Cream: `#F5F0E4`

-   Sage Green: `#DCE9D9`

-   White: `#FFFFFF`

-   Main text: `#24352B`

-   Secondary text: `#68766B`

-   Border: `#E3E8DF`

Gaya visual: - Natural, ramah, bersih, dan terpercaya. - Kartu membulat

sekitar 12--16 px. - Bayangan lembut dan batas tipis. - Tipografi Inter

atau Plus Jakarta Sans. - Ikon sederhana yang konsisten. - Status

ditampilkan dengan warna dan teks. - Gunakan grafik hanya bila mendukung

pemahaman.

### 10.2 Pola layout per role

**Warga:** mobile-first dengan navigasi bawah dan aksi utama yang mudah

ditemukan dan grafik tren kontribusi pribadi berdasarkan periode waktu.\

**Admin RT:** mobile-friendly, input cepat, tombol besar, dan sedikit

pengetikan dan grafik tren pengumpulan minyak di RT masing-masing.\

**Super Admin:** desktop-first dengan sidebar, KPI, filter, tabel,

grafik, dan detail transaksi dan grafik tren pengumpulan seluruh RW dan grafik perbandingan tujuh RT.

### 10.3 Kondisi antarmuka

Setiap halaman relevan harus memiliki: - Loading state. - Empty state. -

Error state. - Validasi formulir. - Konfirmasi tindakan penting. -

Feedback sukses atau gagal. - Tampilan data contoh yang jelas diberi

label jika digunakan untuk prototipe.

### 10.4 Responsive dan Full-Screen Layout

-   Aplikasi harus menggunakan pendekatan responsive design agar dapat menyesuaikan ukuran layar desktop, laptop, tablet, dan smartphone.

-   Layout aplikasi harus memanfaatkan seluruh area layar yang tersedia (full-width dan full-height), bukan menggunakan container sempit yang menyisakan margin kosong berlebihan.

-   Pada desktop, dashboard harus memanfaatkan lebar layar secara optimal agar tabel, grafik, kartu informasi, dan navigasi dapat ditampilkan dengan proporsional.

-   Pada tablet dan smartphone, seluruh komponen harus menyesuaikan ukuran layar tanpa menyebabkan konten terpotong atau horizontal scrolling yang tidak diperlukan.

-   Sidebar pada desktop dapat berubah menjadi navigasi drawer atau menu mobile pada layar yang lebih kecil.

-   Tinggi konten harus menyesuaikan viewport perangkat, dengan scrolling pada area konten apabila diperlukan.

-   Ukuran teks, tombol, kartu, tabel, grafik, dan elemen navigasi harus tetap nyaman digunakan pada setiap ukuran layar.

-   Tidak boleh terdapat elemen yang keluar dari batas layar atau saling bertumpuk akibat perubahan ukuran viewport.

## 11. Persyaratan Nonfungsional

-   **Keamanan:** autentikasi, otorisasi berbasis peran, validasi

    server, dan pembatasan data per RT.

-   **Privasi:** warga tidak boleh melihat data pribadi warga lain yang

    tidak diperlukan.

-   **Auditabilitas:** simpan pelaku, waktu, dan alasan perubahan untuk

    catatan penting.

-   **Responsivitas:** halaman berfungsi pada ponsel, tablet, dan

    desktop.

-   **Aksesibilitas:** kontras memadai, label formulir jelas, dan

    kontrol dapat digunakan dengan sentuhan.

-   **Keandalan data:** hindari duplikasi transaksi dan pastikan

    perhitungan konsisten.

-   **Keterpakaian:** alur pencatatan setoran harus sederhana bagi

    relawan.

-   **Bahasa:** gunakan Bahasa Indonesia untuk label dan pesan

    antarmuka.

## 12. Kebutuhan Desain Google Stitch

Desain harus berupa aplikasi yang memiliki halaman-halaman terhubung,

bukan hanya landing page atau poster presentasi.

Urutan desain yang disarankan: 1. Bangun design system dan komponen

dasar. 2. Bangun navigasi untuk Warga, Admin RT, dan Super Admin. 3.

Rancang Dashboard Warga. 4. Rancang informasi titik pengumpulan,

riwayat, kontribusi, leaderboard, dan profil. 5. Rancang Dashboard Admin

RT dan form pencatatan setoran. 6. Rancang riwayat dan rekap RT. 7.

Rancang Dashboard Super Admin RW. 8. Rancang pengumpulan, penyerahan ke

dinas, dana program, pembelian, paket standar, dan distribusi sembako.

9. Rancang manajemen pengguna dan laporan. 10. Periksa konsistensi

visual, alur navigasi, responsivitas, dan kesesuaian dengan aturan

bisnis.

### Daftar halaman wajib

-   Resident Dashboard

-   Collection Point Information

-   Resident Donation History

-   Resident Contribution

-   Leaderboard

-   Resident Profile

-   RT Admin Dashboard

-   Record Donation Form

-   RT Collection History

-   RT Report

-   RW Super Admin Dashboard

-   Collection Management

-   Agency Handover Records

-   Program Finance

-   Grocery Purchase Management

-   Standard Grocery Package

-   Grocery Distribution

-   Residents and Admin Management

-   Reports

## 13. Acceptance Criteria

Produk atau prototipe dianggap sesuai dengan PRD apabila:

-   [x] Hanya minyak jelantah yang menjadi kategori pengumpulan.

-   [x] Tidak ada pembayaran uang kepada warga atas minyak yang

    disedekahkan.

-   [x] Warga diarahkan ke titik pengumpulan RT dan tidak diminta

    memesan jadwal.

-   [x] Tujuh Admin RT dapat dibedakan penugasannya.

-   [x] Admin RT hanya memiliki akses ke data RT masing-masing.

-   [x] Admin dapat mencatat dan mengonfirmasi volume aktual dalam liter (terhubung ke `public.setoran` dan sinkron otomatis ke `users.total_liter`).

-   [x] Super Admin dapat melihat data seluruh tujuh RT.

-   [ ] Volume terkumpul dan volume yang diserahkan ditampilkan terpisah *(UI sudah terpisah & Backend API `/api/handovers` beserta `public.penyerahan_dinas` + sinkronisasi otomatis ke `public.dana_program` sudah selesai dan terverifikasi; tinggal disambungkan di halaman Frontend `/rw/penyerahan`)*.

-   [ ] Dana masuk, pengeluaran, dan saldo dana tercatat ditampilkan terpisah *(UI sudah terpisah & Backend API `/api/finance/*` beserta `public.dana_program` sudah selesai dan terverifikasi; tinggal disambungkan di halaman Frontend `/rw/dana`, `/rt/dana`, dan `/warga/dana`)*.

-   [ ] Pembelian sembako menyimpan detail item dan bukti transaksi *(UI, tabel `public.pembelian_sembako`, & API backend `/api/groceries/purchases` siap, tinggal integrasi frontend)*.

-   [ ] Paket sembako memiliki satu komposisi standar *(UI & endpoint estimasi harga `latest_unit_prices` pada `/api/groceries/purchases` siap, tinggal integrasi frontend)*.

-   [ ] Setiap catatan distribusi menyimpan jumlah paket, komposisi paket standar saat disalurkan, dan bukti pendukung (tanpa fitur stok inventaris sembako) *(UI, tabel `public.distribusi_sembako`, & API backend `/api/groceries/distributions` siap, tinggal integrasi frontend)*.

-   [x] Warga dapat melihat total kontribusi dari setoran terverifikasi (serta mengunggah foto bukti setoran ke bucket private Supabase Storage `bukti-setoran`).

-   [x] Data contoh tidak disajikan sebagai statistik nyata (setoran aktif 100% dibaca dari `public.setoran`).

-   [x] Navigasi dan gaya visual konsisten di seluruh halaman.

-   [x] Desain responsif dan sesuai kebutuhan tiap role.

-   [x] Aksi penting dan perubahan data setoran/autentikasi memiliki konfirmasi dan jejak audit permanen di `public.audit_logs`.

-   [x] Dashboard menyediakan grafik tren pengumpulan minyak jelantah.

-   [x] Grafik dapat menampilkan data harian, mingguan, dan bulanan.

-   [x] Grafik dapat difilter berdasarkan periode.

-   [x] Super Admin dapat membandingkan volume pengumpulan antar-7 RT.

-   [x] Admin RT hanya melihat grafik RT yang menjadi tanggung jawabnya.

-   [x] Warga hanya melihat grafik kontribusi pribadinya.

-   [x] Grafik menggunakan data setoran terverifikasi dan satuan liter.

-   [x] Grafik tidak mencampurkan volume minyak terkumpul dengan volume minyak yang telah diserahkan ke dinas.

-   [x] Warga dan Admin RT melalui alur aktivasi login pertama (Nomor Rumah/Username + Nama Depan KK) lalu membuat PIN 6 digit, sedangkan Super Admin RW langsung login tanpa setup PIN perdana *(menunggu finalisasi tim bila ada revisi alur login)*.

-   [x] Leaderboard pengumpulan minyak antar-RT menampilkan total liter masing-masing dari 7 RT dan hanya dapat diakses oleh Admin RT serta Super Admin RW (ditolak backend untuk Warga).

-   [ ] Halaman manajemen pengguna (`/rw/pengguna`) dan profil/ganti PIN (`/warga/profil`, `/rt/profil`) terhubung penuh ke API backend (`/api/users`, `/api/users/{id}`, `/api/users/me/profile`, `/api/auth/change-pin`) *(API backend lengkap & terverifikasi; tinggal integrasi di halaman frontend)*.

-   [ ] Halaman laporan & jejak audit (`/rw/laporan` & tab Audit `/rw/pengguna`) serta Dashboard RW (`/rw`) membaca data nyata dari API backend (`/api/reports/overview`, `/api/reports/audit-logs`, dan 5 endpoint transaksi terpisah RW) serta mendukung ekspor CSV *(seluruh API backend lengkap & terverifikasi; tinggal integrasi di halaman frontend)*.

### 13.1 Ringkasan Kesiapan Backend & Panduan Integrasi Tim Frontend

Seluruh endpoint backend pada `backend/routers/` telah diimplementasikan dan terverifikasi terhubung ke Supabase (database + storage private `bukti-setoran`). Tim frontend dapat mengganti mock state di `AppContext` / halaman terkait dengan mengacu pada aturan berikut:

1. **Konvensi Request & Error Global (`frontend/src/lib/api.ts`):**
   - Selalu gunakan `API_BASE_URL` dan sertakan header `Authorization: Bearer <access_token>` dari JWT login.
   - **`401 Unauthorized`:** Token kedaluwarsa atau `token_version` telah berubah (misal setelah ganti PIN, reset akun, atau penonaktifan akun oleh RW) — bersihkan sesi lokal dan arahkan ke `/login`.
   - **`403 Forbidden`:** Role tidak berhak mengakses endpoint — tampilkan pesan akses ditolak / `RoleDeniedBanner`.
   - **`400` / `422`:** Validasi input gagal (misal `correction_reason` atau `reason` wajib tidak diisi). Tampilkan `detail` pesan error dari JSON response backend dalam bahasa Indonesia.
   - **`409 Conflict`:** Terjadi duplikasi data atau *stock warning* pada penyerahan dinas (`POST /api/handovers`).
2. **Alur Unggah & Pratinjau Foto Bukti (Private Bucket `bukti-setoran`):**
   - **Upload:** Kirim `FormData` (`file` JPG/PNG/WEBP maks. 2 MB) ke endpoint `/upload-proof` masing-masing modul (`POST /api/deposits/upload-proof`, `POST /api/handovers/upload-proof`, `POST /api/finance/upload-proof`, `POST /api/groceries/upload-proof`) terlebih dahulu. Seluruh endpoint mengembalikan format seragam `{ "proof_file_name", "proof_path" }`; kirim `proof_path` ke endpoint `POST` pencatatan data.
   - **Tampil Foto:** Jangan pernah membangun URL publik storage secara manual; panggil endpoint `GET .../{id}/proof-url` untuk mendapatkan format seragam `{ "signed_url", "expires_in": 3600, "proof_file_name" }` (bila bukti berupa teks nama berkas non-storage, `signed_url` bernilai `null`).
3. **Peta Endpoint untuk Integrasi Halaman Frontend:**
   - **Autentikasi & PIN (`/login`):** `GET /api/auth/check-username/{username}`, `POST /api/auth/login`, `POST /api/auth/setup-pin`, `GET /api/auth/me`, `PUT /api/auth/change-pin`.
   - **Setoran & Tren Minyak (`/warga/*`, `/rt/*`, `/rw/pengumpulan`):** `GET /api/deposits`, `POST /api/deposits/submit`, `POST /api/deposits/upload-proof`, `GET /api/deposits/{id}/proof-url`, `PUT /api/deposits/{id}/confirm`, `PATCH /api/deposits/{id}/status`.
   - **Leaderboard RT (`/rt/leaderboard`, `/rw/leaderboard`):** `GET /api/leaderboard/rt` *(khusus `ADMIN_RT` & `SUPER_ADMIN_RW`)*.
   - **Penyerahan Dinas (`/rw/penyerahan`):** `GET /api/handovers`, `POST /api/handovers`, `PATCH /api/handovers/{id}/confirm-fund`, `POST /api/handovers/upload-proof`, `GET /api/handovers/{id}/proof-url`.
   - **Dana Program (`/warga/dana`, `/rt/dana`, `/rw/dana`):** `GET /api/finance/summary` *(semua role)*, `GET /api/finance/transactions`, `POST /api/finance/transactions`, `POST /api/finance/upload-proof`, `GET /api/finance/transactions/{id}/proof-url` *(khusus RW)*.
   - **Pembelian & Distribusi Sembako (`/rw/pembelian`, `/rw/distribusi`):** `GET/POST /api/groceries/purchases`, `GET/POST /api/groceries/distributions`, `POST /api/groceries/upload-proof`, `GET /api/groceries/purchases/{id}/proof-url`, `GET /api/groceries/distributions/{id}/proof-url`.
   - **Manajemen Pengguna & Profil (`/rw/pengguna`, `/warga/profil`, `/rt/profil`):** `GET/POST /api/users`, `PATCH /api/users/{user_id}`, `PATCH /api/users/me/profile`, `PUT /api/auth/change-pin`.
   - **Dashboard RW & Pusat Laporan (`/rw`, `/rw/laporan`, tab Audit `/rw/pengguna`):** `GET /api/reports/overview`, `GET /api/reports/audit-logs`, serta 5 endpoint sumber data laporan per tab.
4. **Cakupan Database Saat Ini (7 Tabel Inti — Bab 9.4):**
   - Sesuai keputusan tim, database tetap dipertahankan pada **7 tabel inti** (`users`, `setoran`, `penyerahan_dinas`, `dana_program`, `pembelian_sembako`, `distribusi_sembako`, `audit_logs`).
   - Data konfigurasi **7 Titik Pengumpulan RT (`FR-02`)** dan **Master Komposisi Paket Standar Aktif (`FR-11`)** sementara dikelola di sisi frontend (`collectionPoints` & `packageComposition`, sementara riwayat *snapshot* komposisi saat penyaluran tetap tersimpan permanen di `public.distribusi_sembako` dan referensi harga satuan terbaru dibaca dari `GET /api/groceries/purchases`) hingga data operasional final dikonfirmasi di Bab 14.
5. **Checklist Environment Production Backend (Vercel):**
   - Pastikan variabel `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `JWT_SECRET_KEY` (acak kuat), `ALLOWED_ORIGINS` (domain final frontend), serta `ENV=production` *(atau otomatis lewat `VERCEL_ENV=production`)* telah diatur di dashboard Vercel sebelum *go-live*.

## 14. Hal yang Masih Perlu Dikonfirmasi

Hal berikut tidak boleh diasumsikan sebagai fakta sebelum dikonfirmasi oleh pengelola:

-   Logo final aplikasi (nama aplikasi telah ditetapkan: **MinyaKu**).

-   Alamat pasti dan jam operasional setiap titik pengumpulan RT (`RT 01` s/d `RT 07`).

-   Finalisasi kebijakan alur login & PIN (masih dalam diskusi tim; implementasi saat ini memakai Nomor Rumah + Nama Depan KK lalu PIN 6 digit dengan JWT).

-   Kebijakan pencatatan nama penerima satpam atau cukup jumlah penerima.

-   Komposisi paket sembako standar dan aturan selisih/tumpahan volume minyak.

-   Format bukti serah terima Dinas Kebersihan dan nota pembelian sembako.

-   Jadwal aktivasi Fase 2 (`FR-17`: Sistem Poin Apresiasi Warga 65/30/5%), daftar katalog penukaran non-tunai (barang dapur / potongan iuran RT), serta batas minimum poin untuk penukaran.

*(Catatan keputusan teknis yang sudah ditetapkan: stack Next.js + FastAPI + Supabase PostgreSQL/Storage di Vercel, autentikasi JWT + `bcrypt` + RLS, ketentuan unggah foto bukti `JPG`/`PNG`/`WEBP` maks. 2 MB di bucket private `bukti-setoran`, serta wewenang verifikasi oleh Admin RT terkait atau Super Admin RW dengan koreksi beralasan audit).*

------------------------------------------------------------------------

**Prinsip produk:** setiap liter minyak, setiap dana yang diterima,

setiap pembelian, dan setiap paket yang dibagikan harus dapat ditelusuri

tanpa mencampur data operasional, keuangan, dan kontribusi warga.