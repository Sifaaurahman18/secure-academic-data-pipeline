"""Contoh lengkap kriptografi terapan — Pertemuan 5.

Berkas ini adalah **contoh yang sudah jadi**, bukan tugas. Bacalah dan
jalankan untuk melihat perilaku setiap mekanisme sebelum mengerjakan
`jawaban_p05.py`.

Tiga mekanisme yang dicontohkan:

    1. password hashing  - untuk kata sandi, tidak dapat dikembalikan
    2. enkripsi simetris - untuk data yang perlu dibaca kembali
    3. MAC               - untuk membuktikan pesan tidak diubah pihak lain

Menjalankan:

    python starter/contoh_kriptografi.py

Seluruh contoh memakai data buatan. Tidak ada algoritma kriptografi yang
dibuat sendiri; semuanya memakai pustaka tepercaya.
"""

from __future__ import annotations

import hashlib
import hmac
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BERKAS_KUNCI = Path(__file__).resolve().parent / "secrets" / "kunci_latihan.key"


def judul(teks: str) -> None:
    print(f"\n{'=' * 68}\n{teks}\n{'=' * 68}")


def baris(label: str, nilai: object) -> None:
    print(f"  {label:<30}: {nilai}")


# ---------------------------------------------------------------------------
# 1. Password hashing dengan Argon2
# ---------------------------------------------------------------------------

def contoh_password_hashing() -> None:
    judul("1. PASSWORD HASHING — untuk kata sandi")
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError

    ph = PasswordHasher()
    kata_sandi = "kata-sandi-latihan-yang-panjang"

    hash_pertama = ph.hash(kata_sandi)
    hash_kedua = ph.hash(kata_sandi)

    baris("Kata sandi", kata_sandi)
    baris("Hash pertama", hash_pertama[:58] + "...")
    baris("Hash kedua", hash_kedua[:58] + "...")
    baris("Kedua hash sama?", "YA" if hash_pertama == hash_kedua else "TIDAK")

    print(
        "\n  Kata sandi yang sama menghasilkan hash berbeda karena setiap hash\n"
        "  memakai salt acak. Akibatnya dua pengguna dengan kata sandi sama\n"
        "  tidak dapat dikenali dari basis datanya."
    )

    print()
    baris("Verifikasi kata sandi benar", ph.verify(hash_pertama, kata_sandi))
    try:
        ph.verify(hash_pertama, "kata-sandi-yang-salah")
        baris("Verifikasi kata sandi salah", "BERHASIL — ini tidak boleh terjadi")
    except VerifyMismatchError:
        baris("Verifikasi kata sandi salah", "ditolak, sesuai harapan")

    print(
        "\n  Perhatikan: tidak ada satu pun cara mengembalikan hash menjadi kata\n"
        "  sandi. Sistem hanya dapat memeriksa kecocokan, dan memang hanya itu\n"
        "  yang dibutuhkan."
    )


# ---------------------------------------------------------------------------
# 2. Enkripsi simetris dengan Fernet
# ---------------------------------------------------------------------------

def muat_atau_buat_kunci() -> bytes:
    """Membaca kunci dari berkas, membuatnya bila belum ada.

    Kunci tidak pernah ditulis di dalam kode. Berkasnya berada di folder
    `secrets/` yang sudah terdaftar pada .gitignore.
    """
    from cryptography.fernet import Fernet

    if BERKAS_KUNCI.exists():
        return BERKAS_KUNCI.read_bytes().strip()

    BERKAS_KUNCI.parent.mkdir(parents=True, exist_ok=True)
    kunci = Fernet.generate_key()
    BERKAS_KUNCI.write_bytes(kunci)
    return kunci


def contoh_enkripsi() -> None:
    judul("2. ENKRIPSI SIMETRIS — untuk data yang perlu dibaca kembali")
    from cryptography.fernet import Fernet, InvalidToken

    kunci = muat_atau_buat_kunci()
    f = Fernet(kunci)

    pesan = "Catatan pendampingan mahasiswa MHS-SYN-0007 (data latihan)."
    sandi_pertama = f.encrypt(pesan.encode("utf-8"))
    sandi_kedua = f.encrypt(pesan.encode("utf-8"))

    lokasi = (
        BERKAS_KUNCI.relative_to(Path.cwd())
        if BERKAS_KUNCI.is_relative_to(Path.cwd())
        else BERKAS_KUNCI.name
    )
    baris("Lokasi kunci", lokasi)
    baris("Panjang kunci", f"{len(kunci)} byte")
    baris("Pesan asli", pesan[:46] + "...")
    baris("Hasil enkripsi ke-1", sandi_pertama[:46].decode() + "...")
    baris("Hasil enkripsi ke-2", sandi_kedua[:46].decode() + "...")
    baris("Kedua hasil sama?", "YA" if sandi_pertama == sandi_kedua else "TIDAK")

    print(
        "\n  Pesan yang sama menghasilkan ciphertext berbeda karena setiap\n"
        "  enkripsi memakai nilai acak baru. Bila hasilnya selalu sama, pengamat\n"
        "  dapat mengetahui dua pesan berisi hal yang sama tanpa membukanya."
    )

    print()
    baris("Hasil dekripsi", f.decrypt(sandi_pertama).decode("utf-8")[:44] + "...")

    kunci_lain = Fernet.generate_key()
    try:
        Fernet(kunci_lain).decrypt(sandi_pertama)
        baris("Dekripsi dengan kunci lain", "BERHASIL — ini tidak boleh terjadi")
    except InvalidToken:
        baris("Dekripsi dengan kunci lain", "ditolak, sesuai harapan")

    rusak = bytearray(sandi_pertama)
    rusak[-6] = rusak[-6] ^ 0x01
    try:
        f.decrypt(bytes(rusak))
        baris("Dekripsi ciphertext diubah", "BERHASIL — ini tidak boleh terjadi")
    except InvalidToken:
        baris("Dekripsi ciphertext diubah", "ditolak, sesuai harapan")

    print(
        "\n  Perhatikan hasil terakhir. Fernet tidak hanya merahasiakan, tetapi\n"
        "  juga menolak ciphertext yang diubah. Kerahasiaan dan keutuhan datang\n"
        "  bersama; tidak semua mekanisme enkripsi memberikan keduanya."
    )


# ---------------------------------------------------------------------------
# 3. Hash biasa dibandingkan MAC
# ---------------------------------------------------------------------------

def contoh_keutuhan() -> None:
    judul("3. HASH DAN MAC — untuk membuktikan pesan tidak diubah")

    pesan = b"nilai_akhir=78;kode_mk=SSD1033"
    pesan_diubah = b"nilai_akhir=95;kode_mk=SSD1033"

    print("  a. Hash biasa (SHA-256)\n")
    baris("Hash pesan asli", hashlib.sha256(pesan).hexdigest()[:40] + "...")
    baris("Hash pesan diubah", hashlib.sha256(pesan_diubah).hexdigest()[:40] + "...")
    print(
        "\n  Hash mendeteksi perubahan. Tetapi siapa pun dapat menghitung hash\n"
        "  baru untuk pesan yang sudah diubah, lalu mengganti hash lamanya.\n"
        "  Hash saja tidak membuktikan siapa yang membuatnya."
    )

    print("\n  b. MAC (HMAC-SHA256) dengan kunci bersama\n")
    kunci = muat_atau_buat_kunci()
    tanda = hmac.new(kunci, pesan, hashlib.sha256).hexdigest()
    baris("Tanda keutuhan", tanda[:40] + "...")

    sah = hmac.compare_digest(tanda, hmac.new(kunci, pesan, hashlib.sha256).hexdigest())
    palsu = hmac.compare_digest(tanda, hmac.new(kunci, pesan_diubah, hashlib.sha256).hexdigest())
    baris("Verifikasi pesan asli", "sah" if sah else "ditolak")
    baris("Verifikasi pesan diubah", "sah" if palsu else "ditolak, sesuai harapan")

    print(
        "\n  Tanpa kunci, pihak lain tidak dapat membuat tanda yang sah. Karena\n"
        "  itu MAC membuktikan dua hal sekaligus: pesan tidak berubah, dan\n"
        "  pembuatnya memiliki kunci yang sama."
    )
    print(
        "\n  Perbandingan memakai hmac.compare_digest, bukan tanda sama dengan.\n"
        "  Perbandingan biasa berhenti pada karakter pertama yang berbeda, dan\n"
        "  selisih waktunya dapat dipakai menebak tanda yang benar sedikit demi\n"
        "  sedikit."
    )


def main() -> None:
    print("CONTOH KRIPTOGRAFI TERAPAN — PERTEMUAN 5")
    print("Mata Kuliah Keamanan Data (SSD1033)")
    try:
        contoh_password_hashing()
        contoh_enkripsi()
        contoh_keutuhan()
    except ImportError as galat:
        print(f"\nGAGAL: pustaka belum terpasang ({galat.name}).")
        print(f"  Python yang menjalankan skrip ini: {sys.executable}")
        print(f'  Pasang dengan Python yang sama: "{sys.executable}" -m pip install argon2-cffi cryptography')
        raise SystemExit(1)

    judul("RINGKASAN PEMILIHAN MEKANISME")
    print(
        "  Kata sandi             -> password hashing (Argon2)\n"
        "                          tidak perlu dikembalikan, jadi jangan dienkripsi\n\n"
        "  Data yang dibaca ulang -> enkripsi simetris (Fernet)\n"
        "                          perlu dikembalikan, jadi kuncinya wajib dijaga\n\n"
        "  Bukti tidak berubah    -> MAC (HMAC-SHA256)\n"
        "                          hash saja tidak membuktikan siapa pembuatnya\n"
    )
    print("CONTOH SELESAI")


if __name__ == "__main__":
    main()
