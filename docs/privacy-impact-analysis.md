# Privacy Impact Analysis, Minimisasi, dan Retensi

## 1. Pemrosesan dan Peran (UU No. 27 Tahun 2022)
- **Pengendali data (skenario):** program studi. **Prosesor:** tim pengelola pipeline (Kelompok 6).
- **Subjek data:** mahasiswa; pada proyek ini seluruhnya sintetik.
- **Tujuan:** pengelolaan dan pelaporan nilai akademik untuk latihan keamanan; tidak dipakai untuk keputusan nyata.

## 2. Minimisasi dan Penyamaran
| Berkas / Sumber | Klasifikasi | Atribut Sensitif | Kontrol |
|---|---|---|---|
| `data/raw/…` dan `data/processed/…` | Terbatas | Pengenal, `status_pendampingan` | Akses lokal, tidak diunggah ke repositori |
| `v_nilai_mahasiswa` | Terbatas | Tanpa `status_pendampingan` | View + otorisasi objek |
| Laporan agregat | Internal | Sel berukuran kecil | Ambang sel kecil |
| Log | Internal | Tidak boleh memuat isi baris | Penyensoran |

## 3. Ambang Sel Kecil
- **Ambang:** 5 (`API_AMBANG_SEL_KECIL`).
- **Alasan:** kelompok di bawah 5 orang mudah dikenali.
- **Keterbatasan:** melindungi per laporan; gabungan beberapa laporan masih dapat membuka identitas.

## 4. Jadwal Retensi (usulan, cocokkan dengan worksheet P06)
| Kategori | Masa | Dihitung Sejak | Tindakan | Backup | Penanggung Jawab |
|---|---|---|---|---|---|
| Berkas mentah | 1 semester | Diterima | Hapus | Ikut dihapus saat backup berikutnya | Operator |
| Baris karantina | 30 hari | Dibuat | Hapus | Tidak dicadangkan | Operator |
| Log aktivitas | 1 tahun | Kejadian | Arsip lalu hapus | Disimpan terpisah | Auditor |
| Nilai dan pendampingan | Selama studi + 1 tahun | Kelulusan | Anonimkan | Dienkripsi, masa sama | Admin |
