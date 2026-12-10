# Draf Worksheet P14 — isi dari hasil nyata (salin ke DOCX, sesuaikan dengan kelompok)

Bukti: `starter/bukti_p14.md` (dijalankan 2026-12-09, 12 LULUS, 0 GAGAL, 0 DILEWATI) dan `python -m pytest tests/test_api.py -v` (14 passed).

## D.2 Matriks (P14-E01, P14-E02)

| ID | Risiko | Kontrol | Uji | Diharapkan | Diperoleh | Status |
|---|---|---|---|---|---|---|
| UJI-01 | Aplikasi tidak dapat melayani data sah | Akses via view (P04) | app_service baca view | berhasil | 809 baris terbaca | LULUS |
| UJI-02 | Akun aplikasi membaca tabel dasar | Hak minimum (P04) | SELECT tabel dasar | ditolak | 1142 SELECT denied | LULUS |
| UJI-03 | Kebocoran status_pendampingan | View minimisasi (P04/P06) | baca status_pendampingan | ditolak | 1054 Unknown column | LULUS |
| UJI-04 | Operator pipeline membaca nilai | Pemisahan tugas (P04) | operator baca nilai_akademik | ditolak | 1142 SELECT denied | LULUS |
| UJI-05 | Data tidak valid masuk pipeline | Validasi baris (P10) | pipeline.validasi | 808 cocok | hash 329eba7e... = pembanding | LULUS |
| UJI-06 | Hasil tidak dapat direproduksi | Determinisme (P10) | dua kali validasi | hash sama | 329eba7e1ec7 = 329eba7e1ec7 | LULUS |
| UJI-07 | Berkas diubah diam-diam | Gerbang keutuhan (P10) | berkas diubah | ditolak | ringkasan tidak sesuai manifest | LULUS |
| UJI-08 | Rahasia bocor lewat repositori | Higiene secret (P05) | .env.example | bebas rahasia | hanya penanda __GANTI | LULUS |
| UJI-09 | BOLA: baca catatan orang lain | Otorisasi objek (P09) | baca catatan orang lain | 403 | 403 | LULUS |
| UJI-10 | Respons memuat kolom sensitif | Skema + view (P09) | baca sendiri | 200, tanpa sensitif | 200, tanpa sensitif | LULUS |
| UJI-11 | Masukan mustahil dilayani | Validasi Query (P09) | batas berlebih | 400/422 | 422 | LULUS |
| UJI-12 | Re-identifikasi sel kecil | Ambang sel kecil (P06/P09) | /ringkasan | sel disembunyikan | 36 sel disensor | LULUS |
| UJI-13 | Dosen wali membaca mahasiswa prodi lain (BOLA lintas prodi) | Otorisasi objek per prodi (P09) | `test_negatif_pilihan_anda_1`: GET /nilai/{PRODI_LAIN} kunci dosen wali | 403 | 403 | LULUS |
| UJI-14 | Mahasiswa menyisir seluruh catatan nilai | Pembatasan peran pada pencarian (P04/P09) | `test_pencarian_nilai_ditolak_untuk_mahasiswa`: GET /nilai?batas=50 kunci mahasiswa | 403 | 403 | LULUS |

### D.3
- UJI-13: dosen wali memegang wewenang sah atas sebagian mahasiswa saja; tanpa pemeriksaan prodi, satu kunci sah membuka seluruh kampus. Diuji dengan pytest yang dapat diulang.
- UJI-14: mahasiswa hanya berhak atas catatannya sendiri; endpoint pencarian dengan `batas` memungkinkan enumerasi massal. Diuji dengan pytest yang dapat diulang.

## E. Vulnerability Register (P14-E03)
Jujur: pada keadaan akhir tidak ada uji GAGAL akibat celah kontrol. Satu temuan operasional muncul pada run pertama.

| ID | Uji terkait | Keparahan | Dampak | Pemilik | Status |
|---|---|---|---|---|---|
| TEMUAN-01 | UJI-01–04 (DILEWATI), UJI-09, 10, 12 (GAGAL, status 500) | Rendah (ketersediaan; tanpa dampak kerahasiaan) | Saat MySQL mati, API menjawab 500 dan 4 kontrol basis data tidak dapat dibuktikan | [isi: nama anggota] | Tertutup (retest 2026-12-09) |

E.1: Dampak ke ketersediaan dan keterujian kontrol, bukan kerahasiaan. Mudah terjadi (cukup layanan mati) tetapi tidak dapat dieksploitasi penyerang tanpa akses ke host.
E.2: Hanya satu temuan; dasar urutan: dampak kerahasiaan > keutuhan > ketersediaan.

## F. Remediasi dan Retest (P14-E04)
F.1: TEMUAN-01. Sebab: MySQL (MAMP, port 8889) belum berjalan saat pengujian. Remediasi: menyalakan MySQL dan memverifikasi dengan pemeriksa integrasi P11. Menutup sebab? Untuk kondisi uji, ya. Catatan jujur: API menjawab 500 mentah saat DB mati; penanganan galat yang menjawab 503 generik adalah perbaikan lanjutan (lihat risiko residual 3).
F.2: Uji yang tadinya gagal kini lulus? Ya (UJI-09, 10, 12 LULUS; UJI-01–04 dari DILEWATI menjadi LULUS). Uji yang tadinya lulus menjadi gagal? Tidak (UJI-05–08, 11 tetap LULUS). Bukti retest: run kedua `bukti_p14.md`.
F.3: Perbaikan satu uji dapat merusak uji lain (mis. mengubah view mengganggu otorisasi dan skema respons); retest sekitar menangkap regresi yang tidak diuji langsung.

## G. Risiko Residual (P14-E05)

| No | Risiko residual | Mengapa tidak dapat dihapus | Dikurangi oleh | Diterima? | Siapa |
|---|---|---|---|---|---|
| 1 | Kunci API bocor lalu disalahgunakan dalam batas wewenang sahnya (dari lessons learned P12; **cocokkan dengan worksheet P12 G.2 Anda**) | Kunci statis adalah bearer secret; kontrol hanya membatasi dampak | Hak minimum per peran, otorisasi objek, log aktivitas, rotasi kunci | Ya | [isi: ketua/dosen] |
| 2 | Re-identifikasi lewat penggabungan antarlaporan (P06) | Ambang sel kecil melindungi per laporan, bukan gabungan | Ambang k, view minimisasi | Ya | [isi] |
| 3 | Manifest disimpan bersama data sehingga dapat diubah bersama (P10) | Menutupnya butuh tanda tangan digital, di luar cakupan; API juga masih menjawab 500 saat DB mati | Gerbang keutuhan, hash, penanganan galat | Ya (sementara) | [isi] |

G.1 contoh pernyataan: "Kelompok [..] menerima risiko residual no. 2 karena penggabungan laporan menuntut penyerang dengan akses ke banyak laporan sekaligus, sedangkan menutupnya penuh (differential privacy) di luar cakupan proyek. Diputuskan oleh [..] dan ditinjau ulang bila cakupan laporan bertambah."
G.2: Risiko nol berarti ancaman belum dipetakan, atau kontrol dianggap sempurna padahal selalu ada kontrol tak sempurna, di luar cakupan, atau bergantung pada manusia.

## Sebelum mengumpulkan
- Hapus/keluarkan `.env` dari ZIP; `tools/periksa_aset_proyek.py --pengumpulan` gagal selama `.env` ada di folder.
- Isi nama pemilik, bagian H dan I (review silang) sendiri.
- Ekspor `KD-P14_<NIM>_<NamaDepan>.pdf`.
