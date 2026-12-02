
from utils.database import load_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
format_rupiah, show_error, show_info)
from utils.validation import input_text, input_choice
from modules.auth import require_role


def find_customer_by_name(customers, name):
    for customer in customers:
        if customer["name"].lower() == name.strip().lower():
            return customer
    return None


def find_customer_by_id(customers, code):
    for customer in customers:
        if customer["id"].lower() == code.strip().lower():
            return customer
    return None


def display_customers(customers):
    if len(customers) == 0:
        show_info("Tidak ada data pelanggan.")
        return
    table = make_table(["ID", "Nama Pelanggan", "Jumlah Transaksi", "Total Belanja"])
    for c in customers:
        table.add_row([c["id"], c["name"], c["total_transactions"], format_rupiah(c["total_spent"])])
    print(table)
    print("Jumlah pelanggan:", len(customers))


def customer_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("DATA PELANGGAN")
        print_menu(["1. Lihat semua pelanggan", "2. Cari pelanggan (nama)", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "0"])
        if choice == "1":
            display_customers(load_data("customers.json"))
            pause()
        elif choice == "2":
            keyword = input_text("Nama pelanggan : ").lower()
            results = []
            for c in load_data("customers.json"):
                if keyword in c["name"].lower():
                    results.append(c)
            if len(results) == 0:
                show_error("Pelanggan tidak ditemukan.")
            else:
                display_customers(results)
            pause()
        else:
            return
