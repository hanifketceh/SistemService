"""
utils/algoritma.py

Algoritma pengurutan merge sort yang ditulis sendiri.
"""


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
