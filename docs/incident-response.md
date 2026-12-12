# Prosedur Respons Insiden

## 1. Klasifikasi dan Triase
- **Event:** satu kejadian tercatat. **Alert:** pola menonjol yang ditinjau manusia. **Insiden:** pelanggaran terbukti.
- **Kriteria:** keparahan ditentukan data yang benar-benar keluar; dicatat juga cakupan, apakah masih berlangsung, dan siapa yang dieskalasi.
- **Pemicu alert usulan:** lebih dari 3 penolakan dari satu aktor dalam 5 menit, atau pembacaan nilai di luar jam kerja.

## 2. Penanganan
1. **Amankan bukti:** salin `api.log`, `pipeline.log`, `log_aktivitas` ke lokasi hanya-baca, hitung SHA-256; analisis pada salinan.
2. **Containment:** cabut kunci/akun terdampak. Jangan hapus akun atau log.
3. **Eradication:** tutup sebab (rotasi kunci, pembatasan laju, peringatan).
4. **Recovery:** cocokkan hash dengan manifest, `CHECKSUM TABLE`, jalankan uji positif dan negatif.
5. **Komunikasi:** bila data pribadi nyata terdampak, beri tahu subjek data dan otoritas sesuai UU PDP (data terungkap, waktu, cara, penanganan).

## 3. Lessons Learned Tabletop P12
Skenario: `dosen_wali_demo` membaca 12 mahasiswa (48 catatan) dalam ±2 menit pada dini hari; 5 percobaan lintas prodi ditolak; baru terdeteksi ±7 jam kemudian.
- **Bekerja:** otorisasi objek, pencatatan penolakan, tinjauan log.
- **Kurang:** pembatasan laju, peringatan otomatis, kunci berumur pendek.
