# Threat Model (STRIDE)

## 1. Skenario Ancaman
| ID | Skenario | Elemen | STRIDE | Kerentanan | CIA | Risk | Mitigasi |
|---|---|---|---|---|---|---|---|
| T-01 | CSV dimodifikasi sebelum diproses | F-01, TB-01 | Tampering | Berkas tidak diverifikasi | I | R-01 | Gerbang keutuhan |
| T-02 | Input tidak valid merusak pipeline | P-01 | Tampering / DoS | Tanpa validasi | I, A | R-02 | Aturan validasi, karantina |
| T-03 | Akun aplikasi berhak berlebihan | P-04, TB-02 | Elevation of privilege | Grant terlalu luas | C, I | R-03 | Role dan view |
| T-04 | SQL injection | F-07 | Tampering / Info disclosure | Query dirakit dari teks | C, I | R-05 | Parameter, daftar izin |
| T-05 | Akses record di luar hak | F-06, TB-04 | Info disclosure | Tanpa otorisasi objek | C | R-04 | Cek pemilik dan prodi |
| T-06 | Secret di kode atau log | D-05, repositori | Info disclosure / Spoofing | Rahasia tertulis | C | R-06, R-08 | `.env`, penyensoran, rotasi |
| T-07 | Output memuat data sensitif berlebihan | F-08 | Info disclosure | Skema respons longgar | C | R-07 | View, skema, sel kecil |
| T-08 | Backup tidak dapat dipulihkan | Cadangan | Denial of service | Tidak pernah diuji | A | R-09 | Uji restore + checksum |
| T-09 | Manifest tidak diperiksa | P-01 | Tampering | Gerbang dilewati | I | R-01 | Pipeline berhenti bila tidak cocok |
| T-10 | Galat API membocorkan detail | F-08 | Info disclosure | Galat mentah | C | R-10 | Penangan galat generik |
| T-11 | Tindakan tidak dapat ditelusuri | D-05 | Repudiation | Log tanpa aktor/korelasi | I | R-08 | Log terstruktur |

## 2. Prioritas
| Urutan | Threat / Risk | Prioritas | Alasan | Pertemuan |
|---:|---|---|---|---|
| 1 | T-06 / R-06 | P2 | Sandi lama di riwayat Git sudah dirotasi; pencegahan commit rahasia belum otomatis | P05 |
| 2 | T-05 / R-04 | P1 | Dampak kerahasiaan terbesar | P09 |
| 3 | T-04, T-03 | P1 | Membuka seluruh basis data | P04, P07 |
| 4 | T-01, T-02, T-09 | P2 | Keutuhan data | P10 |
| 5 | T-07, T-10, T-11 | P2 | Kebocoran dan penelusuran | P06, P09 |
| 6 | T-08 | P3 | Ketersediaan | P07, P11 |
