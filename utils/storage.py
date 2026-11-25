"""
utils/storage.py

Fungsi-fungsi untuk membaca dan menulis data dari/ke file CSV.
Modul ini menjadi penghubung antara aplikasi dengan file penyimpanan data.
Menggunakan 'with open()' untuk memastikan file selalu ditutup dengan benar.
"""

import csv
import os


def baca_csv(filepath):
    """
    Membaca file CSV dan mengembalikan list of dictionary.
    Setiap baris CSV menjadi satu dictionary.
    Menggunakan try-except untuk menangani file yang belum ada.
    """
    data = []
    try:
        # Menggunakan with open() agar file otomatis ditutup
        with open(filepath, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(dict(row))
    except FileNotFoundError:
        # Jika file belum ada, kembalikan list kosong
        data = []
    except (csv.Error, UnicodeDecodeError) as error:
        raise ValueError(f"File CSV rusak atau tidak dapat dibaca: {filepath}") from error
    return data


def tulis_csv(filepath, data_list, fieldnames):
    """
    Menulis seluruh data ke file CSV (menimpa isi file lama).
    Parameter:
        filepath   - path file CSV
        data_list  - list of dictionary berisi data
        fieldnames - list nama kolom CSV
    """
    with open(filepath, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data_list)


def tambah_ke_csv(filepath, row_dict, fieldnames):
    """
    Menambahkan satu baris data ke akhir file CSV (append).
    Jika file belum ada atau kosong, header akan ditulis terlebih dahulu.
    """
    # Periksa apakah file sudah ada dan memiliki isi
    file_ada = os.path.exists(filepath) and os.path.getsize(filepath) > 0

    with open(filepath, 'a', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        # Tulis header jika file baru atau kosong
        if not file_ada:
            writer.writeheader()
        writer.writerow(row_dict)


def inisialisasi_csv(filepath, fieldnames, data_awal):
    """
    Mengisi file CSV dengan data awal HANYA jika file masih kosong.
    Fungsi ini memastikan data contoh tidak menimpa data pengguna.
    """
    data_existing = baca_csv(filepath)
    # Hanya tulis data awal jika belum ada data
    if len(data_existing) == 0:
        tulis_csv(filepath, data_awal, fieldnames)
