from flask import Flask, render_template, request
import sqlite3
import os
import shutil

from kategori import KATEGORI, kategorikan_produk

app = Flask(__name__)

# KONFIGURASI DATABASE
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DB_PATH = os.path.join(BASE_DIR, "database", "crsl.db")

if os.environ.get("VERCEL"):
    DB_PATH = "/tmp/crsl.db"

    if os.path.exists(SOURCE_DB_PATH) and not os.path.exists(DB_PATH):
        shutil.copy2(SOURCE_DB_PATH, DB_PATH)
else:
    DB_PATH = SOURCE_DB_PATH

def buat_tabel():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            harga TEXT,
            gambar TEXT,
            link TEXT UNIQUE,
            terakhir_diperbarui DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_harga (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            link TEXT,
            harga TEXT,
            tanggal DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def ambil_produk():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM produk
        ORDER BY id DESC
    """)

    data = cursor.fetchall()
    conn.close()

    return data


def jumlah_produk():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM produk")

    jumlah = cursor.fetchone()[0]
    conn.close()

    return jumlah


@app.route("/")
def dashboard():
    produk = ambil_produk()
    total_produk = jumlah_produk()

    kategori_aktif = request.args.get("kategori", "semua")

    if kategori_aktif != "semua":
        produk = [
            item for item in produk
            if kategorikan_produk(item["nama"]) == kategori_aktif
        ]

    return render_template(
        "index.html",
        produk=produk,
        total_produk=total_produk,
        kategori=KATEGORI,
        kategori_aktif=kategori_aktif
    )


if __name__ == "__main__":
    app.run(debug=True)
