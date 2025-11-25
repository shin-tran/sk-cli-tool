import base64
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad

print("\x1b[38;5;46mLoading cipher library (PyCryptodome)\033[0m")


def des_cbc_encrypt(plaintext, key, iv):
    try:
        if isinstance(plaintext, str):
            data_bytes = plaintext.encode("utf-8")
        else:
            data_bytes = plaintext
        cipher = DES.new(key, DES.MODE_CBC, iv)
        padded_data = pad(data_bytes, DES.block_size)
        encrypted_bytes = cipher.encrypt(padded_data)
        return base64.b64encode(encrypted_bytes).decode("utf-8")
    except Exception as e:
        print(f"Encryption Error: {e}")
        return None


def des_cbc_decrypt(ciphertext_b64, key, iv):
    try:
        encrypted_bytes = base64.b64decode(ciphertext_b64)
        cipher = DES.new(key, DES.MODE_CBC, iv)
        decrypted_padded = cipher.decrypt(encrypted_bytes)
        decrypted_data = unpad(decrypted_padded, DES.block_size)
        return decrypted_data.decode("utf-8")
    except Exception as e:
        # print(f"Decryption debug: {e}") # Uncomment to debug
        return None
