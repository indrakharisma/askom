"""
Unit test untuk fungsi ajukan() SIPERU (src/siperu.py).
Teknik: Equivalence Partitioning (EP) dan Boundary Value Analysis (BVA)
terhadap aturan bisnis R1 (tidak boleh bentrok), R2 (durasi maks 3 jam),
R3 (pengajuan maks H-1), R4 (hanya mahasiswa aktif).

db dan notif adalah data tiruan (mock), karena basis data dan notifikasi
asli belum tersedia. Fungsi test ini bertindak sebagai driver test.
"""
import datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.siperu import ajukan


def buat_db(mahasiswa_aktif=True, peminjaman_lain=None):
    """Driver: membuat mock modul db sesuai kondisi yang diuji."""
    db = Mock()
    db.mahasiswa_aktif.return_value = mahasiswa_aktif
    db.peminjaman.return_value = peminjaman_lain or []
    return db


def buat_notif():
    return Mock()


def booking(mulai, selesai):
    return SimpleNamespace(mulai=mulai, selesai=selesai)


# TC1 - Normal/valid (EP: semua aturan terpenuhi) -> DITERIMA
def test_tc1_pengajuan_valid_diterima():
    db = buat_db(mahasiswa_aktif=True, peminjaman_lain=[])
    notif = buat_notif()
    besok_h2 = datetime.date.today() + datetime.timedelta(days=2)

    hasil = ajukan("111", "R1", besok_h2, 8, 10, db, notif)

    assert hasil == "DITERIMA"
    db.simpan.assert_called_once_with("111", "R1", besok_h2, 8, 10)
    notif.kirim.assert_called_once()


# TC2 - Bentrok yang terdeteksi kode (EP: mulai baru strictly di dalam rentang lama) -> BENTROK
def test_tc2_bentrok_di_tengah_rentang_terdeteksi():
    db = buat_db(mahasiswa_aktif=True, peminjaman_lain=[booking(10, 12)])
    notif = buat_notif()
    besok_h2 = datetime.date.today() + datetime.timedelta(days=2)

    hasil = ajukan("111", "R1", besok_h2, 11, 12, db, notif)

    assert hasil == "BENTROK"
    db.simpan.assert_not_called()
    notif.kirim.assert_not_called()


# TC3 - Mahasiswa tidak aktif (EP: R4) -> DITOLAK
def test_tc3_mahasiswa_tidak_aktif_ditolak():
    db = buat_db(mahasiswa_aktif=False, peminjaman_lain=[])
    notif = buat_notif()
    besok_h2 = datetime.date.today() + datetime.timedelta(days=2)

    hasil = ajukan("999", "R1", besok_h2, 8, 10, db, notif)

    assert hasil == "DITOLAK"
    db.simpan.assert_not_called()


# TC4 - Durasi melebihi batas (BVA: 4 jam, nilai tepat di atas batas 3 jam R2) -> DITOLAK
def test_tc4_durasi_lebih_dari_3_jam_ditolak():
    db = buat_db(mahasiswa_aktif=True, peminjaman_lain=[])
    notif = buat_notif()
    besok_h2 = datetime.date.today() + datetime.timedelta(days=2)

    hasil = ajukan("111", "R1", besok_h2, 8, 12, db, notif)  # durasi = 4

    assert hasil == "DITOLAK"
    db.simpan.assert_not_called()


# TC5 - BVA batas rentang: pengajuan baru MULAI SEBELUM booking lama tapi tetap tumpang tindih
# (existing 10-12, baru 9-11 -> tumpang tindih jam 10-11). Menguji apakah R1 benar-benar
# diperiksa untuk semua bentuk tumpang tindih, bukan hanya saat mulai baru ada di DALAM rentang lama.
def test_tc5_bentrok_tumpang_tindih_awal_seharusnya_terdeteksi():
    db = buat_db(mahasiswa_aktif=True, peminjaman_lain=[booking(10, 12)])
    notif = buat_notif()
    besok_h2 = datetime.date.today() + datetime.timedelta(days=2)

    hasil = ajukan("111", "R1", besok_h2, 9, 11, db, notif)

    # Harapan sesuai aturan bisnis R1: BENTROK (karena 10-11 tumpang tindih dengan 10-12).
    # Test ini SENGAJA diharapkan FAIL: kode hanya memeriksa "mulai baru di dalam rentang
    # lama", sehingga tumpang tindih dari arah sebelumnya tidak terdeteksi -> DEFECT.
    assert hasil == "BENTROK"


# TC6 - Pengajuan di hari yang sama (H-0), seharusnya ditolak oleh R3 (maks H-1)
def test_tc6_pengajuan_h0_seharusnya_ditolak_r3():
    db = buat_db(mahasiswa_aktif=True, peminjaman_lain=[])
    notif = buat_notif()
    hari_ini = datetime.date.today()

    hasil = ajukan("111", "R1", hari_ini, 8, 10, db, notif)

    # Harapan sesuai aturan bisnis R3: DITOLAK (pengajuan H-0 melanggar batas maks H-1).
    # Test ini SENGAJA diharapkan FAIL: kode ajukan() tidak memiliki logika apa pun yang
    # membandingkan 'tanggal' dengan tanggal hari ini -> R3 tidak diperiksa sama sekali (DEFECT).
    assert hasil == "DITOLAK"
