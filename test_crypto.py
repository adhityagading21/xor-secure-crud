from crypto import encrypt, decrypt

KEY = b"my-secret-key-for-xor"

plaintext = "Belajar Kriptografi dan Steganografi"

print("=== ENCRYPTION ===")

ciphertext, nonce = encrypt(plaintext, KEY)

print("Plaintext :", plaintext)
print("Ciphertext:", ciphertext)
print("Nonce     :", nonce)

print("\n=== DECRYPTION ===")

decrypted = decrypt(ciphertext, nonce, KEY)

print("Decrypted :", decrypted)

print("\nValidasi:", plaintext == decrypted)