
import os
from datetime import datetime
from colorama import Fore, Style, init
from prettytable import PrettyTable

init(autoreset=True) 


def clear_terminal():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def pause():
    print(Fore.CYAN + "\nTekan Enter untuk melanjutkan...")
    input()


def show_success(message):
    print(Fore.GREEN + message)


def show_error(message):
    print(Fore.RED + message)


def show_info(message):
    print(Fore.YELLOW + message)


def print_title(title):
    line = "=" * 64
    print(Fore.MAGENTA + line)
    print(Fore.MAGENTA + Style.BRIGHT + "BLUSHÉ - Beauty Store".center(64))
    print(Fore.MAGENTA + title.center(64))
    print(Fore.MAGENTA + line)


def print_subtitle(text):
    print(Fore.MAGENTA + "\n--- " + text + " ---")


def print_menu(options):
    for option in options:
        print("  " + option)
    print("-" * 64)



def make_table(columns):
    table = PrettyTable()
    table.field_names = columns
    table.align = "l"
    table.max_width = 30
    return table


def format_rupiah(number):
    number = int(number)
    text = f"{number:,}"
    return "Rp" + text.replace(",", ".")


def now_string():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_string():
    return datetime.now().strftime("%Y-%m-%d")


def get_next_id(prefix, items, digits):
    biggest = 0
    for item in items:
        number = int(item["id"].split("-")[1])
        if number > biggest:
            biggest = number
    return prefix + "-" + str(biggest + 1).zfill(digits)
