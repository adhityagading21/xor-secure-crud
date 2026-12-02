from crypto import encrypt, decrypt
from database import get_connection

# Secret Key
KEY = b"my-secret-key-for-xor"

# Data plaintext
name = "Adhitya"
plaintext = "Belajar Implementasi Kriptografi Stream XOR"

# 1. Enkripsi data
ciphertext, nonce = encrypt(plaintext, KEY)

print("=== ENCRYPTION ===")
print("Plaintext :", plaintext)
print("Ciphertext:", ciphertext)
print("Nonce     :", nonce)

# 2. Koneksi database
connection = get_connection()

if connection:

    cursor = connection.cursor()

    # 3. Insert ciphertext ke database
    query = """
        INSERT INTO encrypted_data (name, ciphertext, nonce)
        VALUES (%s, %s, %s)
    """

    values = (name, ciphertext, nonce)

    cursor.execute(query, values)
    connection.commit()

    record_id = cursor.lastrowid

    print("\nData berhasil disimpan!")
    print("Record ID:", record_id)

    # 4. Ambil data dari database
    cursor.execute(
        "SELECT ciphertext, nonce FROM encrypted_data WHERE id = %s",
        (record_id,)
    )

    result = cursor.fetchone()

    # 5. Dekripsi data dari database
    decrypted = decrypt(result[0], result[1], KEY)

    print("\n=== DECRYPTION ===")
    print("Ciphertext :", result[0])
    print("Decrypted  :", decrypted)

    # 6. Validasi
    print("\nValidasi:", plaintext == decrypted)

    cursor.close()
    connection.close()

else:
    print("Database connection failed!")