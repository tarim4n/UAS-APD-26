
import os
from utils import database
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
format_rupiah, show_success, show_error, show_info, now_string)
from utils.validation import input_text, input_choice, input_yes_no
from modules.auth import require_role
from modules.products import find_product_by_id

RECEIPT_WIDTH = 48


def get_success_transactions(transactions):
    result = []
    for trx in transactions:
        if trx["status"] == "berhasil":
            result.append(trx)
    return result


def count_sold_by_product(transactions):
    sold = {}
    for trx in get_success_transactions(transactions):
        for item in trx["items"]:
            pid = item["product_id"]
            if pid not in sold:
                sold[pid] = {"name": item["name"], "category": item["category"], "qty": 0}
            sold[pid]["qty"] += item["qty"]
    return sold


def count_demo_and_real(transactions):
    demo = 0
    real = 0
    for trx in transactions:
        if trx["is_demo"]:
            demo += 1
        else:
            real += 1
    return demo, real


def find_transaction(transactions, code):
    for trx in transactions:
        if trx["id"].lower() == code.strip().lower():
            return trx
    return None


def display_transactions(transactions):
    if len(transactions) == 0:
        show_info("Tidak ada transaksi yang ditampilkan.")
        return
    table = make_table(["ID", "Tanggal & Waktu", "Pelanggan", "Kasir", "Item", "Total", "Status", "Jenis"])
    for trx in reversed(transactions):  # terbaru di atas
        total_qty = 0
        for item in trx["items"]:
            total_qty += item["qty"]
        jenis = "Demo" if trx["is_demo"] else "Asli"
        table.add_row([trx["id"], trx["datetime"], trx["customer_name"], trx["cashier_name"],
        total_qty, format_rupiah(trx["total"]), trx["status"], jenis])
    print(table)
    print("Jumlah transaksi:", len(transactions))


def show_transaction_detail(trx):
    print("ID transaksi :", trx["id"])
    print("Tanggal      :", trx["datetime"])
    print("Pelanggan    :", trx["customer_name"])
    print("Kasir        :", trx["cashier_name"], "(" + trx["cashier_username"] + ")")
    print("Status       :", trx["status"])
    print("Jenis data   :", "DEMO (simulasi)" if trx["is_demo"] else "Transaksi asli")
    table = make_table(["Kode", "Produk", "Harga Satuan", "Qty", "Subtotal"])
    for item in trx["items"]:
        table.add_row([item["product_id"], item["name"], format_rupiah(item["price"]),
        item["qty"], format_rupiah(item["subtotal"])])
    print(table)
    print("Subtotal        :", format_rupiah(trx["subtotal"]))
    print("Diskon          :", str(trx["discount_percent"]) + "%")
    print("Nominal diskon  :", format_rupiah(trx["discount_amount"]))
    print("Total pembayaran:", format_rupiah(trx["total"]))
    print("Uang diterima   :", format_rupiah(trx["paid"]))
    print("Kembalian       :", format_rupiah(trx["change"]))
    if trx["status"] == "dibatalkan":
        show_error("Dibatalkan oleh " + trx["cancelled_by"] + " pada " + trx["cancel_date"])
        show_error("Alasan: " + trx["cancel_reason"])


def build_receipt_text(trx):
    width = RECEIPT_WIDTH
    line = "=" * width
    dash = "-" * width

    def make_row(label, value):
        return label + value.rjust(width - len(label))

    lines = [line, "BLUSHÉ".center(width), "Beauty Store".center(width), line,
            "ID Transaksi : " + trx["id"],
            "Tanggal      : " + trx["datetime"],
            "Kasir        : " + trx["cashier_name"],
            "Pelanggan    : " + trx["customer_name"], dash]
    for item in trx["items"]:
        lines.append(item["name"])
        left = "  " + str(item["qty"]) + " x " + format_rupiah(item["price"])
        lines.append(make_row(left, format_rupiah(item["subtotal"])))
    lines.append(dash)
    lines.append(make_row("Subtotal", format_rupiah(trx["subtotal"])))
    lines.append(make_row("Diskon (%)", str(trx["discount_percent"]) + "%"))
    lines.append(make_row("Nominal diskon", format_rupiah(trx["discount_amount"])))
    lines.append(make_row("TOTAL PEMBAYARAN", format_rupiah(trx["total"])))
    lines.append(make_row("Uang diterima", format_rupiah(trx["paid"])))
    lines.append(make_row("Kembalian", format_rupiah(trx["change"])))
    lines.append(dash)
    if trx["is_demo"]:
        lines.append("(Data simulasi / DEMO)".center(width))
    lines.append("Terima kasih sudah berbelanja!".center(width))
    lines.append("Sampai jumpa di BLUSHÉ".center(width))
    lines.append(line)
    return "\n".join(lines)


def save_receipt(trx):
    try:
        os.makedirs(database.RECEIPT_FOLDER, exist_ok=True)
        path = os.path.join(database.RECEIPT_FOLDER, trx["id"] + ".txt")
        with open(path, "w", encoding="utf-8") as file:
            file.write(build_receipt_text(trx))
        return path
    except OSError:
        show_error("Struk gagal disimpan ke file.")
        return None


def cancel_transaction(user):
    if not require_role(user, "admin"):
        return
    transactions = load_data("transactions.json")
    products = load_data("products.json")
    customers = load_data("customers.json")
    clear_terminal()
    print_title("BATALKAN TRANSAKSI")
    trx = find_transaction(transactions, input_text("Kode transaksi : "))
    if trx is None:
        show_error("Transaksi tidak ditemukan.")
        pause()
        return
    print()
    show_transaction_detail(trx)
    if trx["status"] == "dibatalkan":
        show_error("\nTransaksi ini sudah dibatalkan sebelumnya. Stok tidak dikembalikan lagi.")
        pause()
        return
    reason = input_text("\nAlasan pembatalan : ")
    if not input_yes_no("Yakin batalkan transaksi ini? (y/n) : "):
        show_info("Pembatalan dibatalkan.")
        pause()
        return

    for item in trx["items"]:
        product = find_product_by_id(products, item["product_id"])
        if product is not None:
            product["stock"] += item["qty"]
            product["sold"] -= item["qty"]
            if product["sold"] < 0:
                product["sold"] = 0

    for customer in customers:
        if customer["name"].lower() == trx["customer_name"].lower():
            customer["total_transactions"] -= 1
            customer["total_spent"] -= trx["total"]

    trx["status"] = "dibatalkan"
    trx["cancel_reason"] = reason
    trx["cancel_date"] = now_string()
    trx["cancelled_by"] = user["username"]
    save_data("transactions.json", transactions)
    save_data("products.json", products)
    save_data("customers.json", customers)
    show_success("Transaksi berhasil dibatalkan. Stok sudah dikembalikan.")
    pause()


def search_transactions(transactions, keyword):
    keyword = keyword.strip().lower()
    results = []
    for trx in transactions:
        if (keyword in trx["id"].lower() or keyword in trx["customer_name"].lower()
                or keyword in trx["cashier_name"].lower() or keyword in trx["cashier_username"].lower()):
            results.append(trx)
    return results


def transaction_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("DATA TRANSAKSI")
        print_menu(["1. Semua transaksi", "2. Cari transaksi (kode/pelanggan/kasir)",
                    "3. Detail transaksi", "4. Batalkan transaksi", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "4", "0"])
        if choice == "1":
            clear_terminal()
            print_title("SEMUA TRANSAKSI")
            display_transactions(load_data("transactions.json"))
            pause()
        elif choice == "2":
            keyword = input_text("Kata kunci : ")
            results = search_transactions(load_data("transactions.json"), keyword)
            display_transactions(results)
            pause()
        elif choice == "3":
            trx = find_transaction(load_data("transactions.json"), input_text("Kode transaksi : "))
            if trx is None:
                show_error("Transaksi tidak ditemukan.")
            else:
                print()
                show_transaction_detail(trx)
            pause()
        elif choice == "4":
            cancel_transaction(user)
        else:
            return


def get_cashier_transactions(transactions, username):
    result = []
    for trx in transactions:
        if trx["cashier_username"] == username:
            result.append(trx)
    return result


def show_my_transactions(user):
    if not require_role(user, "kasir"):
        return
    mine = get_cashier_transactions(load_data("transactions.json"), user["username"])
    clear_terminal()
    print_title("RIWAYAT TRANSAKSI SAYA")
    display_transactions(mine)
    code = input("\nKetik kode transaksi untuk detail (Enter = kembali) : ").strip()
    if code != "":
        trx = find_transaction(mine, code)   # hanya mencari di transaksi milik sendiri
        if trx is None:
            show_error("Transaksi tidak ditemukan di riwayat Anda.")
        else:
            print()
            show_transaction_detail(trx)
        pause()
