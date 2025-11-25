import sys

try:
    import Crypto
except ImportError:
    print("\x1b[31mError: 'pycryptodome' library not installed!\033[0m")
    print("Please run the following command to install:")
    print("   poetry install")
    sys.exit(1)

from utils import elevate_permission

elevate_permission()

from file_manager import GameSession
import features
import debug

session = GameSession()
session.scan_files_for_id()

if session.user_id:
    session.load_data()
else:
    print("No valid User ID found. Exiting.")
    sys.exit()

# 4. Menu Definition
menu_actions = {
    "Unlock all characters": features.unlock_character_regex,
    "Unlock all skins": features.unlock_skin_regex,
    "Unlock all pets": features.unlock_pet_regex,
    "Unlock all skills": features.unlock_skill_regex,
    "Hack Gems (XML method)": features.change_gems_xml,
    "Hack Season Coin": features.change_season_coin,
    "Max Weapon Obtain Times (Unlock Forge)": features.max_weapon_obtain_times,
    "Get all skin gold frame": features.unlock_gold_frame_all_skin,
    "Get all unlocked skin gold frame": features.unlock_gold_frame_all_unlocked_skin,
    "Get ALL Gold Frames (Skins, Weapons, Pets)": features.unlock_all_gold_frames,
    "Change weapon obtain time": features.change_weapon_obtain_times,
    "Change weapon pass time": features.change_weapon_pass_times,
    "Change weapon pass level": features.change_weapon_pass_level,
    "Unlock all weapon skin": features.unlock_weapon_skin,
    "Auto Complete All Season Tasks": features.complete_all_season_tasks,
    "Dump files for CURRENT User": debug.dump_current_user_data,
}

# 5. Main Loop
while True:
    print("\n--- Soul Knight Editor ---")
    print("0. Save and quit")

    menu_keys = list(menu_actions.keys())

    for i, desc in enumerate(menu_keys, 1):
        print(f"{i}. {desc}")

    try:
        raw = input("Enter a number: ")
        choice = int(raw)

        if choice == 0:
            session.save_data()
            break

        if 1 <= choice <= len(menu_keys):
            key = menu_keys[choice - 1]
            func = menu_actions[key]
            func(session)
        else:
            print("Invalid number.")

    except ValueError:
        print("Please enter a valid integer.")
    except Exception as e:
        print(f"An error occurred: {e}")
