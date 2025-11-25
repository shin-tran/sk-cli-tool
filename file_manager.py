import os
import re
import json
import xml.etree.ElementTree as ET
from config import *
from crypto import des_cbc_decrypt, des_cbc_encrypt
from utils import get_data_from_url


class GameSession:
    def __init__(self):
        self.user_id = None
        self.shared_pref = ""
        self.statistic = {}
        self.item_data = {}
        self.weapon_evo_data = {}
        self.season_data = {}

        # Online data
        self.weapon_list = {}
        self.weapon_skin_list = {}
        self.weapon_id_list = []
        self.weapon_id_list_with_name = []

        # Computed properties
        self.skin_id_highest = {}
        self.unlocked_skin_list = {}

    def scan_files_for_id(self):
        try:
            if not os.path.exists(DEFAULT_DATA_PATH):
                print(f"Directory not found: {DEFAULT_DATA_PATH}")
                self.user_id = input("Enter manual ID: ")
                return

            files = [
                f
                for f in os.listdir(DEFAULT_DATA_PATH)
                if re.match(r"statistic_\d+_\.data$", f)
            ]
            if not files:
                self.user_id = input("Enter ID manually: ")
                return

            if len(files) == 1:
                self.user_id = re.search(r"\d+", files[0]).group()
            else:
                file_ids = {re.search(r"\d+", f).group(): f for f in files}
                print("Available IDs:")
                for fid in file_ids.keys():
                    print(fid)
                while True:
                    selected = input("Enter ID to use: ")
                    if selected in file_ids:
                        self.user_id = selected
                        break
                    print("Invalid ID.")
        except Exception as e:
            print(f"Error scanning: {e}")
            self.user_id = input("Enter ID manually: ")

    def load_data(self):
        print(f"Loading data for User ID: {self.user_id}...")

        # Load XML
        xml_path = DEFAULT_XML_PATH
        if os.path.exists(xml_path):
            tree = ET.parse(xml_path)
            root = tree.getroot()
            # Fix integrity
            for elem in root.findall("int"):
                if elem.get("name") == f"OpenRijTest_{self.user_id}":
                    elem.set("value", "0")
                    break
            self.shared_pref = ET.tostring(root, encoding="unicode")
        else:
            print("XML prefs not found.")
            self.shared_pref = "<root></root>"

        # Helper to load .data
        def load_decrypted(name, key):
            path = os.path.join(DEFAULT_DATA_PATH, f"{name}_{self.user_id}_.data")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                return json.loads(des_cbc_decrypt(content, key, IV) or "{}")
            return {}

        self.statistic = load_decrypted("statistic", KEY_STATISTIC)
        self.item_data = load_decrypted("item_data", KEY_OTHER)
        self.weapon_evo_data = load_decrypted("weapon_evolution_data", KEY_OTHER)
        self.season_data = load_decrypted("season_data", KEY_OTHER)

        # Load Online
        print("Fetching online lists...")
        self.weapon_list = json.loads(get_data_from_url(WEAPON_LIST_URL))
        self.weapon_skin_list = json.loads(get_data_from_url(WEAPON_SKIN_URL))

        self.weapon_id_list = list(self.weapon_list.keys())
        self.weapon_id_list_with_name = [
            f"id: {i}, name: {v}" for i, v in self.weapon_list.items()
        ]

        # Compute Skins
        self._compute_skins()

    def _compute_skins(self):
        for index, char in enumerate(CHARACTER_LIST):
            # Highest Skin ID
            highest = 0
            for match in re.finditer(rf"\d+_c{index}_skin(\d+)", self.shared_pref):
                highest = max(highest, int(match.group(1)))
            self.skin_id_highest[char] = highest

            # Unlocked List
            unlocked = []
            for match in re.finditer(
                rf'(\d+_c{index}_skin(\d+))" value="1"', self.shared_pref
            ):
                unlocked.append(int(match.group(2)))
            self.unlocked_skin_list[char] = sorted(unlocked)

    def save_data(self):
        print("Saving data...")
        # Save XML
        try:
            root = ET.fromstring(self.shared_pref)
            tree = ET.ElementTree(root)
            for elem in root.findall("int"):
                if elem.get("name") == f"OpenRijTest_{self.user_id}":
                    elem.set("value", "0")
                    break
            tree.write(DEFAULT_XML_PATH, encoding="utf-8", xml_declaration=True)
        except Exception as e:
            print(f"Error saving XML: {e}")

        # Save .data
        def save_encrypted(data, name, key):
            content = des_cbc_encrypt(json.dumps(data), key, IV)
            path = os.path.join(DEFAULT_DATA_PATH, f"{name}_{self.user_id}_.data")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

        save_encrypted(self.statistic, "statistic", KEY_STATISTIC)
        save_encrypted(self.item_data, "item_data", KEY_OTHER)
        save_encrypted(self.weapon_evo_data, "weapon_evolution_data", KEY_OTHER)
        save_encrypted(self.season_data, "season_data", KEY_OTHER)
        print("\x1b[38;5;46mSaved Successfully!\033[0m")
