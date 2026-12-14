from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

# Konsol Windows umumnya memakai codepage lama, sehingga tanda pisah pada
# "1–5" tercetak sebagai karakter rusak dan terbaca seolah skrip gagal.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
ASSET_FILE = DATA / "konteks_aset_p02.csv"
SCALE_FILE = DATA / "skala_risiko_p02.csv"
DICTIONARY_FILE = DATA / "kamus_data_p02.md"
MANIFEST_FILE = DATA / "manifest.sha256"

ASSET_COLUMNS = [
    "asset_id",
    "nama_aset",
    "wujud_aset",
    "deskripsi",
    "lokasi",
    "format",
    "tahap_siklus_hidup",
    "pengguna_utama",
    "skenario_gangguan",
]
SCALE_COLUMNS = [
    "nilai",
    "tingkat_likelihood",
    "panduan_likelihood",
    "tingkat_impact",
    "panduan_impact",
]


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def ensure_columns(actual: list[str], expected: list[str], label: str) -> None:
    if actual != expected:
        raise ValueError(
            f"Kolom {label} tidak sesuai.\n"
            f"Diharapkan: {expected}\n"
            f"Ditemukan: {actual}"
        )


def ensure_no_empty(rows: list[dict[str, str]], label: str) -> None:
    for row_number, row in enumerate(rows, start=2):
        empty = [column for column, value in row.items() if value is None or not value.strip()]
        if empty:
            raise ValueError(
                f"Nilai kosong pada {label} baris {row_number}: {', '.join(empty)}"
            )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_manifest(path: Path) -> dict[str, str]:
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path.relative_to(ROOT)}")
    entries: dict[str, str] = {}
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        parts = line.split(maxsplit=1)
        if len(parts) != 2 or len(parts[0]) != 64:
            raise ValueError(f"Format manifest tidak valid pada baris {line_number}.")
        digest, relative_path = parts
        entries[relative_path.lstrip("* ").replace("\\", "/")] = digest.lower()
    return entries


def verify_manifest(entries: dict[str, str], paths: list[Path]) -> None:
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        expected = entries.get(relative)
        if expected is None:
            raise ValueError(f"Manifest tidak memuat: {relative}")
        actual = sha256(path)
        if actual != expected:
            raise ValueError(
                f"Hash tidak cocok untuk {relative}.\n"
                f"Manifest: {expected}\n"
                f"Aktual  : {actual}"
            )


def main() -> None:
    asset_columns, assets = read_csv(ASSET_FILE)
    scale_columns, scales = read_csv(SCALE_FILE)
    ensure_columns(asset_columns, ASSET_COLUMNS, "konteks aset")
    ensure_columns(scale_columns, SCALE_COLUMNS, "skala risiko")
    ensure_no_empty(assets, "konteks aset")
    ensure_no_empty(scales, "skala risiko")

    if len(assets) != 10:
        raise ValueError(f"Konteks aset harus berisi 10 baris; ditemukan {len(assets)}.")
    if [row["nilai"] for row in scales] != ["1", "2", "3", "4", "5"]:
        raise ValueError("Skala risiko harus berurutan dari 1 sampai 5.")

    ids = [row["asset_id"] for row in assets]
    if len(ids) != len(set(ids)):
        raise ValueError("asset_id harus unik.")
    if ids != [f"A-{number:02d}" for number in range(1, 11)]:
        raise ValueError("asset_id harus berurutan dari A-01 sampai A-10.")

    if not DICTIONARY_FILE.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {DICTIONARY_FILE.relative_to(ROOT)}")
    dictionary = DICTIONARY_FILE.read_text(encoding="utf-8").lower()
    for required in ["`asset_id`", "`wujud_aset`", "aset primer", "aset pendukung"]:
        if required not in dictionary:
            raise ValueError(f"Kamus data belum menjelaskan: {required}")

    manifest = read_manifest(MANIFEST_FILE)
    verify_manifest(manifest, [ASSET_FILE, SCALE_FILE])

    print("PEMERIKSAAN ASET P02")
    print(f"Jumlah konteks aset : {len(assets)}")
    print(f"Jumlah kolom aset   : {len(asset_columns)}")
    print(f"Rentang skala risiko: {scales[0]['nilai']}–{scales[-1]['nilai']}")
    print("ID aset             : " + ", ".join(ids))
    print("Nilai kosong        : tidak ditemukan")
    print("Kamus data          : tersedia dan selaras")
    print("Manifest SHA-256    : sesuai")
    print("ASET P02 SIAP DIGUNAKAN")


if __name__ == "__main__":
    main()
