# Hasil Pengujian Keamanan Terintegrasi (P14)

Bukti: `starter/bukti_p14.md` (UJI-01–12) dan `python -m pytest tests/test_api.py -v` (15 passed).

## 1. Matriks Risk–Control–Test–Evidence
| Risk | Test | Kontrol (P) | Prosedur | Expected | Actual | Status |
|---|---|---|---|---|---|---|
| R-03 | UJI-01 | View (P04) | `app_service` baca view | Berhasil | 809 baris | LULUS |
| R-03 | UJI-02 | Hak minimum (P04) | SELECT tabel dasar | Ditolak | Galat 1142 | LULUS |
| R-03 | UJI-03 | Minimisasi view (P06) | Baca `status_pendampingan` | Ditolak | Galat 1054 | LULUS |
| R-03 | UJI-04 | Pemisahan tugas (P04) | Operator baca `nilai_akademik` | Ditolak | Galat 1142 | LULUS |
| R-02 | UJI-05 | Validasi (P10) | `pipeline.validasi` | Cocok pembanding | 808 baris, hash sama | LULUS |
| R-02 | UJI-06 | Determinisme (P10) | Dua kali jalan | Hash sama | Sama | LULUS |
| R-01 | UJI-07 | Gerbang keutuhan (P10) | Berkas diubah | Ditolak | Ditolak | LULUS |
| R-06 | UJI-08 | Higiene secret (P05) | Periksa `.env.example` | Bebas rahasia | Hanya penanda | LULUS |
| R-04 | UJI-09 | Otorisasi objek (P09) | Baca milik orang lain | 403 | 403 | LULUS |
| R-07 | UJI-10 | Skema respons (P09) | Baca milik sendiri | 200 tanpa kolom sensitif | Sesuai | LULUS |
| R-05 | UJI-11 | Validasi `Query()` (P09) | Batas berlebih | 400/422 | 422 | LULUS |
| R-07 | UJI-12 | Sel kecil (P06) | `/ringkasan` | Disensor | 36 sel | LULUS |
| R-04 | UJI-13 | Otorisasi per prodi (P09) | Dosen wali lintas prodi | 403 | 403 | LULUS |
| R-04 | UJI-14 | Pembatasan peran (P09) | Mahasiswa memakai `/nilai` | 403 | 403 | LULUS |
| R-10 | UJI-15 | Penangan galat (P09) | Basis data mati | 503 tanpa detail | Awal 500, retest 503 | LULUS setelah remediasi |

## 2. Vulnerability Register
| ID | Temuan | Keparahan | Remediasi | Owner | Retest |
|---|---|---|---|---|---|
| TEMUAN-01 | 500 saat basis data mati (UJI-15) | Rendah | Penangan `BasisDataTidakSiap` menjawab 503 generik | Sifa Aurahman | LULUS |
| TEMUAN-02 | Sandi akun basis data lama ada di riwayat Git repositori publik | Tinggi | Sandi keempat akun diganti (12-12-2026) | Sifa Aurahman | LULUS: sandi lama ditolak (galat 1045) |

## 3. Remediasi dan Retest
Penangan galat dipasang pada jenis galatnya sehingga berlaku untuk semua endpoint. Setelah perbaikan, seluruh pytest, pengumpul bukti, dan pemeriksa P11 dijalankan ulang tanpa regresi.

TEMUAN-02: setelah rotasi, login dengan keempat sandi lama dari riwayat Git ditolak (galat 1045), pytest (15 passed) dan pemeriksa P11 serta P07 lulus. Riwayat Git belum dibersihkan.
