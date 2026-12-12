"""Pemeriksaan hasil praktikum Pertemuan 5.

Menguji `jawaban_p05.py` yang Anda lengkapi. Yang diperiksa bukan hanya
apakah fungsinya berjalan, melainkan apakah perilakunya benar:

    1. tidak ada kunci atau kata sandi yang tertulis di dalam kode;
    2. kata sandi yang sama menghasilkan bentuk simpan yang berbeda;
    3. kata sandi salah ditolak tanpa melempar galat;
    4. pesan yang sama menghasilkan ciphertext yang berbeda;
    5. ciphertext yang diubah ditolak;
    6. kunci lain tidak dapat membuka ciphertext;
    7. tanda keutuhan menolak pesan yang diubah.

Urutannya sama dengan urutan pemeriksaan saat skrip berjalan, dan sama dengan
daftar pada materi bagian 8, langkah 5.

Menjalankan, dari folder Pertemuan 5:

    python starter/periksa_hasil_p05.py

Skrip ini tidak mengirim apa pun ke luar komputer Anda.
"""

# =============================================================================
# CARA MEMBACA SKRIP INI
# =============================================================================
# Skrip ini adalah "penguji dari luar". Ia tidak menilai gaya kode Anda. Cara
# kerjanya hampir selalu sama:
#
#     1. memanggil fungsi pada jawaban_p05.py dengan masukan yang sudah
#        ditentukan;
#     2. memeriksa PERILAKU hasilnya (berbeda tiap kali? ditolak bila salah?
#        bertipe benar?).
#
# Hanya dua pemeriksaan yang membaca isi kode Anda: periksa_rahasia_di_kode
# (adakah kunci yang tertulis) dan pemeriksaan pemakaian compare_digest.
#
# Urutan jalannya: main() memuat jawaban_p05.py, lalu menjalankan empat
# pemeriksaan berurutan. Pemeriksaan berhenti pada kegagalan PERTAMA. Itu
# sebabnya pesan yang tampil selalu satu; perbaiki, lalu jalankan ulang untuk
# melihat pesan berikutnya (bila ada).
#
# Isi berkas ini dibagi menjadi: alat bantu cetak, empat fungsi periksa_*,
# pelapor galat, dan main() di bagian paling bawah.
# =============================================================================
from __future__ import annotations

# re: pustaka ekspresi reguler (pencocok pola teks). Dipakai untuk mencari kunci tertulis
# dan memeriksa bentuk heksadesimal.
import re
# sys: dipakai untuk mengatur keluaran terminal dan jalur pencarian modul.
import sys
# Path: cara menulis jalur berkas yang sama di Windows, macOS, dan Linux.
from pathlib import Path

# Memaksa keluaran terminal berbahasa UTF-8, supaya huruf dan simbol tampil benar di
# terminal Windows. hasattr(...) memastikan perintah ini hanya dijalankan bila tersedia
# pada versi Python Anda.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# __file__ adalah jalur berkas ini. resolve() menjadikannya jalur lengkap, dan parent
# mengambil folder tempat berkas ini berada, yaitu folder starter/. Karena jalurnya
# dihitung dari berkas ini, hasilnya tidak bergantung pada folder tempat terminal berada.
STARTER = Path(__file__).resolve().parent
# Operator / pada Path menyambung jalur. Ini berkas yang akan diuji.
BERKAS_JAWABAN = STARTER / "jawaban_p05.py"

# Cara kerja pola di bawah, dari kiri ke kanan:
#   ["']             sebuah tanda kutip pembuka (tunggal atau ganda);
#   (?=...{32,})     "lihat ke depan": pastikan setelah kutip ada sedikitnya 32 karakter
#                    berurutan dari himpunan huruf, angka, dan + / = _ - ;
#   [...]{32,}       cocokkan karakter-karakter itu;
#   ["']             sebuah tanda kutip penutup.
# Himpunan karakter itu adalah yang dipakai kunci berkode base64, misalnya kunci Fernet
# sepanjang 44 karakter. Kalimat biasa yang berspasi tidak akan cocok.
# Literal panjang yang menyerupai kunci atau token yang dikodekan base64.
POLA_RAHASIA = re.compile(r"""["'](?=[A-Za-z0-9+/=_-]{32,})[A-Za-z0-9+/=_-]{32,}["']""")


# Gagal adalah jenis galat milik skrip ini. Ia dilempar (raise) setiap kali sebuah
# pemeriksaan tidak terpenuhi, lalu ditangkap main() untuk dicetak sebagai pesan
# "GAGAL: ...". Galat Python lain (yang bukan Gagal) berarti kode Anda sendiri yang
# bermasalah.
class Gagal(Exception):
    """Kegagalan pemeriksaan yang perlu diperbaiki mahasiswa."""


# Mencetak judul bagian, diawali baris kosong (\n).
def bagian(judul: str) -> None:
    print(f"\n== {judul} ==")


# Mencetak satu baris hasil. {label:<40} berarti label rata kiri dalam lebar 40 karakter,
# supaya titik dua pada semua baris sejajar.
def hasil(label: str, nilai: str) -> None:
    print(f"  {label:<40}: {nilai}")


def periksa_rahasia_di_kode() -> None:
    bagian("1. Kunci dan kata sandi di dalam kode")
    # Pemeriksaan 1 membaca jawaban_p05.py sebagai teks biasa, bukan menjalankannya.
    if not BERKAS_JAWABAN.exists():
        raise Gagal(f"berkas {BERKAS_JAWABAN.name} tidak ditemukan.")

    # Daftar (nomor baris, isi baris) yang tampak seperti kunci tertulis.
    baris_bermasalah = []
    for nomor, baris in enumerate(BERKAS_JAWABAN.read_text(encoding="utf-8").splitlines(), start=1):
        # split("#", 1)[0] memotong baris pada tanda # pertama dan mengambil bagian sebelumnya,
        # sehingga isi komentar tidak ikut diperiksa. Kunci yang "disembunyikan" di komentar
        # memang tidak dihitung pemeriksa ini, tetapi tetap bocor bila berkasnya dibagikan.
        bersih = baris.split("#", 1)[0]
        # search: cari pola di mana pun dalam baris (tidak harus dari awal baris).
        if POLA_RAHASIA.search(bersih):
            baris_bermasalah.append((nomor, baris.strip()[:70]))

    if baris_bermasalah:
        rincian = "; ".join(f"baris {n}: {t}" for n, t in baris_bermasalah)
        raise Gagal(
            f"ditemukan nilai panjang yang menyerupai kunci di dalam kode ({rincian}).\n"
            "  Kunci dibaca dari berkas melalui muat_kunci(), tidak ditulis di kode.\n"
            "  Kunci yang pernah tertulis di berkas yang dibagikan harus dianggap\n"
            "  bocor dan wajib diganti, bukan sekadar dihapus."
        )
    hasil("kunci tertulis di kode", "tidak ditemukan")


def periksa_kata_sandi(jawaban) -> None:
    bagian("2. Kata sandi")
    # Pemeriksa memberi kata sandi uji dan memanggil fungsi Anda dua kali dengan kata sandi
    # yang SAMA. Kata sandi uji ini hanya bahan pengujian, bukan kata sandi sungguhan.
    sandi = "kata-sandi-uji-yang-cukup-panjang"

    pertama = jawaban.simpan_kata_sandi(sandi)
    kedua = jawaban.simpan_kata_sandi(sandi)

    # isinstance(x, str): apakah x berupa teks. "not pertama" benar bila teksnya kosong.
    # Fungsi yang lupa return mengembalikan None, dan itu tertangkap di sini.
    if not isinstance(pertama, str) or not pertama:
        raise Gagal("simpan_kata_sandi harus mengembalikan teks yang tidak kosong.")
    # Bila kata sandi asli masih terbaca di dalam hasil, berarti belum diringkas sama sekali.
    if sandi in pertama:
        raise Gagal(
            "bentuk simpan masih memuat kata sandi aslinya.\n"
            "  Berarti kata sandi tidak benar-benar diringkas."
        )
    # Dua panggilan dengan masukan sama harus menghasilkan hasil BERBEDA. Itulah salt acak.
    if pertama == kedua:
        raise Gagal(
            "dua kali menyimpan kata sandi yang sama menghasilkan nilai identik.\n"
            "  Tanpa salt acak, dua pengguna berkata sandi sama dapat dikenali\n"
            "  dari basis datanya, dan tabel hash siap pakai kembali berguna\n"
            "  bagi penyerang."
        )
    hasil("bentuk simpan berbeda tiap kali", "ya, salt bekerja")

    # "is not True" lebih ketat daripada "tidak benar": nilai seperti 1 atau sebuah teks
    # tidak dianggap lolos. Fungsi Anda harus mengembalikan True atau False yang sebenarnya.
    if jawaban.periksa_kata_sandi(pertama, sandi) is not True:
        raise Gagal("periksa_kata_sandi menolak kata sandi yang benar.")
    hasil("kata sandi benar diterima", "ya")

    try:
        # Kata sandi yang salah diberikan di dalam try, karena yang diuji adalah apakah fungsi
        # Anda MELEMPAR galat. Bila melempar, galatnya ditangkap lalu diubah menjadi pesan Gagal
        # yang menjelaskan. "raise ... from galat" menyimpan galat aslinya sebagai penyebab.
        salah = jawaban.periksa_kata_sandi(pertama, "kata-sandi-yang-salah")
    except Exception as galat:
        raise Gagal(
            f"periksa_kata_sandi melempar galat untuk kata sandi salah ({type(galat).__name__}).\n"
            "  Fungsi ini harus mengembalikan False. Halaman login yang melempar\n"
            "  galat membocorkan perbedaan perlakuan antara akun yang ada dan\n"
            "  yang tidak ada."
        ) from galat
    if salah is not False:
        raise Gagal("periksa_kata_sandi menerima kata sandi yang salah.")
    hasil("kata sandi salah ditolak", "ya, mengembalikan False")


def periksa_enkripsi(jawaban) -> None:
    bagian("3. Enkripsi dan dekripsi")
    from cryptography.fernet import Fernet

    kunci = jawaban.muat_kunci()
    # muat_kunci() di atas adalah fungsi milik jawaban_p05.py (sudah disediakan). Pesan uji di
    # bawah adalah data latihan sintetis.
    pesan = "Catatan pendampingan mahasiswa MHS-SYN-0007 (data latihan)."

    # Pesan yang sama dienkripsi dua kali dengan kunci yang sama.
    sandi_pertama = jawaban.enkripsi(kunci, pesan)
    sandi_kedua = jawaban.enkripsi(kunci, pesan)

    # Hasil enkripsi harus berupa byte. Bila Anda mengubahnya menjadi teks dengan .decode,
    # pemeriksaan berhenti di sini.
    if not isinstance(sandi_pertama, (bytes, bytearray)):
        raise Gagal("enkripsi harus mengembalikan bytes.")
    # Pesan diubah menjadi byte lalu dicari di dalam hasil enkripsi. Bila ketemu, berarti
    # teks aslinya masih terbaca (belum benar-benar dienkripsi).
    if pesan.encode("utf-8") in bytes(sandi_pertama):
        raise Gagal("hasil enkripsi masih memuat teks aslinya.")
    if sandi_pertama == sandi_kedua:
        raise Gagal(
            "dua kali mengenkripsi pesan yang sama menghasilkan ciphertext identik.\n"
            "  Bila hasilnya selalu sama, pengamat dapat mengetahui dua pesan\n"
            "  berisi hal yang sama tanpa membukanya."
        )
    hasil("ciphertext berbeda tiap kali", "ya")

    kembali = jawaban.dekripsi(kunci, sandi_pertama)
    if kembali != pesan:
        raise Gagal(f"hasil dekripsi tidak sama dengan pesan asli: {kembali!r}")
    hasil("dekripsi mengembalikan pesan asli", "ya")

    # Menguji ciphertext yang diubah. bytearray adalah salinan byte yang dapat diubah.
    # rusak[-6] adalah anggota keenam dari belakang, yaitu dekat ujung token, tempat Fernet
    # menyimpan tanda keutuhannya. "^= 0x01" membalik satu bit pada anggota itu, sehingga
    # hasilnya hanya berbeda sangat tipis dari aslinya.
    rusak = bytearray(sandi_pertama)
    rusak[-6] ^= 0x01
    try:
        # Mendekripsi ciphertext yang rusak SEHARUSNYA menimbulkan galat. Bila baris ini lolos
        # tanpa galat, baris raise Gagal di bawahnya dijalankan. Pola try ... except Gagal: raise
        # ... except Exception di bawah ini berarti: kegagalan pemeriksa diteruskan, sedangkan
        # galat apa pun dari dekripsi dianggap sebagai penolakan yang benar.
        jawaban.dekripsi(kunci, bytes(rusak))
        raise Gagal(
            "ciphertext yang diubah tetap dapat didekripsi.\n"
            "  Periksa apakah Anda benar-benar memakai Fernet."
        )
    except Gagal:
        raise
    except Exception:
        hasil("ciphertext diubah ditolak", "ya")

    try:
        # Fernet.generate_key() membuat kunci acak yang SALAH. Membuka ciphertext dengan kunci
        # itu harus gagal.
        jawaban.dekripsi(Fernet.generate_key(), sandi_pertama)
        raise Gagal("ciphertext dapat dibuka memakai kunci lain.")
    except Gagal:
        raise
    except Exception:
        hasil("kunci lain ditolak", "ya")


def periksa_keutuhan(jawaban) -> None:
    bagian("4. Tanda keutuhan")
    kunci = jawaban.muat_kunci()
    # Awalan b pada tanda kutip menandakan byte, bukan teks. MAC bekerja pada byte.
    pesan = b"nilai_akhir=78;kode_mk=SSD1033"
    # Pesan kedua hanya berbeda pada satu angka (78 menjadi 95). Tanda milik pesan pertama
    # tidak boleh dianggap sah untuk pesan kedua.
    pesan_diubah = b"nilai_akhir=95;kode_mk=SSD1033"

    tanda = jawaban.tanda_keutuhan(kunci, pesan)
    if not isinstance(tanda, str) or not tanda:
        raise Gagal("tanda_keutuhan harus mengembalikan teks heksadesimal.")
    # fullmatch: SELURUH teks harus berisi hanya angka 0-9 dan huruf a-f (heksadesimal),
    # minimal 32 karakter. Tanda HMAC-SHA256 yang benar panjangnya 64 karakter.
    if not re.fullmatch(r"[0-9a-fA-F]{32,}", tanda):
        raise Gagal(f"tanda tidak berbentuk heksadesimal: {tanda[:40]!r}")
    hasil("tanda berbentuk heksadesimal", f"{len(tanda)} karakter")

    if jawaban.verifikasi_keutuhan(kunci, pesan, tanda) is not True:
        raise Gagal("verifikasi menolak pesan yang tidak diubah.")
    hasil("pesan asli diterima", "ya")

    # Pesan yang sudah diubah, dengan tanda milik pesan asli: verifikasi harus menolaknya
    # (False).
    if jawaban.verifikasi_keutuhan(kunci, pesan_diubah, tanda) is not False:
        raise Gagal(
            "verifikasi menerima pesan yang sudah diubah.\n"
            "  Bandingkan tanda pesan yang diperiksa dengan tanda yang diberikan."
        )
    hasil("pesan diubah ditolak", "ya")

    # Bahan uji, bukan kunci sungguhan. Nilai ini boleh tertulis di sini
    # karena tidak melindungi apa pun; kunci yang dipakai jawaban Anda tetap
    # harus dibaca dari berkas.
    kunci_lain = b"kunci-lain-untuk-pengujian-saja-0123456789"
    if jawaban.verifikasi_keutuhan(kunci_lain, pesan, tanda) is not False:
        raise Gagal("verifikasi menerima tanda yang dibuat dengan kunci berbeda.")
    hasil("tanda dari kunci lain ditolak", "ya")

    # Diperiksa lewat pohon sintaks agar docstring dan komentar yang menyebut
    # compare_digest tidak ikut terhitung; yang dicari adalah pemanggilannya.
    import ast
    # ast.parse mengubah teks kode menjadi "pohon sintaks". ast.walk menelusuri semua
    # simpulnya. Yang dicari adalah PEMANGGILAN (Call) bernama compare_digest di dalam fungsi
    # verifikasi_keutuhan. Menyebut nama itu di komentar atau docstring tidak dihitung.
    pohon = ast.parse(BERKAS_JAWABAN.read_text(encoding="utf-8"))
    fungsi = next((n for n in ast.walk(pohon)
                   if isinstance(n, ast.FunctionDef) and n.name == "verifikasi_keutuhan"), None)
    memanggil = fungsi is not None and any(
        isinstance(n, ast.Call) and (
            (isinstance(n.func, ast.Attribute) and n.func.attr == "compare_digest")
            or (isinstance(n.func, ast.Name) and n.func.id == "compare_digest"))
        for n in ast.walk(fungsi))
    if not memanggil:
        raise Gagal(
            "verifikasi_keutuhan tidak memakai hmac.compare_digest.\n"
            "  Perbandingan biasa berhenti pada karakter pertama yang berbeda,\n"
            "  dan selisih waktunya dapat dipakai menebak tanda yang benar."
        )
    hasil("perbandingan waktu tetap", "ya, memakai compare_digest")


# Dipanggil main() bila kode ANDA menimbulkan galat Python yang tidak dikenali pemeriksa
# (misalnya TypeError karena teks dan byte tertukar). Tanpa fungsi ini yang tampil adalah
# Traceback panjang; dengan fungsi ini yang tampil adalah nama galat, baris kode Anda
# yang menimbulkannya, dan petunjuk singkat.
def laporkan_galat_jawaban(galat: Exception) -> None:
    """Ubah galat Python mentah menjadi pesan yang menunjuk baris pada jawaban_p05.py."""
    import traceback

    print(f"\nGALAT saat pemeriksa menjalankan fungsi Anda: {type(galat).__name__}: {galat}")

    # Traceback adalah rantai "bingkai" (frame): fungsi mana memanggil fungsi mana. Di sini
    # hanya bingkai milik jawaban_p05.py yang diambil, dan yang paling akhir adalah baris
    # kode Anda yang menimbulkan galat.
    bingkai = [b for b in traceback.extract_tb(galat.__traceback__)
               if Path(b.filename).name == BERKAS_JAWABAN.name]
    if bingkai:
        terakhir = bingkai[-1]
        print(f"\n  Terjadi pada {BERKAS_JAWABAN.name}, baris {terakhir.lineno}, di fungsi {terakhir.name}:")
        print(f"      {terakhir.line}")

    # Petunjuk dipilih dari jenis galat dan kata kunci pada pesannya. Bila tidak ada yang
    # cocok, dipakai petunjuk umum.
    pesan = str(galat).lower()
    petunjuk = "Baca pesan galat di atas, lalu periksa baris yang disebut."
    if isinstance(galat, TypeError) and any(k in pesan for k in ("bytes", "encoded", "str", "buffer")):
        petunjuk = (
            "Teks (str) dan byte (bytes) kemungkinan tertukar.\n"
            "  Teks menjadi byte dengan .encode(\"utf-8\"); byte menjadi teks dengan .decode(\"utf-8\").\n"
            "  Lihat butir 2 pada Bekal Python di materi."
        )
    elif type(galat).__name__ in ("InvalidHashError", "VerificationError"):
        petunjuk = (
            "ph.verify menerima bentuk simpan lebih dahulu, baru kata sandi yang diuji.\n"
            "  Periksa urutan kedua argumennya."
        )
    print(f"\n  Petunjuk: {petunjuk}")
    print("\n  Perbaiki lalu jalankan ulang. Catat pesan ini pada worksheet bagian G.")


# Titik awal. Urutannya: (1) pastikan pustaka terpasang, (2) muat jawaban_p05.py,
# (3) jalankan empat pemeriksaan, (4) cetak hasil akhir bila semuanya lolos.
# raise SystemExit(1) mengakhiri skrip dengan kode keluar 1 (artinya gagal); kode
# keluar 0 berarti sukses.
def main() -> None:
    print("PEMERIKSAAN HASIL PRAKTIKUM P05")
    print("Mata Kuliah Keamanan Data (SSD1033)")

    try:
        # "# noqa: F401" memberi tahu alat pemeriksa gaya kode (flake8, ruff, atau VS Code) agar
        # tidak memberi peringatan "diimpor tetapi tidak dipakai" (aturan F401). Impor di sini
        # memang tidak dipakai; tujuannya hanya memastikan pustakanya terpasang. Tanda ini tidak
        # memengaruhi cara program berjalan.
        import argon2  # noqa: F401
        import cryptography  # noqa: F401
    except ImportError as galat:
        print(f"\nGAGAL: pustaka belum terpasang ({galat.name}).")
        print(f"  Python yang menjalankan skrip ini: {sys.executable}")
        print(f'  Pasang dengan Python yang sama: "{sys.executable}" -m pip install argon2-cffi cryptography')
        raise SystemExit(1)

    # Menambahkan folder starter/ ke daftar tempat Python mencari modul, supaya baris
    # "import jawaban_p05" di bawah menemukan berkas jawaban_p05.py.
    sys.path.insert(0, str(STARTER))
    try:
        # Mengimpor berkas jawaban Anda sebagai modul bernama "jawaban". Saat diimpor, kode di
        # tingkat atas berkas itu dijalankan; karena itu kesalahan penulisan (misalnya
        # IndentationError) muncul di sini sebagai "tidak dapat dimuat".
        import jawaban_p05 as jawaban
    except Exception as galat:
        print(f"\nGAGAL: jawaban_p05.py tidak dapat dimuat ({type(galat).__name__}: {galat}).")
        raise SystemExit(1)

    try:
        periksa_rahasia_di_kode()
        periksa_kata_sandi(jawaban)
        periksa_enkripsi(jawaban)
        periksa_keutuhan(jawaban)
    # Urutan except penting: Python mencoba dari atas dan memakai yang pertama cocok.
    # NotImplementedError berarti masih ada TODO yang belum dikerjakan. Gagal berarti sebuah
    # pemeriksaan tidak terpenuhi. Exception (paling bawah) menampung galat lain dari kode
    # Anda.
    except NotImplementedError as galat:
        print(f"\nBELUM SELESAI: {galat}")
        print("\n  Masih ada bagian TODO yang belum dilengkapi pada jawaban_p05.py.")
        raise SystemExit(1)
    except Gagal as galat:
        print(f"\nGAGAL: {galat}")
        print("\n  Perbaiki lalu jalankan ulang. Catat pesan ini pada worksheet bagian G.")
        raise SystemExit(1)
    except Exception as galat:
        laporkan_galat_jawaban(galat)
        raise SystemExit(1)

    print("\nHASIL PRAKTIKUM P05 SESUAI RANCANGAN")
    print(
        "\nSalin keluaran ini ke worksheet bagian G sebagai P05-E04.\n"
        "Lolosnya pemeriksaan ini adalah syarat lulus, bukan nilai. Yang dinilai\n"
        "adalah alasan pemilihan mekanisme dan penjelasan keterbatasannya."
    )


if __name__ == "__main__":
    main()
