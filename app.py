import os

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, abort
)

from dotenv import load_dotenv

from database import get_connection
from crypto import encrypt, decrypt


# Load environment variables
load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY")

key_hex = os.getenv("XOR_SECRET_KEY")

if not app.secret_key or not key_hex:
    raise RuntimeError("Secret key belum dikonfigurasi di file .env")

KEY = bytes.fromhex(key_hex)


# READ: Menampilkan seluruh data
@app.route("/")
def index():

    connection = get_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM encrypted_data
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    cursor.close()
    connection.close()

    # Dekripsi data sebelum ditampilkan
    for record in records:
        try:
            record["plaintext"] = decrypt(
                record["ciphertext"],
                record["nonce"],
                KEY
            )
        except Exception:
            record["plaintext"] = "[Gagal dekripsi]"

    return render_template("index.html", records=records)


# CREATE: Menambahkan data
@app.route("/create", methods=["GET", "POST"])
def create():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        message = request.form.get("message", "")

        if not name or not message.strip():
            flash("Nama dan pesan wajib diisi!", "error")
            return redirect(url_for("create"))

        if len(name) > 100:
            flash("Nama maksimal 100 karakter!", "error")
            return redirect(url_for("create"))

        ciphertext, nonce = encrypt(message, KEY)

        connection = get_connection()

        if not connection:
            return "Database connection failed", 500

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO encrypted_data
            (name, ciphertext, nonce)
            VALUES (%s, %s, %s)
        """, (name, ciphertext, nonce))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data berhasil dienkripsi dan disimpan!", "success")

        return redirect(url_for("index"))

    return render_template("form.html", mode="create")


# UPDATE: Mengubah data
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    connection = get_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM encrypted_data WHERE id = %s",
        (id,)
    )

    record = cursor.fetchone()

    cursor.close()
    connection.close()

    if not record:
        abort(404)

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        message = request.form.get("message", "")

        if not name or not message.strip():
            flash("Nama dan pesan wajib diisi!", "error")
            return redirect(url_for("edit", id=id))

        if len(name) > 100:
            flash("Nama maksimal 100 karakter!", "error")
            return redirect(url_for("edit", id=id))

        # Enkripsi ulang menggunakan nonce baru
        ciphertext, nonce = encrypt(message, KEY)

        connection = get_connection()

        if not connection:
            return "Database connection failed", 500

        cursor = connection.cursor()

        cursor.execute("""
            UPDATE encrypted_data
            SET name = %s,
                ciphertext = %s,
                nonce = %s
            WHERE id = %s
        """, (name, ciphertext, nonce, id))

        connection.commit()

        cursor.close()
        connection.close()

        flash("Data berhasil diperbarui dan dienkripsi ulang!", "success")

        return redirect(url_for("index"))

    try:
        record["plaintext"] = decrypt(
            record["ciphertext"],
            record["nonce"],
            KEY
        )
    except Exception:
        abort(500, description="Gagal mendekripsi data")

    return render_template(
        "form.html",
        mode="edit",
        record=record
    )


# DELETE: Menghapus data
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    connection = get_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM encrypted_data WHERE id = %s",
        (id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash("Data berhasil dihapus!", "success")

    return redirect(url_for("index"))


# Melihat ciphertext
@app.route("/ciphertext/<int:id>")
def ciphertext_view(id):

    connection = get_connection()

    if not connection:
        return "Database connection failed", 500

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM encrypted_data WHERE id = %s",
        (id,)
    )

    record = cursor.fetchone()

    cursor.close()
    connection.close()

    if not record:
        abort(404)

    return render_template(
        "ciphertext.html",
        record=record
    )


if __name__ == "__main__":
    app.run(debug=False)