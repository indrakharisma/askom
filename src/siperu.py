# Kode fungsi ajukan() SIPERU - disalin apa adanya dari Lampiran A untuk keperluan pengujian.
# Tidak diubah secara logika agar hasil pengujian dan pemeriksaan kode mencerminkan kode asli.

def ajukan(nim, ruang, tanggal, mulai, selesai, db, notif):
    if not db.mahasiswa_aktif(nim):
        return "DITOLAK"
    if selesai - mulai > 3:
        return "DITOLAK"
    for p in db.peminjaman(ruang, tanggal):
        if mulai > p.mulai and mulai < p.selesai:
            return "BENTROK"
    db.simpan(nim, ruang, tanggal, mulai, selesai)
    notif.kirim(nim, "Pengajuan diterima")
    return "DITERIMA"
