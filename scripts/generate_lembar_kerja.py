"""Menghasilkan Lembar_Kerja_Asesi_Terisi.docx berisi hasil pengerjaan soal DIT 2."""
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor

HEADER_FILL = "D9E2F3"


def set_cell_fill(cell, hex_color):
    shd = cell._tc.get_or_add_tcPr()
    el = shd.makeelement(qn("w:shd"), {qn("w:val"): "clear", qn("w:color"): "auto", qn("w:fill"): hex_color})
    shd.append(el)


def add_table(doc, widths_in, header, rows):
    table = doc.add_table(rows=1, cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, text in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = text
        cell.paragraphs[0].runs[0].bold = True
        set_cell_fill(cell, HEADER_FILL)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
    for i, w in enumerate(widths_in):
        for row in table.rows:
            row.cells[i].width = Inches(w)
    return table


def add_bullets(doc, items):
    for item in items:
        doc.add_paragraph(item, style="List Bullet")


def heading(doc, text, level=1, color="1F3864"):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor.from_string(color)


def build(out_path):
    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11)
        section.left_margin = section.right_margin = Inches(0.75)
        section.top_margin = section.bottom_margin = Inches(0.75)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Lembar Kerja Asesi - Terisi")
    run.bold = True
    run.font.size = Pt(18)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("DIT 2 - Pengujian Berbasis Program Uji dan Otomasi")
    run.italic = True
    run.font.size = Pt(12)

    doc.add_paragraph(
        "Skema: Penguji Kualitas Perangkat Lunak Muda (Associate Software Quality "
        "Tester) - 33/SSN-TIK/IX/2026"
    )
    doc.add_paragraph(
        "Studi kasus: fungsi ajukan() pada SIPERU (Sistem Peminjaman Ruang Fakultas). "
        "Kode fungsi diuji apa adanya tanpa diubah, sesuai Lampiran A."
    )

    # 1. Unit test
    heading(doc, "1. Unit Test Fungsi ajukan() (data tiruan / stub-mock)")
    doc.add_paragraph(
        "Teknik pengujian: Equivalence Partitioning (EP) dan Boundary Value Analysis "
        "(BVA) terhadap aturan bisnis R1-R4. db dan notif digantikan mock "
        "(unittest.mock.Mock); fungsi test bertindak sebagai driver test. Kode "
        "lengkap: tests/test_ajukan.py."
    )
    add_table(
        doc,
        [0.4, 1.3, 1.9, 2.0, 1.1, 1.1, 0.9],
        ["No", "Teknik pengujian", "Kasus uji", "Data masukan", "Hasil diharapkan", "Hasil aktual", "Lulus/Gagal"],
        [
            ["1", "EP - valid", "Pengajuan valid, semua aturan terpenuhi", "aktif; R1; H-2; 08.00-10.00; tanpa bentrok", "DITERIMA", "DITERIMA", "Lulus"],
            ["2", "BVA - titik di dalam rentang", "Bentrok di tengah rentang booking lain", "existing 10-12; baru 11-12", "BENTROK", "BENTROK", "Lulus"],
            ["3", "EP - invalid (R4)", "Mahasiswa tidak aktif", "mahasiswa_aktif=False; 08.00-10.00", "DITOLAK", "DITOLAK", "Lulus"],
            ["4", "BVA - durasi (R2)", "Durasi melebihi 3 jam", "08.00-12.00 (durasi 4 jam)", "DITOLAK", "DITOLAK", "Lulus"],
            ["5", "BVA - batas rentang (R1)", "Tumpang tindih dari awal rentang tidak terdeteksi", "existing 10-12; baru 09-11", "BENTROK", "DITERIMA", "Gagal"],
            ["6", "EP - tanggal (R3)", "Pengajuan di hari yang sama (H-0)", "tanggal = hari ini; 08.00-10.00", "DITOLAK", "DITERIMA", "Gagal"],
        ],
    )
    p = doc.add_paragraph()
    p.add_run("Hasil eksekusi pytest: 4 passed, 2 failed, total waktu 0.42-0.55 detik.").bold = True

    heading(doc, "Kesalahan yang ditemukan terhadap aturan bisnis", level=2, color="2E5496")
    add_bullets(
        doc,
        [
            "R1 (tidak boleh bentrok) tidak diperiksa secara lengkap. Kode hanya "
            "mendeteksi bentrok bila jam mulai pengajuan baru berada STRICT DI DALAM "
            "rentang booking lama (mulai > p.mulai and mulai < p.selesai). Pola "
            "tumpang tindih lain lolos tanpa terdeteksi: (a) pengajuan baru yang "
            "mulai sebelum booking lama tapi selesainya masuk ke rentang lama "
            "(co. lama 10-12, baru 9-11); (b) pengajuan baru yang mencakup seluruh "
            "rentang booking lama (co. lama 10-11, baru 9-12); (c) pengajuan baru "
            "dengan jam mulai tepat sama dengan jam mulai booking lama (operator "
            "pembanding bersifat strict '>', bukan '>=').",
            "R3 (pengajuan paling lambat H-1) tidak diperiksa sama sekali di dalam "
            "kode. Parameter tanggal hanya dipakai untuk query dan penyimpanan, "
            "tidak pernah dibandingkan dengan tanggal hari ini. Akibatnya pengajuan "
            "H-0 (atau tanggal yang sudah lewat) tetap bisa DITERIMA selama R1, R2, "
            "R4 terpenuhi.",
        ],
    )

    # 2. Rencana uji otomatis
    heading(doc, "2. Rencana Uji Otomatis")
    add_table(
        doc,
        [0.4, 4.5, 0.9, 2.7],
        ["No", "Kasus uji / skenario yang diotomasi", "Jenis", "Kapan dijalankan"],
        [
            ["1", "TC1 - Pengajuan valid -> DITERIMA", "Regresi", "Setiap kode ajukan()/db/notif berubah (CI tiap push/PR)"],
            ["2", "TC2 - Bentrok di tengah rentang -> BENTROK", "Regresi", "Setiap kode ajukan() berubah (CI tiap push/PR)"],
            ["3", "TC3 - Mahasiswa tidak aktif -> DITOLAK", "Regresi", "Setiap kode ajukan() berubah (CI tiap push/PR)"],
            ["4", "TC4 - Durasi > 3 jam -> DITOLAK", "Regresi", "Setiap kode ajukan() berubah (CI tiap push/PR)"],
            ["5", "TC5 & TC6 - tumpang tindih R1 dan batas H-1 R3 (saat ini gagal/defect terbuka)", "Regresi", "Setiap kode ajukan() berubah; wajib dijalankan ulang segera setelah defect R1/R3 diperbaiki, untuk memverifikasi fix"],
            ["6", "Skenario UAT: mahasiswa login, cari ruang kosong, ajukan peminjaman 1 jam untuk besok, menerima notifikasi 'Pengajuan diterima', ruang tidak bisa diajukan mahasiswa lain pada jam sama", "UAT", "Sekali menjelang rilis (sebelum semester baru dimulai), bersama dosen/perwakilan pengguna, sesuai SOP langkah 9"],
        ],
    )
    doc.add_paragraph(
        "Waktu eksekusi: keenam kasus otomatis (TC1-TC6) berjalan di pytest dengan "
        "total 0.42-0.55 detik, jauh di bawah target 2 detik, sehingga layak "
        "dijalankan di setiap commit/CI. Skenario UAT dijalankan manual, estimasi "
        "15-20 menit per sesi sesuai SOP (langkah 9: 20 menit)."
    )

    # 3. Pemeriksaan kode
    heading(doc, "3. Pemeriksaan Kode terhadap Coding Guideline (Lampiran B)")
    add_table(
        doc,
        [0.4, 3.2, 3.9, 0.9],
        ["No", "Ketentuan coding guideline", "Temuan pada Lampiran A", "Prioritas"],
        [
            ["1", "Guideline 4: setiap aturan bisnis R1-R4 diperiksa di kode", "R3 (pengajuan maks H-1) tidak diperiksa sama sekali; parameter tanggal tidak pernah dibandingkan dengan tanggal hari ini", "Tinggi"],
            ["2", "Cacat fungsional terkait pemeriksaan R1 (bagian dari guideline 4)", "Pemeriksaan bentrok tidak lengkap - hanya menangani 1 dari beberapa pola tumpang tindih interval (lihat detail bagian 1)", "Tinggi"],
            ["3", "Guideline 2: tidak menulis angka langsung dalam logika, gunakan konstanta bernama", "Angka 3 pada 'if selesai - mulai > 3' ditulis langsung (magic number); seharusnya konstanta bernama, misal DURASI_MAKS_JAM = 3", "Sedang"],
            ["4", "Guideline 3: setiap fungsi punya komentar/docstring yang menjelaskan tujuan, masukan, keluaran", "Fungsi ajukan() tidak memiliki docstring maupun komentar apa pun", "Sedang"],
            ["5", "Guideline 1: nama fungsi/variabel jelas dan konsisten", "Nama variabel loop 'p' (objek peminjaman) kurang deskriptif dibanding variabel lain yang sudah jelas (nim, ruang, tanggal, mulai, selesai)", "Rendah"],
        ],
    )

    # 4. Analisis kesiapan beban
    heading(doc, "4. Analisis Kesiapan Beban")
    add_table(
        doc,
        [1.7, 6.7],
        ["Butir", "Isian"],
        [
            ["Target beban", "200 pengguna bersamaan (puncak awal semester, Lampiran C), waktu respons <= 2 detik, tingkat galat mendekati 0% karena ini transaksi peminjaman ruang yang kritikal"],
            ["Perbandingan dengan hasil stress test awal", "Pada 200 pengguna: respons rata-rata 3,2 detik (melebihi target 60%) dan galat 4% (bukan 0%). Bahkan pada 100 pengguna (separuh target) respons sudah 1,5 detik, mendekati batas. Pada 300 pengguna, galat melonjak ke 15% - sistem semakin tidak stabil begitu melewati ambang 200 pengguna."],
            ["Kesimpulan kesiapan aplikasi", "BELUM SIAP menghadapi 200 pengguna bersamaan pada awal semester baru. Baik waktu respons maupun tingkat galat pada beban target sudah melampaui target yang ditetapkan."],
            ["Rekomendasi untuk tim", "(1) Profil & temukan bottleneck sebelum go-live (cek apakah notif.kirim bersifat blocking/sinkron, jadikan asinkron/antrian). (2) Tambahkan index pada kombinasi (ruang, tanggal) agar pengecekan bentrok lebih cepat. (3) Lakukan load test ulang, target lulus di 200 pengguna (<=2 detik, galat 0%), uji juga sampai 300 sebagai margin aman. (4) Pertimbangkan caching pencarian ruang (60% akses) dan scaling kapasitas server. (5) Perbaiki dulu defect fungsional R1 & R3 sebelum stress test ulang, karena pengecekan bentrok yang tidak lengkap berisiko menambah double-booking saat beban tinggi. (6) Jika hasil masih di atas target, pertimbangkan akses bertahap per angkatan (staggered access) sebagai mitigasi sementara."],
        ],
    )

    heading(doc, "Ringkasan untuk Presentasi (5 menit presentasi + 10 menit tanya jawab)")
    add_bullets(
        doc,
        [
            "Demo unit test (pytest -v) di depan asesor: tunjukkan 4 lulus, 2 gagal, "
            "dan jelaskan 2 defect yang terungkap (R1 tumpang tindih tidak lengkap, "
            "R3 tidak diperiksa).",
            "Tunjukkan rencana uji otomatis: 6 kasus regresi (total < 1 detik) + 1 "
            "skenario UAT, dan kapan masing-masing dijalankan.",
            "Sampaikan 5 temuan code review dengan prioritas, utamakan 2 temuan "
            "Tinggi (R1 dan R3) karena berdampak langsung ke fungsi bisnis.",
            "Tutup dengan kesimpulan kesiapan beban: BELUM SIAP pada 200 pengguna, "
            "sertakan data pembanding dan 6 rekomendasi konkret ke tim.",
        ],
    )

    doc.save(out_path)
    print(f"written: {out_path}")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Lembar_Kerja_Asesi_Terisi.docx")
