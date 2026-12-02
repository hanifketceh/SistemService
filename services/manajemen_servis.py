"""
services/manajemen_servis.py

Logika bisnis utama untuk mengelola data kendaraan dan riwayat servis.
Kelas ManajemenServis menghubungkan model, storage, dan validasi
menjadi satu kesatuan operasi yang lengkap.
"""

import os
from datetime import datetime

# Import model
from models.kendaraan import Kendaraan
from models.servis import Servis

# Import utilitas
from utils.storage import (
    baca_csv, tambah_ke_csv, tulis_csv, inisialisasi_csv
)
from utils.validasi import validasi_tidak_kosong, validasi_tahun, validasi_biaya


# Kunci pengurutan yang tersedia: nama pilihan -> fungsi kunci (lambda).
KUNCI_URUT = {
    'nama': lambda kendaraan: kendaraan.nama_pemilik.casefold(),
    'tahun': lambda kendaraan: int(kendaraan.tahun),
    'tahun_desc': lambda kendaraan: int(kendaraan.tahun),
    'merek': lambda kendaraan: kendaraan.merek.casefold(),
}


def cari_linear(daftar, kata_kunci):
    """
    Pencarian linear (linear search) pada daftar kendaraan.
    Setiap objek diperiksa satu per satu dari awal sampai akhir; objek
    dipertahankan bila kata kunci muncul di salah satu kolomnya
    (ID, nama pemilik, nomor polisi, merek, jenis, atau tahun).
    Kompleksitas O(n). Kata kunci kosong mengembalikan seluruh data.
    """
    kunci = kata_kunci.strip().casefold()
    if not kunci:
        return list(daftar)
    hasil = []
    for kendaraan in daftar:
        kolom = (kendaraan.id_kendaraan, kendaraan.nama_pemilik,
                 kendaraan.nomor_polisi, kendaraan.merek,
                 kendaraan.jenis, kendaraan.tahun)
        if any(kunci in nilai.casefold() for nilai in kolom):
            hasil.append(kendaraan)
    return hasil


def urutkan_kendaraan(daftar, urutkan='nama'):
    """
    Mengurutkan kendaraan memakai sorted() (algoritma Timsort, O(n log n),
    stabil) dengan lambda dari KUNCI_URUT sebagai key function.

    Raises:
        ValueError: jika pilihan urutan tidak dikenal.
    """
    if urutkan not in KUNCI_URUT:
        raise ValueError("Pilihan pengurutan tidak valid.")
    return sorted(daftar, key=KUNCI_URUT[urutkan],
                  reverse=(urutkan == 'tahun_desc'))


def hitung_total_biaya(*daftar_servis):
    """
    Menjumlahkan biaya dari sejumlah objek Servis (agregat dengan *args).

    Contoh: hitung_total_biaya(servis1, servis2) atau
            hitung_total_biaya(*semua_servis)
    """
    return sum(map(lambda servis: float(servis.biaya), daftar_servis))


def ringkas_servis(daftar_servis, **filter_opsi):
    """
    Menyaring riwayat servis memakai **kwargs lalu menghitung agregatnya.

    Opsi filter (semuanya opsional):
        nomor_polisi  - hanya servis kendaraan tersebut
        jenis_servis  - hanya jenis servis tersebut
        min_biaya     - hanya servis dengan biaya >= nilai ini
    Returns:
        dict berisi 'jumlah' transaksi dan 'total' biaya.
    """
    hasil = list(daftar_servis)
    if 'nomor_polisi' in filter_opsi:
        plat = filter_opsi['nomor_polisi'].casefold()
        hasil = [x for x in hasil if x.nomor_polisi.casefold() == plat]
    if 'jenis_servis' in filter_opsi:
        jenis = filter_opsi['jenis_servis'].casefold()
        hasil = [x for x in hasil if x.jenis_servis.casefold() == jenis]
    if 'min_biaya' in filter_opsi:
        batas = float(filter_opsi['min_biaya'])
        hasil = list(filter(lambda x: float(x.biaya) >= batas, hasil))
    return {'jumlah': len(hasil), 'total': hitung_total_biaya(*hasil)}


class ManajemenServis:
    """Kelas utama untuk mengelola seluruh operasi data."""

    def __init__(self, dir_data):
        """
        Inisialisasi ManajemenServis.
        Parameter:
            dir_data - path ke direktori penyimpanan file CSV
        """
        self.path_kendaraan = os.path.join(dir_data, 'kendaraan.csv')
        self.path_servis = os.path.join(dir_data, 'riwayat_servis.csv')

        # Isi data contoh jika CSV masih kosong
        self._inisialisasi_data_awal()

    # ========================================================
    # INISIALISASI DATA AWAL
    # ========================================================

    def _inisialisasi_data_awal(self):
        """
        Mengisi file CSV dengan data contoh jika masih kosong.
        Data contoh TIDAK akan menimpa data yang sudah tersimpan.
        """
        # Data contoh kendaraan
        data_kendaraan = [
        ]

        # Data contoh riwayat servis
        data_servis = [
        ]

        inisialisasi_csv(self.path_kendaraan, Kendaraan.FIELDNAMES,
                         data_kendaraan)
        inisialisasi_csv(self.path_servis, Servis.FIELDNAMES,
                         data_servis)

    # ========================================================
    # FUNGSI INTERNAL (HELPER)
    # ========================================================

    def _muat_kendaraan(self):
        """Memuat seluruh data kendaraan dari file CSV."""
        data = baca_csv(self.path_kendaraan)
        # Konversi setiap dictionary menjadi objek Kendaraan
        return [Kendaraan.from_dict(d) for d in data]

    def _muat_servis(self):
        """Memuat seluruh data servis dari file CSV."""
        data = baca_csv(self.path_servis)
        return [Servis.from_dict(d) for d in data]

    def _id_kendaraan_baru(self):
        """Membuat ID kendaraan baru secara otomatis."""
        daftar = self._muat_kendaraan()
        if not daftar:
            return '1'
        # Ambil ID terbesar lalu tambah 1
        max_id = max(int(k.id_kendaraan) for k in daftar)
        return str(max_id + 1)

    def _id_servis_baru(self):
        """Membuat ID servis baru secara otomatis."""
        daftar = self._muat_servis()
        if not daftar:
            return '1'
        max_id = max(int(s.id_servis) for s in daftar)
        return str(max_id + 1)

    def daftar_kendaraan(self, kata_kunci='', urutkan='nama'):
        """Mengembalikan kendaraan yang cocok dengan pencarian dan urutan."""
        hasil = cari_linear(self._muat_kendaraan(), kata_kunci)
        return urutkan_kendaraan(hasil, urutkan)

    def daftar_servis(self):
        """Mengembalikan seluruh riwayat servis."""
        return self._muat_servis()

    def simpan_kendaraan(self, **data):
        """Validasi dan simpan kendaraan baru; mengembalikan objeknya."""
        validasi_tidak_kosong(
            nama_pemilik=data.get('nama_pemilik', ''),
            nomor_polisi=data.get('nomor_polisi', ''),
            merek=data.get('merek', ''),
            jenis=data.get('jenis', ''),
            tahun=data.get('tahun', '')
        )
        validasi_tahun(data['tahun'])
        kendaraan = Kendaraan(
            self._id_kendaraan_baru(),
            data['nama_pemilik'].strip(),
            data['nomor_polisi'].strip(),
            data['merek'].strip(),
            data['jenis'].strip(),
            str(data['tahun']).strip()
        )
        tambah_ke_csv(
            self.path_kendaraan, kendaraan.to_dict(), Kendaraan.FIELDNAMES
        )
        return kendaraan

    def simpan_servis(self, **data):
        """Validasi dan simpan riwayat servis baru; mengembalikan objeknya."""
        validasi_tidak_kosong(
            nomor_polisi=data.get('nomor_polisi', ''),
            tanggal_servis=data.get('tanggal_servis', ''),
            jenis_servis=data.get('jenis_servis', ''),
            deskripsi=data.get('deskripsi', ''),
            biaya=data.get('biaya', ''),
            nama_bengkel=data.get('nama_bengkel', '')
        )
        validasi_biaya(data['biaya'])
        try:
            datetime.strptime(data['tanggal_servis'].strip(), '%Y-%m-%d')
        except ValueError:
            raise ValueError("Tanggal servis harus berformat YYYY-MM-DD.")
        nomor_polisi = data['nomor_polisi'].strip()
        if not any(
            kendaraan.nomor_polisi.casefold() == nomor_polisi.casefold()
            for kendaraan in self._muat_kendaraan()
        ):
            raise ValueError(
                f"Kendaraan '{nomor_polisi}' tidak terdaftar. "
                "Tambahkan kendaraan terlebih dahulu."
            )

        servis = Servis(
            self._id_servis_baru(),
            nomor_polisi,
            data['tanggal_servis'].strip(),
            data['jenis_servis'].strip(),
            data['deskripsi'].strip(),
            str(data['biaya']).strip(),
            data['nama_bengkel'].strip()
        )
        tambah_ke_csv(self.path_servis, servis.to_dict(), Servis.FIELDNAMES)
        return servis

    # ========================================================
    # HAPUS DATA
    # ========================================================

    def hapus_kendaraan_id(self, id_kendaraan):
        """
        Menghapus kendaraan berdasarkan ID.
        Kendaraan yang masih memiliki riwayat servis tidak dapat dihapus.

        Returns:
            bool: True jika data ditemukan dan dihapus, selain itu False.
        """
        kendaraan = baca_csv(self.path_kendaraan)
        target = next(
            (row for row in kendaraan
             if row.get('id_kendaraan') == str(id_kendaraan)),
            None
        )
        if target is None:
            return False

        nomor_polisi = target.get('nomor_polisi', '').upper()
        servis = self._muat_servis()
        if any(s.nomor_polisi.upper() == nomor_polisi for s in servis):
            raise ValueError(
                "Kendaraan masih memiliki riwayat servis. "
                "Hapus riwayat servis terkait terlebih dahulu."
            )

        tulis_csv(
            self.path_kendaraan,
            [row for row in kendaraan
             if row.get('id_kendaraan') != str(id_kendaraan)],
            Kendaraan.FIELDNAMES
        )
        return True

    def hapus_servis_id(self, id_servis):
        """
        Menghapus riwayat servis berdasarkan ID.

        Returns:
            bool: True jika data ditemukan dan dihapus, selain itu False.
        """
        servis = baca_csv(self.path_servis)
        if not any(row.get('id_servis') == str(id_servis) for row in servis):
            return False

        tulis_csv(
            self.path_servis,
            [row for row in servis if row.get('id_servis') != str(id_servis)],
            Servis.FIELDNAMES
        )
        return True
