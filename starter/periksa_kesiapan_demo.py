"""Pra-terbang kesiapan demonstrasi — Pertemuan 15.

Alat ini menjawab satu pertanyaan sebelum Anda maju presentasi: **apakah paket
ini aman diserahkan dan dapat dijalankan ulang oleh orang lain?** Alat ini tidak
menguji ulang kontrol keamanan — itu pekerjaan pemeriksa integrasi (P11) dan
pengumpul bukti (P14). Alat ini memeriksa hal yang khusus untuk demonstrasi dan
serah-terima: sanitasi rahasia, reproduksibilitas dari petunjuk, dan
kelengkapan paket menurut Definition of Done.

Menjalankan, dari folder proyek:

    python "starter/periksa_kesiapan_demo.py"

Empat bagian:

    1. Sanitasi serah-terima   tidak ada rahasia yang ikut terbawa
    2. Reproduksibilitas       petunjuk ada, dan alur menghasilkan hasil sama
    3. Kelengkapan paket        berkas yang dijanjikan Definition of Done ada
    4. Kesiapan alat demo       pemeriksa yang akan Anda jalankan live tersedia

Alat ini tidak membutuhkan MySQL. Yang dikerjakannya hanya membaca berkas dan menjalankan
langkah pipeline yang bebas basis data; tidak ada yang diubah permanen.

Lolosnya pra-terbang bukan jaminan presentasi yang baik — itu urusan latihan
dan cerita Anda. Pra-terbang hanya memastikan paketnya tidak akan mempermalukan Anda
karena sebab yang dapat dicegah: rahasia bocor, demo tak jalan, berkas hilang.
"""

from __future__ import annotations

import io
import re
import sys
from contextlib import redirect_stdout
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

STARTER = Path(__file__).resolve().parent


def _cari_proyek() -> Path | None:
    """Temukan akar proyek secure-academic-data-pipeline.

    Dicari berurutan: folder kerja saat ini beserta folder di atasnya (skrip
    dijalankan dari akar proyek), folder di atas skrip ini (skrip ditaruh di
    <proyek>/starter/), lalu susunan folder mata kuliah, yaitu
    03_Materi Pertemuan/<pertemuan>/starter/ bersebelahan dengan
    04_Proyek dan Praktikum/.
    """
    kandidat = [Path.cwd(), *Path.cwd().parents, *STARTER.parents]
    if len(STARTER.parents) > 2:
        kandidat.append(STARTER.parents[2] / "04_Proyek dan Praktikum" / "secure-academic-data-pipeline")
    return next((k for k in kandidat if (k / "api").is_dir() and (k / "pipeline").is_dir()), None)


PROYEK = _cari_proyek()

if PROYEK is None:  # pragma: no cover
    print("GAGAL: folder proyek secure-academic-data-pipeline tidak ditemukan.")
    print("Jalankan skrip ini dari akar proyek, misalnya:")
    print("    cd secure-academic-data-pipeline")
    print(f"    python starter/{Path(__file__).name}")
    raise SystemExit(1)

sys.path.insert(0, str(PROYEK))

# Pola rahasia: runtutan panjang mirip kunci, dan pasangan password=... terisi.
POLA_TOKEN = re.compile(r"\b[A-Za-z0-9_\-]{32,}\b")
POLA_SANDI = re.compile(r"(?i)\b(password|passwd|pwd|secret|token|api[_-]?key)\s*[=:]\s*[^\s,;)'\"]+")
PENANDA_AMAN = ("__GANTI", "127.0.0.1", "localhost", "secure_academic_lab",
                "app_service", "operator_pipeline")


class Temuan(Exception):
    """Satu syarat kesiapan belum terpenuhi."""


def bagian(judul: str) -> None:
    print(f"\n{judul}")
    print("-" * len(judul))


def lapor(ok: bool, teks: str, catatan: str = "") -> bool:
    tanda = "  OK  " if ok else " BELUM"
    print(f"[{tanda}] {teks}" + (f" — {catatan}" if catatan else ""))
    return ok


def _mengandung_rahasia(teks: str, pola_sandi: bool = False) -> str | None:
    """Kembalikan potongan mencurigakan bila ada, selain penanda yang aman.

    `pola_sandi` hanya dinyalakan untuk berkas SQL, tempat `IDENTIFIED BY '...'`
    berarti kata sandi harfiah. Pada kode Python, `password=<pemanggilan>` atau
    `password=[RAHASIA]` adalah kode yang membaca atau menyensor rahasia, bukan
    rahasia itu sendiri — menyalakan pola itu di sana hanya menghasilkan
    peringatan palsu.
    """
    if pola_sandi:
        for cocok in POLA_SANDI.finditer(teks):
            petikan = cocok.group(0)
            nilai = petikan.split("=", 1)[-1].split(":", 1)[-1].strip().strip("'\"")
            if any(a in petikan for a in PENANDA_AMAN):
                continue
            # nilai yang berupa pemanggilan/ekspresi kode, bukan literal rahasia
            if nilai.startswith(("[", "{", "os.", "konfigurasi", "%")) or "(" in nilai:
                continue
            return petikan[:40]
    for cocok in POLA_TOKEN.finditer(teks):
        petikan = cocok.group(0)
        if any(a in petikan for a in PENANDA_AMAN):
            continue
        # abaikan ringkasan heksadesimal (checksum), bukan rahasia
        if re.fullmatch(r"[0-9a-f]{32,64}", petikan):
            continue
        # abaikan pengenal kode yang panjang (huruf kecil dan garis bawah saja)
        if re.fullmatch(r"[a-z_]{32,}", petikan):
            continue
        return petikan[:40]
    return None


# ---------------------------------------------------------------------
# 1. Sanitasi serah-terima
# ---------------------------------------------------------------------


def periksa_sanitasi() -> list[bool]:
    bagian("1. Sanitasi serah-terima — tidak ada rahasia yang ikut")
    hasil = []

    # .env.example hanya boleh berisi penanda, bukan nilai rahasia.
    contoh = PROYEK / ".env.example"
    bersih = True
    keterangan = ""
    if not contoh.exists():
        bersih, keterangan = False, ".env.example tidak ditemukan"
    else:
        penanda = ("PASSWORD", "SECRET", "API_KEY", "TOKEN")
        for baris in contoh.read_text(encoding="utf-8").splitlines():
            baris = baris.strip()
            if not baris or baris.startswith("#") or "=" not in baris:
                continue
            nama, nilai = (x.strip() for x in baris.split("=", 1))
            atas = nama.upper()
            if atas.endswith(("_PATH", "_DIR")) or not any(t in atas for t in penanda):
                continue
            if nilai and not nilai.startswith("__GANTI"):
                bersih, keterangan = False, f"{nama} terisi nilai"
                break
    hasil.append(lapor(bersih, ".env.example hanya memuat penanda", keterangan))

    # roles.sql harus kembali memakai penanda kata sandi.
    roles = PROYEK / "database" / "roles.sql"
    roles_ok = not roles.exists() or "__GANTI" in roles.read_text(encoding="utf-8")
    hasil.append(lapor(roles_ok, "roles.sql memakai penanda kata sandi",
                       "" if roles_ok else "ganti kata sandi terisi dengan __GANTI"))

    # .env boleh ada saat bekerja, ASALKAN terdaftar pada .gitignore sehingga
    # tidak ikut terbawa ke paket. Yang berbahaya bukan keberadaannya di sini,
    # melainkan ikut tersalinnya ke paket yang diserahkan.
    gitignore = PROYEK / ".gitignore"
    env_aman = True
    ket = ""
    if (PROYEK / ".env").exists():
        terdaftar = gitignore.exists() and ".env" in gitignore.read_text(encoding="utf-8")
        env_aman = terdaftar
        ket = "" if terdaftar else ".env ada tetapi TIDAK di .gitignore — akan ikut terbawa"
    else:
        ket = ".env tidak ada di folder kerja"
    hasil.append(lapor(env_aman, ".env tidak akan ikut ke paket", ket))

    # Pindai kode dan SQL yang akan dibagikan untuk rahasia terisi.
    bocor = []
    for pola in ("api/*.py", "pipeline/*.py", "database/*.sql", "tools/*.py"):
        sql = pola.endswith(".sql")
        for berkas in PROYEK.glob(pola):
            temuan = _mengandung_rahasia(berkas.read_text(encoding="utf-8", errors="ignore"), pola_sandi=sql)
            if temuan:
                bocor.append(f"{berkas.name}: {temuan}")
    hasil.append(lapor(not bocor, "kode dan SQL bebas rahasia terisi",
                       "" if not bocor else "; ".join(bocor[:3])))

    # Log yang akan disertakan tidak boleh memuat rahasia.
    log_bocor = []
    for berkas in (PROYEK / "logs").glob("*.log"):
        temuan = _mengandung_rahasia(berkas.read_text(encoding="utf-8", errors="ignore"))
        if temuan:
            log_bocor.append(f"{berkas.name}: {temuan}")
    hasil.append(lapor(not log_bocor, "log bebas rahasia",
                       "" if not log_bocor else "; ".join(log_bocor[:3])))
    return hasil


# ---------------------------------------------------------------------
# 2. Reproduksibilitas dari petunjuk
# ---------------------------------------------------------------------


def periksa_reproduksibilitas() -> list[bool]:
    bagian("2. Reproduksibilitas — orang lain dapat menjalankannya")
    hasil = []

    readme = PROYEK / "README.md"
    ada_readme = readme.exists()
    hasil.append(lapor(ada_readme, "README paket ada"))
    if ada_readme:
        teks = readme.read_text(encoding="utf-8")
        menyebut = "pipeline" in teks.lower() and ("periksa_aset" in teks or "requirements" in teks)
        hasil.append(lapor(menyebut, "README menyebut cara menjalankan"))

    # Alur bebas basis data dapat direproduksi: dua jalan, satu hash.
    try:
        from pipeline import konfigurasi, keutuhan, validasi
        with redirect_stdout(io.StringIO()):
            validasi.jalankan(); a = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
            validasi.jalankan(); b = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
        banding = keutuhan.hitung_sha256(konfigurasi.BERKAS_PEMBANDING)
        hasil.append(lapor(a == b, "pipeline menghasilkan hasil yang sama tiap jalan"))
        hasil.append(lapor(a == banding, "hasil cocok dengan berkas pembanding"))
    except NotImplementedError:
        lapor(False, "reproduksibilitas pipeline", "TODO P10 belum selesai — selesaikan dahulu")
        hasil.append(False)
    except Exception as g:  # pragma: no cover
        lapor(False, "reproduksibilitas pipeline", f"galat ({type(g).__name__})")
        hasil.append(False)
    return hasil


# ---------------------------------------------------------------------
# 3. Kelengkapan paket
# ---------------------------------------------------------------------


def periksa_kelengkapan() -> list[bool]:
    bagian("3. Kelengkapan paket — yang dijanjikan Definition of Done")
    wajib = [
        ("dataset sintetik", "data/processed/akademik_sintetik_bersih.csv"),
        ("manifest checksum", "data/manifest.sha256"),
        ("schema MySQL", "database/schema.sql"),
        ("role dan privilege", "database/roles.sql"),
        ("konfigurasi contoh", ".env.example"),
        ("daftar pustaka", "requirements.txt"),
        ("panduan reproduksi", "README.md"),
        ("starter API", "api/main.py"),
        ("pipeline", "pipeline/validasi.py"),
        ("pengujian", "tests/test_api.py"),
    ]
    hasil = []
    for nama, jalur in wajib:
        hasil.append(lapor((PROYEK / jalur).exists(), nama, jalur))
    return hasil


# ---------------------------------------------------------------------
# 4. Kesiapan alat demonstrasi
# ---------------------------------------------------------------------


def periksa_alat_demo() -> list[bool]:
    bagian("4. Kesiapan alat demonstrasi — yang dijalankan live")
    # Alat dicari di folder starter/ proyek (tempat yang diminta worksheet), di
    # folder skrip ini, lalu pada susunan folder mata kuliah.
    materi = STARTER.parents[1] if len(STARTER.parents) > 1 else STARTER
    alat = [
        ("pemeriksa integrasi (kontrol menyatu)", "periksa_integrasi_p11.py",
         "P11 - Integrasi Secure Academic Data Pipeline"),
        ("pengumpul bukti (uji positif dan negatif)", "kumpulkan_bukti_p14.py",
         "P14 - Pengujian Keamanan Terintegrasi"),
    ]
    hasil = []
    for nama, berkas, pertemuan in alat:
        tempat = [PROYEK / "starter" / berkas, STARTER / berkas, materi / pertemuan / "starter" / berkas]
        hasil.append(lapor(any(t.exists() for t in tempat), nama))
    print("\n  Tunjukkan kegagalan secara aman lewat gerbang keutuhan (P10): ubah satu")
    print("  nilai pada berkas mentah, jalankan pipeline, perlihatkan penolakannya,")
    print("  lalu pulihkan dengan `python tools/buat_dataset.py`.")
    return hasil


def main() -> None:
    print("PRA-TERBANG KESIAPAN DEMONSTRASI — PERTEMUAN 15")
    print(f"Folder proyek: {PROYEK}")

    semua = []
    semua += periksa_sanitasi()
    semua += periksa_reproduksibilitas()
    semua += periksa_kelengkapan()
    semua += periksa_alat_demo()

    ok = sum(1 for x in semua if x)
    total = len(semua)
    print(f"\nKesiapan: {ok} dari {total} syarat terpenuhi.")
    if ok == total:
        print("PAKET SIAP DIDEMONSTRASIKAN DAN DISERAHKAN.")
        print("Sisanya bukan urusan alat ini: latih ceritanya, dan jujurlah tentang")
        print("risiko residual saat mempertahankannya.")
    else:
        print("BELUM SIAP. Lengkapi butir yang bertanda BELUM di atas sebelum presentasi.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
