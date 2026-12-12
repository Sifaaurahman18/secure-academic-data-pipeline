"""Gunakan .env proyek induk; folder demo tidak menyimpan kredensial."""

from dataclasses import dataclass, field
from pathlib import Path
import os

from dotenv import dotenv_values


@dataclass(frozen=True)
class Pengaturan:
    host: str = "127.0.0.1"
    port: int = 3306
    password: str = field(default="", repr=False)
    proyek: Path | None = None
    user: str = field(default="app_service", init=False)
    database: str = field(default="secure_academic_lab", init=False)


def cari_proyek(lokasi: Path | None = None) -> Path:
    if lokasi is not None:
        kandidat = [lokasi.resolve()]
    else:
        folder = Path(__file__).resolve().parent
        kandidat = [Path.cwd(), *Path.cwd().parents, *folder.parents]
        for induk in folder.parents:
            kandidat.append(induk / "04_Proyek dan Praktikum" / "secure-academic-data-pipeline")
    for akar in kandidat:
        if (akar / "api").is_dir() and (akar / "pipeline").is_dir():
            return akar
    raise ValueError(
        "Proyek tidak ditemukan. Salin folder demo_sql_injection ke starter/ "
        "dalam secure-academic-data-pipeline, atau gunakan --proyek PATH_PROYEK."
    )


def baca_pengaturan(lokasi: Path | None = None) -> Pengaturan:
    proyek = cari_proyek(lokasi)
    env = dotenv_values(proyek / ".env")

    def nilai(nama: str, awal: str) -> str:
        return os.environ.get(nama, str(env.get(nama) or awal))

    host = nilai("DB_HOST", "127.0.0.1")
    if host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Demo ini memakai MySQL lokal. Atur DB_HOST ke 127.0.0.1 atau localhost.")
    try:
        port = int(nilai("DB_PORT", "3306"))
    except ValueError as galat:
        raise ValueError("DB_PORT harus berupa angka, misalnya 3306.") from galat
    if not 1 <= port <= 65535:
        raise ValueError("DB_PORT harus berada antara 1 dan 65535.")
    password = nilai("DB_PASSWORD", "")
    if password.startswith("__GANTI_"):
        password = ""
    return Pengaturan(host=host, port=port, password=password, proyek=proyek)
