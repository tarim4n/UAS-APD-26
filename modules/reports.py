
from utils.database import load_data
from utils.helpers import (clear_terminal, pause, print_title, print_subtitle, make_table,
format_rupiah, show_info)
from modules.auth import require_role
from modules.products import get_stock_status, selection_sort
from modules.transactions import get_success_transactions, count_sold_by_product, count_demo_and_real


def get_sales_per_category(transactions):
    data = {}
    for trx in get_success_transactions(transactions):
        for item in trx["items"]:
            name = item["category"]
            if name not in data:
                data[name] = {"name": name, "qty": 0, "sales": 0}
            data[name]["qty"] += item["qty"]
            data[name]["sales"] += item["subtotal"]
    result = []
    for name in data:
        result.append(data[name])
    return result


def get_sold_list(products, transactions):
    sold = count_sold_by_product(transactions)
    result = []
    for p in products:
        if p["active"]:
            qty = 0
            if p["id"] in sold:
                qty = sold[p["id"]]["qty"]
            result.append({"name": p["name"], "sold": qty})
    return result


def display_report(user):
    if not require_role(user, "admin"):
        return
    products = load_data("products.json")
    transactions = load_data("transactions.json")
    success = get_success_transactions(transactions)

    clear_terminal()
    print_title("LAPORAN PENJUALAN")
    if len(transactions) == 0:
        show_info("Belum ada data transaksi.")
        pause()
        return
    demo, real = count_demo_and_real(transactions)
    if demo > 0:
        show_info("Catatan: sebagian data adalah DATA SIMULASI (demo: " + str(demo) + ", asli: " + str(real) + ")")

    total_sales = 0       
    total_discount = 0
    total_revenue = 0     
    biggest = None
    customer_set = set()  
    per_cashier = {}
    for trx in success:
        total_sales += trx["subtotal"]
        total_discount += trx["discount_amount"]
        total_revenue += trx["total"]
        customer_set.add(trx["customer_name"].lower())
        if biggest is None or trx["total"] > biggest["total"]:
            biggest = trx
        name = trx["cashier_name"]
        if name not in per_cashier:
            per_cashier[name] = {"count": 0, "revenue": 0}
        per_cashier[name]["count"] += 1
        per_cashier[name]["revenue"] += trx["total"]
    cancelled = len(transactions) - len(success)
    sold_list = get_sold_list(products, transactions)
    total_qty = 0
    for item in sold_list:
        total_qty += item["sold"]

    print_subtitle("Ringkasan penjualan")
    table = make_table(["Keterangan", "Nilai"])
    table.add_row(["Total penjualan (sebelum diskon)", format_rupiah(total_sales)])
    table.add_row(["Total diskon diberikan", format_rupiah(total_discount)])
    table.add_row(["Total pendapatan (transaksi berhasil)", format_rupiah(total_revenue)])
    table.add_row(["Jumlah transaksi berhasil", len(success)])
    table.add_row(["Jumlah transaksi dibatalkan", cancelled])
    table.add_row(["Total produk terjual", total_qty])
    table.add_row(["Jumlah pelanggan yang bertransaksi", len(customer_set)])
    print(table)

    best = selection_sort(sold_list, "sold", True)
    worst = selection_sort(sold_list, "sold", False)
    print_subtitle("5 produk terlaris")
    table = make_table(["No", "Produk", "Terjual"])
    for i in range(min(5, len(best))):
        table.add_row([i + 1, best[i]["name"], best[i]["sold"]])
    print(table)
    print_subtitle("5 produk penjualan paling sedikit (produk aktif)")
    table = make_table(["No", "Produk", "Terjual"])
    for i in range(min(5, len(worst))):
        table.add_row([i + 1, worst[i]["name"], worst[i]["sold"]])
    print(table)

    print_subtitle("Penjualan berdasarkan kategori (sebelum diskon)")
    categories = selection_sort(get_sales_per_category(transactions), "sales", True)
    table = make_table(["Kategori", "Jumlah Terjual", "Penjualan"])
    for c in categories:
        table.add_row([c["name"], c["qty"], format_rupiah(c["sales"])])
    print(table)

    print_subtitle("Ringkasan stok")
    total_stock = 0
    stock_value = 0
    safe = 0
    low = 0
    empty = 0
    for p in products:
        total_stock += p["stock"]
        stock_value += p["stock"] * p["cost_price"]
        if p["active"]:
            status = get_stock_status(p)
            if status == "Aman":
                safe += 1
            elif status == "Menipis":
                low += 1
            else:
                empty += 1
    table = make_table(["Keterangan", "Nilai"])
    table.add_row(["Total stok", total_stock])
    table.add_row(["Nilai stok (harga modal)", format_rupiah(stock_value)])
    table.add_row(["Produk aktif stok aman", safe])
    table.add_row(["Produk aktif stok menipis", low])
    table.add_row(["Produk aktif stok habis", empty])
    print(table)
    if low + empty > 0:
        table = make_table(["ID", "Produk", "Stok", "Minimum", "Status"])
        for p in products:
            if p["active"] and get_stock_status(p) != "Aman":
                table.add_row([p["id"], p["name"], p["stock"], p["min_stock"], get_stock_status(p)])
        print(table)

    print_subtitle("Ringkasan transaksi")
    if len(success) > 0:
        average = total_revenue // len(success)
        print("Rata-rata nilai transaksi :", format_rupiah(average))
        print("Transaksi terbesar        :", biggest["id"], "-", format_rupiah(biggest["total"]))
    table = make_table(["Kasir", "Jumlah Transaksi", "Pendapatan"])
    for name in per_cashier:
        table.add_row([name, per_cashier[name]["count"], format_rupiah(per_cashier[name]["revenue"])])
    print(table)
    pause()
