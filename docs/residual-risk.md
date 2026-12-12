# Risiko Residual dan Risk Acceptance

| No | Risiko Residual | Sumber | Mengapa Tidak Dapat Dihapus | Pengurang | Diterima? | Pemilik Keputusan |
|---:|---|---|---|---|---|---|
| 1 | Kunci API bocor lalu dipakai dalam batas wewenang sahnya | Lessons learned P12 | Kunci statis adalah bearer secret | Hak minimum, otorisasi objek, log, rotasi | Ya | Kelompok 6 |
| 2 | Re-identifikasi lewat gabungan laporan | P06 | Ambang sel kecil hanya per laporan | Sel kecil, minimisasi view | Ya | Kelompok 6 |
| 3 | Manifest diubah bersama datanya | P10 | Butuh tanda tangan digital dengan kunci terpisah | Gerbang keutuhan, hak minimum | Ya (sementara) | Kelompok 6 |

## Keputusan Risk Acceptance
- **No. 1:** diterima untuk lingkungan laboratorium; ditinjau bila ada akses dari luar `localhost`.
- **No. 2:** diterima karena penutupan penuh (mis. differential privacy) di luar cakupan dan datanya sintetik; ditinjau bila cakupan laporan bertambah.
- **No. 3:** diterima sementara; ditinjau bila berkas diterima dari pihak luar.

TEMUAN-02 (sandi di riwayat Git) **tidak** diterima sebagai risiko residual dan sudah ditutup dengan rotasi pada 12-12-2026. Nilai lama masih ada di riwayat Git, tetapi sudah tidak berlaku.

## Keterbatasan dan Pengungkapan AI Generatif
- Diuji hanya di satu komputer lokal; tanpa TLS, pembatasan laju, atau peringatan otomatis.
- AI generatif (Claude) membantu memeriksa proyek, mengisi fungsi pada `jawaban_p05.py` dan `jawaban_p07.py`, menyusun draf berkas `docs/`, README, dan slide, serta menulis skrip penggantian sandi basis data dan memverifikasi hasilnya. [ISI: sebutkan penggunaan AI lain bila ada.]
