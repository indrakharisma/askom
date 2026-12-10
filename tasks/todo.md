## Plan: Mengerjakan Soal DIT 2 - Pengujian Berbasis Program Uji dan Otomasi (Skema Penguji Kualitas Perangkat Lunak Muda)

Konteks soal (dari `13. a.FR.IA.04A...docx` dan lampirannya):
- Studi kasus: fungsi `ajukan()` pada sistem SIPERU (peminjaman ruang fakultas).
- Aturan bisnis: R1 (tidak boleh bentrok), R2 (durasi maks 3 jam), R3 (pengajuan maks H-1), R4 (hanya mahasiswa aktif).
- Waktu pengerjaan soal asli: 40 menit pengerjaan + 15 menit presentasi. Saya akan mengerjakan seluruh tugas (T1-T4) tanpa batasan waktu tersebut, sebagai simulasi penuh.

### To-Do
- [x] 1. Siapkan struktur folder kerja (`src/`, `tests/`) dan tulis ulang kode fungsi `ajukan()` dari Lampiran A sebagai modul Python yang bisa diuji (db & notif sebagai interface stub/mock).
- [x] 2. Rancang kasus uji secara sistematis (equivalence partitioning + boundary value analysis) untuk R1-R4, minimal 3 kasus termasuk kasus bentrok, memakai data tiruan (mock/stub) untuk db dan notif.
- [x] 3. Implementasikan unit test (pytest + unittest.mock) sesuai rancangan, jalankan, catat hasil tiap kasus (lulus/gagal) dan temukan+catat kesalahan terhadap aturan bisnis apa adanya (tanpa memperbaiki kode produksi).
  - Hasil run: 4 passed, 2 failed (0.55s total) - lihat `tests/test_ajukan.py`.
  - Defect ditemukan: (a) R1 - pemeriksaan bentrok hanya menangkap kasus mulai baru berada DI DALAM rentang lama, tumpang tindih dari arah lain tidak terdeteksi; (b) R3 - kode tidak memiliki logika sama sekali untuk memeriksa batas H-1.
- [x] 4. Susun rencana uji otomatis: pilih kasus mana yang jadi regresi, tambahkan 1 skenario UAT dari sisi pengguna, catat waktu eksekusi aktual (dari hasil run pytest).
  - Seluruh TC1-TC6 dijadikan regresi (CI, tiap kode ajukan()/db/notif berubah); total waktu eksekusi 0.42-0.55 detik.
  - 1 skenario UAT ditambahkan: pengajuan peminjaman dari sisi mahasiswa sampai menerima notifikasi, dan ruang terkunci bagi mahasiswa lain pada jam sama.
- [x] 5. Lakukan pemeriksaan kode (code review) fungsi `ajukan()` terhadap coding guideline Lampiran B, minimal 3 temuan dengan prioritas perbaikan (Tinggi/Sedang/Rendah).
  - 5 temuan: R3 tidak diperiksa (Tinggi), pemeriksaan bentrok R1 tidak lengkap (Tinggi), magic number durasi (Sedang), tidak ada docstring (Sedang), nama variabel loop `p` kurang jelas (Rendah).
- [x] 6. Lakukan analisis kesiapan beban: tentukan target beban dari Lampiran C, bandingkan dengan hasil stress test Lampiran D, simpulkan kesiapan aplikasi, beri rekomendasi.
  - Target: 200 pengguna bersamaan, ≤2 detik, galat ~0%. Hasil stress test awal pada 200 pengguna: 3.2 detik & galat 4% -> BELUM SIAP. Rekomendasi optimasi diberikan.
- [x] 7. Isi "Lembar Kerja Asesi" (dari file Lampiran) dengan seluruh hasil di atas, simpan sebagai dokumen lembar kerja yang lengkap.
  - Tersimpan di `Lembar_Kerja_Asesi_Terisi.docx` (dibuat via `scripts/generate_lembar_kerja.js`), isi diverifikasi dengan pandoc.
- [x] 8. Susun ringkasan untuk presentasi (poin-poin yang harus didemonstrasikan ke asesor sesuai FR.IA.04A).
  - Tercantum di bagian akhir `Lembar_Kerja_Asesi_Terisi.docx` ("Ringkasan untuk Presentasi").

### Review

**Kode & test (kelompok pekerjaan 2 - Pengujian Berbasis Program Uji dan Otomasi):**
- `src/siperu.py`: fungsi `ajukan()` disalin apa adanya dari Lampiran A (tidak diubah), menjadi kode yang diuji.
- `tests/test_ajukan.py`: 6 unit test (pytest) dengan teknik Equivalence Partitioning + Boundary Value Analysis terhadap R1-R4, memakai `unittest.mock.Mock` sebagai pengganti modul `db` dan `notif`. Hasil run: 4 lulus, 2 gagal (0,42-0,55 detik total).
- Dua kasus gagal membuktikan dua defect nyata pada kode produksi (bukan pada test): (1) pemeriksaan bentrok R1 tidak menangkap semua pola tumpang tindih interval; (2) aturan R3 (batas H-1) tidak diperiksa sama sekali di kode. Kode produksi SENGAJA tidak diperbaiki, sesuai instruksi soal untuk mencatat temuan apa adanya.
- `tasks/todo.md` ini dipakai sebagai pelacak rencana & progres sesuai alur kerja proyek.

**Dokumen hasil (deliverable utama):**
- `Lembar_Kerja_Asesi_Terisi.docx` berisi 4 bagian sesuai permintaan soal FR.IA.04A: (1) tabel unit test + kesalahan terhadap aturan bisnis, (2) rencana uji otomatis (6 kasus regresi + 1 skenario UAT, dengan waktu eksekusi), (3) pemeriksaan kode terhadap coding guideline Lampiran B (5 temuan berprioritas), (4) analisis kesiapan beban (target 200 pengguna vs hasil stress test Lampiran D, kesimpulan "belum siap", 6 rekomendasi), ditutup ringkasan presentasi 5+10 menit.
- `scripts/generate_lembar_kerja.js`: skrip Node (`docx` npm package) yang menghasilkan dokumen di atas; bisa dijalankan ulang bila ada revisi isi.

**Catatan/keterbatasan:**
- LibreOffice (`soffice`) tidak terpasang di mesin Windows ini sehingga dokumen tidak bisa dirender ke PDF/gambar untuk pratinjau visual; verifikasi dilakukan dengan `pandoc -t markdown` untuk memastikan seluruh isi (teks & tabel) tersimpan benar. Disarankan membuka file di Microsoft Word untuk pengecekan tata letak sebelum presentasi ke asesor.
- Folder kerja ini bukan git repository, sehingga tidak ada commit yang dibuat (aturan "commit setiap langkah" pada CLAUDE.md tidak berlaku tanpa repo git).
