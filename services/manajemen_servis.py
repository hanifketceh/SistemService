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
            {'id_kendaraan': '1', 'nama_pemilik': 'Andi Pratama',
             'nomor_polisi': 'BE 1234 ABC', 'merek': 'Honda',
             'jenis': 'Beat', 'tahun': '2020'},
            {'id_kendaraan': '2', 'nama_pemilik': 'Budi Santoso',
             'nomor_polisi': 'BE 2345 DEF', 'merek': 'Yamaha',
             'jenis': 'NMAX', 'tahun': '2021'},
            {'id_kendaraan': '3', 'nama_pemilik': 'Citra Dewi',
             'nomor_polisi': 'BE 3456 GHI', 'merek': 'Honda',
             'jenis': 'Vario', 'tahun': '2019'},
        ]

        # Data contoh riwayat servis
        data_servis = [
            {'id_servis': '1', 'nomor_polisi': 'BE 1234 ABC',
             'tanggal_servis': '2026-01-15', 'jenis_servis': 'Servis Rutin',
             'deskripsi': 'Ganti oli dan filter udara',
             'biaya': '85000', 'nama_bengkel': 'Bengkel Jaya Motor'},
            {'id_servis': '2', 'nomor_polisi': 'BE 2345 DEF',
             'tanggal_servis': '2026-02-20', 'jenis_servis': 'Perbaikan',
             'deskripsi': 'Ganti kampas rem depan dan belakang',
             'biaya': '150000', 'nama_bengkel': 'Bengkel Maju Jaya'},
            {'id_servis': '3', 'nomor_polisi': 'BE 1234 ABC',
             'tanggal_servis': '2026-03-10', 'jenis_servis': 'Servis Besar',
             'deskripsi': 'Tune up mesin dan ganti busi',
             'biaya': '250000', 'nama_bengkel': 'Bengkel Jaya Motor'},
            {'id_servis': '4', 'nomor_polisi': 'BE 3456 GHI',
             'tanggal_servis': '2026-04-05', 'jenis_servis': 'Servis Rutin',
             'deskripsi': 'Ganti oli mesin',
             'biaya': '75000', 'nama_bengkel': 'Bengkel Sentosa'},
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
        daftar = self._muat_kendaraan()
        kunci = kata_kunci.strip().casefold()
        if kunci:
            daftar = list(filter(
                lambda kendaraan: any(
                    kunci in nilai.casefold()
                    for nilai in (
                        kendaraan.id_kendaraan, kendaraan.nama_pemilik,
                        kendaraan.nomor_polisi, kendaraan.merek,
                        kendaraan.jenis, kendaraan.tahun
                    )
                ),
                daftar
            ))

        kunci_urut = {
            'nama': lambda kendaraan: kendaraan.nama_pemilik.casefold(),
            'tahun': lambda kendaraan: int(kendaraan.tahun),
            'tahun_desc': lambda kendaraan: int(kendaraan.tahun),
            'merek': lambda kendaraan: kendaraan.merek.casefold(),
        }
        if urutkan not in kunci_urut:
            raise ValueError("Pilihan pengurutan tidak valid.")
        return sorted(
            daftar,
            key=kunci_urut[urutkan],
            reverse=(urutkan == 'tahun_desc')
        )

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

    def tampilkan_data(self, *args):
        """
        Menampilkan satu atau lebih item data ke layar.
        Menggunakan *args sehingga bisa menerima jumlah item yang fleksibel.

        Contoh pemanggilan:
            self.tampilkan_data(kendaraan1, kendaraan2, kendaraan3)
        """
        if not args:
            print("  Tidak ada data untuk ditampilkan.")
            return
        for i, item in enumerate(args, 1):
            print(f"  {i}. {item}")

    # ========================================================
    # MENU 1: LIHAT DATA KENDARAAN
    # ========================================================

    def lihat_kendaraan(self):
        """Menampilkan seluruh data kendaraan yang tersimpan."""
        daftar = self._muat_kendaraan()
        print("\n--- DATA KENDARAAN ---")
        if not daftar:
            print("  Belum ada data kendaraan.")
        else:
            # Memanggil tampilkan_data() dengan *args (unpacking list)
            self.tampilkan_data(*daftar)
        print()

    # ========================================================
    # MENU 2: TAMBAH KENDARAAN
    # ========================================================

    def tambah_kendaraan(self):
        """Menambahkan data kendaraan baru melalui input pengguna."""
        print("\n--- TAMBAH KENDARAAN BARU ---")
        try:
            nama_pemilik = input("  Nama Pemilik    : ").strip()
            nomor_polisi = input("  Nomor Polisi    : ").strip()
            merek        = input("  Merek Kendaraan : ").strip()
            jenis        = input("  Jenis Kendaraan : ").strip()
            tahun        = input("  Tahun Kendaraan : ").strip()

            # Validasi semua field tidak boleh kosong (**kwargs)
            validasi_tidak_kosong(
                nama_pemilik=nama_pemilik,
                nomor_polisi=nomor_polisi,
                merek=merek,
                jenis=jenis,
                tahun=tahun
            )

            # Validasi tahun harus angka dan dalam rentang wajar
            validasi_tahun(tahun)

            # Buat ID otomatis dan simpan ke CSV
            id_baru = self._id_kendaraan_baru()
            kendaraan = Kendaraan(id_baru, nama_pemilik, nomor_polisi,
                                  merek, jenis, tahun)
            tambah_ke_csv(self.path_kendaraan, kendaraan.to_dict(),
                          Kendaraan.FIELDNAMES)

            print(f"\n  [OK] Kendaraan berhasil ditambahkan!")
            print(f"       {kendaraan}")

        except ValueError as e:
            # Tangkap error validasi agar program tidak berhenti
            print(f"\n  [GAGAL] {e}")

    # ========================================================
    # MENU 3: LIHAT RIWAYAT SERVIS
    # ========================================================

    def lihat_servis(self):
        """Menampilkan seluruh riwayat servis yang tersimpan."""
        daftar = self._muat_servis()
        print("\n--- RIWAYAT SERVIS ---")
        if not daftar:
            print("  Belum ada data riwayat servis.")
        else:
            self.tampilkan_data(*daftar)

            # Tampilkan juga deskripsi perbaikan untuk setiap servis
            print("\n  Detail perbaikan:")
            for s in daftar:
                print(f"    [{s.id_servis}] {s.deskripsi}")
        print()

    # ========================================================
    # MENU 4: TAMBAH RIWAYAT SERVIS
    # ========================================================

    def tambah_servis(self):
        """Menambahkan data riwayat servis baru melalui input pengguna."""
        print("\n--- TAMBAH RIWAYAT SERVIS ---")
        try:
            nomor_polisi   = input("  Nomor Polisi        : ").strip()
            tanggal_servis = input("  Tanggal (YYYY-MM-DD): ").strip()
            jenis_servis   = input("  Jenis Servis        : ").strip()
            deskripsi      = input("  Deskripsi Perbaikan : ").strip()
            biaya          = input("  Biaya Servis (Rp)   : ").strip()
            nama_bengkel   = input("  Nama Bengkel        : ").strip()

            # Validasi semua field tidak boleh kosong (**kwargs)
            validasi_tidak_kosong(
                nomor_polisi=nomor_polisi,
                tanggal_servis=tanggal_servis,
                jenis_servis=jenis_servis,
                deskripsi=deskripsi,
                biaya=biaya,
                nama_bengkel=nama_bengkel
            )

            # Validasi biaya harus angka positif
            validasi_biaya(biaya)

            # Periksa apakah nomor polisi terdaftar di data kendaraan
            daftar_kendaraan = self._muat_kendaraan()
            # Gunakan lambda dan filter untuk mencari kendaraan
            cocok = list(filter(
                lambda k: k.nomor_polisi.upper() == nomor_polisi.upper(),
                daftar_kendaraan
            ))
            if not cocok:
                raise ValueError(
                    f"Kendaraan '{nomor_polisi}' tidak terdaftar! "
                    f"Tambahkan kendaraan terlebih dahulu."
                )

            # Buat ID otomatis dan simpan ke CSV
            id_baru = self._id_servis_baru()
            servis = Servis(id_baru, nomor_polisi, tanggal_servis,
                            jenis_servis, deskripsi, biaya, nama_bengkel)
            tambah_ke_csv(self.path_servis, servis.to_dict(),
                          Servis.FIELDNAMES)

            print(f"\n  [OK] Riwayat servis berhasil ditambahkan!")
            print(f"       {servis}")

        except ValueError as e:
            print(f"\n  [GAGAL] {e}")

    # ========================================================
    # MENU 5: HAPUS DATA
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

    def hapus_data(self):
        """Meminta konfirmasi lalu menghapus kendaraan atau riwayat servis."""
        print("\n--- HAPUS DATA ---")
        print("  1. Hapus Kendaraan")
        print("  2. Hapus Riwayat Servis")
        jenis = input("  Pilih jenis data (1-2): ").strip()
        if jenis not in ('1', '2'):
            print("  [GAGAL] Pilihan tidak valid!")
            return

        id_label = "ID kendaraan" if jenis == '1' else "ID servis"
        id_data = input(f"  Masukkan {id_label} yang akan dihapus: ").strip()
        if not id_data:
            print("  [GAGAL] ID tidak boleh kosong!")
            return

        konfirmasi = input("  Ketik HAPUS untuk mengonfirmasi: ").strip()
        if konfirmasi != "HAPUS":
            print("  Penghapusan dibatalkan.")
            return

        try:
            berhasil = (
                self.hapus_kendaraan_id(id_data)
                if jenis == '1'
                else self.hapus_servis_id(id_data)
            )
            if berhasil:
                print("  [OK] Data berhasil dihapus.")
            else:
                print(f"  [GAGAL] {id_label.capitalize()} '{id_data}' tidak ditemukan.")
        except ValueError as e:
            print(f"\n  [GAGAL] {e}")

    # ========================================================
    # MENU 6: CARI KENDARAAN (SEARCHING)
    # ========================================================

    def cari_kendaraan(self):
        """
        Mencari kendaraan berdasarkan kata kunci.
        Menggunakan algoritma linear search dengan lambda dan filter.
        """
        print("\n--- CARI KENDARAAN ---")
        kata_kunci = input("  Kata kunci (nama/nopol/merek): ").strip()

        if not kata_kunci:
            print("  [GAGAL] Kata kunci tidak boleh kosong!")
            return

        daftar = self._muat_kendaraan()
        kunci_upper = kata_kunci.upper()

        # Linear search: gunakan filter() dengan lambda
        # Cari di semua field yang relevan
        hasil = list(filter(
            lambda k: (kunci_upper in k.nama_pemilik.upper() or
                       kunci_upper in k.nomor_polisi.upper() or
                       kunci_upper in k.merek.upper() or
                       kunci_upper in k.jenis.upper()),
            daftar
        ))

        print(f"\n  Hasil pencarian untuk '{kata_kunci}':")
        if hasil:
            self.tampilkan_data(*hasil)
        else:
            print("  Tidak ditemukan kendaraan yang cocok.")
        print()

    # ========================================================
    # MENU 7: URUTKAN KENDARAAN (SORTING)
    # ========================================================

    def urutkan_kendaraan(self):
        """
        Mengurutkan dan menampilkan data kendaraan.
        Menggunakan sorted() dengan lambda sebagai key function.
        """
        print("\n--- URUTKAN KENDARAAN ---")
        print("  1. Berdasarkan Nama Pemilik (A-Z)")
        print("  2. Berdasarkan Tahun (Terlama ke Terbaru)")
        print("  3. Berdasarkan Tahun (Terbaru ke Terlama)")
        print("  4. Berdasarkan Merek (A-Z)")

        pilihan = input("  Pilih urutan (1-4): ").strip()

        daftar = self._muat_kendaraan()
        if not daftar:
            print("  Belum ada data kendaraan.")
            return

        # Sorting menggunakan sorted() dengan lambda sebagai key
        if pilihan == '1':
            hasil = sorted(daftar,
                           key=lambda k: k.nama_pemilik.lower())
            label = "Nama Pemilik (A-Z)"
        elif pilihan == '2':
            hasil = sorted(daftar,
                           key=lambda k: int(k.tahun))
            label = "Tahun (Terlama ke Terbaru)"
        elif pilihan == '3':
            hasil = sorted(daftar,
                           key=lambda k: int(k.tahun), reverse=True)
            label = "Tahun (Terbaru ke Terlama)"
        elif pilihan == '4':
            hasil = sorted(daftar,
                           key=lambda k: k.merek.lower())
            label = "Merek (A-Z)"
        else:
            print("  [GAGAL] Pilihan tidak valid!")
            return

        print(f"\n  Kendaraan diurutkan berdasarkan {label}:")
        self.tampilkan_data(*hasil)
        print()

    # ========================================================
    # MENU 8: TOTAL BIAYA SERVIS
    # ========================================================

    def total_biaya(self):
        """
        Menghitung dan menampilkan total biaya servis.
        Menggunakan lambda dengan map() untuk mengolah data biaya.
        """
        daftar_servis = self._muat_servis()

        print("\n--- TOTAL BIAYA SERVIS ---")

        if not daftar_servis:
            print("  Belum ada data riwayat servis.")
            return

        # Gunakan map() dengan lambda untuk mengambil biaya
        biaya_list = list(map(lambda s: float(s.biaya), daftar_servis))
        total = sum(biaya_list)

        print(f"  Jumlah transaksi servis : {len(daftar_servis)}")
        print(f"  Total biaya servis      : Rp{int(total):,}")

        # Tampilkan rincian biaya per kendaraan
        print("\n  Rincian per kendaraan:")
        daftar_kendaraan = self._muat_kendaraan()
        for kendaraan in daftar_kendaraan:
            # Filter servis milik kendaraan ini (lambda + filter)
            servis_milik = list(filter(
                lambda s: s.nomor_polisi == kendaraan.nomor_polisi,
                daftar_servis
            ))
            if servis_milik:
                biaya_total = sum(
                    map(lambda s: float(s.biaya), servis_milik)
                )
                print(f"    - {kendaraan.merek} {kendaraan.jenis} "
                      f"({kendaraan.nomor_polisi}): "
                      f"{len(servis_milik)} servis, "
                      f"Rp{int(biaya_total):,}")
        print()
