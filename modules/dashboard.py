
from utils.database import load_data
from utils.helpers import (clear_terminal, pause, print_title, print_subtitle, make_table,
format_rupiah, show_info, today_string)
from modules.auth import require_role
from modules.products import get_stock_status
from modules.transactions import (get_success_transactions, count_sold_by_product,
count_demo_and_real, get_cashier_transactions)


def count_stock_alerts(products):
    low = 0
    empty = 0
    for p in products:
        if p["active"]:
            status = get_stock_status(p)
            if status == "Menipis":
                low += 1
            elif status == "Habis":
                empty += 1
    return low, empty


def show_alert_table(products):
    table = make_table(["ID", "Nama Produk", "Stok", "Minimum", "Status"])
    count = 0
    for p in products:
        if p["active"] and get_stock_status(p) != "Aman":
            table.add_row([p["id"], p["name"], p["stock"], p["min_stock"], get_stock_status(p)])
            count += 1
    if count > 0:
        print_subtitle("Produk stok menipis / habis")
        print(table)


def show_admin_dashboard(user):
    if not require_role(user, "admin"):
        return
    products = load_data("products.json")
    categories = load_data("categories.json")
    transactions = load_data("transactions.json")
    success = get_success_transactions(transactions)

    total_stock = 0
    for p in products:
        total_stock += p["stock"]
    total_revenue = 0
    revenue_today = 0
    for trx in success:
        total_revenue += trx["total"]
        if trx["datetime"][:10] == today_string():
            revenue_today += trx["total"]
    sold = count_sold_by_product(transactions)
    total_sold = 0
    best_name = "-"
    best_qty = 0
    for pid in sold:
        total_sold += sold[pid]["qty"]
        if sold[pid]["qty"] > best_qty:
            best_qty = sold[pid]["qty"]
            best_name = sold[pid]["name"]
    low, empty = count_stock_alerts(products)
    demo, real = count_demo_and_real(transactions)

    clear_terminal()
    print_title("DASHBOARD ADMIN")
    print("Selamat datang,", user["name"])
    if demo > 0:
        show_info("Catatan: data awal adalah DATA SIMULASI (is_demo = True). Transaksi demo: "
        + str(demo) + ", transaksi asli: " + str(real))
    table = make_table(["Informasi", "Nilai"])
    table.add_row(["Total produk", len(products)])
    table.add_row(["Total kategori", len(categories)])
    table.add_row(["Total stok produk", total_stock])
    table.add_row(["Transaksi berhasil", len(success)])
    table.add_row(["Total pendapatan", format_rupiah(total_revenue)])
    table.add_row(["Pendapatan hari ini", format_rupiah(revenue_today)])
    table.add_row(["Produk stok menipis", low])
    table.add_row(["Produk stok habis", empty])
    table.add_row(["Jumlah produk terjual", total_sold])
    table.add_row(["Produk terlaris", best_name + " (" + str(best_qty) + " terjual)"])
    print(table)
    show_alert_table(products)
    pause()


def show_cashier_dashboard(user):
    if not require_role(user, "kasir"):
        return
    products = load_data("products.json")
    mine = get_success_transactions(get_cashier_transactions(load_data("transactions.json"), user["username"]))
    total_sales = 0
    for trx in mine:
        total_sales += trx["total"]
    active_count = 0
    total_stock = 0
    for p in products:
        if p["active"]:
            active_count += 1
            total_stock += p["stock"]
    low, empty = count_stock_alerts(products)

    clear_terminal()
    print_title("DASHBOARD KASIR")
    table = make_table(["Informasi", "Nilai"])
    table.add_row(["Nama kasir", user["name"]])
    table.add_row(["Jumlah transaksi saya", len(mine)])
    table.add_row(["Total penjualan saya", format_rupiah(total_sales)])
    table.add_row(["Produk aktif", active_count])
    table.add_row(["Total stok tersedia", total_stock])
    table.add_row(["Produk stok menipis", low])
    table.add_row(["Produk stok habis", empty])
    print(table)
    show_alert_table(products)
    pause()
