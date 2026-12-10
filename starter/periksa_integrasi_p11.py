"""Pemeriksaan integrasi Pertemuan 11 — setiap sambungan alur end-to-end.

Berbeda dari pemeriksa pertemuan sebelumnya, skrip ini **tidak menguji satu
komponen**. Skrip ini menguji *seam* — sambungan tempat dua komponen bertemu — pada
alur dari berkas mentah sampai jawaban API. Kegagalan integrasi bersarang di
sambungan, bukan di dalam komponen, dan hanya terlihat ketika alur ditempuh
utuh.

Menjalankan, dari folder mana pun:

    python "starter/periksa_integrasi_p11.py"

Yang diperiksa, berurutan mengikuti arah data mengalir:

    1. Konfigurasi tunggal    satu .env, satu DB_NAME, dua akun terpisah
    2. Seam pipeline          berkas mentah -> processed, cocok pembanding
    3. Reproduksibilitas      dua kali jalan menghasilkan hash yang sama
    4. Seam basis data        app_service membaca view; operator_pipeline terpisah
    5. Seam API               /sehat, /nilai berkunci, BOLA ditutup, sel kecil disembunyikan
    6. Promosi                catatan batch dan data pada view cocok (baca saja)

Bagian 1 sampai 3 tidak membutuhkan MySQL. Bagian 4 membutuhkan MySQL menyala.
Bagian 5 membutuhkan MySQL, kunci API pada .env, dan starter API yang kelima
TODO-nya sudah selesai (P09). Bagian yang syaratnya tidak terpenuhi dilewati
dengan keterangan, bukan dianggap gagal — kecuali BOLA yang terbuka, yang
memang kegagalan integrasi dan dilaporkan sebagaimana adanya.

Efek samping: menulis ulang `data/processed/hasil_pipeline.csv`, menambah satu
berkas karantina, dan menambah beberapa baris `log_aktivitas` (log bersifat
tambah-saja, ini wajar). Tidak ada tabel yang dibuat, diubah, atau dihapus.

Lolosnya pemeriksa adalah syarat kesiapan tahap 3, bukan nilainya.
"""

from __future__ import annotations

import io
import sys
import warnings
from contextlib import redirect_stdout
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

warnings.filterwarnings("ignore", message=".*httpx.*")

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

# Kode mahasiswa milik kunci mahasiswa, dan kode milik orang lain untuk BOLA.
# Keduanya ada pada dataset sintetik.
KODE_SENDIRI = "MHS-SYN-0002"
KODE_ORANG_LAIN = "MHS-SYN-0004"


class Gagal(Exception):
    """Satu sambungan tidak terbukti bekerja."""


class Lewati(Exception):
    """Syarat sebuah sambungan belum terpenuhi; bukan kegagalan."""


def bagian(judul: str) -> None:
    print(f"\n{judul}")
    print("-" * len(judul))


def lapor(label: str, nilai: str) -> None:
    print(f"  {label:<46} {nilai}")


def harus(benar: bool, pesan: str) -> None:
    if not benar:
        raise Gagal(pesan)


def _diam(fungsi, *argumen):
    """Jalankan sesuatu tanpa membocorkan keluaran layarnya ke laporan."""
    with redirect_stdout(io.StringIO()):
        return fungsi(*argumen)


# ---------------------------------------------------------------------
# 1. Konfigurasi tunggal
# ---------------------------------------------------------------------


def periksa_konfigurasi():
    bagian("1. Konfigurasi tunggal — satu .env, dua akun terpisah")

    from pipeline import konfigurasi as pipa
    from api import konfigurasi as apikonf

    harus(
        pipa.DB_NAME == apikonf.DB_NAME,
        "pipeline dan API menunjuk DB_NAME yang berbeda "
        f"({pipa.DB_NAME!r} vs {apikonf.DB_NAME!r}). Satukan ke satu .env di akar proyek",
    )
    lapor("pipeline dan API menunjuk basis data yang sama", apikonf.DB_NAME)

    harus(
        pipa.DB_USER != apikonf.DB_USER,
        "pipeline dan API memakai akun yang sama "
        f"({apikonf.DB_USER!r}). Integrasi menyatukan konfigurasi, bukan identitas",
    )
    lapor("akun terpisah", f"API={apikonf.DB_USER}, pipeline={pipa.DB_USER}")

    # Hanya variabel yang membawa rahasia yang diperiksa. Nilai konfigurasi
    # biasa seperti DB_HOST memang boleh terisi pada berkas contoh.
    penanda_rahasia = ("PASSWORD", "SECRET", "API_KEY", "TOKEN", "KEY")
    contoh = PROYEK / ".env.example"
    harus(contoh.exists(), ".env.example tidak ditemukan; paket belum lengkap")
    for baris in contoh.read_text(encoding="utf-8").splitlines():
        baris = baris.strip()
        if not baris or baris.startswith("#") or "=" not in baris:
            continue
        nama, nilai = (bagian.strip() for bagian in baris.split("=", 1))
        atas = nama.upper()
        # Jalur dan folder menyimpan lokasi berkas kunci, bukan kuncinya.
        if atas.endswith(("_PATH", "_DIR")):
            continue
        if not any(tanda in atas for tanda in penanda_rahasia):
            continue
        harus(
            not nilai or nilai.startswith("__GANTI"),
            f".env.example memuat nilai rahasia yang sudah terisi pada {nama}; "
            "variabel rahasia hanya boleh berisi penanda __GANTI",
        )
    lapor(".env.example bersih dari nilai rahasia", "ya")

    harus((PROYEK / "requirements.txt").exists(), "requirements.txt tidak ditemukan")
    lapor("requirements.txt tersedia", "ya")


# ---------------------------------------------------------------------
# 2. Seam pipeline  +  3. Reproduksibilitas
# ---------------------------------------------------------------------


def periksa_seam_pipeline():
    bagian("2. Seam pipeline — berkas mentah ke processed")

    from pipeline import konfigurasi, keutuhan, validasi

    kode = _diam(validasi.jalankan)
    harus(kode == 0, "python -m pipeline.validasi berakhir dengan galat")

    hasil = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
    pembanding = keutuhan.hitung_sha256(konfigurasi.BERKAS_PEMBANDING)
    harus(
        hasil == pembanding,
        "hasil pipeline belum sama dengan berkas pembanding. Selesaikan TODO "
        "P10 lebih dahulu; integrasi menyatukan komponen yang sudah benar",
    )
    lapor("pipeline menghasilkan keluaran yang benar", hasil[:16] + "...")

    bagian("3. Reproduksibilitas — dua kali jalan, satu hash")
    _diam(validasi.jalankan)
    kedua = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
    harus(
        hasil == kedua,
        "dua kali menjalankan pipeline menghasilkan berkas berbeda; "
        "alur belum dapat direproduksi",
    )
    lapor("dua kali dijalankan, hasilnya sama", "ya")


# ---------------------------------------------------------------------
# 4. Seam basis data
# ---------------------------------------------------------------------


def periksa_seam_basis_data():
    bagian("4. Seam basis data — dua akun, satu basis data")

    from api import basis_data as api_db
    from pipeline import basis_data as pipa_db

    try:
        with api_db.koneksi() as sambungan:
            kursor = sambungan.cursor(dictionary=True)
            kursor.execute("SELECT * FROM v_nilai_mahasiswa LIMIT 1")
            baris = kursor.fetchone()
            kursor.close()
    except api_db.BasisDataTidakSiap as galat:
        raise Lewati(f"MySQL belum siap ({galat}). Bagian 4 dan 5 dilewati") from galat

    harus(baris is not None, "view v_nilai_mahasiswa kosong; seed belum dimuat?")
    harus(
        "status_pendampingan" not in baris,
        "view yang dibaca API memuat status_pendampingan; kontrol privasi P04 "
        "tidak bertahan melewati integrasi",
    )
    lapor("app_service membaca view tanpa status_pendampingan", "ya")

    # Akun pipeline terpisah: dapat menulis staging, tidak dapat membaca
    # nilai_akademik. Dibuktikan tanpa menulis data agar staging tetap bersih.
    try:
        with pipa_db.koneksi() as sambungan:
            kursor = sambungan.cursor()
            try:
                kursor.execute("SELECT 1 FROM nilai_akademik LIMIT 1")
                kursor.fetchall()
                terbaca = True
            except Exception:
                terbaca = False
            finally:
                kursor.close()
        harus(
            not terbaca,
            "operator_pipeline dapat membaca nilai_akademik; pemisahan tugas P04 "
            "tidak bertahan melewati integrasi",
        )
        lapor("operator_pipeline tidak dapat membaca nilai_akademik", "ya")
    except pipa_db.BasisDataTidakSiap as galat:
        raise Lewati(f"akun pipeline belum siap ({galat})") from galat


# ---------------------------------------------------------------------
# 5. Seam API
# ---------------------------------------------------------------------


def periksa_seam_api():
    bagian("5. Seam API — kunci, otorisasi objek, dan sel kecil")

    from api import keamanan

    terpasang = keamanan.daftar_kunci_terpasang()
    if "API_KEY_MAHASISWA" not in terpasang or "API_KEY_ANALIS" not in terpasang:
        raise Lewati(
            "kunci API belum lengkap pada .env (butuh API_KEY_MAHASISWA dan "
            "API_KEY_ANALIS). Bagian 5 dilewati"
        )

    try:
        from fastapi.testclient import TestClient
        from api.main import app
    except Exception as galat:  # pragma: no cover - lingkungan tidak lengkap
        raise Lewati(f"starter API tidak dapat dimuat ({galat})") from galat

    kunci_mhs = keamanan.konfigurasi.ambil("API_KEY_MAHASISWA")
    kunci_analis = keamanan.konfigurasi.ambil("API_KEY_ANALIS")
    klien = TestClient(app, raise_server_exceptions=False)

    r = klien.get("/sehat")
    harus(r.status_code == 200, f"GET /sehat menjawab {r.status_code}, seharusnya 200")
    lapor("healthcheck /sehat hidup", "200")

    r = klien.get(f"/nilai/{KODE_SENDIRI}", headers={"X-API-Key": kunci_mhs})
    harus(
        r.status_code == 200,
        f"GET /nilai/{KODE_SENDIRI} dengan kunci mahasiswa menjawab {r.status_code}, "
        "seharusnya 200. Periksa apakah kunci .env cocok dengan keamanan.py",
    )
    isi = r.json()
    harus(isi, "jawaban /nilai kosong; basis data tidak tersambung ke API?")
    harus(
        all("status_pendampingan" not in baris for baris in isi),
        "jawaban API memuat status_pendampingan; kontrol privasi bocor lewat API",
    )
    lapor("mahasiswa membaca catatannya sendiri, tanpa kolom sensitif", "200")

    r = klien.get(f"/nilai/{KODE_ORANG_LAIN}", headers={"X-API-Key": kunci_mhs})
    harus(
        r.status_code != 200,
        f"BOLA TERBUKA: mahasiswa membaca catatan {KODE_ORANG_LAIN} dan memperoleh "
        f"{r.status_code}. Selesaikan TODO 1 otorisasi objek (P09) sebelum integrasi",
    )
    harus(
        r.status_code == 403,
        f"akses lintas objek menjawab {r.status_code}, seharusnya 403",
    )
    lapor("otorisasi objek menutup BOLA", "403")

    r = klien.get("/ringkasan", headers={"X-API-Key": kunci_analis})
    harus(r.status_code == 200, f"GET /ringkasan menjawab {r.status_code}, seharusnya 200")
    sel = r.json()
    disensor = [s for s in sel if s.get("disensor")]
    harus(
        disensor,
        "tidak ada satu pun sel yang disensor pada /ringkasan; penyembunyian sel kecil "
        "P06 tidak berjalan pada laporan API",
    )
    lapor("laporan agregat menyembunyikan sel kecil", f"{len(disensor)} sel disensor")


def periksa_promosi():
    bagian("6. Promosi batch ke tabel utama — bukti setelah promosi")
    from api import basis_data as api_db, konfigurasi as cfg
    try:
        from promosi_p11 import KOLOM, ringkasan_batch
        import mysql.connector
    except ImportError as galat:
        raise Lewati("promosi_p11.py atau mysql-connector-python belum tersedia") from galat
    batch = cfg.ambil("P11_BATCH_ID", "P11-DEMO")
    user = cfg.ambil("PROMOSI_DB_USER", "")
    sandi = cfg.ambil("PROMOSI_DB_PASSWORD", "")
    if not user or not sandi:
        raise Lewati("akun promosi belum dikonfigurasi")
    if user != "promotor_p11" or cfg.DB_HOST not in ("127.0.0.1", "localhost", "::1") or cfg.DB_NAME != "secure_academic_lab":
        raise Gagal("pemeriksaan promosi hanya untuk akun dan basis data lab lokal")
    try:
        with mysql.connector.connect(host=cfg.DB_HOST, port=cfg.DB_PORT, database=cfg.DB_NAME,
                                     user=user, password=sandi) as db:
            with db.cursor(dictionary=True) as k:
                k.execute("SELECT sidik_sha256, jumlah FROM promosi_batch_p11 WHERE batch_id=%s", (batch,))
                catatan = k.fetchone()
                k.execute("SELECT staging_id, " + ", ".join(KOLOM) +
                          " FROM staging_nilai WHERE batch_id=%s ORDER BY staging_id", (batch,))
                baris = k.fetchall()
    except mysql.connector.Error as galat:
        raise Lewati(f"akun atau tabel promosi belum siap ({type(galat).__name__})") from galat
    harus(catatan is not None, f"batch {batch} belum dipromosikan; jalankan langkah peninjauan dan persetujuan")
    harus(baris and catatan["jumlah"] == len(baris), "jumlah staging tidak sesuai catatan promosi")
    harus(catatan["sidik_sha256"] == ringkasan_batch(baris), "isi staging berubah sejak promosi")
    try:
        with api_db.koneksi() as db:
            with db.cursor(dictionary=True) as k:
                for item in baris:
                    k.execute("SELECT record_id, kode_mahasiswa, program_studi, semester, kode_mk, nilai_angka, persentase_kehadiran, status_kelulusan FROM v_nilai_mahasiswa WHERE record_id=%s", (item["record_id"],))
                    tampak = k.fetchone()
                    harus(tampak is not None, "baris batch tidak ditemukan pada view API")
                    for nama in ("record_id", "kode_mahasiswa", "program_studi", "semester", "kode_mk", "nilai_angka", "persentase_kehadiran", "status_kelulusan"):
                        harus(str(tampak[nama]) == str(item[nama]), f"nilai {nama} pada view berbeda dari staging")
    except api_db.BasisDataTidakSiap as galat:
        raise Lewati(f"koneksi API belum siap ({type(galat).__name__})") from galat
    lapor("batch tercatat dan kolom view cocok", f"{batch}: {len(baris)} baris")
    print("  Catatan: view tidak membuka status_pendampingan; kolom itu tidak dibandingkan.")


def main() -> None:
    print("PEMERIKSAAN INTEGRASI PERTEMUAN 11")
    print(f"Folder proyek: {PROYEK}")

    dilewati: list[str] = []
    try:
        periksa_konfigurasi()
        periksa_seam_pipeline()
        for langkah in (periksa_seam_basis_data, periksa_seam_api, periksa_promosi):
            try:
                langkah()
            except Lewati as lewat:
                dilewati.append(str(lewat))
                print(f"  (dilewati) {lewat}")
    except Gagal as galat:
        print(f"\nGAGAL: {galat}")
        raise SystemExit(1)
    except NotImplementedError as galat:
        print(f"\nBELUM SELESAI: {galat}")
        print("  Selesaikan pemeriksa P09 dan P10 lebih dahulu, lalu jalankan lagi.")
        raise SystemExit(1)

    if dilewati:
        print("\nSAMBUNGAN YANG DIPERIKSA HIJAU; sebagian dilewati karena syaratnya")
        print("belum terpenuhi. Lengkapi lalu jalankan lagi untuk menguji seluruh alur.")
    else:
        print("\nSELURUH SAMBUNGAN INTEGRASI PERTEMUAN 11 HIJAU")


if __name__ == "__main__":
    main()
