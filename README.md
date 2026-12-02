# XOR Secure CRUD

## 1. Tentang Aplikasi

XOR Secure CRUD adalah aplikasi web sederhana yang dibuat untuk tugas implementasi kriptografi. Aplikasi ini menerapkan metode Stream XOR untuk mengenkripsi pesan sebelum disimpan ke database MySQL/MariaDB.

Aplikasi menyediakan fungsi CRUD (Create, Read, Update, Delete). Perbedaannya dengan CRUD biasa, isi pesan tidak disimpan sebagai teks asli (*plaintext*), tetapi disimpan dalam bentuk hasil enkripsi (*ciphertext*). Saat data perlu ditampilkan atau diedit, aplikasi melakukan dekripsi menggunakan secret key dan nonce yang sesuai.

## 2. Tujuan Pembuatan

Tujuan pembuatan aplikasi ini adalah:

- Memahami konsep dasar enkripsi dan dekripsi menggunakan operasi XOR.
- Menerapkan pembentukan keystream menggunakan HMAC-SHA256.
- Mengintegrasikan proses enkripsi dan dekripsi ke dalam aplikasi CRUD.
- Memahami penyimpanan ciphertext dan nonce di database.

## 3. Teknologi yang Digunakan

- **Python** sebagai bahasa pemrograman.
- **Flask** sebagai framework web.
- **MySQL/MariaDB** sebagai database.
- **HTML dan CSS** untuk tampilan aplikasi.
- **HMAC-SHA256** untuk menghasilkan blok keystream.
- **Base64** untuk mengubah data biner menjadi format teks agar dapat disimpan di database.

## 4. Fitur Aplikasi

1. **Create** — Menambahkan data baru. Pesan dienkripsi sebelum disimpan.
2. **Read** — Menampilkan data yang tersimpan. Pesan didekripsi sebelum ditampilkan.
3. **Update** — Mengubah data. Pesan baru dienkripsi kembali menggunakan nonce baru.
4. **Delete** — Menghapus data berdasarkan ID.
5. **Ciphertext Viewer** — Menampilkan ciphertext dan nonce yang tersimpan di database.

## 5. Konsep Dasar Stream XOR

Stream XOR merupakan metode enkripsi yang menggabungkan setiap byte plaintext dengan byte keystream menggunakan operasi XOR.

Rumus enkripsi:

```text
C = P XOR K
```

Rumus dekripsi:

```text
P = C XOR K
```

Keterangan:

- `P` = Plaintext, yaitu pesan asli.
- `C` = Ciphertext, yaitu hasil enkripsi.
- `K` = Keystream, yaitu rangkaian byte yang digunakan dalam operasi XOR.

Operasi XOR dapat digunakan kembali untuk dekripsi karena memiliki sifat:

```text
(P XOR K) XOR K = P
```

Artinya, jika ciphertext di-XOR kembali dengan keystream yang sama, plaintext awal dapat diperoleh.

### Komponen yang Digunakan

- **Secret key**: kunci rahasia yang digunakan HMAC-SHA256 untuk menghasilkan keystream.
- **Nonce**: nilai acak 16 byte yang dibuat saat enkripsi. Nonce digunakan sebagai bagian input pembentukan keystream dan disimpan bersama ciphertext.
- **Counter**: angka yang bertambah setiap kali aplikasi membutuhkan blok keystream berikutnya.
- **HMAC-SHA256**: fungsi yang menghasilkan blok keystream berdasarkan secret key dan data input.

## 6. Implementasi Algoritma pada Program

Implementasi algoritma berada di file `crypto.py`. Program membentuk keystream dengan HMAC-SHA256, kemudian melakukan operasi XOR antara plaintext dan keystream.

### 6.1 Pembentukan Keystream

Fungsi `generate_keystream(key, nonce, length)` bertugas menghasilkan keystream sesuai panjang data yang akan dienkripsi.

Langkah kerjanya:

1. Program menyiapkan variabel keystream kosong dan counter mulai dari 0.
2. Program menggabungkan label `STREAM-XOR-V1`, nonce, dan counter yang direpresentasikan sebagai 8 byte.
3. HMAC-SHA256 memproses data tersebut menggunakan secret key.
4. Hasil HMAC ditambahkan ke keystream.
5. Counter ditambah satu dan proses diulang sampai panjang keystream mencukupi.
6. Keystream dipotong sesuai panjang plaintext atau ciphertext.

Setiap blok yang dihasilkan memiliki panjang 32 byte karena menggunakan SHA-256.

### 6.2 Proses Enkripsi

Proses enkripsi dilakukan oleh fungsi `encrypt(plaintext, key)`.

1. Pesan dari pengguna diubah menjadi byte menggunakan UTF-8.
2. Program membuat nonce acak sepanjang 16 byte menggunakan `os.urandom(16)`.
3. Fungsi `generate_keystream()` dipanggil untuk menghasilkan keystream sepanjang plaintext.
4. Setiap byte plaintext di-XOR dengan byte keystream yang bersesuaian.
5. Hasil operasi XOR menjadi ciphertext.
6. Ciphertext dan nonce diubah ke format Base64 agar dapat disimpan sebagai teks di database.
7. Fungsi mengembalikan ciphertext dan nonce.

### 6.3 Proses Dekripsi

Proses dekripsi dilakukan oleh fungsi `decrypt(ciphertext_base64, nonce_base64, key)`.

1. Ciphertext dan nonce yang tersimpan dalam format Base64 dikembalikan menjadi byte.
2. Program membentuk kembali keystream menggunakan secret key dan nonce yang sama.
3. Setiap byte ciphertext di-XOR dengan byte keystream yang bersesuaian.
4. Hasil operasi dikembalikan menjadi byte plaintext.
5. Byte plaintext diubah menjadi string menggunakan UTF-8.

Secret key yang sama dan nonce yang tersimpan diperlukan agar keystream yang dihasilkan saat dekripsi sama dengan keystream saat enkripsi.

## 7. Alur Kerja Program

Bagian ini menjelaskan hubungan antara halaman aplikasi, proses kriptografi, dan database. Route aplikasi berada di `app.py`, fungsi enkripsi-dekripsi berada di `crypto.py`, sedangkan koneksi database berada di `database.py`.

### 7.1 Alur Create

```text
Pengguna mengisi nama dan pesan
              |
              v
       Validasi input
              |
              v
       Fungsi encrypt()
              |
              v
  Plaintext diubah menjadi byte
              |
              v
  Membuat nonce dan keystream
              |
              v
    Operasi XOR menghasilkan
          ciphertext
              |
              v
 Ciphertext dan nonce di-Base64
              |
              v
 Simpan nama, ciphertext, nonce
          ke database
              |
              v
       Data berhasil dibuat
```

Pada proses ini, kolom `name` disimpan sebagai teks biasa. Pesan pada kolom `message` dienkripsi terlebih dahulu dan disimpan ke kolom `ciphertext`, sedangkan nonce disimpan ke kolom `nonce`.

### 7.2 Alur Read

```text
Pengguna membuka halaman utama
              |
              v
    Ambil data dari database
              |
              v
   Ambil ciphertext dan nonce
              |
              v
       Fungsi decrypt()
              |
              v
   Membentuk ulang keystream
              |
              v
 Ciphertext di-XOR dengan
       keystream
              |
              v
       Mendapat plaintext
              |
              v
 Tampilkan pesan asli di halaman
```

Jika proses dekripsi gagal, aplikasi menampilkan teks `[Gagal dekripsi]` pada data tersebut.

### 7.3 Alur Update

1. Aplikasi mengambil data berdasarkan ID.
2. Data pesan didekripsi agar isi aslinya dapat ditampilkan pada form edit.
3. Pengguna mengubah nama atau pesan.
4. Setelah form dikirim, aplikasi melakukan validasi input.
5. Pesan baru dienkripsi menggunakan fungsi `encrypt()`.
6. Proses enkripsi membuat nonce baru.
7. Nama, ciphertext, dan nonce diperbarui di database.

### 7.4 Alur Delete

1. Pengguna memilih data yang akan dihapus.
2. Aplikasi menerima ID data.
3. Aplikasi menjalankan perintah `DELETE` berdasarkan ID tersebut.
4. Perubahan disimpan ke database.

Proses delete tidak membutuhkan dekripsi karena aplikasi hanya menghapus record berdasarkan ID.

### 7.5 Alur Ciphertext Viewer

Fitur Ciphertext Viewer mengambil data berdasarkan ID dan menampilkan ciphertext serta nonce yang tersimpan di database. Fitur ini membantu melihat bahwa pesan di database disimpan dalam bentuk hasil enkripsi, bukan plaintext.

## 8. Struktur Database

Database yang digunakan bernama `xor_secure_crud` dengan satu tabel utama, yaitu `encrypted_data`.

| Kolom | Tipe Data | Keterangan |
|---|---|---|
| id | INT | Primary key dan auto increment |
| name | VARCHAR(100) | Nama data, disimpan sebagai teks biasa |
| ciphertext | TEXT | Pesan yang sudah dienkripsi dan di-Base64 |
| nonce | VARCHAR(64) | Nonce yang di-Base64 |
| created_at | TIMESTAMP | Waktu data dibuat |
| updated_at | TIMESTAMP | Waktu data terakhir diperbarui |

## 9. Struktur Folder Project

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

Keterangan file utama:

- `app.py` mengatur route Flask, validasi input, proses CRUD, dan pemanggilan fungsi enkripsi/dekripsi.
- `crypto.py` berisi fungsi pembentukan keystream, enkripsi, dan dekripsi.
- `database.py` mengatur koneksi ke MySQL/MariaDB.
- `templates/` berisi halaman HTML aplikasi.
- `database/xor_secure_crud.sql` berisi dump database untuk keperluan import.
- `.env.example` berisi contoh nama environment variable yang diperlukan.

File `.env` dibuat sendiri di komputer saat menjalankan aplikasi dan tidak disertakan di repository karena berisi secret key.

## 10. Persiapan dan Cara Menjalankan Aplikasi

Pastikan Python 3, XAMPP atau MySQL/MariaDB, dan web browser sudah tersedia.

### 10.1 Clone Repository

```bash
git clone https://github.com/adhityagading21/xor-secure-crud.git
cd xor-secure-crud
```

### 10.2 Membuat Virtual Environment

```bash
python -m venv venv
```

Aktifkan melalui Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 10.3 Install Library

```bash
pip install -r requirements.txt
```

### 10.4 Menyiapkan Database

Jalankan MySQL/MariaDB melalui XAMPP, kemudian buka phpMyAdmin:

```text
http://localhost/phpmyadmin
```

Buat database dengan nama `xor_secure_crud`, lalu import file:

```text
database/xor_secure_crud.sql
```

### 10.5 Menyiapkan Environment Variable

Buat file `.env` di direktori utama project. Gunakan format dari `.env.example`, kemudian isi secret key sendiri.

Contoh:

```env
XOR_SECRET_KEY=isi_dengan_secret_key_hex_64_karakter
FLASK_SECRET_KEY=isi_dengan_secret_key_flask
```

Untuk membuat key, jalankan perintah berikut dua kali agar mendapatkan dua nilai yang berbeda:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

- `XOR_SECRET_KEY` digunakan untuk proses enkripsi dan dekripsi.
- `FLASK_SECRET_KEY` digunakan oleh Flask.

Gunakan `XOR_SECRET_KEY` yang sama untuk membaca data yang sebelumnya sudah dienkripsi. Jika key berubah atau hilang, data lama tidak dapat didekripsi menggunakan key baru.

### 10.6 Menyesuaikan Koneksi Database

Periksa konfigurasi di `database.py` dan sesuaikan dengan MySQL/MariaDB yang digunakan.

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

### 10.7 Menjalankan Aplikasi

Pastikan MySQL/MariaDB berjalan dan virtual environment sudah aktif. Jalankan:

```bash
python app.py
```

Buka browser dan akses:

```text
http://127.0.0.1:5000
```

## 11. Pengujian Aplikasi

Pengujian dilakukan untuk memastikan fungsi CRUD dan proses enkripsi-dekripsi berjalan sesuai tujuan.

Pengujian yang dilakukan:

- Menambahkan data melalui halaman aplikasi.
- Memeriksa bahwa pesan disimpan sebagai ciphertext di database.
- Memastikan pesan dapat ditampilkan kembali sebagai plaintext.
- Mengubah data yang sudah tersimpan.
- Melihat ciphertext dan nonce melalui Ciphertext Viewer.
- Menghapus data berdasarkan ID.

Berdasarkan pengujian yang telah dilakukan, fungsi Create, Read, Update, dan Delete dapat berjalan. Proses enkripsi dan dekripsi juga berhasil dilakukan menggunakan secret key dan nonce yang sesuai.

Screenshot hasil pengujian dapat ditambahkan pada bagian ini sebagai bukti proses aplikasi.

## 12. Keterbatasan Implementasi

Aplikasi ini dibuat untuk pembelajaran dan demonstrasi konsep Stream XOR. Pembentukan keystream menggunakan HMAC-SHA256 pada program ini merupakan implementasi sederhana untuk kebutuhan tugas, bukan pengganti algoritma enkripsi standar yang telah diaudit.

Implementasi ini belum menyediakan mekanisme autentikasi atau pemeriksaan integritas ciphertext. Artinya, aplikasi belum dapat memastikan apakah ciphertext telah diubah oleh pihak lain. Karena itu, implementasi ini tidak disarankan untuk melindungi data penting pada lingkungan produksi.

Untuk penggunaan produksi, gunakan algoritma enkripsi terstandar yang juga menyediakan perlindungan integritas, misalnya AES-GCM.

## 13. Kesimpulan

Melalui aplikasi XOR Secure CRUD, proses enkripsi dan dekripsi Stream XOR diterapkan pada operasi CRUD berbasis web. Pesan yang dimasukkan pengguna dienkripsi sebelum disimpan ke database, kemudian didekripsi kembali saat perlu ditampilkan atau diedit.

Pembuatan aplikasi ini membantu memahami hubungan antara plaintext, secret key, nonce, keystream, ciphertext, operasi XOR, dan penyimpanan data pada database.
