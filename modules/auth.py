
from utils.database import load_data
from utils.helpers import clear_terminal, print_title, show_error, pause
from utils.validation import input_text

MAX_ATTEMPTS = 3


def login():
    users = load_data("users.json")
    attempts = 0
    while attempts < MAX_ATTEMPTS:
        clear_terminal()
        print_title("LOGIN")
        if attempts > 0:
            show_error("Username atau password salah. Sisa percobaan: " + str(MAX_ATTEMPTS - attempts))
        username = input_text("Username : ")
        password = input_text("Password : ")
        for user in users:
            if user["username"].lower() == username.lower() and user["password"] == password:
                return user
        attempts += 1
    show_error("Percobaan login sudah 3 kali. Program ditutup.")
    return None


def require_role(user, role):
    if user is not None and user["role"] == role:
        return True
    show_error("AKSES DITOLAK! Fitur ini khusus " + role + ".")
    pause()
    return False
