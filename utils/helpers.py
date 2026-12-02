# =====================================================
# helpers.py - Fungsi bantu yang dipakai di banyak file
# (membersihkan layar, warna, format rupiah, tabel, dll)
# =====================================================
import os
from datetime import datetime
from colorama import Fore, Style, init
from prettytable import PrettyTable

init(autoreset=True)  # supaya warna otomatis kembali normal setelah print


def clear_terminal():
    """Membersihkan layar terminal (Windows = cls, Mac/Linux = clear)."""
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def pause():
    """Menahan layar supaya pengguna sempat membaca hasilnya."""
    print(Fore.CYAN + "\nTekan Enter untuk melanjutkan...")
    input()


# ---------- Pesan berwarna ----------
def show_success(message):
    print(Fore.GREEN + message)


def show_error(message):
    print(Fore.RED + message)


def show_info(message):
    print(Fore.YELLOW + message)


# ---------- Tampilan judul dan menu ----------
def print_title(title):
    line = "=" * 64
    print(Fore.MAGENTA + line)
    print(Fore.MAGENTA + Style.BRIGHT + "BLUSHÉ - Beauty Store".center(64))
    print(Fore.MAGENTA + title.center(64))
    print(Fore.MAGENTA + line)


def print_subtitle(text):
    print(Fore.MAGENTA + "\n--- " + text + " ---")


def print_menu(options):
    """options = list berisi teks menu, contoh: ['1. Dashboard', '0. Logout']"""
    for option in options:
        print("  " + option)
    print("-" * 64)


# ---------- Tabel ----------
def make_table(columns):
    """Membuat tabel PrettyTable dengan nama kolom yang diberikan."""
    table = PrettyTable()
    table.field_names = columns
    table.align = "l"
    table.max_width = 30
    return table


# ---------- Format angka dan waktu ----------
def format_rupiah(number):
    """Contoh: 1250000 -> Rp1.250.000"""
    number = int(number)
    text = f"{number:,}"
    return "Rp" + text.replace(",", ".")


def now_string():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_string():
    return datetime.now().strftime("%Y-%m-%d")


def get_next_id(prefix, items, digits):
    """Membuat ID berikutnya. Contoh: PRD-041 jika ID terbesar PRD-040."""
    biggest = 0
    for item in items:
        number = int(item["id"].split("-")[1])
        if number > biggest:
            biggest = number
    return prefix + "-" + str(biggest + 1).zfill(digits)
