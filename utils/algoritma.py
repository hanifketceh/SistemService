"""
utils/algoritma.py

Algoritma pencarian dan pengurutan yang ditulis sendiri:
linear search untuk pencarian dan merge sort untuk pengurutan.
"""


def linear_search(data, cocok):
    """
    Memeriksa data satu per satu dari awal sampai akhir.

    Parameter:
        data  - list yang akan diperiksa
        cocok - fungsi yang mengembalikan True jika item sesuai

    Returns:
        list berisi semua item yang sesuai. Kompleksitas O(n).
    """
    hasil = []
    for item in data:
        if cocok(item):
            hasil.append(item)
    return hasil


def merge_sort(data, key=lambda item: item, reverse=False):
    """
    Mengurutkan data dengan membagi dua, mengurutkan tiap bagian,
    lalu menggabungkannya. Kompleksitas O(n log n).

    Parameter:
        data    - list yang akan diurutkan (tidak diubah)
        key     - fungsi penentu nilai pembanding
        reverse - True untuk urutan menurun

    Returns:
        list baru yang sudah terurut. Item dengan nilai sama
        tetap pada urutan semula (stabil).
    """
    if len(data) <= 1:
        return list(data)
    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, reverse)
    kanan = merge_sort(data[tengah:], key, reverse)
    return _gabung(kiri, kanan, key, reverse)


def _gabung(kiri, kanan, key, reverse):
    """Menggabungkan dua list terurut menjadi satu list terurut."""
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        nilai_kiri = key(kiri[i])
        nilai_kanan = key(kanan[j])
        # Ambil dari kanan hanya jika memang harus berada di depan
        if reverse:
            ambil_kanan = nilai_kanan > nilai_kiri
        else:
            ambil_kanan = nilai_kanan < nilai_kiri
        if ambil_kanan:
            hasil.append(kanan[j])
            j += 1
        else:
            hasil.append(kiri[i])
            i += 1
    # Tambahkan sisa item yang belum diambil
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil
