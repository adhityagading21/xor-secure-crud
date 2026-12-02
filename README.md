# XOR Secure CRUD

Aplikasi CRUD berbasis web menggunakan Python Flask dan MySQL/MariaDB. Pesan yang dimasukkan pengguna dienkripsi menggunakan metode Stream XOR sebelum disimpan ke database. Saat data ditampilkan atau diedit, aplikasi mendekripsi ciphertext menggunakan secret key dan nonce yang tersimpan.

Repository: https://github.com/adhityagading21/xor-secure-crud

## Fitur

- Menambahkan data dan mengenkripsi pesan sebelum disimpan.
- Menampilkan data dengan mendekripsi pesan dari database.
- Mengubah data dan mengenkripsi ulang pesan menggunakan nonce baru.
- Menghapus data berdasarkan ID.
- Melihat ciphertext dan nonce melalui Ciphertext Viewer.

## Teknologi

- Python
- Flask
- MySQL/MariaDB
- HTML dan CSS
- HMAC-SHA256
- Base64

## Cara Kerja Enkripsi

Program menerapkan operasi XOR antara plaintext dan keystream.

```text
Enkripsi : Ciphertext = Plaintext XOR Keystream
Dekripsi : Plaintext  = Ciphertext XOR Keystream
```

Keystream dibentuk menggunakan HMAC-SHA256. Secret key menjadi kunci HMAC, sedangkan nonce dan counter menjadi bagian dari data yang diproses. Nonce dibuat secara acak setiap kali pesan dienkripsi.

### Kode inti (`crypto.py`)

Fungsi `generate_keystream()` membentuk keystream sepanjang data yang akan diproses. Setiap blok HMAC menghasilkan 32 byte, lalu counter dinaikkan untuk menghasilkan blok berikutnya.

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

Fungsi `encrypt()` mengubah pesan menjadi byte UTF-8, membuat nonce acak 16 byte, lalu melakukan XOR antara plaintext dan keystream. Hasil ciphertext dan nonce diubah ke Base64 agar dapat disimpan sebagai teks di database.

```python
def encrypt(plaintext, key):
    plaintext_bytes = plaintext.encode("utf-8")
    nonce = os.urandom(16)

    keystream = generate_keystream(
        key,
        nonce,
        len(plaintext_bytes)
    )

    ciphertext = bytes(
        p ^ k for p, k in zip(plaintext_bytes, keystream)
    )

    return (
        base64.b64encode(ciphertext).decode("utf-8"),
        base64.b64encode(nonce).decode("utf-8")
    )
```

Fungsi `decrypt()` melakukan proses kebalikan. Ciphertext dan nonce di-decode dari Base64, kemudian program membentuk kembali keystream dengan key dan nonce yang sama. XOR antara ciphertext dan keystream menghasilkan plaintext.

```python
def decrypt(ciphertext_base64, nonce_base64, key):
    ciphertext = base64.b64decode(ciphertext_base64)
    nonce = base64.b64decode(nonce_base64)

    keystream = generate_keystream(
        key,
        nonce,
        len(ciphertext)
    )

    plaintext_bytes = bytes(
        c ^ k for c, k in zip(ciphertext, keystream)
    )

    return plaintext_bytes.decode("utf-8")
```

## Alur di Aplikasi

Proses kriptografi tersebut dipanggil dari route Flask di `app.py`:

- **Create:** aplikasi menerima nama dan pesan, memanggil `encrypt()`, lalu menyimpan nama, ciphertext, dan nonce ke tabel `encrypted_data`.
- **Read:** aplikasi mengambil data dari database, memanggil `decrypt()` untuk setiap record, lalu menampilkan pesan aslinya.
- **Update:** aplikasi mendekripsi pesan saat form edit dibuka. Ketika form disimpan, pesan baru dienkripsi kembali dan disimpan bersama nonce baru.
- **Delete:** aplikasi menghapus record berdasarkan ID. Proses ini tidak memerlukan enkripsi atau dekripsi.
- **Ciphertext Viewer:** aplikasi menampilkan ciphertext dan nonce yang tersimpan di database.

## Database

Nama database: `xor_secure_crud`  
Nama tabel: `encrypted_data`

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | INT | Primary key, auto increment |
| `name` | VARCHAR(100) | Nama data |
| `ciphertext` | TEXT | Pesan dalam bentuk ciphertext Base64 |
| `nonce` | VARCHAR(64) | Nonce dalam bentuk Base64 |
| `created_at` | TIMESTAMP | Waktu data dibuat |
| `updated_at` | TIMESTAMP | Waktu data diperbarui |

File dump database tersedia di `database/xor_secure_crud.sql`. Dump tersebut berisi struktur tabel dan beberapa record contoh untuk pengujian.

## Menjalankan Aplikasi

Aplikasi dapat dijalankan di Windows, Linux, maupun macOS selama Python 3 dan MySQL/MariaDB tersedia. Perintah aktivasi virtual environment berbeda sesuai sistem operasi.

### 1. Ambil source code

```bash
git clone https://github.com/adhityagading21/xor-secure-crud.git
cd xor-secure-crud
```

### 2. Buat dan aktifkan virtual environment

Buat virtual environment:

```bash
python -m venv venv
```

Aktifkan sesuai sistem operasi:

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

Database dapat dibuat dan di-import melalui phpMyAdmin atau client MySQL/MariaDB. Jika menggunakan command line, contoh perintahnya:

```sql
CREATE DATABASE xor_secure_crud;
```

```bash
mysql -u root -p xor_secure_crud < database/xor_secure_crud.sql
```

Sesuaikan username dan metode autentikasi database dengan konfigurasi di komputer masing-masing.

### 5. Atur konfigurasi aplikasi

Buat file `.env` di direktori utama project dengan mengacu pada `.env.example`.

Contoh:

```env
XOR_SECRET_KEY=isi_dengan_secret_key_hex_64_karakter
FLASK_SECRET_KEY=isi_dengan_secret_key_flask
```

Buat dua nilai key yang berbeda. Salah satu cara membuat key adalah menggunakan Python:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Jalankan perintah tersebut dua kali. Gunakan hasil pertama untuk `XOR_SECRET_KEY` dan hasil kedua untuk `FLASK_SECRET_KEY`.

Selanjutnya, buka `database.py` dan sesuaikan konfigurasi koneksi database:

```python
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "xor_secure_crud"
}
```

Isi host, port, username, dan password sesuai konfigurasi MySQL/MariaDB yang digunakan.

### 6. Jalankan aplikasi

Pastikan virtual environment aktif dan database sudah berjalan, lalu jalankan:

```bash
python app.py
```

Buka alamat berikut di browser:

```text
http://127.0.0.1:5000
```

## Pengujian

Pengujian dilakukan melalui aplikasi dengan mencoba menambahkan data, melihat pesan yang sudah didekripsi, mengubah data, membuka Ciphertext Viewer, dan menghapus data. Selain itu, file `test_crypto.py` dan `test_database.py` tersedia untuk pengujian fungsi kriptografi dan koneksi database.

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
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── form.html
│   └── ciphertext.html
├── test_crypto.py
├── test_database.py
└── test_insert.py
```

---

Catatan: `XOR_SECRET_KEY` harus disimpan dengan aman dan tetap sama agar data yang sudah tersimpan dapat didekripsi kembali. Jangan mengunggah file `.env` ke repository.
