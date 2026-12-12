# Data Flow Diagram dan Trust Boundary

## 1. Berkas Sumber Diagram
Mermaid, tertanam di berkas ini.

```mermaid
flowchart LR
  OP([Operator pipeline]) -->|F-01 CSV| P1[P-01 Gerbang keutuhan + validasi]
  P1 -->|F-02 baris ditolak| D2[(D-02 Karantina)]
  P1 -->|F-03 baris sah| D3[(D-03 Processed)]
  D3 --> P2[P-02 Muat ke staging]
  P2 -->|F-04| D4[(D-04 MySQL)]
  PR([Promotor]) -->|F-05 tinjau + setujui sidik| P3[P-03 Promosi batch]
  P3 --> D4
  U([Mahasiswa / Dosen wali / Analis]) -->|F-06 permintaan + kunci API| P4[P-04 FastAPI]
  P4 -->|F-07 query berparameter| D4
  P4 -->|F-08 respons terbatas| U
  P1 -.-> D5[(D-05 Log)]
  P4 -.-> D5
  AU([Auditor]) -->|F-09 baca| D5
```

## 2. Elemen DFD
| ID | Jenis | Komponen | Catatan |
|---|---|---|---|
| P-01 | Proses | `pipeline/keutuhan.py`, `pipeline/validasi.py` | SHA-256 + manifest, aturan per baris, duplikat |
| P-02 | Proses | `pipeline/muat.py` | Satu transaksi; gagal berarti rollback |
| P-03 | Proses | `starter/promosi_p11.py` | Akun `promotor_p11` terpisah |
| P-04 | Proses | `api/` | Terhubung sebagai `app_service` |
| D-01 | Data store | `data/raw/` | Tidak pernah diubah pipeline |
| D-02 | Data store | `data/karantina/` | Baris ditolak beserta alasannya |
| D-03 | Data store | `data/processed/` | Hasil yang lolos |
| D-04 | Data store | `secure_academic_lab` | Tabel, view, `staging_nilai` |
| D-05 | Data store | `logs/`, `log_aktivitas` | Disanitasi |

## 3. Trust Boundary
| ID | Aliran | Perubahan Kepercayaan | Mengapa Penting |
|---|---|---|---|
| TB-01 | F-01 | Berkas dari luar masuk ke pipeline | Berkas dapat diubah atau tidak sah |
| TB-02 | F-04, F-07 | Proses aplikasi ke basis data | Hak akun menentukan batas kerusakan |
| TB-03 | F-05 | Staging ke tabel utama | Data menjadi dasar keputusan |
| TB-04 | F-06, F-08 | Pengguna ke API | Autentikasi, otorisasi objek, minimisasi |
