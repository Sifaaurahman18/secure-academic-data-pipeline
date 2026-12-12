"""Jalankan dari akar proyek: python starter/demo_sql_injection/jalankan.py"""

import argparse
from dataclasses import replace
import getpass
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

try:
    import uvicorn
    from demo_sql_injection.aplikasi import buat_aplikasi
    from demo_sql_injection.konfigurasi import baca_pengaturan
except ImportError as galat:
    raise SystemExit(
        f"Pustaka belum lengkap: {galat.name}.\n"
        "Pasang dari akar proyek: python -m pip install -r starter/demo_sql_injection/requirements.txt"
    ) from galat


def main():
    parser = argparse.ArgumentParser(description="Demo web SQL injection P07 pada MySQL lokal.")
    parser.add_argument("--proyek", type=Path, help="Lokasi proyek jika tidak ditemukan otomatis.")
    parser.add_argument("--port", type=int, default=8017, help="Port web, bawaan 8017.")
    parser.add_argument("--tanya-sandi", action="store_true", help="Minta kata sandi di terminal, abaikan DB_PASSWORD tersimpan.")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Port web harus berada antara 1 dan 65535.")
    try:
        pengaturan = baca_pengaturan(args.proyek)
    except ValueError as galat:
        parser.error(str(galat))
    if args.tanya_sandi or not pengaturan.password:
        pengaturan = replace(pengaturan, password=getpass.getpass("Kata sandi MySQL app_service: "))
    print(f"Buka http://127.0.0.1:{args.port}")
    print("MySQL: secure_academic_lab, akun app_service. Hentikan dengan Ctrl+C.")
    uvicorn.run(buat_aplikasi(pengaturan), host="127.0.0.1", port=args.port, access_log=False)


if __name__ == "__main__":
    main()
