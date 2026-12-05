"""
tests/test_servisku.py

Unit test untuk menguji fungsionalitas aplikasi ServisKu.
Menggunakan modul unittest bawaan Python.

Jalankan dengan perintah:
    python3 -m unittest tests.test_servisku -v
"""

import unittest
import os
import sys
import tempfile

# Tambahkan path root proyek agar modul bisa di-import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.kendaraan import Kendaraan
from models.servis import Servis
from utils.validasi import validasi_tidak_kosong, validasi_tahun, validasi_biaya
from utils.storage import baca_csv, tulis_csv
from utils.algoritma import linear_search, merge_sort
from services.manajemen_servis import ManajemenServis
from ui.dashboard import create_app


# ============================================================
# TEST KELAS KENDARAAN
# ============================================================

class TestKendaraan(unittest.TestCase):
    """Unit test untuk kelas Kendaraan."""

    def test_buat_kendaraan(self):
        """Test pembuatan objek Kendaraan."""
        k = Kendaraan('1', 'Andi', 'BE 1234 ABC', 'Honda', 'Beat', '2020')
        self.assertEqual(k.id_kendaraan, '1')
        self.assertEqual(k.nama_pemilik, 'Andi')
        self.assertEqual(k.nomor_polisi, 'BE 1234 ABC')
        self.assertEqual(k.merek, 'Honda')
        self.assertEqual(k.jenis, 'Beat')
        self.assertEqual(k.tahun, '2020')

    def test_to_dict(self):
        """Test konversi objek Kendaraan ke dictionary."""
        k = Kendaraan('1', 'Andi', 'BE 1234 ABC', 'Honda', 'Beat', '2020')
        d = k.to_dict()
        self.assertEqual(d['id_kendaraan'], '1')
        self.assertEqual(d['merek'], 'Honda')
        self.assertEqual(len(d), 6)  # Harus ada 6 field

    def test_from_dict(self):
        """Test pembuatan objek Kendaraan dari dictionary."""
        data = {
            'id_kendaraan': '1', 'nama_pemilik': 'Andi',
            'nomor_polisi': 'BE 1234 ABC', 'merek': 'Honda',
            'jenis': 'Beat', 'tahun': '2020'
        }
        k = Kendaraan.from_dict(data)
        self.assertEqual(k.merek, 'Honda')
        self.assertEqual(k.jenis, 'Beat')

    def test_str(self):
        """Test representasi string Kendaraan."""
        k = Kendaraan('1', 'Andi', 'BE 1234 ABC', 'Honda', 'Beat', '2020')
        teks = str(k)
        self.assertIn('Honda', teks)
        self.assertIn('BE 1234 ABC', teks)


# ============================================================
# TEST KELAS SERVIS
# ============================================================

class TestServis(unittest.TestCase):
    """Unit test untuk kelas Servis."""

    def test_buat_servis(self):
        """Test pembuatan objek Servis."""
        s = Servis('1', 'BE 1234 ABC', '2026-01-15', 'Servis Rutin',
                   'Ganti oli', '85000', 'Bengkel Jaya')
        self.assertEqual(s.id_servis, '1')
        self.assertEqual(s.nomor_polisi, 'BE 1234 ABC')
        self.assertEqual(s.biaya, '85000')

    def test_to_dict(self):
        """Test konversi objek Servis ke dictionary."""
        s = Servis('1', 'BE 1234 ABC', '2026-01-15', 'Servis Rutin',
                   'Ganti oli', '85000', 'Bengkel Jaya')
        d = s.to_dict()
        self.assertEqual(d['jenis_servis'], 'Servis Rutin')
        self.assertEqual(len(d), 7)  # Harus ada 7 field

    def test_from_dict(self):
        """Test pembuatan objek Servis dari dictionary."""
        data = {
            'id_servis': '1', 'nomor_polisi': 'BE 1234 ABC',
            'tanggal_servis': '2026-01-15', 'jenis_servis': 'Servis Rutin',
            'deskripsi': 'Ganti oli', 'biaya': '85000',
            'nama_bengkel': 'Bengkel Jaya'
        }
        s = Servis.from_dict(data)
        self.assertEqual(s.nama_bengkel, 'Bengkel Jaya')


# ============================================================
# TEST FUNGSI VALIDASI
# ============================================================

class TestValidasi(unittest.TestCase):
    """Unit test untuk fungsi-fungsi validasi."""

    def test_validasi_tidak_kosong_valid(self):
        """Test: field yang terisi tidak boleh error."""
        # Tidak boleh raise exception
        validasi_tidak_kosong(nama="Andi", merek="Honda")

    def test_validasi_tidak_kosong_invalid(self):
        """Test: field kosong harus raise ValueError."""
        with self.assertRaises(ValueError):
            validasi_tidak_kosong(nama="", merek="Honda")

    def test_validasi_tahun_valid(self):
        """Test: tahun yang benar mengembalikan integer."""
        self.assertEqual(validasi_tahun('2020'), 2020)

    def test_validasi_tahun_bukan_angka(self):
        """Test: tahun bukan angka harus raise ValueError."""
        with self.assertRaises(ValueError):
            validasi_tahun('abc')

    def test_validasi_tahun_di_luar_rentang(self):
        """Test: tahun di luar 1900-2030 harus raise ValueError."""
        with self.assertRaises(ValueError):
            validasi_tahun('1800')

    def test_validasi_biaya_valid(self):
        """Test: biaya yang benar mengembalikan float."""
        self.assertEqual(validasi_biaya('85000'), 85000.0)

    def test_validasi_biaya_negatif(self):
        """Test: biaya negatif harus raise ValueError."""
        with self.assertRaises(ValueError):
            validasi_biaya('-1000')

    def test_validasi_biaya_bukan_angka(self):
        """Test: biaya bukan angka harus raise ValueError."""
        with self.assertRaises(ValueError):
            validasi_biaya('gratis')


# ============================================================
# TEST FUNGSI STORAGE CSV
# ============================================================

class TestStorage(unittest.TestCase):
    """Unit test untuk fungsi baca/tulis CSV."""

    def setUp(self):
        """Siapkan file CSV sementara untuk testing."""
        self.test_file = os.path.join(
            os.path.dirname(__file__), 'test_temp.csv'
        )

    def tearDown(self):
        """Hapus file CSV sementara setelah test selesai."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_tulis_dan_baca_csv(self):
        """Test: tulis data ke CSV lalu baca kembali."""
        fieldnames = ['id', 'nama']
        data = [
            {'id': '1', 'nama': 'Andi'},
            {'id': '2', 'nama': 'Budi'}
        ]
        tulis_csv(self.test_file, data, fieldnames)
        hasil = baca_csv(self.test_file)
        self.assertEqual(len(hasil), 2)
        self.assertEqual(hasil[0]['nama'], 'Andi')
        self.assertEqual(hasil[1]['nama'], 'Budi')

    def test_baca_csv_file_tidak_ada(self):
        """Test: membaca file yang tidak ada mengembalikan list kosong."""
        hasil = baca_csv('file_yang_tidak_ada_12345.csv')
        self.assertEqual(hasil, [])


class TestHapusData(unittest.TestCase):
    """Unit test penghapusan data melalui layanan manajemen."""

    def setUp(self):
        """Siapkan direktori data terpisah untuk setiap pengujian."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manajer = ManajemenServis(self.temp_dir.name)
        tulis_csv(self.manajer.path_kendaraan, [{
            'id_kendaraan': '1', 'nama_pemilik': 'Andi Pratama',
            'nomor_polisi': 'BE 1234 ABC', 'merek': 'Honda',
            'jenis': 'Beat', 'tahun': '2020'
        }], Kendaraan.FIELDNAMES)
        tulis_csv(self.manajer.path_servis, [{
            'id_servis': '1', 'nomor_polisi': 'BE 1234 ABC',
            'tanggal_servis': '2026-01-15', 'jenis_servis': 'Servis Rutin',
            'deskripsi': 'Ganti oli', 'biaya': '85000',
            'nama_bengkel': 'Bengkel Tes'
        }], Servis.FIELDNAMES)

    def tearDown(self):
        """Hapus direktori sementara setelah pengujian."""
        self.temp_dir.cleanup()

    def test_hapus_riwayat_servis_menyimpan_perubahan(self):
        """Menghapus servis berdasarkan ID harus tersimpan ke CSV."""
        self.assertTrue(self.manajer.hapus_servis_id('1'))
        self.assertNotIn(
            '1', [row['id_servis'] for row in baca_csv(self.manajer.path_servis)]
        )

    def test_hapus_kendaraan_yang_memiliki_riwayat_ditolak(self):
        """Kendaraan dengan servis terkait tidak boleh dihapus."""
        with self.assertRaises(ValueError):
            self.manajer.hapus_kendaraan_id('1')
        self.assertIn(
            '1',
            [row['id_kendaraan'] for row in baca_csv(self.manajer.path_kendaraan)]
        )

    def test_hapus_kendaraan_tanpa_riwayat(self):
        """Kendaraan tanpa servis terkait dapat dihapus."""
        kendaraan = baca_csv(self.manajer.path_kendaraan)
        kendaraan.append({
            'id_kendaraan': '99', 'nama_pemilik': 'Tester',
            'nomor_polisi': 'TEST 999', 'merek': 'Test',
            'jenis': 'Unit', 'tahun': '2024'
        })
        tulis_csv(
            self.manajer.path_kendaraan, kendaraan, Kendaraan.FIELDNAMES
        )

        self.assertTrue(self.manajer.hapus_kendaraan_id('99'))
        self.assertNotIn(
            '99',
            [row['id_kendaraan'] for row in baca_csv(self.manajer.path_kendaraan)]
        )

    def test_hapus_id_tidak_ditemukan(self):
        """ID yang tidak ditemukan tidak mengubah data."""
        self.assertFalse(self.manajer.hapus_servis_id('999'))


# ============================================================
# TEST PENCARIAN, PENGURUTAN, DAN AGREGASI (TANPA UI)
# ============================================================

class TestPencarianPengurutan(unittest.TestCase):
    """Unit test algoritma dan pengolahan data, terpisah dari UI."""

    def setUp(self):
        """Siapkan data kendaraan di direktori sementara."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.manajer = ManajemenServis(self.temp_dir.name)
        baris = [
            ('1', 'Citra', 'BE 1 A', 'Yamaha', 'Aerox', '2024'),
            ('2', 'andi', 'BE 2 B', 'Honda', 'Beat', '2020'),
            ('3', 'Budi', 'BE 3 C', 'Suzuki', 'Nex', '2022'),
        ]
        tulis_csv(
            self.manajer.path_kendaraan,
            [dict(zip(Kendaraan.FIELDNAMES, b)) for b in baris],
            Kendaraan.FIELDNAMES
        )

    def tearDown(self):
        """Hapus direktori sementara."""
        self.temp_dir.cleanup()

    def _nama(self, **opsi):
        """Mengambil daftar nama pemilik dari hasil pengolahan."""
        return [k.nama_pemilik for k in self.manajer.daftar_kendaraan(**opsi)]

    def test_linear_search(self):
        """Linear search mengembalikan semua item yang cocok."""
        self.assertEqual(linear_search([1, 2, 3, 4], lambda x: x % 2 == 0), [2, 4])

    def test_merge_sort_naik_dan_turun(self):
        """Merge sort mengurutkan tanpa mengubah data asli."""
        data = [5, 2, 9, 1]
        self.assertEqual(merge_sort(data), [1, 2, 5, 9])
        self.assertEqual(merge_sort(data, reverse=True), [9, 5, 2, 1])
        self.assertEqual(data, [5, 2, 9, 1])

    def test_merge_sort_stabil(self):
        """Item bernilai sama tetap pada urutan semula."""
        data = [('a', 1), ('b', 2), ('c', 1)]
        self.assertEqual(
            merge_sort(data, key=lambda x: x[1]),
            [('a', 1), ('c', 1), ('b', 2)]
        )
        self.assertEqual(
            merge_sort(data, key=lambda x: x[1], reverse=True),
            [('b', 2), ('a', 1), ('c', 1)]
        )

    def test_cari_kendaraan(self):
        """Pencarian tidak membedakan huruf besar dan kecil."""
        self.assertEqual(self._nama(kata_kunci='HONDA'), ['andi'])
        self.assertEqual(self._nama(kata_kunci='tidak ada'), [])

    def test_urutkan_kendaraan(self):
        """Pengurutan berdasarkan nama, tahun, dan merek."""
        self.assertEqual(self._nama(urutkan='nama'), ['andi', 'Budi', 'Citra'])
        self.assertEqual(self._nama(urutkan='tahun'), ['andi', 'Budi', 'Citra'])
        self.assertEqual(self._nama(urutkan='tahun_desc'), ['Citra', 'Budi', 'andi'])
        self.assertEqual(self._nama(urutkan='merek'), ['andi', 'Budi', 'Citra'])

    def test_hitung_total(self):
        """Total biaya menerima jumlah argumen yang fleksibel."""
        self.assertEqual(self.manajer.hitung_total(), 0)
        self.assertEqual(self.manajer.hitung_total('1000', 2500), 3500.0)


class TestFileRusak(unittest.TestCase):
    """Unit test penanganan file CSV yang rusak."""

    def _buka_dengan(self, isi):
        """Membuat aplikasi dengan file kendaraan.csv berisi data rusak."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = os.path.join(temp.name, 'kendaraan.csv')
        with open(path, 'wb') as file:
            file.write(isi)
        return create_app(temp.name).test_client(), path

    def test_file_rusak_tidak_membuat_aplikasi_crash(self):
        """Aplikasi tetap terbuka dan isi file rusak tidak ditimpa."""
        for isi in (b'\xff\xfe\x00rusak', b'a,b\n1,2\n'):
            client, path = self._buka_dengan(isi)
            self.assertEqual(client.get('/').status_code, 200)
            respons = client.post('/kendaraan/tambah', data={
                'nama_pemilik': 'A', 'nomor_polisi': 'B', 'merek': 'C',
                'jenis': 'D', 'tahun': '2020'
            })
            self.assertEqual(respons.status_code, 302)
            self.assertEqual(client.post('/servis/1/hapus').status_code, 302)
            with open(path, 'rb') as file:
                self.assertEqual(file.read(), isi)


class TestWebUI(unittest.TestCase):
    """Unit test untuk route dan formulir antarmuka web."""

    def setUp(self):
        """Buat aplikasi dan data terisolasi untuk setiap pengujian."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(self.temp_dir.name)
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        manajer = self.app.extensions['servisku_manajer']
        tulis_csv(manajer.path_kendaraan, [
            {
                'id_kendaraan': '1', 'nama_pemilik': 'Andi Pratama',
                'nomor_polisi': 'BE 1234 ABC', 'merek': 'Honda',
                'jenis': 'Beat', 'tahun': '2020'
            },
            {
                'id_kendaraan': '2', 'nama_pemilik': 'Budi Santoso',
                'nomor_polisi': 'BE 2345 DEF', 'merek': 'Yamaha',
                'jenis': 'NMAX', 'tahun': '2021'
            }
        ], Kendaraan.FIELDNAMES)
        tulis_csv(manajer.path_servis, [{
            'id_servis': '1', 'nomor_polisi': 'BE 1234 ABC',
            'tanggal_servis': '2026-01-15', 'jenis_servis': 'Servis Rutin',
            'deskripsi': 'Ganti oli', 'biaya': '85000',
            'nama_bengkel': 'Bengkel Tes'
        }], Servis.FIELDNAMES)

    def tearDown(self):
        """Bersihkan direktori data sementara."""
        self.temp_dir.cleanup()

    def test_dashboard_memuat_tabel_csv(self):
        """Halaman utama menampilkan tabel data dari CSV."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Data Kendaraan', response.data)
        self.assertIn(b'Riwayat Servis', response.data)
        self.assertIn(b'Andi Pratama', response.data)

    def test_pencarian_dan_pengurutan_di_dashboard(self):
        """Parameter pencarian dan pengurutan mengubah hasil tabel."""
        response = self.client.get('/?q=Budi&urutkan=tahun_desc')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'<td class="strong">Budi Santoso</td>', response.data)
        self.assertNotIn(b'<td class="strong">Andi Pratama</td>', response.data)

    def test_tambah_kendaraan_dari_form(self):
        """POST formulir menulis kendaraan baru ke CSV."""
        response = self.client.post('/kendaraan/tambah', data={
            'nama_pemilik': 'Dina',
            'nomor_polisi': 'BE 8888 XYZ',
            'merek': 'Suzuki',
            'jenis': 'Nex',
            'tahun': '2022'
        })
        self.assertEqual(response.status_code, 302)
        kendaraan = baca_csv(
            self.app.extensions['servisku_manajer'].path_kendaraan
        )
        self.assertTrue(any(row['nama_pemilik'] == 'Dina' for row in kendaraan))

    def test_hapus_servis_dari_tabel(self):
        """Aksi hapus pada UI menghapus riwayat dari CSV."""
        response = self.client.post('/servis/1/hapus')
        self.assertEqual(response.status_code, 302)
        servis = baca_csv(
            self.app.extensions['servisku_manajer'].path_servis
        )
        self.assertNotIn('1', [row['id_servis'] for row in servis])

    def test_tambah_servis_dari_form(self):
        """POST formulir memvalidasi dan menyimpan riwayat servis."""
        response = self.client.post('/servis/tambah', data={
            'nomor_polisi': 'BE 1234 ABC',
            'tanggal_servis': '2026-06-18',
            'jenis_servis': 'Servis Rutin',
            'deskripsi': 'Ganti oli',
            'biaya': '90000',
            'nama_bengkel': 'Bengkel Tes'
        })
        self.assertEqual(response.status_code, 302)
        servis = baca_csv(
            self.app.extensions['servisku_manajer'].path_servis
        )
        self.assertTrue(any(row['nama_bengkel'] == 'Bengkel Tes' for row in servis))

    def test_tanggal_servis_invalid_ditolak(self):
        """Formulir menolak tanggal yang tidak berformat ISO."""
        response = self.client.post('/servis/tambah', data={
            'nomor_polisi': 'BE 1234 ABC',
            'tanggal_servis': '23 06 18',
            'jenis_servis': 'Servis Rutin',
            'deskripsi': 'Ganti oli',
            'biaya': '90000',
            'nama_bengkel': 'Bengkel Tes'
        }, follow_redirects=True)
        self.assertIn(b'Tanggal servis harus berformat YYYY-MM-DD.', response.data)


if __name__ == "__main__":
    unittest.main()
