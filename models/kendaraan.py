"""
models/kendaraan.py

Mendefinisikan kelas Kendaraan untuk merepresentasikan data kendaraan.
Setiap objek Kendaraan menyimpan informasi lengkap satu kendaraan.
"""


class Kendaraan:
    """Kelas untuk merepresentasikan data kendaraan milik pengguna."""

    # Header kolom untuk file CSV kendaraan
    FIELDNAMES = ['id_kendaraan', 'nama_pemilik', 'nomor_polisi',
                  'merek', 'jenis', 'tahun']

    def __init__(self, id_kendaraan, nama_pemilik, nomor_polisi,
                 merek, jenis, tahun):
        """Inisialisasi objek Kendaraan dengan atribut lengkap."""
        self.id_kendaraan = id_kendaraan
        self.nama_pemilik = nama_pemilik
        self.nomor_polisi = nomor_polisi
        self.merek = merek
        self.jenis = jenis
        self.tahun = tahun

    def __str__(self):
        """Mengembalikan representasi string objek Kendaraan."""
        return (f"[{self.id_kendaraan}] {self.merek} {self.jenis} "
                f"({self.tahun}) - {self.nomor_polisi} "
                f"| Pemilik: {self.nama_pemilik}")

    def to_dict(self):
        """Mengubah objek Kendaraan menjadi dictionary untuk CSV."""
        return {
            'id_kendaraan': self.id_kendaraan,
            'nama_pemilik': self.nama_pemilik,
            'nomor_polisi': self.nomor_polisi,
            'merek': self.merek,
            'jenis': self.jenis,
            'tahun': self.tahun
        }

    @staticmethod
    def from_dict(data):
        """Membuat objek Kendaraan dari dictionary (data baris CSV)."""
        return Kendaraan(
            id_kendaraan=data['id_kendaraan'],
            nama_pemilik=data['nama_pemilik'],
            nomor_polisi=data['nomor_polisi'],
            merek=data['merek'],
            jenis=data['jenis'],
            tahun=data['tahun']
        )
