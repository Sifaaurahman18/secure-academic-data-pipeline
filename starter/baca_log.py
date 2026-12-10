"""Pembaca log untuk tabletop Pertemuan 12 — menggabungkan sumber jadi satu lini masa.

Alat ini **sudah jadi** dan tidak memuat TODO. Fungsinya membantu Anda membaca
log insiden, bukan menggantikan pekerjaan menganalisisnya. Tidak ada SIEM yang
dibangun di sini: hanya membaca berkas, menggabungkannya menurut waktu, dan
menyaring.

Ketiga berkas pada `logs_insiden/` adalah bahan tabletop:

    api.log            kejadian starter API (satu JSON per baris)
    pipeline.log       kejadian pipeline (satu JSON per baris)
    log_aktivitas.csv  ekspor tabel audit = gabungan keduanya

Bahwa `log_aktivitas.csv` sudah menggabungkan kedua komponen bukan kebetulan:
itulah buah dari keputusan "logging yang menyatu" pada Pertemuan 11. Alat ini
menunjukkan bahwa menggabungkan kedua berkas `.log` menghasilkan lini masa yang
sama — satu insiden terbaca sebagai satu cerita, bukan dua.

Contoh pemakaian, dari folder starter P12:

    python baca_log.py                              seluruh kejadian, urut waktu
    python baca_log.py --aktor dosen_wali_demo      satu aktor saja
    python baca_log.py --hasil ditolak              hanya yang ditolak
    python baca_log.py --sejak 2026-08-26T02:00     sejak waktu tertentu
    python baca_log.py --sampai 2026-08-26T02:12    sampai waktu tertentu
    python baca_log.py --ringkas                    hitung kejadian per aktor dan hasil

Penyaring boleh digabung. Alat ini hanya membaca; tidak pernah menulis, mengubah,
atau menghapus apa pun — sebuah bukti tidak boleh berubah saat
diperiksa.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

LOGS = Path(__file__).resolve().parent / "logs_insiden"

KOLOM = ("waktu", "aktor", "komponen", "aksi", "objek", "hasil", "korelasi_id", "keterangan")


def baca_jsonl(berkas: Path) -> list[dict]:
    """Baca berkas log berformat satu JSON per baris."""
    if not berkas.exists():
        return []
    baris = []
    for teks in berkas.read_text(encoding="utf-8").splitlines():
        teks = teks.strip()
        if teks:
            baris.append(json.loads(teks))
    return baris


def muat_semua() -> list[dict]:
    """Gabungkan kedua berkas .log komponen menjadi satu lini masa.

    Sengaja membaca dari berkas per-komponen, bukan dari `log_aktivitas.csv`,
    untuk menunjukkan bahwa penggabungan menghasilkan lini masa yang sama.
    """
    gabung = baca_jsonl(LOGS / "api.log") + baca_jsonl(LOGS / "pipeline.log")
    return sorted(gabung, key=lambda e: e["waktu"])


def saring(baris: list[dict], argumen) -> list[dict]:
    hasil = baris
    if argumen.aktor:
        hasil = [e for e in hasil if e["aktor"] == argumen.aktor]
    if argumen.komponen:
        hasil = [e for e in hasil if e["komponen"] == argumen.komponen]
    if argumen.hasil:
        hasil = [e for e in hasil if e["hasil"] == argumen.hasil]
    if argumen.korelasi:
        hasil = [e for e in hasil if e["korelasi_id"] == argumen.korelasi]
    if argumen.sejak:
        hasil = [e for e in hasil if e["waktu"] >= argumen.sejak]
    if argumen.sampai:
        hasil = [e for e in hasil if e["waktu"] <= argumen.sampai]
    return hasil


def cetak_baris(baris: list[dict]) -> None:
    if not baris:
        print("(tidak ada kejadian yang cocok)")
        return
    print(f"{'waktu':<20} {'aktor':<16} {'komponen':<12} {'aksi':<16} "
          f"{'hasil':<9} objek / keterangan")
    print("-" * 100)
    for e in baris:
        print(f"{e['waktu']:<20} {e['aktor']:<16} {e['komponen']:<12} "
              f"{e['aksi']:<16} {e['hasil']:<9} {e['objek']}  |  {e['keterangan']}")
    print(f"\n{len(baris)} kejadian")


def cetak_ringkas(baris: list[dict]) -> None:
    """Hitung kejadian per aktor dan hasil — cara cepat melihat yang menonjol."""
    per_aktor = Counter((e["aktor"], e["hasil"]) for e in baris)
    print(f"{'aktor':<18} {'hasil':<10} jumlah")
    print("-" * 40)
    for (aktor, hasil), n in sorted(per_aktor.items(), key=lambda x: (-x[1], x[0])):
        print(f"{aktor:<18} {hasil:<10} {n}")
    print(f"\nTotal {len(baris)} kejadian dari {len({e['aktor'] for e in baris})} aktor.")

    ditolak = Counter(e["aktor"] for e in baris if e["hasil"] == "ditolak")
    if ditolak:
        print("\nAktor dengan kejadian ditolak (perhatikan yang menonjol):")
        for aktor, n in ditolak.most_common():
            print(f"  {aktor:<18} {n} ditolak")


def main() -> None:
    p = argparse.ArgumentParser(description="Pembaca log tabletop P12.")
    p.add_argument("--aktor", help="saring menurut satu aktor")
    p.add_argument("--komponen", help="saring menurut komponen, misalnya starter_api")
    p.add_argument("--hasil", help="saring menurut hasil: berhasil, ditolak, gagal")
    p.add_argument("--korelasi", help="saring menurut satu korelasi_id")
    p.add_argument("--sejak", help="hanya kejadian sejak waktu ini (YYYY-MM-DDTHH:MM:SS)")
    p.add_argument("--sampai", help="hanya kejadian sampai waktu ini")
    p.add_argument("--ringkas", action="store_true", help="hitungan per aktor dan hasil")
    argumen = p.parse_args()

    if not (LOGS / "api.log").exists():
        print(f"GAGAL: berkas log tidak ditemukan di {LOGS}")
        print("  Pastikan folder logs_insiden/ ada beserta api.log dan pipeline.log.")
        raise SystemExit(1)

    baris = saring(muat_semua(), argumen)
    if argumen.ringkas:
        cetak_ringkas(baris)
    else:
        cetak_baris(baris)


if __name__ == "__main__":
    main()
