"""
models/servis.py

Mendefinisikan kelas Servis untuk merepresentasikan data riwayat servis.
Setiap objek Servis menyimpan informasi lengkap satu catatan servis kendaraan.
"""


class Servis:
    """Kelas untuk merepresentasikan data riwayat servis kendaraan."""

    # Header kolom untuk file CSV riwayat servis
    FIELDNAMES = ['id_servis', 'nomor_polisi', 'tanggal_servis',
                  'jenis_servis', 'deskripsi', 'biaya', 'nama_bengkel']

    def __init__(self, id_servis, nomor_polisi, tanggal_servis,
                 jenis_servis, deskripsi, biaya, nama_bengkel):
        """Inisialisasi objek Servis dengan atribut lengkap."""
        self.id_servis = id_servis
        self.nomor_polisi = nomor_polisi
        self.tanggal_servis = tanggal_servis
        self.jenis_servis = jenis_servis
        self.deskripsi = deskripsi
        self.biaya = biaya
        self.nama_bengkel = nama_bengkel

    def __str__(self):
        """Mengembalikan representasi string objek Servis."""
        # Format biaya menjadi format rupiah
        try:
            biaya_fmt = f"Rp{int(float(self.biaya)):,}"
        except (ValueError, TypeError):
            biaya_fmt = f"Rp{self.biaya}"
        return (f"[{self.id_servis}] {self.nomor_polisi} | "
                f"{self.tanggal_servis} | {self.jenis_servis} | "
                f"{biaya_fmt} | {self.nama_bengkel}")

    def to_dict(self):
        """Mengubah objek Servis menjadi dictionary untuk CSV."""
        return {
            'id_servis': self.id_servis,
            'nomor_polisi': self.nomor_polisi,
            'tanggal_servis': self.tanggal_servis,
            'jenis_servis': self.jenis_servis,
            'deskripsi': self.deskripsi,
            'biaya': self.biaya,
            'nama_bengkel': self.nama_bengkel
        }

    @staticmethod
    def from_dict(data):
        """Membuat objek Servis dari dictionary (data baris CSV)."""
        return Servis(
            id_servis=data['id_servis'],
            nomor_polisi=data['nomor_polisi'],
            tanggal_servis=data['tanggal_servis'],
            jenis_servis=data['jenis_servis'],
            deskripsi=data['deskripsi'],
            biaya=data['biaya'],
            nama_bengkel=data['nama_bengkel']
        )
