# XOR Secure CRUD

Aplikasi CRUD berbasis web menggunakan Python Flask dan MySQL/MariaDB. Pesan yang dimasukkan pengguna dienkripsi menggunakan metode Stream XOR sebelum disimpan ke database. Ketika data dibaca atau diedit, aplikasi mendekripsi ciphertext menggunakan secret key dan nonce yang tersimpan.

## Fitur

- Create: menambahkan data dan mengenkripsi pesan sebelum disimpan.
- Read: menampilkan data dengan mendekripsi pesan dari database.
- Update: mengubah data dan mengenkripsi ulang pesan menggunakan nonce baru.
- Delete: menghapus data berdasarkan ID.
- Ciphertext Viewer: menampilkan ciphertext dan nonce yang tersimpan.

## Teknologi

- Python dan Flask
- MySQL/MariaDB
- HTML dan CSS
- HMAC-SHA256 untuk pembentukan keystream
- Base64 untuk representasi data biner

## Implementasi Stream XOR

Enkripsi dilakukan dengan operasi XOR antara plaintext dan keystream. Proses dekripsi menggunakan operasi yang sama dengan keystream yang identik.

```text
Ciphertext = Plaintext XOR Keystream
Plaintext  = Ciphertext XOR Keystream
```

Keystream dibentuk menggunakan HMAC-SHA256. Secret key digunakan sebagai kunci HMAC, sedangkan nonce dan counter menjadi bagian dari input. Nonce dibuat secara acak pada setiap proses enkripsi.

### Pembentukan keystream

Fungsi `generate_keystream()` menghasilkan blok keystream sampai panjangnya mencukupi data yang akan diproses. Setiap hasil HMAC-SHA256 menghasilkan 32 byte.

```python
def generate_keystream(key, nonce, length):
    keystream = b""
    counter = 0

    while len(keystream) < length:
        data = b"STREAM-XOR-V1" + nonce + counter.to_bytes(8, "big")
        hash_block = hmac.new(key, data, hashlib.sha256).digest()

        keystream += hash_block
        counter += 1

    return keystream[:length]
```

### Enkripsi

Fungsi `encrypt()` mengubah plaintext menjadi byte UTF-8, membuat nonce acak 16 byte, lalu melakukan XOR dengan keystream. Ciphertext dan nonce dikodekan menggunakan Base64 sebelum dikembalikan untuk disimpan ke database.

```python
def encrypt(plaintext, key):
    plaintext_bytes = plaintext.encode("utf-8")
    nonce = os.urandom(16)

    keystream = generate_keystream(key, nonce, len(plaintext_bytes))
    ciphertext = bytes(p ^ k for p, k in zip(plaintext_bytes, keystream))

    return (
        base64.b64encode(ciphertext).decode("utf-8"),
        base64.b64encode(nonce).decode("utf-8")
    )
```

### Dekripsi

Fungsi `decrypt()` mendekode ciphertext dan nonce dari Base64, membentuk kembali keystream dengan secret key dan nonce yang sama, lalu melakukan operasi XOR untuk memperoleh plaintext.

```python
def decrypt(ciphertext_base64, nonce_base64, key):
    ciphertext = base64.b64decode(ciphertext_base64)
    nonce = base64.b64decode(nonce_base64)

    keystream = generate_keystream(key, nonce, len(ciphertext))
    plaintext_bytes = bytes(c ^ k for c, k in zip(ciphertext, keystream))

    return plaintext_bytes.decode("utf-8")
```

## Alur Aplikasi

Route aplikasi dikelola di `app.py`, proses enkripsi dan dekripsi berada di `crypto.py`, sedangkan koneksi database diatur di `database.py`.

- **Create:** data dari form divalidasi, pesan dienkripsi, lalu nama, ciphertext, dan nonce disimpan ke tabel `encrypted_data`.
- **Read:** aplikasi mengambil record dari database, mendekripsi ciphertext, lalu menampilkan pesan aslinya.
- **Update:** pesan didekripsi saat form edit ditampilkan. Setelah perubahan disimpan, pesan dienkripsi kembali dengan nonce baru.
- **Delete:** record dihapus berdasarkan ID.
- **Ciphertext Viewer:** menampilkan ciphertext dan nonce dari record yang dipilih.

## Dokumentasi Aplikasi

### Halaman utama

Daftar data yang tersimpan. Pesan ditampilkan dalam bentuk plaintext setelah berhasil didekripsi.

![Halaman utama aplikasi](screenshots/01-dashboard.png)

### Menambahkan data

Form untuk memasukkan nama dan pesan baru.

![Form tambah data](screenshots/02-create.png)

### Hasil enkripsi

Ciphertext dan nonce yang dihasilkan untuk salah satu record.

![Ciphertext Viewer](screenshots/03-ciphertext-viewer.png)

### Data di database

Record pada tabel `encrypted_data`. Kolom `ciphertext` dan `nonce` berisi nilai yang disimpan oleh aplikasi.

![Data pada database](screenshots/04-database-record.png)

### Memperbarui data

Tampilan data setelah proses update berhasil dilakukan.

![Hasil update data](screenshots/05-update.png)

### Menghapus data

Tampilan daftar data setelah record yang dipilih berhasil dihapus.

![Hasil delete data](screenshots/06-delete.png)

## Database

Database bernama `xor_secure_crud` dengan tabel utama `encrypted_data`.

| Kolom | Tipe Data | Keterangan |
|---|---|---|
| `id` | INT | Primary key, auto increment |
| `name` | VARCHAR(100) | Nama data |
| `ciphertext` | TEXT | Pesan terenkripsi dalam format Base64 |
| `nonce` | VARCHAR(64) | Nonce dalam format Base64 |
| `created_at` | TIMESTAMP | Waktu data dibuat |
| `updated_at` | TIMESTAMP | Waktu data diperbarui |

Dump database tersedia di `database/xor_secure_crud.sql`.

## Menjalankan Aplikasi

Aplikasi dapat dijalankan pada Windows, Linux, maupun macOS selama Python 3 dan MySQL/MariaDB tersedia.

### 1. Clone repository

```bash
git clone https://github.com/adhityagading21/xor-secure-crud.git
cd xor-secure-crud
```

### 2. Buat virtual environment

```bash
python -m venv venv
```

Aktifkan virtual environment sesuai sistem operasi.

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install dependency

```bash
pip install -r requirements.txt
```

### 4. Siapkan database

Pastikan layanan MySQL/MariaDB sudah berjalan. Buat database bernama `xor_secure_crud`, kemudian import file `database/xor_secure_crud.sql`.

Database dapat dibuat melalui phpMyAdmin atau client MySQL/MariaDB. Jika menggunakan command line:

```sql
CREATE DATABASE xor_secure_crud;
```

Kemudian import dump:

```bash
mysql -u root -p xor_secure_crud < database/xor_secure_crud.sql
```

Sesuaikan username dan metode autentikasi database dengan konfigurasi lokal.

### 5. Konfigurasi aplikasi

Buat file `.env` di direktori utama project dengan mengacu pada `.env.example`.

```env
XOR_SECRET_KEY=isi_dengan_secret_key_hex_64_karakter
FLASK_SECRET_KEY=isi_dengan_secret_key_flask
```

Buat dua key yang berbeda. Key dapat dibuat menggunakan Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Jalankan perintah tersebut dua kali. Gunakan satu hasil untuk `XOR_SECRET_KEY` dan hasil lainnya untuk `FLASK_SECRET_KEY`.

Sesuaikan konfigurasi koneksi database di `database.py` dengan lingkungan yang digunakan:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "xor_secure_crud"
}
```

### 6. Jalankan aplikasi

Pastikan virtual environment aktif dan database berjalan.

```bash
python app.py
```

Buka aplikasi melalui browser:

```text
http://127.0.0.1:5000
```

## Pengujian

Pengujian dilakukan melalui aplikasi dengan mencoba menambahkan, membaca, mengubah, dan menghapus data. Ciphertext Viewer dan isi tabel database digunakan untuk memeriksa hasil penyimpanan ciphertext dan nonce. File `test_crypto.py` dan `test_database.py` juga tersedia untuk pengujian fungsi kriptografi dan koneksi database.

## Struktur Project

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
├── screenshots/
│   ├── 01-dashboard.png
│   ├── 02-create.png
│   ├── 03-ciphertext-viewer.png
│   ├── 04-database-record.png
│   ├── 05-update.png
│   └── 06-delete.png
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── form.html
│   └── ciphertext.html
├── test_crypto.py
├── test_database.py
└── test_insert.py
```

