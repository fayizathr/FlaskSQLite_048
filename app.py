
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "flask_sqlite_secret"

DATABASE = "mahasiswa.db"


# Koneksi database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Membuat tabel secara otomatis
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS mahasiswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nim TEXT NOT NULL UNIQUE,
            nama TEXT NOT NULL,
            jurusan TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Halaman utama dan tambah data
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        nim = request.form["nim"].strip()
        nama = request.form["nama"].strip()
        jurusan = request.form["jurusan"].strip()
        email = request.form["email"].strip()

        if not all([nim, nama, jurusan, email]):
            flash("Semua kolom wajib diisi!", "error")
            return redirect(url_for("index"))

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO mahasiswa (nim, nama, jurusan, email)
                VALUES (?, ?, ?, ?)
            """, (nim, nama, jurusan, email))

            conn.commit()
            flash("Data mahasiswa berhasil ditambahkan!", "success")

        except sqlite3.IntegrityError:
            flash("NIM sudah terdaftar!", "error")

        finally:
            conn.close()

        return redirect(url_for("index"))

    conn = get_db_connection()
    mahasiswa = conn.execute(
        "SELECT * FROM mahasiswa ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", mahasiswa=mahasiswa)


# Edit data mahasiswa
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = get_db_connection()

    data = conn.execute(
        "SELECT * FROM mahasiswa WHERE id = ?", (id,)
    ).fetchone()

    if data is None:
        conn.close()
        flash("Data mahasiswa tidak ditemukan!", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        nim = request.form["nim"].strip()
        nama = request.form["nama"].strip()
        jurusan = request.form["jurusan"].strip()
        email = request.form["email"].strip()

        if not all([nim, nama, jurusan, email]):
            conn.close()
            flash("Semua kolom wajib diisi!", "error")
            return redirect(url_for("edit", id=id))

        try:
            conn.execute("""
                UPDATE mahasiswa
                SET nim = ?, nama = ?, jurusan = ?, email = ?
                WHERE id = ?
            """, (nim, nama, jurusan, email, id))

            conn.commit()
            flash("Data berhasil diperbarui!", "success")

        except sqlite3.IntegrityError:
            flash("NIM sudah digunakan mahasiswa lain!", "error")

        finally:
            conn.close()

        return redirect(url_for("index"))

    conn.close()
    return render_template("edit.html", data=data)


# Hapus data mahasiswa
@app.route("/hapus/<int:id>", methods=["POST"])
def hapus(id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM mahasiswa WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    flash("Data mahasiswa berhasil dihapus!", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
