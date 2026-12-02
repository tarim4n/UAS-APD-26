
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
                           format_rupiah, show_success, show_error, show_info,
                           now_string, get_next_id)
from utils.validation import input_text, input_int, input_choice, input_yes_no
from modules.auth import require_role
from modules.products import find_product_by_id, search_product, display_products
from modules.customers import find_customer_by_name, find_customer_by_id, display_customers
from modules.transactions import build_receipt_text, save_receipt


def calculate_discount(subtotal):
    if subtotal > 500000:
        percent = 10
    elif subtotal > 300000:
        percent = 5
    else:
        percent = 0
    discount_amount = subtotal * percent // 100
    total = subtotal - discount_amount
    return percent, discount_amount, total


def calculate_subtotal(cart):
    subtotal = 0
    for item in cart:
        subtotal += item["subtotal"]
    return subtotal


def print_price_summary(subtotal, percent, discount_amount, total):
    print("Subtotal          :", format_rupiah(subtotal))
    print("Diskon            :", str(percent) + "%")
    print("Nominal diskon    :", format_rupiah(discount_amount))
    print("Total pembayaran  :", format_rupiah(total))


def show_cart(cart):
    if len(cart) == 0:
        show_info("Keranjang masih kosong.")
        return
    table = make_table(["No", "Kode", "Nama Produk", "Harga", "Qty", "Subtotal"])
    for i in range(len(cart)):
        item = cart[i]
        table.add_row([i + 1, item["product_id"], item["name"], format_rupiah(item["price"]),
                       item["qty"], format_rupiah(item["subtotal"])])
    print(table)
    subtotal = calculate_subtotal(cart)
    percent, discount_amount, total = calculate_discount(subtotal)
    print_price_summary(subtotal, percent, discount_amount, total)


def find_in_cart(cart, product_id):
    for item in cart:
        if item["product_id"] == product_id:
            return item
    return None


def add_to_cart(cart, products):
    code = input_text("Kode produk (contoh PRD-001) : ")
    product = find_product_by_id(products, code)
    if product is None:
        show_error("Produk tidak ditemukan.")
        pause()
        return
    if not product["active"]:
        show_error("Produk ini nonaktif dan tidak bisa dijual.")
        pause()
        return
    table = make_table(["Nama Produk", "Brand", "Kategori", "Harga", "Stok Tersedia"])
    table.add_row([product["name"], product["brand"], product["category"],
                   format_rupiah(product["price"]), product["stock"]])
    print(table)
    if product["stock"] == 0:
        show_error("Stok produk habis.")
        pause()
        return
    qty = input_int("Jumlah : ", 1)
    item = find_in_cart(cart, product["id"])
    qty_in_cart = 0
    if item is not None:
        qty_in_cart = item["qty"]
    if qty_in_cart + qty > product["stock"]:
        show_error("Stok tidak cukup! Stok tersedia " + str(product["stock"])
        + ", sudah di keranjang " + str(qty_in_cart) + ".")
        pause()
        return
    if item is not None:        
        item["qty"] += qty
        item["subtotal"] = item["price"] * item["qty"]
    else:
        cart.append({"product_id": product["id"], "name": product["name"],
        "brand": product["brand"], "category": product["category"],
        "price": product["price"], "qty": qty,
                     "subtotal": product["price"] * qty})
    show_success("Produk dimasukkan ke keranjang.")
    pause()


def change_cart_qty(cart, products):
    if len(cart) == 0:
        show_error("Keranjang kosong.")
        pause()
        return
    number = input_int("Nomor barang di keranjang : ", 1, len(cart))
    item = cart[number - 1]
    product = find_product_by_id(products, item["product_id"])
    new_qty = input_int("Jumlah baru (stok tersedia " + str(product["stock"]) + ") : ", 1, product["stock"])
    item["qty"] = new_qty
    item["subtotal"] = item["price"] * new_qty
    show_success("Jumlah diubah.")
    pause()


def remove_from_cart(cart):
    if len(cart) == 0:
        show_error("Keranjang kosong.")
        pause()
        return
    number = input_int("Nomor barang yang dihapus : ", 1, len(cart))
    cart.pop(number - 1)
    show_success("Barang dihapus dari keranjang.")
    pause()


def search_product_for_cashier(products):
    keyword = input_text("Cari produk (kode/nama/brand/kategori) : ")
    results = []
    for p in search_product(products, keyword):
        if p["active"]:
            results.append(p)
    if len(results) == 0:
        show_error("Produk tidak ditemukan.")
    else:
        display_products(results)
    pause()


def choose_customer():
    while True:
        customers = load_data("customers.json")
        print("  1. Ketik nama pelanggan")
        print("  2. Pilih dari daftar pelanggan terdaftar")
        choice = input_choice("Pilih (1/2) : ", ["1", "2"])
        if choice == "1":
            name = input_text("Nama pelanggan : ")
            customer = find_customer_by_name(customers, name)
            if customer is None:
                show_info("Pelanggan baru, akan didaftarkan setelah transaksi berhasil.")
                return name
            show_info("Pelanggan terdaftar: " + customer["id"] + " - " + customer["name"])
            return customer["name"]
        else:
            display_customers(customers)
            customer = find_customer_by_id(customers, input_text("ID pelanggan (contoh CUS-001) : "))
            if customer is not None:
                return customer["name"]
            show_error("ID pelanggan tidak ditemukan.")


def save_transaction(user, customer_name, cart, subtotal, percent, discount_amount, total, paid, change):
    products = load_data("products.json")
    transactions = load_data("transactions.json")
    customers = load_data("customers.json")
    for item in cart:
        product = find_product_by_id(products, item["product_id"])
        if product is None or product["stock"] < item["qty"]:
            show_error("Stok " + item["name"] + " tidak cukup. Transaksi dibatalkan.")
            return None
    items = []
    for item in cart:
        items.append(item.copy())   
    trx = {
        "id": get_next_id("TRX", transactions, 4),
        "datetime": now_string(),
        "customer_name": customer_name,
        "cashier_username": user["username"],
        "cashier_name": user["name"],
        "items": items, "subtotal": subtotal,
        "discount_percent": percent, "discount_amount": discount_amount,
        "total": total, "paid": paid, "change": change,
        "status": "berhasil", "is_demo": False,
        "cancel_reason": "", "cancel_date": "", "cancelled_by": "",
    }
    for item in cart:
        product = find_product_by_id(products, item["product_id"])
        product["stock"] -= item["qty"]
        product["sold"] += item["qty"]
    customer = find_customer_by_name(customers, customer_name)
    if customer is None:
        customer = {"id": get_next_id("CUS", customers, 3), "name": customer_name,
                    "total_transactions": 0, "total_spent": 0}
        customers.append(customer)
    customer["total_transactions"] += 1
    customer["total_spent"] += total
    transactions.append(trx)
    save_data("transactions.json", transactions)
    save_data("products.json", products)
    save_data("customers.json", customers)
    return trx


def print_receipt(trx):
    print()
    print(build_receipt_text(trx))
    path = save_receipt(trx)
    if path is not None:
        show_success("Struk disimpan di: receipts/" + trx["id"] + ".txt")


def checkout(user, customer_name, cart):
    """Mengembalikan 'selesai', 'kembali' (ke keranjang), atau 'batal'."""
    subtotal = calculate_subtotal(cart)
    percent, discount_amount, total = calculate_discount(subtotal)
    clear_terminal()
    print_title("PEMBAYARAN")
    show_cart(cart)
    print()
    while True:
        paid = input_int("Uang pembayaran (0 = kembali ke keranjang) : ", 0)
        if paid == 0:
            return "kembali"
        if paid < total:
            show_error("Uang kurang Rp" + str(total - paid) + ". Masukkan ulang.")
        else:
            break
    change = paid - total
    clear_terminal()
    print_title("RINGKASAN TRANSAKSI")
    print("Pelanggan :", customer_name)
    print("Kasir     :", user["name"])
    show_cart(cart)
    print("Uang diterima     :", format_rupiah(paid))
    print("Kembalian         :", format_rupiah(change))
    print()
    if not input_yes_no("Konfirmasi transaksi? (y/n) : "):
        show_info("Transaksi dibatalkan sebelum konfirmasi. Stok tidak berubah.")
        pause()
        return "batal"
    trx = save_transaction(user, customer_name, cart, subtotal, percent, discount_amount, total, paid, change)
    if trx is None:
        pause()
        return "batal"
    show_success("\nTransaksi BERHASIL disimpan.")
    print_receipt(trx)
    pause()
    return "selesai"


def create_transaction(user):
    if not require_role(user, "kasir"):
        return
    products = load_data("products.json")
    clear_terminal()
    print_title("TRANSAKSI BARU")
    customer_name = choose_customer()
    cart = []
    while True:
        clear_terminal()
        print_title("TRANSAKSI BARU")
        print("Kasir     :", user["name"])
        print("Pelanggan :", customer_name)
        print()
        show_cart(cart)
        print()
        print_menu(["1. Tambah produk (kode)", "2. Cari produk", "3. Ubah jumlah barang",
                    "4. Hapus barang", "5. Bayar", "0. Batalkan transaksi"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "4", "5", "0"])
        if choice == "1":
            add_to_cart(cart, products)
        elif choice == "2":
            search_product_for_cashier(products)
        elif choice == "3":
            change_cart_qty(cart, products)
        elif choice == "4":
            remove_from_cart(cart)
        elif choice == "5":
            if len(cart) == 0:
                show_error("Keranjang masih kosong.")
                pause()
            else:
                result = checkout(user, customer_name, cart)
                if result != "kembali":
                    return
        else:
            if len(cart) > 0 and not input_yes_no("Keranjang berisi barang. Yakin batalkan? (y/n) : "):
                continue
            show_info("Transaksi dibatalkan. Stok tidak berubah.")
            pause()
            return
