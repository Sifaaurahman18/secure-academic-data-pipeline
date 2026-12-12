# Register Bukti Pengujian — Pertemuan 14

Dikumpulkan otomatis oleh `kumpulkan_bukti_p14.py` pada 2026-12-10 13:49.
Ini bukti mentah; triase, remediasi, dan risiko residual ditulis pada worksheet.

| ID | Jenis | Risiko | Kontrol | Pertemuan | Diharapkan | Diperoleh | Status |
|---|---|---|---|---|---|---|---|
| UJI-01 | positif | Akun aplikasi dengan hak berlebih | Akses hanya via view | P04 | app_service membaca view | 809 baris terbaca melalui view | LULUS |
| UJI-02 | negatif | Pembacaan tabel dasar langsung | Hak minimum pada view | P04 | SELECT tabel dasar ditolak | ditolak (1142 (42000): SELECT command denied to user 'app_service'@'l) | LULUS |
| UJI-03 | negatif | Kebocoran atribut sensitif | Kolom sensitif di luar view | P04/P06 | status_pendampingan tak terjangkau | ditolak (1054 (42S22): Unknown column 'status_pendampingan' in 'field) | LULUS |
| UJI-04 | negatif | Pipeline merusak nilai tervalidasi | Pemisahan tugas akun | P04 | operator_pipeline tak baca nilai_akademik | ditolak (1142 (42000): SELECT command denied to user 'operator_pipeli) | LULUS |
| UJI-05 | positif | Data cacat masuk ke sistem | Validasi per baris | P10 | 808 diterima, cocok pembanding | hash keluaran 329eba7e1ec71dfa = pembanding | LULUS |
| UJI-06 | positif | Hasil tak dapat direproduksi | Keluaran deterministik | P10 | dua jalan, satu hash | jalan-1 329eba7e1ec7 vs jalan-2 329eba7e1ec7 | LULUS |
| UJI-07 | negatif | Data masukan diubah diam-diam | Gerbang keutuhan + manifest | P10 | berkas berubah ditolak | ditolak: ringkasan tidak sesuai manifest | LULUS |
| UJI-08 | negatif | Rahasia bocor lewat contoh konfigurasi | Penanda pada .env.example | P05 | .env.example bebas rahasia | hanya memuat penanda __GANTI | LULUS |
| UJI-09 | negatif | Objek dibaca lintas pemilik (BOLA) | Otorisasi tingkat objek | P09 | baca catatan orang lain -> 403 | status 403 (diharapkan 403) | LULUS |
| UJI-10 | positif | Kolom sensitif keluar lewat API | Skema respons + view | P09 | baca sendiri 200, tanpa kolom sensitif | 200; kolom sensitif tidak ada | LULUS |
| UJI-11 | negatif | Masukan mustahil dilayani | Validasi Query() | P09 | batas berlebih -> 400/422 | status 422 (diharapkan 400/422) | LULUS |
| UJI-12 | positif | Re-identifikasi lewat laporan agregat | Penyembunyian sel kecil | P06/P09 | sel kecil disembunyikan | 36 sel disensor | LULUS |
