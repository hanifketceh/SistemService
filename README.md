# ServisKu — Sistem Informasi Manajemen Riwayat Servis Kendaraan

## Deskripsi

ServisKu adalah aplikasi web lokal untuk mengelola data kendaraan dan riwayat servis. Tampilan menggunakan HTML/CSS, logika serta validasi data menggunakan Python, dan CSV sebagai penyimpanan permanen.

## Teknologi

- **Python** — Bahasa pemrograman dan logika aplikasi
- **Flask** — Menghubungkan halaman web dengan logika Python
- **HTML/CSS** — Antarmuka dan tabel data
- **CSV** — Format penyimpanan data
- **Unittest** — Framework pengujian unit

## Struktur Folder

```text
ServisKu/
├── main.py                        # Entry point server web
├── requirements.txt               # Dependensi Python
├── models/                         # Model kendaraan dan servis
├── services/
│   └── manajemen_servis.py        # Logika dan operasi data
├── ui/
│   ├── dashboard.py               # Factory Flask dan route
│   ├── templates/
│   │   └── dashboard.html         # Halaman tabel dan formulir
│   └── static/
│       └── style.css              # Gaya tampilan
├── utils/
│   ├── storage.py                 # Baca/tulis file CSV
│   ├── algoritma.py               # Linear search dan merge sort
│   └── validasi.py                # Validasi input
├── data/
│   ├── kendaraan.csv              # Data kendaraan
│   └── riwayat_servis.csv          # Riwayat servis
└── tests/
    └── test_servisku.py           # Pengujian unit dan route web
```

## Fitur

- Melihat dan menambahkan data kendaraan serta riwayat servis.
- Mencari kendaraan berdasarkan ID, nama pemilik, nomor polisi, merek, jenis, atau tahun.
- Mengurutkan data kendaraan berdasarkan nama, tahun, atau merek menggunakan merge sort (pencarian menggunakan linear search).
- Menghitung total biaya servis.
- Menghapus kendaraan atau riwayat servis dari tabel. Kendaraan dengan riwayat servis terkait tidak dapat dihapus sampai riwayatnya dibersihkan.
- Data disimpan ke `data/kendaraan.csv` dan `data/riwayat_servis.csv`, sehingga tetap tersedia setelah aplikasi ditutup.

## Cara Menjalankan

Jalankan dari folder `ServisKu`:

```bash
python -m pip install -r requirements.txt
python main.py
```

Buka http://127.0.0.1:5001 di browser.

## Menjalankan dari VS Code

1. Buka folder `ServisKu` sebagai workspace VS Code.
2. Instal ekstensi **Python** dari Microsoft jika belum tersedia.
3. Pilih menu **Run and Debug** (`Ctrl+Shift+D` atau `Cmd+Shift+D`).
4. Pilih **ServisKu: Jalankan dan buka browser**, lalu tekan tombol **Run**.

Browser akan terbuka otomatis setelah server Flask siap.

## Cara Menjalankan Test

```bash
python -m unittest tests.test_servisku -v
```
