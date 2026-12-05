"""
utils/validasi.py

Fungsi-fungsi validasi input data pengguna.
Menggunakan raise untuk memberikan pesan error yang jelas.
Menggunakan **kwargs untuk validasi field yang fleksibel.
"""

import math


def validasi_tidak_kosong(**kwargs):
    """
    Memvalidasi bahwa semua field tidak kosong.
    Menggunakan **kwargs sehingga bisa menerima field dengan nama apapun.

    Contoh pemanggilan:
        validasi_tidak_kosong(nama="Andi", merek="Honda")

    Raises:
        ValueError: jika ada field yang kosong.
    """
    for nama_field, nilai in kwargs.items():
        if not str(nilai).strip():
            # Gunakan raise untuk memberitahu error secara spesifik
            raise ValueError(
                f"Field '{nama_field}' tidak boleh kosong!"
            )


def validasi_tahun(tahun):
    """
    Memvalidasi format dan rentang tahun kendaraan.

    Raises:
        ValueError: jika tahun bukan angka atau di luar rentang.
    """
    try:
        tahun_int = int(tahun)
    except ValueError:
        raise ValueError("Tahun harus berupa angka!")

    if tahun_int < 1900 or tahun_int > 2030:
        raise ValueError("Tahun harus antara 1900 dan 2030!")

    return tahun_int


def validasi_biaya(biaya):
    """
    Memvalidasi bahwa biaya servis adalah angka yang tidak negatif.

    Raises:
        ValueError: jika biaya bukan angka atau bernilai negatif.
    """
    try:
        biaya_float = float(biaya)
    except ValueError:
        raise ValueError("Biaya harus berupa angka!")

    if not math.isfinite(biaya_float):
        raise ValueError("Biaya harus berupa angka!")

    if biaya_float < 0:
        raise ValueError("Biaya tidak boleh negatif!")

    return biaya_float
