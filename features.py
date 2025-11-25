import re
from utils import select, list_to_dict_with_update, get_integer_input
from config import CHARACTER_LIST


def unlock_character_regex(session):
    session.shared_pref = re.sub(
        r'(name="[^"]*?c\d+_unlock">)False', r"\1True", session.shared_pref
    )
    print("\x1b[38;5;46mUnlocked all characters (ID & LOCAL)\033[0m")


def unlock_pet_regex(session):
    session.shared_pref = re.sub(
        r'(name="[^"]*?p\d+_unlock">)False', r"\1True", session.shared_pref
    )
    print("\x1b[38;5;46mUnlocked all pets (ID & LOCAL)\033[0m")


def unlock_skin_regex(session):
    session.shared_pref = re.sub(
        r'(name="[^"]*?c\d+_skin\d+" value=")-?\d+', r"\g<1>1", session.shared_pref
    )
    print("\x1b[38;5;46mUnlocked all skins (ID & LOCAL)\033[0m")


def unlock_skill_regex(session):
    session.shared_pref = re.sub(
        r'(name="[^"]*?skill_\d+_unlock" value=")-?\d+', r"\g<1>1", session.shared_pref
    )
    print("\x1b[38;5;46mUnlocked all skills (ID & LOCAL)\033[0m")


def change_gems_xml(session):
    search_pattern = re.search(
        r'name="[^"]*?gems" value="(-?\d+)"', session.shared_pref
    )
    current_val = search_pattern.group(1) if search_pattern else "Not found"
    print(f"\x1b[36mCurrent Gems in XML: {current_val}\033[0m")
    try:
        new_gems = get_integer_input("Enter new Gems amount: ")
        session.shared_pref = re.sub(
            r'(name="[^"]*?gems" value=")-?\d+',
            rf"\g<1>{new_gems}",
            session.shared_pref,
        )
        print(f"\x1b[38;5;46mUpdated XML Gems to: {new_gems}\033[0m")
    except Exception as e:
        print(f"Error updating gems: {e}")


def change_season_coin(session):
    # Lấy giá trị hiện tại (mặc định là 0 nếu không tìm thấy)
    current_coin = session.season_data.get("coin", 0)
    print(f"\x1b[36mCurrent Season Coin: {current_coin}\033[0m")

    try:
        new_coin = get_integer_input("Enter new Season Coin amount: ")

        # Cập nhật giá trị vào bộ nhớ
        session.season_data["coin"] = new_coin

        # Cập nhật thêm vào cumulativeCoinCount (Tổng coin tích lũy) để tránh lỗi logic game
        if "cumulativeCoinCount" in session.season_data:
            session.season_data["cumulativeCoinCount"] = max(
                session.season_data["cumulativeCoinCount"], new_coin
            )

        print(f"\x1b[38;5;46mUpdated Season Coin to: {new_coin}\033[0m")
    except Exception as e:
        print(f"Error updating season coin: {e}")


def change_weapon_obtain_times(session):
    pick = select(session.weapon_id_list, session.weapon_id_list_with_name)
    data = list_to_dict_with_update(pick)
    if "object2ObtainTime" not in session.statistic:
        session.statistic["object2ObtainTime"] = {}
    for key, value in data.items():
        session.statistic["object2ObtainTime"][key] = value
    print("\x1b[38;5;46mUpdated obtain time\033[0m")


def change_weapon_pass_times(session):
    pick = select(session.weapon_id_list, session.weapon_id_list_with_name)
    data = list_to_dict_with_update(pick)
    if "object2PassTime" not in session.statistic:
        session.statistic["object2PassTime"] = {}
    for key, value in data.items():
        session.statistic["object2PassTime"][key] = value
    print("\x1b[38;5;46mUpdated pass time\033[0m")


def change_weapon_pass_level(session):
    pick = select(session.weapon_id_list, session.weapon_id_list_with_name)
    print("0: No frame, 1: Silver frame, 2: Gold frame")
    data = list_to_dict_with_update(pick)
    if "object2PassLevel" not in session.statistic:
        session.statistic["object2PassLevel"] = {}
    for key, value in data.items():
        session.statistic["object2PassLevel"][key] = value
    print("\x1b[38;5;46mUpdated pass level\033[0m")


def unlock_gold_frame_all_skin(session):
    if "object2PassTime" not in session.statistic:
        session.statistic["object2PassTime"] = {}
    if "object2PassLevel" not in session.statistic:
        session.statistic["object2PassLevel"] = {}

    # session.skin_id_highest là dict { "Name": max_id }
    # i sẽ là Tên nhân vật (VD: "Knight"), v là số skin
    for key, value in (
        {
            f"{i}{v}": 99
            for i in session.skin_id_highest
            for v in range(session.skin_id_highest[i] + 1)
        }
    ).items():
        if key not in session.statistic["object2PassTime"]:
            session.statistic["object2PassTime"][key] = value

    session.statistic["object2PassLevel"].update(
        {
            f"{i}{v}": 2
            for i in session.skin_id_highest
            for v in range(session.skin_id_highest[i] + 1)
        }
    )
    print("\x1b[38;5;46mGot all skin gold frame\033[0m")


def unlock_gold_frame_all_unlocked_skin(session):
    if "object2PassTime" not in session.statistic:
        session.statistic["object2PassTime"] = {}
    if "object2PassLevel" not in session.statistic:
        session.statistic["object2PassLevel"] = {}

    for key, value in (
        {f"{i}{v}": 1 for i in CHARACTER_LIST for v in session.unlocked_skin_list[i]}
    ).items():
        if key not in session.statistic["object2PassTime"]:
            session.statistic["object2PassTime"][key] = value

    session.statistic["object2PassLevel"].update(
        {f"{i}{v}": 2 for i in CHARACTER_LIST for v in session.unlocked_skin_list[i]}
    )
    print("\x1b[38;5;46mGot all unlocked skin gold frame\033[0m")


def unlock_weapon_skin(session):
    session.weapon_evo_data = session.weapon_skin_list
    if "blueprints" not in session.item_data:
        session.item_data["blueprints"] = {}
    for weapon in [
        name
        for name, info in session.weapon_skin_list["weapons"].items()
        if info.get("Level") == 1
    ]:
        session.item_data["blueprints"][f"blueprint_evolution_{weapon}"] = "Researched"
    print("\x1b[38;5;46mUnlocked all weapon skin\033[0m")


def unlock_all_gold_frames(session):
    """
    Mở khóa Khung Vàng (Gold Frame) cho:
    1. Tất cả Skin nhân vật (Character Skins).
    2. Tất cả Vũ khí (Weapons).
    3. Tất cả Thú cưng (Pets).
    """
    print("Unlocking Gold Frames...")

    if "object2PassLevel" not in session.statistic:
        session.statistic["object2PassLevel"] = {}

    target_dict = session.statistic["object2PassLevel"]
    count = 0

    # 1. Hack Khung Vàng cho Skin Nhân Vật
    # Duyệt qua danh sách nhân vật và skin đã tính toán trong session
    for char_name in CHARACTER_LIST:
        # Lấy số lượng skin cao nhất của nhân vật đó (từ file save XML)
        # Hoặc mặc định loop 1 khoảng an toàn (ví dụ 0-50) nếu muốn mở dư
        max_skin = session.skin_id_highest.get(char_name, 20)

        for skin_idx in range(max_skin + 20):  # +20 để mở dư các skin chưa sở hữu
            key = f"{char_name}{skin_idx}"
            target_dict[key] = 2  # 2 = Gold Frame
            count += 1

    # 2. Hack Khung Vàng cho Vũ Khí
    for weapon_id in session.weapon_id_list:
        target_dict[weapon_id] = 2
        count += 1

    # 3. Hack Khung Vàng cho Thú Cưng (Pet)
    # Giả sử có khoảng 50 pet
    for i in range(50):
        target_dict[f"pet{i}"] = 2
        count += 1

    # 4. Cập nhật object2PassTime (Số lần thắng) để hợp thức hóa
    # Nếu có khung vàng mà số lần thắng = 0 thì hơi vô lý
    if "object2PassTime" not in session.statistic:
        session.statistic["object2PassTime"] = {}

    for key in target_dict.keys():
        if target_dict[key] == 2:  # Nếu là khung vàng
            # Set số lần thắng ít nhất là 1
            session.statistic["object2PassTime"][key] = max(
                session.statistic["object2PassTime"].get(key, 0), 1
            )

    print(
        f"\x1b[38;5;46mSuccess! Unlocked Gold Frames for {count} items (Skins, Weapons, Pets).\033[0m"
    )


def max_weapon_obtain_times(session):
    """
    Đặt số lần nhận của toàn bộ vũ khí (có trong weapon list) thành 999.
    Giúp mở khóa chế tạo (Forge) cho tất cả vũ khí.
    """
    print("Processing weapon obtain times...")

    # Kiểm tra xem dữ liệu statistic có key object2ObtainTime chưa, nếu chưa thì tạo mới
    if "object2ObtainTime" not in session.statistic:
        session.statistic["object2ObtainTime"] = {}

    count = 0
    # Duyệt qua danh sách ID vũ khí đã tải từ online (weapon_id_list)
    for weapon_id in session.weapon_id_list:
        # Set giá trị thành 999
        session.statistic["object2ObtainTime"][weapon_id] = 999
        count += 1

    print(f"\x1b[38;5;46mSuccess! Set 999 obtain times for {count} weapons.\033[0m")
    print("All weapons should now be craftable in the Forge Table.")


def complete_all_season_tasks(session):
    """
    Tìm toàn bộ các key "IsComplete": false trong season_data
    và chuyển thành true để hoàn thành mọi nhiệm vụ.
    """
    print("Scanning season data for incomplete tasks...")
    count = 0

    # Hàm đệ quy để đào sâu vào cấu trúc JSON
    def recursive_scan(data):
        nonlocal count
        if isinstance(data, dict):
            for key, value in data.items():
                # Nếu tìm thấy IsComplete là False -> Đổi thành True
                if key == "IsComplete" and value is False:
                    data[key] = True
                    count += 1

                # Nếu value là dict hoặc list thì đào tiếp
                elif isinstance(value, (dict, list)):
                    recursive_scan(value)

        elif isinstance(data, list):
            for item in data:
                recursive_scan(item)

    # Bắt đầu quét từ gốc file season_data
    if session.season_data:
        recursive_scan(session.season_data)
        print(f"\x1b[38;5;46mSuccess! Auto-completed {count} tasks.\033[0m")
        print("Go to Season Mode -> Trophy/Quest menu to claim your rewards.")
    else:
        print("\x1b[31mError: Season data is empty.\033[0m")
