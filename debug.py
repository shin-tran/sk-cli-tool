import os
import json
from config import DEFAULT_DATA_PATH, KEY_STATISTIC, KEY_OTHER, IV
from crypto import des_cbc_decrypt, DES, unpad


def dump_current_user_data(session):
    output_dir = "debug_output"
    user_id = session.user_id

    if not user_id:
        print("\x1b[31mError: No User ID selected.\033[0m")
        return

    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
        except:
            pass

    print(f"\x1b[36mDumping files for User ID: {user_id}...\033[0m")

    try:
        suffix = f"_{user_id}_.data"
        files = [f for f in os.listdir(DEFAULT_DATA_PATH) if f.endswith(suffix)]
    except FileNotFoundError:
        print("Data dir not found.")
        return

    if not files:
        print("No files found.")
        return

    for filename in files:
        file_path = os.path.join(DEFAULT_DATA_PATH, filename)
        current_key = KEY_STATISTIC if "statistic" in filename else KEY_OTHER

        try:
            with open(file_path, "rb") as f:
                raw = f.read()
            if not raw:
                print(f"  [SKIP] {filename} (Empty)")
                continue

            # Try Base64 Text
            decrypted = None
            try:
                decrypted = des_cbc_decrypt(raw.decode("utf-8"), current_key, IV)
            except:
                pass

            # Try Raw Binary (fallback)
            if not decrypted:
                try:
                    cipher = DES.new(current_key, DES.MODE_CBC, IV)
                    decrypted_bytes = cipher.decrypt(raw)
                    # Unpad thủ công nếu cần hoặc dùng try-except
                    decrypted = unpad(decrypted_bytes, DES.block_size).decode("utf-8")
                except:
                    # In màu đỏ cho FAIL
                    print(f"  [\x1b[31mFAIL\033[0m] {filename}")
                    continue

            # Format JSON
            ext = ".txt"
            try:
                obj = json.loads(decrypted)
                content = json.dumps(obj, indent=4, ensure_ascii=False)
                ext = ".json"
            except:
                content = decrypted

            out_name = f"{filename.replace('.data', '')}{ext}"
            with open(os.path.join(output_dir, out_name), "w", encoding="utf-8") as f:
                f.write(content)

            # In màu xanh lá cho OK
            print(f"  [\x1b[32mOK\033[0m] {filename}")

        except Exception as e:
            # In màu đỏ cho ERROR
            print(f"  [\x1b[31mERROR\033[0m] {filename}: {e}")

    # Dump XML
    if session.shared_pref:
        try:
            with open(
                os.path.join(output_dir, f"playerprefs_{user_id}.xml"),
                "w",
                encoding="utf-8",
            ) as f:
                f.write(session.shared_pref)
            print("  [\x1b[32mOK\033[0m] PlayerPrefs XML dumped.")
        except Exception as e:
            print(f"  [\x1b[31mFAIL\033[0m] PlayerPrefs XML: {e}")
