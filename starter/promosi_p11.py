"""Promosikan satu batch staging yang ditinjau ke tabel utama (praktikum P11).

Pindahkan berkas ini ke starter/, jalankan dari akar proyek. Contoh:
  python starter/promosi_p11.py --batch ID_BATCH --tinjau
  python starter/promosi_p11.py --batch ID_BATCH --setujui SHA256_HASIL_TINJAU

Hanya untuk data sintetik dan database lab. Isi PROMOSI_DB_USER dan
PROMOSI_DB_PASSWORD di .env; akun harus terpisah dari akun API dan pipeline.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import sys
from pathlib import Path

PROYEK = Path(__file__).resolve().parents[1]
if str(PROYEK) not in sys.path:
    sys.path.insert(0, str(PROYEK))

from api import konfigurasi as api_konfigurasi
from pipeline import aturan, konfigurasi as pipa_konfigurasi, validasi

KOLOM = (
    "record_id", "kode_mahasiswa", "program_studi", "semester", "kode_mk",
    "nilai_angka", "persentase_kehadiran", "status_kelulusan",
    "status_pendampingan", "waktu_pembaruan",
)
TUJUAN = tuple(k for k in KOLOM if k != "program_studi")


class PromosiGagal(Exception):
    """Batch tidak boleh dipromosikan."""


def ringkasan_batch(baris: list[dict]) -> str:
    """Sidik seluruh isi batch, termasuk urutan dan identitas baris staging."""
    data = json.dumps(baris, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def periksa_baris(baris: list[dict]) -> None:
    if not baris:
        raise PromosiGagal("Batch tidak ditemukan atau tidak berisi baris.")
    kode_sah = aturan.muat_kode_mk_sah()
    data = [{k: b[k] for k in KOLOM} for b in baris]
    if any(aturan.periksa_baris(b, kode_sah) for b in data):
        raise PromosiGagal("Batch mengandung baris tidak valid; tidak ada data dipromosikan.")
    if validasi.cari_duplikat(data):
        raise PromosiGagal("Batch mengandung duplikat; tidak ada data dipromosikan.")


def proses(sambungan, batch_id: str, sidik_disetujui: str | None = None) -> tuple[str, int]:
    """Tinjau batch, atau sisipkan semua baris dan catatan batch dalam satu transaksi."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", batch_id):
        raise PromosiGagal("ID batch tidak sah.")
    if sidik_disetujui is not None and not re.fullmatch(r"[0-9a-f]{64}", sidik_disetujui):
        raise PromosiGagal("Sidik persetujuan harus SHA-256 dalam 64 karakter heksadesimal kecil.")
    kursor = None
    try:
        kursor = sambungan.cursor(dictionary=True)
        kursor.execute("SET SESSION sql_mode = %s", ("STRICT_ALL_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO",))
        sambungan.start_transaction(isolation_level="REPEATABLE READ")
        kursor.execute(
            "SELECT staging_id, " + ", ".join(KOLOM)
            + " FROM staging_nilai WHERE batch_id = %s ORDER BY staging_id",
            (batch_id,),
        )
        baris = kursor.fetchall()
        periksa_baris(baris)
        for item in baris:
            kursor.execute("SELECT program_studi FROM mahasiswa WHERE kode_mahasiswa = %s", (item["kode_mahasiswa"],))
            identitas = kursor.fetchone()
            if identitas is None or identitas["program_studi"] != item["program_studi"]:
                raise PromosiGagal("Mahasiswa atau program studi batch tidak cocok dengan referensi.")
        sidik = ringkasan_batch(baris)
        if sidik_disetujui is None:
            sambungan.rollback()
            return sidik, len(baris)
        if not hmac.compare_digest(sidik, sidik_disetujui):
            raise PromosiGagal("Isi batch berubah sejak ditinjau; tinjau ulang sebelum menyetujui.")
        kursor.execute(
            "INSERT INTO promosi_batch_p11 (batch_id, sidik_sha256, jumlah) VALUES (%s, %s, %s)",
            (batch_id, sidik, len(baris)),
        )
        sql = "INSERT INTO nilai_akademik (" + ", ".join(TUJUAN) + ") VALUES (" + ", ".join(["%s"] * len(TUJUAN)) + ")"
        kursor.executemany(sql, [tuple(b[k] for k in TUJUAN) for b in baris])
        if kursor.rowcount != len(baris):
            raise PromosiGagal("Jumlah sisipan tidak sesuai jumlah batch; transaksi dibatalkan.")
        sambungan.commit()
        return sidik, len(baris)
    except Exception:
        sambungan.rollback()
        raise
    finally:
        if kursor is not None:
            kursor.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--tinjau", action="store_true")
    mode.add_argument("--setujui", metavar="SHA256")
    args = parser.parse_args()
    try:
        import mysql.connector
        user = api_konfigurasi.ambil("PROMOSI_DB_USER")
        password = api_konfigurasi.ambil("PROMOSI_DB_PASSWORD")
        if user != "promotor_p11" or user in (api_konfigurasi.DB_USER, pipa_konfigurasi.DB_USER):
            raise PromosiGagal("Gunakan akun promotor_p11 yang terpisah dari akun API dan pipeline.")
        if api_konfigurasi.DB_NAME != "secure_academic_lab":
            raise PromosiGagal("Contoh ini hanya boleh digunakan pada secure_academic_lab.")
        if api_konfigurasi.DB_HOST not in ("127.0.0.1", "localhost", "::1"):
            raise PromosiGagal("Contoh ini hanya boleh terhubung ke database pada komputer sendiri.")
        sambungan = mysql.connector.connect(
            host=api_konfigurasi.DB_HOST, port=api_konfigurasi.DB_PORT,
            database=api_konfigurasi.DB_NAME, user=user, password=password,
            autocommit=False,
        )
        try:
            sidik, jumlah = proses(sambungan, args.batch, args.setujui)
        finally:
            sambungan.close()
        print("Batch:", args.batch)
        print("Jumlah baris:", jumlah)
        print("SHA-256 batch:", sidik)
        print("Promosi berhasil." if args.setujui else "Hanya ditinjau; tidak ada data dipromosikan.")
        return 0
    except PromosiGagal as galat:
        print("GAGAL:", galat, file=sys.stderr)
    except Exception as galat:
        print("GAGAL: transaksi dibatalkan atau koneksi tidak tersedia. "
              f"Periksa akun, tabel, data duplikat, dan kendala database ({type(galat).__name__}).",
              file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
