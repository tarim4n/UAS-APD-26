
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
show_success, show_error, show_info)
from utils.validation import input_text, input_int, input_choice
from modules.auth import require_role
from modules.products import find_product_by_id, get_stock_status


def display_stock(products, only_alert):
    table = make_table(["ID", "Nama Produk", "Kategori", "Stok", "Minimum", "Status Stok"])
    count = 0
    for p in products:
        status = get_stock_status(p)
        if only_alert and status == "Aman":
            continue
        table.add_row([p["id"], p["name"], p["category"], p["stock"], p["min_stock"], status])
        count += 1
    if count == 0:
        show_info("Tidak ada data untuk ditampilkan.")
    else:
        print(table)


def add_stock():
    products = load_data("products.json")
    clear_terminal()
    print_title("TAMBAH STOK")
    product = find_product_by_id(products, input_text("Kode produk : "))
    if product is None:
        show_error("Produk tidak ditemukan.")
        pause()
        return
    print("Produk       :", product["name"])
    print("Stok saat ini:", product["stock"])
    amount = input_int("Jumlah stok yang ditambahkan : ", 1, 100000)
    product["stock"] = product["stock"] + amount
    save_data("products.json", products)
    show_success("Stok berhasil ditambah. Stok sekarang: " + str(product["stock"]))
    pause()


def inventory_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("MANAJEMEN STOK")
        print_menu(["1. Lihat stok semua produk", "2. Tambah stok",
                    "3. Lihat stok menipis / habis", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "0"])
        if choice == "1":
            clear_terminal()
            print_title("STOK SEMUA PRODUK")
            display_stock(load_data("products.json"), False)
            pause()
        elif choice == "2":
            add_stock()
        elif choice == "3":
            clear_terminal()
            print_title("STOK MENIPIS / HABIS")
            display_stock(load_data("products.json"), True)
            pause()
        else:
            return
