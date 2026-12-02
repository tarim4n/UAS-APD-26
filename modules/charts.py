
import matplotlib.pyplot as plt
from utils.database import load_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu,show_info)
from utils.validation import input_choice
from modules.auth import require_role
from modules.products import selection_sort
from modules.transactions import get_success_transactions, count_sold_by_product
from modules.reports import get_sales_per_category


def get_daily_revenue(transactions):
    dates = []
    revenues = []
    for trx in get_success_transactions(transactions):
        day = trx["datetime"][:10]
        if day in dates:
            index = dates.index(day)
            revenues[index] += trx["total"]
        else:
            dates.append(day)
            revenues.append(trx["total"])
    return dates, revenues


def show_daily_revenue_chart():
    dates, revenues = get_daily_revenue(load_data("transactions.json"))
    if len(dates) == 0:
        show_info("Belum ada transaksi berhasil, grafik belum bisa dibuat.")
        pause()
        return
    labels = []
    for day in dates:
        labels.append(day[5:])      
    plt.figure(figsize=(10, 5))
    plt.plot(labels, revenues, marker="o", color="#d6336c")
    plt.title("Pendapatan Harian BLUSHÉ")
    plt.xlabel("Tanggal (bulan-hari)")
    plt.ylabel("Pendapatan (Rp)")
    plt.ticklabel_format(style="plain", axis="y")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.show()


def show_best_seller_chart():
    sold = count_sold_by_product(load_data("transactions.json"))
    if len(sold) == 0:
        show_info("Belum ada produk terjual, grafik belum bisa dibuat.")
        pause()
        return
    sold_list = []
    for pid in sold:
        sold_list.append({"name": sold[pid]["name"], "sold": sold[pid]["qty"]})
    best = selection_sort(sold_list, "sold", True)
    names = []
    quantities = []
    for i in range(min(10, len(best))):
        names.append(best[i]["name"])
        quantities.append(best[i]["sold"])
    plt.figure(figsize=(11, 6))
    plt.barh(names, quantities, color="#e64980")
    plt.gca().invert_yaxis()        
    plt.title("10 Produk Terlaris")
    plt.xlabel("Jumlah terjual")
    plt.tight_layout()
    plt.show()


def show_category_chart():
    data = get_sales_per_category(load_data("transactions.json"))
    if len(data) == 0:
        show_info("Belum ada penjualan, grafik belum bisa dibuat.")
        pause()
        return
    names = []
    sales = []
    for c in data:
        names.append(c["name"])
        sales.append(c["sales"])
    plt.figure(figsize=(7, 7))
    plt.pie(sales, labels=names, autopct="%1.1f%%")
    plt.title("Penjualan per Kategori")
    plt.tight_layout()
    plt.show()


def chart_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("GRAFIK PENJUALAN")
        print_menu(["1. Pendapatan harian (line chart)", "2. Produk terlaris (bar chart)",
                    "3. Penjualan per kategori (pie chart)", "0. Kembali"])
        choice = input_choice("Pilih grafik : ", ["1", "2", "3", "0"])
        if choice == "1":
            show_daily_revenue_chart()
        elif choice == "2":
            show_best_seller_chart()
        elif choice == "3":
            show_category_chart()
        else:
            return
