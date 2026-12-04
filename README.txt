BANK SAMPAH DIGITAL - FLASK
Paket lengkap untuk dijalankan secara lokal di Windows / Python + MySQL.

A. YANG DIBUTUHKAN
1. Python 3.10 atau lebih baru (saat instalasi centang Add Python to PATH).
2. MySQL Server dan phpMyAdmin (misalnya melalui XAMPP).
3. Browser modern.


STRUKTUR FOLDER PROYEK
Setelah ZIP diekstrak, folder proyek berisi:
- app.py                 : logika aplikasi Flask dan route.
- templates/             : seluruh halaman HTML Jinja2, termasuk base.html dan login.
- static/css/style.css   : stylesheet tampilan web.
- database.sql           : dump database yang diberikan.
- requirements.txt       : daftar dependensi Python.
- .env.example           : contoh konfigurasi koneksi database.
- setup_windows.bat      : membuat virtual environment dan memasang library.
- run_windows.bat        : menjalankan server Flask.

Template HTML sudah dipisahkan menjadi file di folder templates/ dan dipanggil
oleh Flask render_template(). CSS juga dipisahkan ke folder static/css/.

B. PERSIAPAN DATABASE (WAJIB SEKALI)
1. Jalankan MySQL.
2. Buka phpMyAdmin: http://localhost/phpmyadmin
3. Buat database bernama manajemen_bank_sampah jika belum ada.
4. Pilih database tersebut lalu tab Import.
5. Pilih file database.sql dari folder proyek dan klik Import/Go.
   Catatan: database.sql adalah dump SQL yang Anda berikan, bukan database baru buatan aplikasi.

C. SETUP APLIKASI (WINDOWS)
1. Ekstrak seluruh ZIP ke folder yang mudah ditemukan.
2. Klik dua kali setup_windows.bat. Tunggu sampai pemasangan library selesai.
3. Buka file .env menggunakan Notepad. Sesuaikan DB_HOST, DB_USER, DB_PASSWORD, DB_NAME dengan MySQL Anda.
   Contoh XAMPP standar biasanya DB_HOST=localhost, DB_USER=root, DB_PASSWORD= (kosong).
4. Klik dua kali run_windows.bat.
5. Buka http://127.0.0.1:5000 di browser.

D. SETUP MANUAL (JIKA FILE BAT TIDAK BISA DIPAKAI)
Buka CMD di folder proyek, lalu jalankan:
  python -m venv venv
  venv\Scripts\activate
  pip install -r requirements.txt
  copy .env.example .env
  python app.py
Edit .env sebelum menjalankan aplikasi jika konfigurasi MySQL berbeda.

E. LOGIN
Gunakan username dan kata sandi akun yang sudah tersimpan di tabel user pada database.
Akun admin terdeteksi dari akun dengan role petugas dan jabatan Administrator.
Dump database hanya menyimpan hash kata sandi, bukan kata sandi aslinya. Karena itu paket ini tidak mengarang atau menampilkan password login.

F. FITUR BERDASARKAN PERAN
NASABAH
- Dasbor saldo dan ringkasan setoran.
- Riwayat setoran milik sendiri.
- Melihat harga sampah dari pengepul.
- Mengajukan penarikan saldo dan melihat statusnya.
- Melihat profil.

PETUGAS
- Dasbor operasional.
- Input setoran dengan beberapa kategori sampah dan berat per kategori.
- Melihat daftar setoran dan menyetujui/menolak setoran.
- Memproses pengajuan penarikan saldo.
- Melihat direktori nasabah dan daftar harga.

PENGEPUL
- Dasbor khusus pengepul.
- Mengatur harga beli per kategori sampah per kilogram.
- Melihat daftar harga miliknya.
- Tidak menampilkan daftar setoran masuk atau riwayat transaksi nasabah pada dasbor pengepul.

ADMINISTRATOR
- Ringkasan operasional dan akses ke semua halaman aplikasi.
- CRUD akun pengguna, nasabah dan saldo, petugas, pengepul, kategori,
  harga, setoran dan detail setoran, serta penarikan tersedia di halaman
  modul masing-masing.
- Akun administrator tetap memakai role database petugas dengan jabatan
  Administrator; tidak ada role database baru.

G. CATATAN DATABASE
- Aplikasi memakai tabel yang tersedia pada SQL yang diberikan: user, nasabah, petugas, pengepul, jenis_sampah, harga_sampah, setoran_sampah, detail_setoran, saldo_nasabah, dan penarikkan_saldo.
- Data contoh dari PPT tidak dimasukkan sebagai data baru; halaman mengambil isi dari database.
- Dump SQL belum berisi transaksi setoran dan tabel saldo_nasabah belum berisi saldo awal. Nilai saldo/riwayat dapat kosong atau nol sampai transaksi tersedia.
- Tabel penarikkan_saldo tidak memiliki kolom catatan, sehingga catatan tidak disimpan.
- Jika database MySQL Anda sudah pernah diisi, jangan import ulang tanpa backup karena dapat menimpa/duplikasi data sesuai pilihan import.

H. TROUBLESHOOTING
- Error koneksi MySQL: pastikan service MySQL aktif dan nilai DB_* pada .env benar.
- Error database tidak ditemukan: buat/import database manajemen_bank_sampah.
- Error library: jalankan setup_windows.bat lagi.
- Jika port 5000 sedang digunakan, ubah PORT di .env.
- Jika login gagal, pastikan akun berstatus disetujui dan gunakan password asli akun. Hash di SQL tidak dapat dipakai sebagai password.

I. CATATAN PENGEMBANGAN
- Jalankan hanya di komputer lokal untuk penggunaan tugas/demo.
- Sebelum dipublikasikan ke internet, ganti SECRET_KEY dengan nilai acak yang kuat, matikan debug, aktifkan HTTPS, dan tambahkan perlindungan CSRF serta konfigurasi produksi.

HAK AKSES DAN KEAMANAN
- Pemeriksaan akses administrator diterapkan pada backend untuk semua route
  yang memakai pembatasan role.
- Administrator aktif tidak dapat menghapus akunnya sendiri atau mengubah
  role/status maupun jabatan administratornya sendiri.
- Form relasi menggunakan pilihan akun, nasabah, petugas, pengepul, kategori,
  setoran, dan harga yang tersedia; input divalidasi di server.
- Kata sandi baru disimpan dalam bentuk hash. Saat mengedit akun, kata sandi
  dapat dikosongkan agar tidak berubah.
- Penghapusan yang melanggar foreign key ditolak dan ditampilkan sebagai
  pesan kesalahan.
- Pengepul hanya dapat melihat dan mengubah daftar harga miliknya sendiri.
- Jangan bagikan file .env. File itu tidak disertakan dalam paket; buat salinan
  dari .env.example dan isi konfigurasi MySQL lokal Anda.
