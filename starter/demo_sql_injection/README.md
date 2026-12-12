# Demo Web SQL Injection P07

Demo siap pakai untuk membandingkan pencarian nilai versi rentan dan aman.
Keduanya menjalankan query pada MySQL proyek `secure-academic-data-pipeline`,
memakai data sintetik `secure_academic_lab` dan akun `app_service`.

## Penempatan

1. Unduh [ZIP demo web P07](https://modul-belajar.vercel.app/assets/keamanan-data/pertemuan-7/demo-web-sql-injection-p07.zip), lalu ekstrak. Di dalamnya ada satu folder bernama `demo_sql_injection`.
2. Buka proyek `secure-academic-data-pipeline` yang sudah digunakan sejak P04.
3. Salin **seluruh folder** `demo_sql_injection` ke folder `starter/` proyek tersebut. Buat `starter/` jika belum ada. Berkas pertemuan sebelumnya tetap disimpan.

Semua isi folder demo harus ikut, termasuk `aplikasi.py`, `basis_data.py`,
`konfigurasi.py`, `__init__.py`, dan subfolder `statis/`. Berkas pengujian atau
pengemasan di luar folder demo tidak diperlukan mahasiswa. Demo ini juga
tidak memerlukan `koneksi.py`, `jawaban_p07.py`, atau skrip P07 lain.

Pastikan hasil penyalinannya seperti berikut. `jalankan.py` harus ditemukan
pada `starter/demo_sql_injection/jalankan.py`.

```text
secure-academic-data-pipeline/
  .env
  api/
  pipeline/
  starter/
    demo_sql_injection/
      jalankan.py
      aplikasi.py
      basis_data.py
      konfigurasi.py
      __init__.py
      requirements.txt
      README.md
      statis/
        index.html
        tampilan.css
        demo.js
        database.svg
```

## Konfigurasi MySQL dan .env

Nyalakan layanan MySQL di WAMP. Gunakan basis data `secure_academic_lab`,
data sintetik, dan akun `app_service` yang sudah disiapkan pada P04.
Jika penyiapan itu sudah selesai, gunakan kembali basis data yang ada.

Buka `.env` pada **akar proyek**, sejajar dengan `api/`, `pipeline/`, dan
`starter/`. Jika belum ada, buat salinan `.env.example` bernama `.env`.
Folder demo menggunakan `.env` proyek ini; tidak perlu membuat `.env` kedua
di dalam `starter/` atau `demo_sql_injection/`.

Periksa lima variabel berikut pada `.env` yang sudah ada. Pertahankan
konfigurasi lain, seperti kunci API dan pengaturan pipeline.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=secure_academic_lab
DB_USER=app_service
DB_PASSWORD=__GANTI_DENGAN_SANDI_APP_SERVICE__
```

| Variabel | Nilai yang digunakan |
|---|---|
| `DB_HOST` | Alamat MySQL lokal, biasanya `127.0.0.1` atau `localhost`. |
| `DB_PORT` | Port layanan MySQL. Biasanya `3306`; sesuaikan dengan WAMP Anda. |
| `DB_NAME` | Basis data proyek, yaitu `secure_academic_lab`. |
| `DB_USER` | Akun aplikasi proyek, yaitu `app_service`. |
| `DB_PASSWORD` | Kata sandi akun `app_service` yang berlaku pada MySQL Anda. Ganti penanda pada contoh dengan nilai tersebut. |

Demo membaca `DB_HOST`, `DB_PORT`, dan `DB_PASSWORD`; akun dan basis datanya
tetap `app_service` dan `secure_academic_lab`. `DB_USER` dan `DB_NAME` di atas
juga menunjukkan konfigurasi yang digunakan starter API proyek.

**Kata sandi harus cocok dengan akun di MySQL.** Mengubah teks `DB_PASSWORD`
di `.env` hanya mengubah kata sandi yang dicoba aplikasi; tindakan itu tidak
mengubah kata sandi akun MySQL. Gunakan sandi yang ditetapkan saat penyiapan
akun `app_service`. Jika sandinya tidak diketahui atau tidak cocok, minta
dosen atau pengelola lab membantu menyelaraskannya.

Nilai pada contoh adalah penanda, bukan sandi yang harus dipakai seluruh
kelas. Simpan sandi hanya pada `.env` masing-masing dan jangan memasukkannya
ke kode, worksheet, tangkapan layar, atau ZIP yang dibagikan.

## Menjalankan Server

1. Di VS Code, pilih **File > Open Folder**, lalu buka folder `secure-academic-data-pipeline`.
2. Pilih **Terminal > New Terminal**. Jalankan semua perintah di bawah dari **akar proyek**, yaitu folder yang berisi `api/`, `pipeline/`, `starter/`, dan `.env`. Aktifkan virtual environment proyek yang biasa Anda gunakan.
3. Pasang pustaka demo dengan Python dari lingkungan tersebut. Pemasangan ini cukup dilakukan sekali per lingkungan:

   ```bash
   python -m pip install -r starter/demo_sql_injection/requirements.txt
   ```

4. Jalankan server:

   ```bash
   python starter/demo_sql_injection/jalankan.py
   ```

5. Tunggu terminal mencetak `Buka http://127.0.0.1:8017`, lalu buka alamat itu di browser. Biarkan terminal tetap terbuka selama demo digunakan.
6. Pada halaman, tunggu status **Terhubung**. Pencarian kode biasa akan dijalankan otomatis dan hasilnya tampil pada kedua versi. Jika koneksi gagal, gunakan petunjuk pada bagian **Jika Belum Berjalan** sebelum melanjutkan percobaan.

Bila `python` tidak dikenali, gunakan `py` di Windows atau `python3` pada
sistem yang memakainya, secara konsisten pada kedua perintah di atas.

Jika `DB_PASSWORD` kosong atau masih berupa penanda `__GANTI_...`, server
menanyakan sandi `app_service` sekali melalui terminal sebelum berjalan.
Ketikan sandi tidak tampak di layar; tetap ketik lalu tekan Enter.

Jika kata sandi tersimpan belum cocok, masukkan kata sandi lewat terminal
tanpa mengubah `.env` proyek:

```bash
python starter/demo_sql_injection/jalankan.py --tanya-sandi
```

Jika port 8017 sudah dipakai, pilih port lain:

```bash
python starter/demo_sql_injection/jalankan.py --port 8018
```

Lalu buka **http://127.0.0.1:8018**. `DB_PORT=3306` adalah port MySQL,
sedangkan `--port 8017` atau `--port 8018` adalah port halaman web; keduanya
merupakan layanan yang berbeda.

Bila proyek tidak ditemukan otomatis, tambahkan `--proyek` dengan lokasi
akar proyek. Contoh:

```bash
python starter/demo_sql_injection/jalankan.py --proyek "D:/Kuliah/secure-academic-data-pipeline"
```

## Urutan Percobaan

Satu masukan dikirim ke kedua versi. Pada desktop hasilnya berdampingan;
pada layar sempit kedua versi tersusun ke bawah.

Pilih contoh secara berurutan sesuai tabel berikut. Setiap pilihan akan
mengisi kolom masukan dan **langsung menjalankan perbandingan**. Jika Anda
mengetik atau mengubah masukan sendiri, tekan **Bandingkan hasil** untuk
menjalankannya.

| Contoh | Yang diamati pada versi rentan | Yang diamati pada versi aman |
|---|---|---|
| Kode biasa | Nilai untuk `MHS-SYN-0007` tampil. | Hasilnya sama dengan versi rentan. |
| Syarat selalu benar | Masukan `' OR '1'='1` membuka baris lain. Query masih memiliki `LIMIT 5`. | Seluruh masukan dicari sebagai kode mahasiswa; umumnya hasilnya 0 baris. |
| Baca view lain | `UNION` membaca `v_ringkasan_kelulusan`; tanda `-- ` membuat `LIMIT 5` di belakangnya menjadi komentar. | `UNION` dan komentar tetap menjadi bagian nilai pencarian; umumnya hasilnya 0 baris. |
| Petik tunggal | Petik tambahan merusak teks query dan memunculkan galat SQL. | Petik diteruskan sebagai bagian nilai, tanpa merusak perintah SQL. |

Pada setiap percobaan, periksa **Query SQL**, **Parameter terpisah**, dan
**Hasil MySQL** pada kedua versi. Pada versi rentan, isi masukan tampak
menempel pada query. Pada versi aman, query tetap memakai `%s`, sedangkan
masukan tampil terpisah sebagai parameter.

Hasil `0 baris` pada versi aman ketika menerima muatan injection adalah
hasil yang diharapkan: tidak ada kode mahasiswa yang sama dengan seluruh
teks muatan itu. Aplikasi memperlakukan masukan sebagai nilai pencarian.
Jumlah hasil pencarian kode biasa mengikuti data yang tersedia; tidak
harus sama dengan angka contoh di komputer dosen.

Pada contoh `UNION`, baris bertanda `BOCOR` berasal dari view ringkasan.
Kolom terakhir pada baris tersebut berisi **jumlah lulus**, bukan nilai
mahasiswa. Ini memperlihatkan pengambilan data lain lewat lima kolom hasil
pencarian yang sama. Jumlah hasil dapat berbeda mengikuti isi basis data.

Layar membatasi tampilan sampai 100 baris. Label `100+ baris` berarti hasil
melebihi batas tampilan; bukan jumlah seluruh baris. Batas layar ini terpisah
dari `LIMIT 5` di query rentan.

## Membaca Kode

Buka **Kode Python yang membedakan** pada masing-masing panel untuk
melihat inti perbedaannya, lalu telusuri berkas sumber berikut bila perlu.

- `basis_data.py`: bandingkan `query_rentan()` dan `query_aman()`. Inilah inti
  pelajarannya. Pada versi rentan, f-string memasukkan nilai ke teks SQL.
  Pada versi aman, nilai diberikan lewat argumen parameter `execute()`.
- `aplikasi.py`: menerima permintaan web dan menyajikan hasil perbandingan.
- `konfigurasi.py`: menemukan proyek dan membaca `.env` induk.
- `statis/`: halaman, gaya, dan interaksi browser. Tidak memerlukan internet
  atau layanan JavaScript eksternal.

Demo ini berjalan pada alamat lokal `127.0.0.1`. Setiap pencarian memakai
transaksi MySQL hanya-baca dan satu prepared statement. Kedua versi memakai
prepared cursor agar percobaan dibatasi satu statement: **query yang sudah
dirakit dengan f-string tetap rentan terhadap OR dan UNION**. Versi aman
memisahkan nilai dari perintah melalui parameter. Perintah bertumpuk bukan
bagian demo web ini; demonstrasi ini tidak mencoba menghapus tabel.

Demo mengajarkan pencegahan SQL injection. Parameter tidak menggantikan
otorisasi: pada portal sebenarnya, aplikasi tetap perlu memeriksa apakah
pengguna berhak membaca kode mahasiswa yang diminta. Akun lab dan view
membatasi data yang bisa dijangkau demo ini.

Setelah selesai, kembali ke terminal server dan tekan **Ctrl+C**. Jika
Anda mengubah `.env`, hentikan server lalu jalankan kembali agar konfigurasi
baru dibaca, kemudian muat ulang halaman browser.

Demo ini merupakan contoh siap pakai. Pengerjaan empat TODO praktikum
tetap dilakukan pada `jawaban_p07.py`, mengikuti Langkah 3 sampai 5 modul P07.

## Jika Belum Berjalan

| Pesan atau keadaan | Periksa |
|---|---|
| Pustaka belum lengkap | Jalankan perintah pip di atas menggunakan Python dari virtual environment proyek. |
| Proyek tidak ditemukan | Letakkan folder pada `starter/` proyek atau isi `--proyek`. |
| MySQL belum terhubung / connection refused | Pastikan MySQL WAMP menyala dan `DB_PORT` sesuai. |
| Access denied | Periksa kata sandi `app_service` pada `.env`, atau jalankan dengan `--tanya-sandi` untuk memasukkannya di terminal. |
| Perubahan `.env` belum terbaca | Hentikan server dengan `Ctrl+C`, jalankan kembali, lalu muat ulang halaman. Variabel lingkungan pada terminal, jika disetel, didahulukan dari `.env`; periksa juga nilai tersebut. |
| View atau basis data tidak ditemukan | Periksa penyiapan P04 dan pemuatan data proyek. |
| Pencarian biasa kosong | Pastikan data sintetik sudah dimuat dan kode contoh ada pada view. |
| Address already in use | Jalankan dengan `--port 8018`, lalu buka alamat yang dicetak terminal. |

Folder ini tidak perlu diisi `.env` baru. Jangan menyertakan `.env` proyek,
kata sandi, atau berkas hasil pencadangan saat membagikan folder demo.

## Sumber Teknis

- MySQL Connector/Python: https://dev.mysql.com/doc/connector-python/en/connector-python-api-mysqlcursorprepared.html
- Transaksi hanya-baca: https://dev.mysql.com/doc/connector-python/en/connector-python-api-mysqlconnection-start-transaction.html
- Ikon database berasal dari Lucide: https://lucide.dev/icons/database
  Lisensinya disertakan pada `LISENSI-IKON.txt`.
