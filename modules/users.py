
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
show_success, show_error, show_info)
from utils.validation import input_text, input_choice, input_yes_no, input_optional_text
from modules.auth import require_role


def find_user(users, username):
    for u in users:
        if u["username"].lower() == username.strip().lower():
            return u
    return None


def display_users():
    users = load_data("users.json")
    table = make_table(["No", "Username", "Nama", "Role"])
    for i in range(len(users)):
        table.add_row([i + 1, users[i]["username"], users[i]["name"], users[i]["role"]])
    print(table)


def ask_password(prompt):
    while True:
        password = input_text(prompt)
        if len(password) < 4:
            show_error("Password minimal 4 karakter.")
        else:
            return password


def add_user():
    users = load_data("users.json")
    username = input_text("Username kasir baru : ")
    if find_user(users, username) is not None:
        show_error("Username sudah dipakai.")
    else:
        name = input_text("Nama lengkap : ")
        password = ask_password("Password (min 4 karakter) : ")
        users.append({"username": username, "password": password, "role": "kasir", "name": name})
        save_data("users.json", users)
        show_success("Akun kasir berhasil ditambahkan.")
    pause()


def update_user():
    users = load_data("users.json")
    user = find_user(users, input_text("Username kasir yang diubah : "))
    if user is None or user["role"] != "kasir":
        show_error("Akun kasir tidak ditemukan.")
    else:
        print("Tekan Enter jika tidak ingin mengubah.")
        user["name"] = input_optional_text("Nama baru : ", user["name"])
        new_password = input("Password baru (Enter = tidak diubah) : ").strip()
        if new_password != "":
            if len(new_password) < 4:
                show_error("Password minimal 4 karakter, password tidak diubah.")
            else:
                user["password"] = new_password
        save_data("users.json", users)
        show_success("Data akun disimpan.")
    pause()


def delete_user():
    users = load_data("users.json")
    user = find_user(users, input_text("Username kasir yang dihapus : "))
    if user is None:
        show_error("Akun tidak ditemukan.")
    elif user["role"] != "kasir":
        show_error("Akun admin tidak boleh dihapus.")
    elif input_yes_no("Yakin hapus akun " + user["username"] + "? (y/n) : "):
        users.remove(user)
        save_data("users.json", users)
        show_success("Akun dihapus. (Riwayat transaksi kasir tetap tersimpan.)")
    else:
        show_info("Penghapusan dibatalkan.")
    pause()


def user_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("MANAJEMEN USER")
        display_users()
        print_menu(["1. Tambah akun kasir", "2. Ubah akun kasir", "3. Hapus akun kasir", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "0"])
        if choice == "1":
            add_user()
        elif choice == "2":
            update_user()
        elif choice == "3":
            delete_user()
        else:
            return
