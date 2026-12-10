"""Buat satu baris sintetik dari hasil pipeline P10 dan muat ke staging.

Jalankan validasi P10 lebih dulu, lalu jalankan dari akar proyek:
    python starter/siapkan_demo_promosi_p11.py
Gunakan hanya data sintetik dan basis data lab pada komputer sendiri.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

PROYEK = Path(__file__).resolve().parents[1]
if str(PROYEK) not in sys.path:
    sys.path.insert(0, str(PROYEK))
from pipeline import aturan, basis_data, konfigurasi, keutuhan, muat

BATCH = "P11-DEMO"
RECORD = "P11-DEMO001"
MAHASISWA = "MHS-SYN-0002"


def main() -> int:
    try:
        if konfigurasi.DB_NAME != "secure_academic_lab" or konfigurasi.DB_HOST not in ("localhost", "127.0.0.1", "::1"):
            raise ValueError("Gunakan database secure_academic_lab di komputer sendiri.")
        if konfigurasi.DB_USER != "operator_pipeline":
            raise ValueError("Gunakan akun operator_pipeline pada konfigurasi pipeline.")
        if keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN) != keutuhan.hitung_sha256(konfigurasi.BERKAS_PEMBANDING):
            raise ValueError("Hasil pipeline berbeda dari pembanding; selesaikan validasi P10 dahulu.")
        with konfigurasi.BERKAS_KELUARAN.open(encoding="utf-8", newline="") as f:
            baris = list(csv.DictReader(f))
        calon = [b for b in baris if b["kode_mahasiswa"] == MAHASISWA]
        if not calon:
            raise ValueError("Mahasiswa sintetik demo tidak ditemukan dalam hasil pipeline.")
        contoh = dict(calon[0])
        semester = contoh["semester"]
        dipakai = {b["kode_mk"] for b in baris if b["kode_mahasiswa"] == MAHASISWA and b["semester"] == semester}
        tersedia = sorted(aturan.muat_kode_mk_sah() - dipakai)
        if not tersedia:
            raise ValueError("Tidak ada mata kuliah baru untuk contoh pada hasil pipeline.")
        contoh.update(record_id=RECORD, kode_mk=tersedia[0])
        if aturan.periksa_baris(contoh, aturan.muat_kode_mk_sah()):
            raise ValueError("Contoh tidak lolos aturan P10.")
        with basis_data.koneksi() as db:
            with db.cursor() as k:
                k.execute("SELECT COUNT(*) FROM staging_nilai WHERE batch_id=%s", (BATCH,))
                if k.fetchone()[0]:
                    raise ValueError("Batch demo sudah ada; jangan muat ulang. Gunakan batch yang ada.")
            jumlah = muat.muat_batch(db, [contoh], BATCH)
        if jumlah != 1:
            raise ValueError("Jumlah baris yang dimuat tidak sesuai harapan.")
        print(f"Batch {BATCH}: 1 baris sintetik dimuat oleh operator_pipeline melalui fungsi P10.")
        print(f"Record {RECORD}; kode mahasiswa {MAHASISWA}; kode mata kuliah {contoh['kode_mk']}.")
        return 0
    except ValueError as galat:
        print(f"GAGAL: {galat}", file=sys.stderr)
        return 1
    except Exception as galat:
        print(f"GAGAL: penyiapan demo tidak selesai ({type(galat).__name__}). "
              "Periksa hasil P10, konfigurasi, dan apakah batch demo sudah ada.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
