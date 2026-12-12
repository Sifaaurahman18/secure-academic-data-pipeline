"""Lembar jawaban praktikum Pertemuan 5.

Lengkapi tiga bagian bertanda TODO. Setiap bagian berisi dua fungsi pendek.
Baca `contoh_kriptografi.py` terlebih dahulu; seluruh pola yang dibutuhkan
sudah ada di sana.

Setelah selesai, jalankan pemeriksa:

    python starter/periksa_hasil_p05.py

> JANGAN menuliskan kunci atau kata sandi apa pun di dalam berkas ini.
> Kunci dibaca dari berkas melalui fungsi `muat_kunci()` yang sudah
> disediakan. Pemeriksa akan menolak berkas yang memuat kunci tertulis.

Jangan mengubah nama fungsi maupun jumlah parameternya. Pemeriksa
memanggilnya berdasarkan nama.
"""

from __future__ import annotations

import hashlib
import hmac
from pathlib import Path

BERKAS_KUNCI = Path(__file__).resolve().parent / "secrets" / "kunci_latihan.key"


def muat_kunci() -> bytes:
    """Membaca kunci dari berkas, membuatnya bila belum ada.

    Sudah disediakan. Perhatikan bahwa kunci tidak pernah muncul di dalam
    kode, dan berkasnya berada di folder yang sudah didaftarkan pada
    .gitignore.
    """
    from cryptography.fernet import Fernet

    if BERKAS_KUNCI.exists():
        return BERKAS_KUNCI.read_bytes().strip()
    BERKAS_KUNCI.parent.mkdir(parents=True, exist_ok=True)
    kunci = Fernet.generate_key()
    BERKAS_KUNCI.write_bytes(kunci)
    return kunci


# ===========================================================================
# TODO 1 — Kata sandi
#
# Petugas laboratorium menyimpan kata sandi akun praktikum. Kata sandi tidak
# pernah perlu ditampilkan kembali; sistem hanya perlu memeriksa kecocokan.
#
# Pakai argon2.PasswordHasher.
# ===========================================================================

def simpan_kata_sandi(kata_sandi: str) -> str:
    """Mengembalikan bentuk simpan dari kata sandi.

    Hasilnya adalah teks yang boleh disimpan di basis data.
    """
    from argon2 import PasswordHasher

    return PasswordHasher().hash(kata_sandi)


def periksa_kata_sandi(bentuk_simpan: str, kata_sandi: str) -> bool:
    """Mengembalikan True bila kata sandi cocok, False bila tidak.

    Perhatikan: fungsi ini harus mengembalikan False untuk kata sandi yang
    salah, bukan melempar galat. Pikirkan mengapa perilaku itu yang
    diinginkan pada halaman login.
    """
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError

    try:
        return PasswordHasher().verify(bentuk_simpan, kata_sandi)
    except VerifyMismatchError:
        return False


# ===========================================================================
# TODO 2 — Data yang perlu dibaca kembali
#
# Catatan pendampingan perlu dirahasiakan, tetapi konselor harus dapat
# membukanya kembali. Berbeda dari kata sandi, data ini memang perlu
# dikembalikan ke bentuk semula.
#
# Pakai cryptography.fernet.Fernet.
# ===========================================================================

def enkripsi(kunci: bytes, teks: str) -> bytes:
    """Mengembalikan bentuk terenkripsi dari teks."""
    from cryptography.fernet import Fernet

    return Fernet(kunci).encrypt(teks.encode("utf-8"))


def dekripsi(kunci: bytes, sandi: bytes) -> str:
    """Mengembalikan teks semula dari bentuk terenkripsi."""
    from cryptography.fernet import Fernet

    return Fernet(kunci).decrypt(sandi).decode("utf-8")


# ===========================================================================
# TODO 3 — Bukti pesan tidak diubah
#
# Berkas nilai dikirim antarbagian. Penerima perlu yakin isinya tidak diubah
# di tengah jalan, dan bahwa tandanya dibuat pihak yang memegang kunci.
#
# Pakai hmac dan hashlib dari pustaka standar.
# ===========================================================================

def tanda_keutuhan(kunci: bytes, pesan: bytes) -> str:
    """Mengembalikan tanda keutuhan pesan dalam bentuk heksadesimal."""
    return hmac.new(kunci, pesan, hashlib.sha256).hexdigest()


def verifikasi_keutuhan(kunci: bytes, pesan: bytes, tanda: str) -> bool:
    """Mengembalikan True bila tanda cocok dengan pesan.

    Gunakan hmac.compare_digest, bukan tanda sama dengan biasa. Alasannya
    dijelaskan pada contoh dan wajib Anda tuliskan pada worksheet.
    """
    return hmac.compare_digest(tanda_keutuhan(kunci, pesan), tanda)


if __name__ == "__main__":
    print("Berkas ini berisi jawaban praktikum, bukan program yang dijalankan sendiri.")
    print("Jalankan pemeriksa: python starter/periksa_hasil_p05.py")
