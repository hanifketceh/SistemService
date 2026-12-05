"""
ui/dashboard.py

Class UI, factory Flask, dan route untuk antarmuka web ServisKu.
Tampilan disajikan dari template HTML; pengolahan data tetap dilakukan Python.
"""

import os
import secrets

from flask import Flask, flash, redirect, render_template, request, url_for

from services.manajemen_servis import ManajemenServis, hitung_total_biaya


class AplikasiServisKu:
    """Class UI: mengatur halaman web, route, dan aksi formulir."""

    def __init__(self, dir_data):
        """Menyiapkan aplikasi Flask dan layanan data."""
        self.app = Flask(__name__)
        self.app.secret_key = secrets.token_hex(32)
        os.makedirs(dir_data, exist_ok=True)
        self.manajer = ManajemenServis(dir_data)
        self.app.extensions['servisku_manajer'] = self.manajer
        self._daftarkan_route()

    def _daftarkan_route(self):
        """Menghubungkan alamat web dengan method yang menanganinya."""
        rute = [
            ('/', self.dashboard, 'GET'),
            ('/kendaraan/tambah', self.tambah_kendaraan, 'POST'),
            ('/servis/tambah', self.tambah_servis, 'POST'),
            ('/kendaraan/<id_kendaraan>/hapus', self.hapus_kendaraan, 'POST'),
            ('/servis/<id_servis>/hapus', self.hapus_servis, 'POST'),
        ]
        for alamat, fungsi, metode in rute:
            self.app.add_url_rule(
                alamat, fungsi.__name__, fungsi, methods=[metode]
            )

    def dashboard(self):
        """Menampilkan ringkasan serta tabel kendaraan dan riwayat servis."""
        kata_kunci = request.args.get('q', '').strip()
        urutkan = request.args.get('urutkan', 'nama')
        try:
            semua_kendaraan = self.manajer.daftar_kendaraan(urutkan=urutkan)
            kendaraan = self.manajer.daftar_kendaraan(kata_kunci, urutkan)
            servis = self.manajer.daftar_servis()
            total_biaya = hitung_total_biaya(*servis)
        except (OSError, ValueError, KeyError) as error:
            flash(f'Data tidak dapat dibaca: {error}', 'error')
            semua_kendaraan, kendaraan, servis, total_biaya = [], [], [], 0

        return render_template(
            'dashboard.html',
            kendaraan=kendaraan,
            jumlah_kendaraan=len(semua_kendaraan),
            servis=servis,
            kata_kunci=kata_kunci,
            urutkan=urutkan,
            total_biaya=total_biaya
        )

    def tambah_kendaraan(self):
        """Validasi dan simpan kendaraan baru dari formulir."""
        try:
            kendaraan = self.manajer.simpan_kendaraan(**request.form.to_dict())
            flash(
                f'Kendaraan {kendaraan.nomor_polisi} berhasil ditambahkan.',
                'success'
            )
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#kendaraan')

    def tambah_servis(self):
        """Validasi dan simpan riwayat servis baru dari formulir."""
        try:
            servis = self.manajer.simpan_servis(**request.form.to_dict())
            flash(
                f'Riwayat servis #{servis.id_servis} berhasil ditambahkan.',
                'success'
            )
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#riwayat')

    def hapus_kendaraan(self, id_kendaraan):
        """Hapus kendaraan yang tidak lagi memiliki riwayat servis."""
        try:
            if self.manajer.hapus_kendaraan_id(id_kendaraan):
                flash('Data kendaraan berhasil dihapus.', 'success')
            else:
                flash('Kendaraan tidak ditemukan.', 'error')
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#kendaraan')

    def hapus_servis(self, id_servis):
        """Hapus satu catatan riwayat servis berdasarkan ID."""
        try:
            if self.manajer.hapus_servis_id(id_servis):
                flash('Riwayat servis berhasil dihapus.', 'success')
            else:
                flash('Riwayat servis tidak ditemukan.', 'error')
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#riwayat')


def create_app(dir_data=None):
    """Membuat aplikasi web ServisKu dan mengembalikan objek Flask."""
    if dir_data is None:
        dir_data = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'data'
        )
    return AplikasiServisKu(dir_data).app
