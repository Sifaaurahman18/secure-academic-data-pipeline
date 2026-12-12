"""Dua cara menjalankan pencarian yang sama pada MySQL sungguhan."""

from datetime import date, datetime
from decimal import Decimal
from time import perf_counter

import mysql.connector

from .konfigurasi import Pengaturan


KOLOM = ["kode_mahasiswa", "program_studi", "semester", "kode_mk", "nilai_angka"]
BATAS_TAMPIL = 100
AWAL_QUERY = (
    "SELECT kode_mahasiswa, program_studi, semester, kode_mk, nilai_angka "
    "FROM v_nilai_mahasiswa "
)


def query_rentan(masukan: str) -> tuple[str, None]:
    # Disengaja untuk pembelajaran: masukan ikut membentuk teks SQL.
    return AWAL_QUERY + f"WHERE kode_mahasiswa = '{masukan}' LIMIT 5", None


def query_aman(masukan: str) -> tuple[str, tuple[str]]:
    return AWAL_QUERY + "WHERE kode_mahasiswa = %s LIMIT 5", (masukan,)


def buka(pengaturan: Pengaturan):
    koneksi = mysql.connector.connect(
        host=pengaturan.host,
        port=pengaturan.port,
        user=pengaturan.user,
        password=pengaturan.password,
        database=pengaturan.database,
        connection_timeout=4,
        read_timeout=5,
        write_timeout=5,
        allow_local_infile=False,
        autocommit=True,
    )
    try:
        with koneksi.cursor() as kursor:
            kursor.execute("SET SESSION MAX_EXECUTION_TIME = 2000")
        koneksi.start_transaction(readonly=True)
    except Exception:
        koneksi.close()
        raise
    return koneksi


def pesan_galat(galat: Exception, pengaturan: Pengaturan) -> str:
    pesan = str(galat)
    if pengaturan.password:
        pesan = pesan.replace(pengaturan.password, "[disamarkan]")
    return pesan[:600]


def status_basis_data(pengaturan: Pengaturan) -> dict:
    koneksi = None
    try:
        koneksi = buka(pengaturan)
        with koneksi.cursor() as kursor:
            kursor.execute("SELECT CURRENT_USER(), DATABASE()")
            akun, database = kursor.fetchone()
            kursor.execute("SELECT COUNT(*) FROM v_nilai_mahasiswa")
            jumlah = kursor.fetchone()[0]
        return {"siap": True, "akun": akun, "database": database, "jumlah_baris": jumlah}
    except mysql.connector.Error as galat:
        return {"siap": False, "akun": pengaturan.user, "database": pengaturan.database,
                "pesan": pesan_galat(galat, pengaturan)}
    finally:
        if koneksi is not None:
            koneksi.close()


def nilai_json(nilai):
    if isinstance(nilai, (bytes, bytearray)):
        return nilai.decode("utf-8", errors="replace")
    if isinstance(nilai, Decimal):
        return str(nilai)
    if isinstance(nilai, (date, datetime)):
        return nilai.isoformat()
    return nilai


def jalankan(pengaturan: Pengaturan, query: str, parameter: tuple | None) -> dict:
    mulai = perf_counter()
    hasil = {"query": query, "parameter": list(parameter) if parameter is not None else [],
             "kolom": KOLOM, "baris": [], "jumlah": 0, "terpotong": False, "galat": None}
    koneksi = None
    try:
        koneksi = buka(pengaturan)
        # Prepared cursor membatasi satu statement. Query yang sudah dirakit
        # dengan f-string tetap rentan terhadap OR dan UNION di dalam statement.
        kursor = koneksi.cursor(prepared=True)
        kursor.execute(query, parameter)
        baris = kursor.fetchmany(BATAS_TAMPIL + 1)
        hasil["terpotong"] = len(baris) > BATAS_TAMPIL
        hasil["jumlah"] = None if hasil["terpotong"] else len(baris)
        hasil["baris"] = [[nilai_json(v) for v in row] for row in baris[:BATAS_TAMPIL]]
    except mysql.connector.Error as galat:
        hasil["galat"] = pesan_galat(galat, pengaturan)
    finally:
        # Menutup sesi juga melepaskan hasil yang belum dibaca dan transaksi.
        if koneksi is not None:
            koneksi.close()
    hasil["durasi_ms"] = round((perf_counter() - mulai) * 1000, 1)
    return hasil


def bandingkan(pengaturan: Pengaturan, masukan: str) -> dict:
    return {
        "masukan": masukan,
        "rentan": jalankan(pengaturan, *query_rentan(masukan)),
        "aman": jalankan(pengaturan, *query_aman(masukan)),
        "batas_tampil": BATAS_TAMPIL,
    }
