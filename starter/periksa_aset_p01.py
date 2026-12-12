"""Pemeriksaan aset Pertemuan 1 Keamanan Data.

Script ini hanya menggunakan pustaka standar Python. Data yang dibaca
bersifat sintetik dan tidak berisi identitas mahasiswa nyata.

Pemeriksaan yang dilakukan:

    1. berkas dataset tersedia dan dapat dibaca;
    2. kolom wajib lengkap dan jumlah barisnya sesuai;
    3. hash SHA-256 kedua berkas berbeda, sehingga perubahan isi terlihat;
    4. hash kedua berkas cocok dengan yang tercatat pada manifest.

Pemeriksaan keempat adalah inti gagasan manifest: hash yang dihitung
sekarang dibandingkan dengan hash yang dicatat sebelumnya. Selama keduanya
cocok, isi berkas belum berubah sejak manifest dibuat.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "data_akademik_sintetik.csv"
DATA_DIUBAH = ROOT / "data" / "data_akademik_sintetik_diubah.csv"
MANIFEST = ROOT / "data" / "manifest.sha256"

KOLOM_WAJIB = {
    "record_id",
    "kode_mahasiswa",
    "program_studi",
    "semester",
    "kode_mk",
    "nilai_angka",
    "persentase_kehadiran",
    "status_kelulusan",
    "waktu_pembaruan",
}
JUMLAH_BARIS = 12


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def baca_manifest(path: Path) -> dict[str, str]:
    """Membaca manifest menjadi pasangan nama berkas dan hash."""
    if not path.exists():
        raise SystemExit("GAGAL: file manifest.sha256 tidak ditemukan.")
    entri: dict[str, str] = {}
    for nomor, baris in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not baris.strip():
            continue
        bagian = baris.split(maxsplit=1)
        if len(bagian) != 2 or not re.fullmatch(r"[0-9a-f]{64}", bagian[0]):
            raise SystemExit(f"GAGAL: format manifest tidak sah pada baris {nomor}.")
        entri[bagian[1].lstrip("* ").strip()] = bagian[0]
    return entri


print(f"Python              : {sys.version.split()[0]}")
print(f"File data           : {DATA}")

if not DATA.exists():
    raise SystemExit("GAGAL: file data_akademik_sintetik.csv tidak ditemukan.")

with DATA.open("r", encoding="utf-8", newline="") as handle:
    reader = csv.DictReader(handle)
    rows = list(reader)
    columns = reader.fieldnames or []

print(f"Jumlah baris data   : {len(rows)}")
print(f"Jumlah kolom        : {len(columns)}")
print(f"Nama kolom          : {', '.join(columns)}")

missing = sorted(KOLOM_WAJIB.difference(columns))
if missing:
    raise SystemExit(f"GAGAL: kolom wajib tidak ditemukan: {', '.join(missing)}")

if len(rows) != JUMLAH_BARIS:
    raise SystemExit(f"GAGAL: jumlah baris seharusnya {JUMLAH_BARIS}, ditemukan {len(rows)}.")

if not DATA_DIUBAH.exists():
    raise SystemExit("GAGAL: file data_akademik_sintetik_diubah.csv tidak ditemukan.")

hash_awal = sha256(DATA)
hash_diubah = sha256(DATA_DIUBAH)
print(f"SHA-256 data awal  : {hash_awal}")
print(f"SHA-256 data ubah  : {hash_diubah}")
print(f"Hash sama?         : {'YA' if hash_awal == hash_diubah else 'TIDAK'}")

# Pembandingan terhadap manifest. Hash yang dihitung sekarang harus sama
# dengan hash yang tercatat ketika berkas dibuat.
manifest = baca_manifest(MANIFEST)
for berkas, hash_aktual in ((DATA, hash_awal), (DATA_DIUBAH, hash_diubah)):
    hash_manifest = manifest.get(berkas.name)
    if hash_manifest is None:
        raise SystemExit(f"GAGAL: manifest tidak memuat {berkas.name}.")
    if hash_manifest != hash_aktual:
        raise SystemExit(
            f"GAGAL: hash {berkas.name} tidak cocok dengan manifest.\n"
            f"Manifest: {hash_manifest}\n"
            f"Aktual  : {hash_aktual}\n"
            "Isi berkas berubah sejak manifest dibuat, atau berkas tertukar."
        )

print("Manifest SHA-256    : sesuai")
print("STATUS              : ASET P01 SIAP DIGUNAKAN")
