"""Pengumpul bukti pengujian keamanan — Pertemuan 14.

Alat ini menjalankan sekumpulan uji keamanan positif dan negatif terhadap
sistem terintegrasi Anda, lalu mencetak **matriks risk–control–test–evidence**
dan menuliskan register bukti yang dapat Anda lampirkan pada proyek tahap 4.

Yang dilakukannya:

    - menjalankan tiap uji dari katalog (data, bukan kode tersembunyi);
    - mencatat "yang diharapkan" dan "yang diperoleh" untuk setiap uji;
    - memberi setiap bukti sebuah ID (UJI-xx) yang dapat ditelusuri ke
      risiko dan kontrolnya;
    - menulis `bukti_p14.md`, register bukti berstempel waktu.

Yang **tidak** dilakukannya: memutuskan mana temuan yang penting, bagaimana
memperbaikinya, dan risiko apa yang tersisa. Itu pekerjaan Anda pada worksheet —
dan itulah yang dinilai. Alat ini mengumpulkan bukti; Anda yang menafsirkannya.

Menjalankan, dari folder proyek:

    python "starter/kumpulkan_bukti_p14.py"

Uji yang membutuhkan MySQL atau kunci API dilewati dengan keterangan bila
syaratnya belum ada — bukan dianggap gagal. Uji integritas menyunting berkas
mentah sementara lalu **memulihkannya kembali**; tidak ada berkas yang berubah
permanen, dan tidak ada tabel yang dibuat, diubah, atau dihapus.

Bukti dari alat ini adalah titik awal, bukan seluruh pengujian. Katalog di
bawah menutupi kontrol inti; Anda diminta menambah uji milik sendiri dari
risiko pada threat model kelompok.
"""

from __future__ import annotations

import io
import sys
import warnings
from contextlib import redirect_stdout
from datetime import datetime, timezone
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

KODE_SENDIRI = "MHS-SYN-0002"
KODE_ORANG_LAIN = "MHS-SYN-0004"


class Lewati(Exception):
    """Syarat uji belum terpenuhi; hasil dicatat 'dilewati', bukan gagal."""


def _diam(fungsi, *a):
    with redirect_stdout(io.StringIO()):
        return fungsi(*a)


# ---------------------------------------------------------------------
# Fungsi uji. Masing-masing mengembalikan (lolos: bool, diperoleh: str),
# atau melempar Lewati bila syaratnya belum ada.
# ---------------------------------------------------------------------


def _koneksi_app():
    from api import basis_data as db
    try:
        return db.koneksi(), db
    except db.BasisDataTidakSiap as g:
        raise Lewati(f"MySQL belum siap ({type(g).__name__})") from g


def uji_view_positif():
    """app_service dapat membaca view yang diizinkan."""
    from api import basis_data as db
    try:
        with db.koneksi() as s:
            k = s.cursor()
            k.execute("SELECT COUNT(*) FROM v_nilai_mahasiswa")
            n = k.fetchone()[0]
            k.close()
    except db.BasisDataTidakSiap as g:
        raise Lewati(f"MySQL belum siap ({type(g).__name__})") from g
    return n > 0, f"{n} baris terbaca melalui view"


def uji_tabel_dasar_ditolak():
    """app_service TIDAK dapat membaca tabel nilai_akademik langsung."""
    from api import basis_data as db
    try:
        with db.koneksi() as s:
            k = s.cursor()
            try:
                k.execute("SELECT * FROM nilai_akademik LIMIT 1")
                k.fetchall()
                return False, "TERBACA — hak berlebih pada tabel dasar"
            except Exception as g:
                return True, f"ditolak ({str(g).split(';')[0][:60]})"
            finally:
                k.close()
    except db.BasisDataTidakSiap as g:
        raise Lewati(f"MySQL belum siap ({type(g).__name__})") from g


def uji_pendampingan_tak_terjangkau():
    """Kolom status_pendampingan tidak dapat dijangkau app_service."""
    from api import basis_data as db
    try:
        with db.koneksi() as s:
            k = s.cursor()
            try:
                k.execute("SELECT status_pendampingan FROM v_nilai_mahasiswa LIMIT 1")
                k.fetchall()
                return False, "TERBACA — kolom sensitif bocor lewat view"
            except Exception as g:
                return True, f"ditolak ({str(g).split(';')[0][:60]})"
            finally:
                k.close()
    except db.BasisDataTidakSiap as g:
        raise Lewati(f"MySQL belum siap ({type(g).__name__})") from g


def uji_pipeline_terpisah():
    """operator_pipeline TIDAK dapat membaca nilai_akademik."""
    from pipeline import basis_data as db
    try:
        with db.koneksi() as s:
            k = s.cursor()
            try:
                k.execute("SELECT * FROM nilai_akademik LIMIT 1")
                k.fetchall()
                return False, "TERBACA — pemisahan tugas bocor"
            except Exception as g:
                return True, f"ditolak ({str(g).split(';')[0][:60]})"
            finally:
                k.close()
    except db.BasisDataTidakSiap as g:
        raise Lewati(f"MySQL belum siap ({type(g).__name__})") from g


def uji_validasi_pipeline():
    """Pipeline menerima 808 baris dan mengarantina 23; cocok pembanding."""
    from pipeline import konfigurasi, keutuhan, validasi
    try:
        kode = _diam(validasi.jalankan)
    except NotImplementedError as g:
        raise Lewati("TODO P10 belum selesai") from g
    if kode != 0:
        return False, "pipeline.validasi berakhir dengan galat"
    hasil = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
    banding = keutuhan.hitung_sha256(konfigurasi.BERKAS_PEMBANDING)
    return hasil == banding, f"hash keluaran {hasil[:16]} {'=' if hasil==banding else '!='} pembanding"


def uji_reproduksibilitas():
    """Dua kali menjalankan pipeline menghasilkan hash yang sama."""
    from pipeline import konfigurasi, keutuhan, validasi
    try:
        _diam(validasi.jalankan); a = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
        _diam(validasi.jalankan); b = keutuhan.hitung_sha256(konfigurasi.BERKAS_KELUARAN)
    except NotImplementedError as g:
        raise Lewati("TODO P10 belum selesai") from g
    return a == b, f"jalan-1 {a[:12]} vs jalan-2 {b[:12]}"


def uji_gerbang_keutuhan():
    """Gerbang keutuhan menolak berkas mentah yang diubah, lalu dipulihkan."""
    from pipeline import konfigurasi, keutuhan
    berkas = konfigurasi.BERKAS_MASUKAN
    try:
        keutuhan.hitung_sha256(berkas)
    except NotImplementedError as g:
        raise Lewati("TODO P10 (hitung_sha256) belum selesai") from g
    if not berkas.exists():
        raise Lewati("berkas mentah tidak ditemukan")
    asli = berkas.read_bytes()
    try:
        berkas.write_bytes(asli + b"# baris sisipan\n")   # ubah sementara
        try:
            keutuhan.gerbang_keutuhan(berkas)
            return False, "TIDAK ditolak — gerbang tidak menghentikan berkas berubah"
        except keutuhan.KeutuhanGagal:
            return True, "ditolak: ringkasan tidak sesuai manifest"
    finally:
        berkas.write_bytes(asli)                            # pulihkan persis


def uji_env_bersih():
    """.env.example tidak memuat nilai rahasia yang terisi."""
    contoh = PROYEK / ".env.example"
    if not contoh.exists():
        return False, ".env.example tidak ditemukan"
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
            return False, f"{nama} terisi nilai rahasia"
    return True, "hanya memuat penanda __GANTI"


def _klien():
    from api import keamanan
    terpasang = keamanan.daftar_kunci_terpasang()
    if "API_KEY_MAHASISWA" not in terpasang:
        raise Lewati("kunci API belum lengkap pada .env")
    try:
        from fastapi.testclient import TestClient
        from api.main import app
    except Exception as g:
        raise Lewati(f"starter API tidak dapat dimuat ({type(g).__name__})") from g
    return TestClient(app, raise_server_exceptions=False), keamanan


def uji_api_baca_sendiri():
    """Mahasiswa dapat membaca catatannya sendiri (200), tanpa kolom sensitif."""
    klien, keamanan = _klien()
    kunci = keamanan.konfigurasi.ambil("API_KEY_MAHASISWA")
    r = klien.get(f"/nilai/{KODE_SENDIRI}", headers={"X-API-Key": kunci})
    if r.status_code != 200:
        return False, f"status {r.status_code}, diharapkan 200"
    bocor = any("status_pendampingan" in b for b in r.json())
    return not bocor, "200; kolom sensitif tidak ada" if not bocor else "200 tetapi kolom sensitif bocor"


def uji_api_bola():
    """Otorisasi objek menolak pembacaan catatan orang lain (403)."""
    klien, keamanan = _klien()
    kunci = keamanan.konfigurasi.ambil("API_KEY_MAHASISWA")
    r = klien.get(f"/nilai/{KODE_ORANG_LAIN}", headers={"X-API-Key": kunci})
    return r.status_code == 403, f"status {r.status_code} (diharapkan 403)"


def uji_api_validasi():
    """Masukan mustahil ditolak, bukan dilayani (bukan 200/500)."""
    klien, keamanan = _klien()
    kunci = keamanan.konfigurasi.ambil("API_KEY_MAHASISWA")
    r = klien.get("/nilai", params={"batas": 100000}, headers={"X-API-Key": kunci})
    return r.status_code in (400, 422), f"status {r.status_code} (diharapkan 400/422)"


def uji_api_sel_kecil():
    """Laporan agregat menyembunyikan sel kecil."""
    klien, keamanan = _klien()
    terpasang = keamanan.daftar_kunci_terpasang()
    if "API_KEY_ANALIS" not in terpasang:
        raise Lewati("API_KEY_ANALIS belum ada")
    kunci = keamanan.konfigurasi.ambil("API_KEY_ANALIS")
    r = klien.get("/ringkasan", headers={"X-API-Key": kunci})
    if r.status_code != 200:
        return False, f"status {r.status_code}, diharapkan 200"
    ditekan = [s for s in r.json() if s.get("disensor")]
    return bool(ditekan), f"{len(ditekan)} sel disensor"


# ---------------------------------------------------------------------
# Katalog: risiko -> kontrol -> uji. Inilah tulang punggung matriks.
# ---------------------------------------------------------------------

KATALOG = [
    # (id, risiko, kontrol, pertemuan, jenis, harapan, fungsi)
    ("UJI-01", "Akun aplikasi dengan hak berlebih", "Akses hanya via view", "P04",
     "positif", "app_service membaca view", uji_view_positif),
    ("UJI-02", "Pembacaan tabel dasar langsung", "Hak minimum pada view", "P04",
     "negatif", "SELECT tabel dasar ditolak", uji_tabel_dasar_ditolak),
    ("UJI-03", "Kebocoran atribut sensitif", "Kolom sensitif di luar view", "P04/P06",
     "negatif", "status_pendampingan tak terjangkau", uji_pendampingan_tak_terjangkau),
    ("UJI-04", "Pipeline merusak nilai tervalidasi", "Pemisahan tugas akun", "P04",
     "negatif", "operator_pipeline tak baca nilai_akademik", uji_pipeline_terpisah),
    ("UJI-05", "Data cacat masuk ke sistem", "Validasi per baris", "P10",
     "positif", "808 diterima, cocok pembanding", uji_validasi_pipeline),
    ("UJI-06", "Hasil tak dapat direproduksi", "Keluaran deterministik", "P10",
     "positif", "dua jalan, satu hash", uji_reproduksibilitas),
    ("UJI-07", "Data masukan diubah diam-diam", "Gerbang keutuhan + manifest", "P10",
     "negatif", "berkas berubah ditolak", uji_gerbang_keutuhan),
    ("UJI-08", "Rahasia bocor lewat contoh konfigurasi", "Penanda pada .env.example", "P05",
     "negatif", ".env.example bebas rahasia", uji_env_bersih),
    ("UJI-09", "Objek dibaca lintas pemilik (BOLA)", "Otorisasi tingkat objek", "P09",
     "negatif", "baca catatan orang lain -> 403", uji_api_bola),
    ("UJI-10", "Kolom sensitif keluar lewat API", "Skema respons + view", "P09",
     "positif", "baca sendiri 200, tanpa kolom sensitif", uji_api_baca_sendiri),
    ("UJI-11", "Masukan mustahil dilayani", "Validasi Query()", "P09",
     "negatif", "batas berlebih -> 400/422", uji_api_validasi),
    ("UJI-12", "Re-identifikasi lewat laporan agregat", "Penyembunyian sel kecil", "P06/P09",
     "positif", "sel kecil disembunyikan", uji_api_sel_kecil),
]


def main() -> None:
    print("PENGUMPULAN BUKTI PENGUJIAN KEAMANAN — PERTEMUAN 14")
    print(f"Folder proyek : {PROYEK}")
    waktu = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
    print(f"Waktu         : {waktu}\n")

    hasil = []
    for uji_id, risiko, kontrol, tm, jenis, harapan, fungsi in KATALOG:
        try:
            lolos, diperoleh = fungsi()
            status = "LULUS" if lolos else "GAGAL"
        except Lewati as l:
            status, diperoleh = "DILEWATI", str(l)
        hasil.append((uji_id, risiko, kontrol, tm, jenis, harapan, status, diperoleh))

    lebar_id = 7
    print(f"{'ID':<{lebar_id}} {'Jns':<8} {'Kontrol':<26} {'Status':<9} Diperoleh")
    print("-" * 100)
    for uji_id, risiko, kontrol, tm, jenis, harapan, status, diperoleh in hasil:
        print(f"{uji_id:<{lebar_id}} {jenis:<8} {kontrol[:25]:<26} {status:<9} {diperoleh}")

    lulus = sum(1 for h in hasil if h[6] == "LULUS")
    gagal = sum(1 for h in hasil if h[6] == "GAGAL")
    lewat = sum(1 for h in hasil if h[6] == "DILEWATI")
    print(f"\nRingkasan: {lulus} lulus, {gagal} gagal, {lewat} dilewati, dari {len(hasil)} uji.")
    if gagal:
        print("Ada uji GAGAL. Itu temuan: catat pada vulnerability register, "
              "triase, perbaiki, lalu jalankan ulang sebagai retest.")
    if lewat:
        print("Uji DILEWATI berarti syaratnya belum ada (MySQL mati, kunci "
              "belum diisi, atau TODO belum selesai). Lengkapi lalu jalankan lagi.")

    # Tulis register bukti yang dapat dilampirkan.
    berkas = STARTER / "bukti_p14.md"
    baris_md = [
        "# Register Bukti Pengujian — Pertemuan 14",
        f"\nDikumpulkan otomatis oleh `kumpulkan_bukti_p14.py` pada {waktu}.",
        "Ini bukti mentah; triase, remediasi, dan risiko residual ditulis pada worksheet.\n",
        "| ID | Jenis | Risiko | Kontrol | Pertemuan | Diharapkan | Diperoleh | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for uji_id, risiko, kontrol, tm, jenis, harapan, status, diperoleh in hasil:
        baris_md.append(
            f"| {uji_id} | {jenis} | {risiko} | {kontrol} | {tm} | {harapan} | {diperoleh} | {status} |"
        )
    berkas.write_text("\n".join(baris_md) + "\n", encoding="utf-8")
    print(f"\nRegister bukti ditulis: {berkas.name}")


if __name__ == "__main__":
    main()
