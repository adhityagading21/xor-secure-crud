# XOR Secure CRUD

## Tentang Aplikasi

XOR Secure CRUD adalah aplikasi sederhana berbasis web yang dibuat untuk memenuhi tugas implementasi kriptografi.

Aplikasi ini menggunakan metode Stream XOR untuk mengenkripsi dan mendekripsi pesan sebelum disimpan ke database MySQL/MariaDB.

Tujuan aplikasi ini adalah menunjukkan penerapan proses enkripsi dan dekripsi pada operasi CRUD (Create, Read, Update, Delete). Pesan disimpan di database dalam bentuk ciphertext, bukan teks aslinya.

## Teknologi yang Digunakan

- Python
- Flask
- MySQL/MariaDB
- HTML dan CSS
- HMAC-SHA256 untuk menghasilkan keystream
- Stream XOR untuk proses enkripsi dan dekripsi
- Base64 untuk mengubah data biner menjadi format teks

## Fitur Aplikasi

1. **Create** — Menambahkan data baru. Pesan dienkripsi sebelum disimpan ke database.
2. **Read** — Menampilkan data yang tersimpan. Pesan didekripsi agar isi aslinya dapat dibaca.
3. **Update** — Mengubah data yang sudah tersimpan. Pesan baru dienkripsi kembali sebelum diperbarui.
4. **Delete** — Menghapus data berdasarkan ID.
5. **Ciphertext Viewer** — Melihat ciphertext dan nonce yang tersimpan di database.

## Cara Kerja Enkripsi dan Dekripsi

Aplikasi menggunakan metode Stream XOR. Secara sederhana, metode ini melakukan operasi XOR antara plaintext dan keystream untuk menghasilkan ciphertext.

### Proses Enkripsi

1. Pengguna memasukkan nama dan pesan.
2. Pesan diubah menjadi byte.
3. Aplikasi membuat nonce secara acak.
4. HMAC-SHA256 digunakan untuk menghasilkan keystream berdasarkan secret key, nonce, dan counter.
5. Plaintext di-XOR dengan keystream untuk menghasilkan ciphertext.
6. Ciphertext dan nonce diubah ke format Base64, lalu disimpan ke database.

### Proses Dekripsi

1. Aplikasi mengambil ciphertext dan nonce dari database.
2. Data Base64 dikembalikan ke bentuk byte.
3. Keystream dibuat kembali menggunakan secret key dan nonce yang sama.
4. Ciphertext di-XOR dengan keystream.
5. Hasilnya dikembalikan menjadi plaintext agar pesan asli dapat ditampilkan.

Nonce digunakan untuk menghasilkan keystream yang berbeda pada setiap proses enkripsi. Nonce bukan secret key dan tidak perlu dirahasiakan. Secret key harus dijaga kerahasiaannya.

## Struktur Database

Database yang digunakan bernama `xor_secure_crud` dengan satu tabel utama, yaitu `encrypted_data`.

| Kolom | Tipe Data | Keterangan |
|---|---|---|
| id | INT | Primary key dan auto increment |
| name | VARCHAR(100) | Nama data |
| ciphertext | TEXT | Pesan yang sudah dienkripsi |
| nonce | VARCHAR(64) | Nonce yang digunakan saat enkripsi |
| created_at | TIMESTAMP | Waktu data dibuat |
| updated_at | TIMESTAMP | Waktu data terakhir diperbarui |

Pada aplikasi ini, kolom `name` masih disimpan dalam bentuk teks biasa. Enkripsi diterapkan pada isi pesan yang disimpan di kolom `ciphertext`.

## Struktur Folder Project

```text
xor-secure-crud/
├── app.py
├── crypto.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── database/
│   └── xor_secure_crud.sql
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── form.html
│   └── ciphertext.html
├── test_crypto.py
├── test_database.py
└── test_insert.py
```

File `.env` dibuat sendiri di komputer masing-masing saat menjalankan aplikasi. File tersebut tidak disertakan di repository karena berisi secret key.

## Persiapan Sebelum Menjalankan Aplikasi

Pastikan Python 3, XAMPP atau MySQL/MariaDB, dan web browser sudah tersedia.

### 1. Clone Repository

Jalankan perintah berikut:

```bash
git clone https://github.com/adhityagading21/xor-secure-crud.git
cd xor-secure-crud
```

### 2. Membuat Virtual Environment

```bash
python -m venv venv
```

Aktifkan virtual environment melalui Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Library

```bash
pip install -r requirements.txt
```

### 4. Menyiapkan Database

Jalankan MySQL/MariaDB melalui XAMPP, kemudian buka phpMyAdmin:

```text
http://localhost/phpmyadmin
```

Buat database dengan nama `xor_secure_crud`, lalu import file berikut:

```text
database/xor_secure_crud.sql
```

### 5. Menyiapkan Environment Variable

Buat file bernama `.env` di direktori utama project. Salin format dari `.env.example`, lalu isi dengan secret key milik sendiri.

Contoh isi file `.env`:

```env
XOR_SECRET_KEY=isi_dengan_secret_key_hex_64_karakter
FLASK_SECRET_KEY=isi_dengan_secret_key_flask
```

Untuk membuat secret key, jalankan perintah berikut di terminal:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Jalankan perintah tersebut dua kali agar mendapatkan dua key yang berbeda.

- `XOR_SECRET_KEY` digunakan untuk proses enkripsi dan dekripsi.
- `FLASK_SECRET_KEY` digunakan oleh Flask.

Penting: gunakan `XOR_SECRET_KEY` yang sama untuk membaca data yang sebelumnya sudah dienkripsi. Jika key berubah, data lama tidak dapat didekripsi menggunakan key baru.

### 6. Menyesuaikan Koneksi Database

Periksa konfigurasi di file `database.py` dan sesuaikan dengan MySQL/MariaDB yang digunakan.

Contoh konfigurasi:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "xor_secure_crud"
}
```

Jika database menggunakan password, isi bagian `password` sesuai konfigurasi.

### 7. Menjalankan Aplikasi

Pastikan MySQL/MariaDB sedang berjalan dan virtual environment sudah aktif. Jalankan:

```bash
python app.py
```

Kemudian buka browser dan akses:

```text
http://127.0.0.1:5000
```

## Pengujian Aplikasi

Pengujian dilakukan untuk memastikan fungsi CRUD dan proses enkripsi-dekripsi berjalan dengan baik.

Pengujian yang dilakukan meliputi:

- Menambahkan data baru melalui aplikasi.
- Memastikan pesan tersimpan sebagai ciphertext di database.
- Memastikan pesan dapat ditampilkan kembali sebagai plaintext.
- Mengubah data yang sudah tersimpan.
- Melihat ciphertext dan nonce melalui Ciphertext Viewer.
- Menghapus data berdasarkan ID.

Berdasarkan pengujian yang dilakukan, fungsi Create, Read, Update, dan Delete dapat berjalan. Proses enkripsi dan dekripsi juga berhasil dilakukan menggunakan secret key dan nonce yang sesuai.

## Catatan

Aplikasi ini dibuat untuk keperluan pembelajaran dan demonstrasi implementasi kriptografi Stream XOR.

Metode keystream yang digunakan merupakan implementasi sederhana berbasis HMAC-SHA256 untuk kebutuhan tugas. Implementasi ini belum memiliki mekanisme autentikasi atau integritas ciphertext, sehingga tidak disarankan untuk digunakan sebagai sistem enkripsi produksi.

Untuk penggunaan produksi, sebaiknya gunakan algoritma enkripsi standar yang menyediakan perlindungan kerahasiaan sekaligus integritas data, seperti AES-GCM.

## Penutup

Melalui aplikasi ini, saya mempelajari bagaimana metode Stream XOR dapat diterapkan pada aplikasi berbasis web, mulai dari proses enkripsi, penyimpanan ciphertext ke database, hingga proses dekripsi untuk menampilkan kembali data aslinya.

Aplikasi ini juga menjadi latihan untuk memahami penerapan kriptografi dalam operasi CRUD menggunakan Python, Flask, dan MySQL/MariaDB.
