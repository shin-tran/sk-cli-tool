import os
import sys
import subprocess
import urllib.request


def elevate_permission():
    if os.geteuid() != 0:
        print(
            "\x1b[33mScript is not running as Root. Requiring su privileges...\033[0m"
        )
        try:
            args = [sys.executable] + sys.argv
            cmd = " ".join(f'"{arg}"' for arg in args)
            subprocess.check_call(["su", "-c", cmd])
            sys.exit(0)
        except Exception as e:
            print(f"\x1b[31mError: Unable to get Root permission. {e}\033[0m")
            sys.exit(1)


def get_integer_input(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Invalid input! Please enter an integer.")


def get_data_from_url(url):
    try:
        with urllib.request.urlopen(url) as response:
            return response.read().decode("utf-8")
    except Exception as e:
        print(f"Error fetching URL: {e}")
        return "{}"


def parse_selection(selection: str, max_index: int):
    selected_indices = set()
    for part in selection.split():
        if "-" in part:
            try:
                start, end = map(int, part.split("-"))
                if start < 1 or end > max_index or start > end:
                    continue
                selected_indices.update(range(start, end + 1))
            except ValueError:
                continue
        else:
            try:
                num = int(part)
                if 1 <= num <= max_index:
                    selected_indices.add(num)
            except ValueError:
                continue
    return sorted(selected_indices)


def select(items, display, name=None):
    display_name = (name + " ") if name else ""
    print(f"Select {display_name}from the given list:")
    for i, item in enumerate(display or items, 1):
        print(f"{i}. {item}")
    selection = input("Select by number, range, or 'all' (e.g., '1 3 5-8' or 'all'): ")

    if selection.lower() == "all":
        return list(items)
    else:
        selected_indices = parse_selection(selection, len(items))
        return [items[i - 1] for i in selected_indices]


def list_to_dict_with_update(items):
    data = {key: None for key in items}
    print("Do you want to enter values for all items at once? ((yes)/no)")
    choice = input().strip().lower()

    if choice == "no" or choice == "n":
        for key in items:
            data[key] = get_integer_input(f"Enter an integer value for '{key}': ")
    else:
        new_value = get_integer_input("Enter the integer value to set for all items: ")
        data = {key: new_value for key in items}
    return data
