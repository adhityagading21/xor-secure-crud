import hashlib
import hmac
import os
import base64


# Generate keystream menggunakan HMAC-SHA256
def generate_keystream(key, nonce, length):

    keystream = b""
    counter = 0

    while len(keystream) < length:

        data = b"STREAM-XOR-V1" + nonce + counter.to_bytes(8, "big")

        hash_block = hmac.new(
            key,
            data,
            hashlib.sha256
        ).digest()

        keystream += hash_block
        counter += 1

    return keystream[:length]


# Encryption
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


# Decryption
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