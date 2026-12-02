# =====================================================
# BLUSHÉ - Beauty Store Management System
# File utama: jalankan dengan  python main.py
# =====================================================
from utils.database import check_data_files
from utils.helpers import (clear_terminal, pause, print_title, print_menu,
                           show_error, show_info, show_success)
from utils.validation import input_choice, input_yes_no
from modules.auth import login
from modules.dashboard import show_admin_dashboard, show_cashier_dashboard
from modules.products import (product_menu, view_products, search_products_menu)
from modules.categories import category_menu
from modules.inventory import inventory_menu
from modules.cashier import create_transaction
from modules.transactions import transaction_menu, show_my_transactions
from modules.customers import customer_menu
from modules.reports import display_report
from modules.charts import chart_menu
from modules.users import user_menu


def admin_menu(user):
    while True:
        clear_terminal()
        print_title("MENU ADMIN")
        print("Login sebagai:", user["name"], "(admin)")
        print_menu(["1. Dashboard", "2. Manajemen Produk", "3. Manajemen Kategori",
                    "4. Manajemen Stok", "5. Data Transaksi", "6. Data Pelanggan",
                    "7. Laporan Penjualan", "8. Grafik Penjualan", "9. Manajemen User",
                    "0. Logout"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"])
        if choice == "1":
            show_admin_dashboard(user)
        elif choice == "2":
            product_menu(user)
        elif choice == "3":
            category_menu(user)
        elif choice == "4":
            inventory_menu(user)
        elif choice == "5":
            transaction_menu(user)
        elif choice == "6":
            customer_menu(user)
        elif choice == "7":
            display_report(user)
        elif choice == "8":
            chart_menu(user)
        elif choice == "9":
            user_menu(user)
        else:
            if input_yes_no("Yakin ingin logout? (y/n) : "):
                return


def cashier_menu(user):
    while True:
        clear_terminal()
        print_title("MENU KASIR")
        print("Login sebagai:", user["name"], "(kasir)")
        print_menu(["1. Dashboard", "2. Transaksi Baru", "3. Lihat Produk",
                    "4. Cari Produk", "5. Riwayat Transaksi Saya", "0. Logout"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "4", "5", "0"])
        if choice == "1":
            show_cashier_dashboard(user)
        elif choice == "2":
            create_transaction(user)
        elif choice == "3":
            view_products(user)
        elif choice == "4":
            search_products_menu(user)
        elif choice == "5":
            show_my_transactions(user)
        else:
            if input_yes_no("Yakin ingin logout? (y/n) : "):
                return


def main():
    bad_files = check_data_files()
    if len(bad_files) > 0:
        clear_terminal()
        print_title("DATA BERMASALAH")
        show_error("File data berikut tidak ditemukan atau rusak: " + ", ".join(bad_files))
        show_info("Jalankan perintah ini untuk membuat ulang data awal:  python generate_data.py")
        return
    while True:
        clear_terminal()
        print_title("SELAMAT DATANG")
        print("  Sistem Manajemen Penjualan, Transaksi, dan Inventaris Toko Kosmetik")
        show_info("               a little beauty, a lot of confidence              ")
        print()
        print_menu(["1. Login", "0. Keluar"])
        choice = input_choice("Pilih menu : ", ["1", "0"])
        if choice == "0":
            break
        user = login()
        if user is None:
            break                       # 3 kali salah -> program ditutup
        if user["role"] == "admin":
            admin_menu(user)
        else:
            cashier_menu(user)
    show_success("Terima kasih telah menggunakan BLUSHÉ. Sampai jumpa!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
