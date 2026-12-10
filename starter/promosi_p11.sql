-- Instalasi sekali oleh administrator pada basis data LAB yang telah dibuat.
-- Buat akun promotor_p11@localhost secara terpisah sebelum menjalankan GRANT.
-- Jangan menyimpan kata sandi aktif di berkas SQL atau menjalankan ulang roles.sql P04.
USE secure_academic_lab;

CREATE TABLE IF NOT EXISTS promosi_batch_p11 (
  batch_id VARCHAR(40) NOT NULL PRIMARY KEY,
  sidik_sha256 CHAR(64) NOT NULL,
  jumlah INT UNSIGNED NOT NULL,
  dilakukan_pada DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

GRANT SELECT ON secure_academic_lab.staging_nilai TO 'promotor_p11'@'localhost';
GRANT SELECT (kode_mahasiswa, program_studi) ON secure_academic_lab.mahasiswa TO 'promotor_p11'@'localhost';
GRANT INSERT ON secure_academic_lab.nilai_akademik TO 'promotor_p11'@'localhost';
GRANT SELECT, INSERT ON secure_academic_lab.promosi_batch_p11 TO 'promotor_p11'@'localhost';
