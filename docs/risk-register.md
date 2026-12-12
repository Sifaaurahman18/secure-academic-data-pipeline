# Risk Register Kelompok 6

Skala 1–5 (L×I: 1–4 Rendah, 5–9 Sedang, 10–16 Tinggi, 17–25 Sangat Tinggi). Skor L dan I adalah **usulan**; sesuaikan dengan hasil diskusi kelompok.

| Risk ID | Aset | Ancaman & Kerentanan | Inheren | Kontrol & Bukti | Residual | Usulan | Pemilik | Status |
|---|---|---|---:|---|---:|---|---|---|
| R-01 | A-01 Dataset mentah | Berkas diubah sebelum diproses | 3×4=12 | Manifest SHA-256 (UJI-07) | 6 | Tanda tangan manifest | Kelompok 6 | Terkendali sebagian |
| R-02 | A-06 Skrip validasi | Data cacat masuk sistem | 4×4=16 | Aturan validasi (UJI-05, 06) | 4 | — | Kelompok 6 | Terkendali |
| R-03 | A-07 `app_service` | Hak berlebihan | 3×5=15 | View + hak minimum (UJI-01, 02) | 5 | Audit grant berkala | Kelompok 6 | Terkendali |
| R-04 | A-02 Nilai | BOLA: membaca data orang lain | 4×5=20 | Otorisasi objek (UJI-09, 13, 14) | 8 | Pembatasan laju | Kelompok 6 | Terkendali sebagian |
| R-05 | A-02 Nilai | SQL injection | 3×5=15 | Query berparameter, daftar izin (P07, P09) | 5 | Tinjauan kode | Kelompok 6 | Terkendali |
| R-06 | A-08 Konfigurasi | Rahasia bocor lewat kode atau riwayat Git | 4×5=20 | `.gitignore`, penanda `.env.example` (UJI-08) | 5 | Pindai rahasia sebelum commit; bersihkan riwayat Git bila disepakati | Sifa Aurahman | Terkendali sebagian |
| R-07 | A-03 Laporan agregat | Re-identifikasi sel kecil | 3×4=12 | Ambang 5 (UJI-12) | 6 | Tinjau gabungan laporan | Kelompok 6 | Diterima |
| R-08 | A-04 Log | Log memuat rahasia atau data pribadi | 3×4=12 | Penyensoran (P07, P10) | 4 | — | Kelompok 6 | Terkendali |
| R-09 | A-05 Cadangan | Tidak dapat dipulihkan atau bocor | 3×4=12 | `cadangan_pulih.py`, checksum | 8 | Uji pemulihan berkala, enkripsi | [ISI] | Perlu bukti uji |
| R-10 | A-09 MySQL | Layanan mati / galat membocorkan detail | 3×3=9 | 503 generik (UJI-15) | 4 | Healthcheck basis data | Kelompok 6 | Terkendali |

## Perubahan Lintas Tahap
- **P6:** ambang sel kecil ditetapkan 5; `status_pendampingan` dikeluarkan dari view API.
- **P14:** TEMUAN-01 (500 saat basis data mati) ditutup; R-06 dibuka karena riwayat Git.
- **12-12-2026:** sandi `app_service`, `analyst`, `operator_pipeline`, dan `auditor` diganti; sandi lama ditolak (galat 1045). R-06 turun dari 15 ke 5. Nilai lama masih terlihat di riwayat Git, tetapi tidak berlaku lagi di basis data lokal.
