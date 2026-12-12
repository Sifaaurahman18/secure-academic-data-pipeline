# Desain Kontrol Akses dan Kriptografi

## 1. Matriks Role–Permission
| Akun | Tugas | Hak yang Diberikan | Dilarang |
|---|---|---|---|
| `admin_lab` | Mengelola skema dan akun | Semua hak pada `secure_academic_lab.*` | Dipakai API atau pipeline |
| `app_service` | Melayani API | SELECT `v_nilai_mahasiswa`, `v_ringkasan_kelulusan`; INSERT log | Tabel dasar, baca log |
| `analyst` | Analisis agregat | SELECT `v_ringkasan_kelulusan`, `v_ringkasan_pendampingan` | Data tingkat record |
| `operator_pipeline` | Memuat batch | SELECT/INSERT `staging_nilai`; SELECT `mata_kuliah`; INSERT log | Identitas, `nilai_akademik` |
| `auditor` | Meninjau | SELECT `log_aktivitas` | Mengubah atau menghapus |
| `promotor_p11` | Promosi batch | SELECT staging; SELECT kolom (kode, prodi) mahasiswa; INSERT `nilai_akademik`; SELECT/INSERT `promosi_batch_p11` | UPDATE, DELETE |

## 2. Kriptografi dan Kunci
| Kebutuhan | Dibaca Kembali? | Mekanisme | Lokasi Kunci | Rotasi | Yang Tidak Terlindungi |
|---|---|---|---|---|---|
| Kata sandi akun aplikasi | Tidak | Argon2 (`argon2-cffi`) | — | Bila diduga bocor | Sandi lemah tetap bisa ditebak |
| Catatan pendampingan | Ya | Fernet | `starter/secrets/` | Berkala | Siapa pun pemegang kunci |
| Keutuhan pesan | — | HMAC-SHA256, `compare_digest` | `starter/secrets/` | Berkala | Kerahasiaan isi |
| Penyamaran pengenal | Tidak | HMAC berkunci (P06) | `starter/secrets/` | Berkala | Penggabungan data lain |
| Rahasia DB dan API | — | Variabel lingkungan | `.env` (tidak di ZIP) | Bila pernah ter-commit | Akses ke komputer lokal |
| Keutuhan berkas | Tidak | SHA-256 + manifest | `data/manifest.sha256` | Lewat skrip resmi | Manifest ikut diubah |

## 3. Catatan Implementasi
- API dan pipeline memakai satu `.env` dengan akun terpisah.
- Promosi ke tabel utama mensyaratkan persetujuan sidik SHA-256 hasil tinjauan.
- Query berparameter; nama kolom pengurutan diperiksa terhadap daftar izin.
