"""Pemeriksaan kesiapan lingkungan Python dan MySQL.

Dikerjakan setelah Pertemuan 2 dan sebelum Pertemuan 4. Tujuannya memastikan
setiap mahasiswa dapat benar-benar terhubung ke MySQL dan menjalankan perintah
dasar, sehingga waktu praktikum kontrol akses pada Pertemuan 4 tidak habis untuk
menyelesaikan masalah pemasangan.

Pemeriksaan yang dilakukan:

    1. versi Python;
    2. ketersediaan pustaka mysql-connector-python;
    3. koneksi ke server MySQL;
    4. hak membuat tabel, menambah baris, membaca, dan menghapus tabel;
    5. penggunaan query berparameter.

Menjalankan:

    python periksa_kesiapan_mysql.py

Kata sandi diminta saat skrip berjalan dan tidak pernah disimpan ke berkas.
Bila Anda ingin mengganti host, port, pengguna, atau nama basis data, atur
variabel lingkungan berikut sebelum menjalankan skrip:

    DB_HOST     bawaan 127.0.0.1
    DB_PORT     bawaan 3306
    DB_USER     bawaan root
    DB_NAME     bawaan latihan_kesiapan

Skrip ini tidak mengubah basis data mata kuliah mana pun. Tabel percobaan yang
dibuat akan dihapus kembali sebelum skrip selesai.

Jalankan dari terminal sungguhan, misalnya Git Bash, Command Prompt, atau
terminal bawaan VS Code. Permintaan kata sandi memakai getpass, yang membaca
langsung dari konsol. Bila skrip dijalankan dari notebook atau dari panel Run
yang tidak menyediakan konsol, permintaan kata sandi dapat tidak muncul dan
skrip tampak menggantung.
"""

from __future__ import annotations

import getpass
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

NAMA_TABEL = "cek_kesiapan"

BARIS_CONTOH = [
    ("MHS-SYN-0001", 82),
    ("MHS-SYN-0002", 76),
    ("MHS-SYN-0003", 64),
]


def bagian(judul: str) -> None:
    print(f"\n== {judul} ==")


def petunjuk_gagal(pesan: str, saran: list[str]) -> None:
    print(f"\nGAGAL: {pesan}")
    print("\nLangkah yang dapat dicoba:")
    for nomor, langkah in enumerate(saran, start=1):
        print(f"  {nomor}. {langkah}")
    print(
        "\nCatat pesan kesalahan lengkap pada worksheet Pertemuan 2 bagian P.\n"
        "Masalah lingkungan dilaporkan, bukan disembunyikan."
    )
    raise SystemExit(1)


def main() -> None:
    print("PEMERIKSAAN KESIAPAN LINGKUNGAN")
    print("Mata Kuliah Keamanan Data (SSD1033)")

    # ---------------------------------------------------------------
    bagian("1. Python")
    versi = sys.version_info
    print(f"Versi Python        : {versi.major}.{versi.minor}.{versi.micro}")
    if versi < (3, 9):
        petunjuk_gagal(
            "versi Python terlalu lama untuk pustaka yang dipakai mata kuliah",
            [
                "Pasang Python 3.9 atau lebih baru dari python.org.",
                "Jalankan ulang `python --version` untuk memastikan versi yang aktif.",
            ],
        )

    # ---------------------------------------------------------------
    bagian("2. Pustaka mysql-connector-python")
    try:
        import mysql.connector
        from mysql.connector import Error as MySQLError
    except ImportError:
        petunjuk_gagal(
            "pustaka mysql-connector-python belum terpasang",
            [
                "Aktifkan virtual environment bila Anda memakainya.",
                f"Python yang menjalankan skrip ini: {sys.executable}",
                f'Pasang dengan Python yang sama: "{sys.executable}" -m pip install mysql-connector-python',
                "Jalankan ulang skrip ini.",
            ],
        )
        return
    print(f"Versi connector     : {mysql.connector.__version__}")

    # ---------------------------------------------------------------
    bagian("3. Koneksi MySQL")
    host = os.environ.get("DB_HOST", "127.0.0.1")
    port = int(os.environ.get("DB_PORT", "3306"))
    user = os.environ.get("DB_USER", "root")
    nama_db = os.environ.get("DB_NAME", "latihan_kesiapan")

    print(f"Host                : {host}")
    print(f"Port                : {port}")
    print(f"Pengguna            : {user}")
    print(f"Basis data          : {nama_db}")
    print("\nMasukkan kata sandi MySQL. Ketikan tidak ditampilkan di layar,")
    print("dan kata sandi tidak disimpan ke berkas mana pun.")
    sandi = getpass.getpass("Kata sandi MySQL: ")

    try:
        koneksi = mysql.connector.connect(
            host=host, port=port, user=user, password=sandi, connection_timeout=10
        )
    except MySQLError as galat:
        petunjuk_gagal(
            f"tidak dapat terhubung ke MySQL ({galat.errno}: {galat.msg})",
            [
                "Pastikan layanan MySQL sedang berjalan pada komputer Anda.",
                "Periksa host, port, dan nama pengguna melalui MySQL Workbench.",
                "Bila muncul 'Access denied', periksa kembali nama pengguna dan kata sandi.",
                "Bila muncul 'Can't connect', periksa apakah layanan MySQL aktif.",
            ],
        )
        return

    # Kata sandi tidak lagi dibutuhkan setelah koneksi terbentuk.
    sandi = ""

    try:
        kursor = koneksi.cursor()
        kursor.execute("SELECT VERSION(), CURRENT_USER()")
        versi_server, pengguna_aktif = kursor.fetchone()
        print(f"\nVersi server MySQL  : {versi_server}")
        print(f"Identitas aktif     : {pengguna_aktif}")

        # -----------------------------------------------------------
        bagian("4. Hak dasar pada basis data latihan")
        try:
            kursor.execute(f"CREATE DATABASE IF NOT EXISTS `{nama_db}`")
        except MySQLError as galat:
            petunjuk_gagal(
                f"tidak dapat membuat basis data latihan ({galat.errno}: {galat.msg})",
                [
                    "Minta akun laboratorium yang memiliki hak CREATE kepada dosen atau laboran.",
                    "Atau tetapkan basis data yang sudah ada melalui variabel DB_NAME, "
                    "misalnya: DB_NAME=nama_db_anda python periksa_kesiapan_mysql.py",
                ],
            )
        kursor.execute(f"USE `{nama_db}`")

        kursor.execute(f"DROP TABLE IF EXISTS {NAMA_TABEL}")
        kursor.execute(
            f"""
            CREATE TABLE {NAMA_TABEL} (
              kode_mahasiswa VARCHAR(16) NOT NULL PRIMARY KEY,
              nilai_angka    TINYINT UNSIGNED NOT NULL
            )
            """
        )
        print("CREATE TABLE        : berhasil")

        kursor.executemany(
            f"INSERT INTO {NAMA_TABEL} (kode_mahasiswa, nilai_angka) VALUES (%s, %s)",
            BARIS_CONTOH,
        )
        koneksi.commit()
        print(f"INSERT              : berhasil, {kursor.rowcount} baris")

        kursor.execute(f"SELECT COUNT(*) FROM {NAMA_TABEL}")
        (jumlah,) = kursor.fetchone()
        print(f"SELECT COUNT        : {jumlah} baris")
        if jumlah != len(BARIS_CONTOH):
            petunjuk_gagal(
                f"jumlah baris seharusnya {len(BARIS_CONTOH)}, ditemukan {jumlah}",
                ["Jalankan ulang skrip ini agar tabel percobaan dibuat dari awal."],
            )

        # -----------------------------------------------------------
        bagian("5. Query berparameter")
        # Nilai dikirim terpisah dari perintah SQL. Pola inilah yang dipakai
        # sepanjang mata kuliah, dan alasannya dibahas pada Pertemuan 7.
        kursor.execute(
            f"SELECT nilai_angka FROM {NAMA_TABEL} WHERE kode_mahasiswa = %s",
            ("MHS-SYN-0002",),
        )
        hasil = kursor.fetchone()
        print(f"Hasil query         : {hasil[0] if hasil else 'tidak ada'}")
        if not hasil or hasil[0] != 76:
            petunjuk_gagal(
                "query berparameter tidak mengembalikan nilai yang diharapkan",
                ["Jalankan ulang skrip ini.", "Laporkan hasilnya kepada dosen bila tetap gagal."],
            )

        # -----------------------------------------------------------
        bagian("6. Pembersihan")
        kursor.execute(f"DROP TABLE {NAMA_TABEL}")
        koneksi.commit()
        print("DROP TABLE          : berhasil")
        print("Tabel percobaan sudah dihapus. Basis data latihan dibiarkan kosong.")

    except MySQLError as galat:
        petunjuk_gagal(
            f"perintah SQL gagal ({galat.errno}: {galat.msg})",
            [
                "Periksa apakah akun Anda memiliki hak CREATE, INSERT, SELECT, dan DROP.",
                "Salin pesan kesalahan lengkap ke worksheet dan tanyakan pada sesi berikutnya.",
            ],
        )
    finally:
        try:
            kursor.close()
            koneksi.close()
        except Exception:
            pass

    print("\nLINGKUNGAN SIAP UNTUK PERTEMUAN 4")
    print(
        "\nSalin keluaran di atas ke worksheet Pertemuan 2 bagian P.\n"
        "Sebelum menyalin, ganti nama host atau nama komputer yang bersifat\n"
        "pribadi dengan [REDACTED]. Jangan pernah menyalin kata sandi."
    )


if __name__ == "__main__":
    main()
