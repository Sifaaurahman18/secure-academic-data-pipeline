# Project Charter — Secure Academic Data Pipeline

## 1. Tujuan Proyek
Mengamankan alur data akademik **sintetik** dari berkas CSV sampai disajikan lewat API: keutuhan masukan diperiksa, data cacat dikarantina, akses dibatasi per peran, data sensitif diminimalkan, dan setiap tindakan penting tercatat.

## 2. Ruang Lingkup dan Batas Otorisasi
- **Dalam lingkup:** dataset sintetik, pipeline Python, basis data `secure_academic_lab`, starter FastAPI di `localhost`.
- **Di luar lingkup:** sistem produksi, data mahasiswa nyata, target pihak ketiga, deployment cloud.

## 3. Anggota Kelompok 6 dan Peran
| Nama | NIM | Peran Utama | Bagian yang Dikerjakan |
|---|---|---|---|
| Sifa Aurahman | 60124002 | [ISI] | [ISI] |
| [ISI anggota lain] | | | |

## 4. Definisi Selesai
- Pipeline menghasilkan hash yang sama setiap dijalankan dan cocok dengan pembanding.
- `pytest tests/` lulus; pemeriksa P10, P11, dan P15 lulus.
- Paket serahan bebas dari `.env`, `secrets/`, kata sandi, dan isi `logs/`.
- Kesembilan berkas `docs/` terisi dan risiko residual dinyatakan.
