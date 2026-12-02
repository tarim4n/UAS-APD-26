
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
show_success, show_error, show_info, get_next_id)
from utils.validation import input_text, input_choice, input_yes_no
from modules.auth import require_role


def count_products(products, category_name):
    count = 0
    for p in products:
        if p["category"] == category_name:
            count += 1
    return count


def display_categories():
    categories = load_data("categories.json")
    products = load_data("products.json")
    if len(categories) == 0:
        show_info("Belum ada kategori.")
        return
    table = make_table(["ID", "Nama Kategori", "Jumlah Produk"])
    for c in categories:
        table.add_row([c["id"], c["name"], count_products(products, c["name"])])
    print(table)


def find_category(categories, code):
    for c in categories:
        if c["id"].lower() == code.strip().lower():
            return c
    return None


def name_already_used(categories, name, skip_id=""):
    used_names = set()
    for c in categories:
        if c["id"] != skip_id:
            used_names.add(c["name"].lower())
    return name.lower() in used_names


def add_category():
    categories = load_data("categories.json")
    name = input_text("Nama kategori baru : ")
    if name_already_used(categories, name):
        show_error("Kategori sudah ada.")
    else:
        new_category = {"id": get_next_id("CAT", categories, 3), "name": name}
        categories.append(new_category)
        save_data("categories.json", categories)
        show_success("Kategori ditambahkan dengan ID " + new_category["id"])
    pause()


def update_category():
    categories = load_data("categories.json")
    products = load_data("products.json")
    category = find_category(categories, input_text("ID kategori yang diubah : "))
    if category is None:
        show_error("Kategori tidak ditemukan.")
        pause()
        return
    new_name = input_text("Nama baru untuk '" + category["name"] + "' : ")
    if name_already_used(categories, new_name, category["id"]):
        show_error("Nama kategori sudah dipakai.")
    else:
        old_name = category["name"]
        category["name"] = new_name
        for p in products:          
            if p["category"] == old_name:
                p["category"] = new_name
        save_data("categories.json", categories)
        save_data("products.json", products)
        show_success("Kategori berhasil diubah.")
    pause()


def delete_category():
    categories = load_data("categories.json")
    products = load_data("products.json")
    category = find_category(categories, input_text("ID kategori yang dihapus : "))
    if category is None:
        show_error("Kategori tidak ditemukan.")
    elif count_products(products, category["name"]) > 0:
        show_error("Kategori masih dipakai oleh produk, tidak bisa dihapus.")
    elif input_yes_no("Yakin hapus kategori '" + category["name"] + "'? (y/n) : "):
        categories.remove(category)
        save_data("categories.json", categories)
        show_success("Kategori berhasil dihapus.")
    else:
        show_info("Penghapusan dibatalkan.")
    pause()


def category_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("MANAJEMEN KATEGORI")
        display_categories()
        print_menu(["1. Tambah kategori", "2. Ubah kategori", "3. Hapus kategori", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "0"])
        if choice == "1":
            add_category()
        elif choice == "2":
            update_category()
        elif choice == "3":
            delete_category()
        else:
            return
