"""
ui/dashboard.py

Factory Flask dan route untuk antarmuka web ServisKu.
Tampilan disajikan dari template HTML; pengolahan data tetap dilakukan Python.
"""

import os
import secrets

from flask import Flask, flash, redirect, render_template, request, url_for

from services.manajemen_servis import ManajemenServis, hitung_total_biaya


def create_app(dir_data=None):
    """Membuat aplikasi web dan menyiapkan layanan penyimpanan CSV."""
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    if dir_data is None:
        dir_data = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'data'
        )
    os.makedirs(dir_data, exist_ok=True)
    manajer = ManajemenServis(dir_data)
    app.extensions['servisku_manajer'] = manajer

    @app.get('/')
    def dashboard():
        """Menampilkan ringkasan serta tabel kendaraan dan riwayat servis."""
        kata_kunci = request.args.get('q', '').strip()
        urutkan = request.args.get('urutkan', 'nama')
        try:
            semua_kendaraan = manajer.daftar_kendaraan(urutkan=urutkan)
            kendaraan = manajer.daftar_kendaraan(kata_kunci, urutkan)
            servis = manajer.daftar_servis()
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

    @app.post('/kendaraan/tambah')
    def tambah_kendaraan():
        """Validasi dan simpan kendaraan baru dari formulir."""
        try:
            kendaraan = manajer.simpan_kendaraan(**request.form.to_dict())
            flash(
                f'Kendaraan {kendaraan.nomor_polisi} berhasil ditambahkan.',
                'success'
            )
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#kendaraan')

    @app.post('/servis/tambah')
    def tambah_servis():
        """Validasi dan simpan riwayat servis baru dari formulir."""
        try:
            servis = manajer.simpan_servis(**request.form.to_dict())
            flash(
                f'Riwayat servis #{servis.id_servis} berhasil ditambahkan.',
                'success'
            )
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#riwayat')

    @app.post('/kendaraan/<id_kendaraan>/hapus')
    def hapus_kendaraan(id_kendaraan):
        """Hapus kendaraan yang tidak lagi memiliki riwayat servis."""
        try:
            if manajer.hapus_kendaraan_id(id_kendaraan):
                flash('Data kendaraan berhasil dihapus.', 'success')
            else:
                flash('Kendaraan tidak ditemukan.', 'error')
        except (ValueError, OSError) as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#kendaraan')

    @app.post('/servis/<id_servis>/hapus')
    def hapus_servis(id_servis):
        """Hapus satu catatan riwayat servis berdasarkan ID."""
        try:
            if manajer.hapus_servis_id(id_servis):
                flash('Riwayat servis berhasil dihapus.', 'success')
            else:
                flash('Riwayat servis tidak ditemukan.', 'error')
        except OSError as error:
            flash(str(error), 'error')
        return redirect(url_for('dashboard') + '#riwayat')

    return app
