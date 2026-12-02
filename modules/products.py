
from utils.database import load_data, save_data
from utils.helpers import (clear_terminal, pause, print_title, print_menu, make_table,
format_rupiah, show_success, show_error, show_info, get_next_id)
from utils.validation import (input_text, input_int, input_choice, input_yes_no,
input_optional_text, input_optional_int)
from modules.auth import require_role

SORT_OPTIONS = (
    ("1", "Nama A-Z", "name", False),
    ("2", "Harga termurah", "price", False),
    ("3", "Harga termahal", "price", True),
    ("4", "Stok terbanyak", "stock", True),
    ("5", "Stok paling sedikit", "stock", False),
    ("6", "Produk terlaris", "sold", True),
)


def get_stock_status(product):
    if product["stock"] == 0:
        return "Habis"
    elif product["stock"] <= product["min_stock"]:
        return "Menipis"
    else:
        return "Aman"


def find_product_by_id(products, code):
    for product in products:
        if product["id"].lower() == code.strip().lower():
            return product
    return None


def search_product(products, keyword):
    keyword = keyword.strip().lower()
    results = []
    for product in products:
        if (keyword in product["id"].lower() or keyword in product["name"].lower()
                or keyword in product["brand"].lower() or keyword in product["category"].lower()):
            results.append(product)
    return results


def get_sort_value(product, key_name):
    if key_name == "name":
        return product["name"].lower()
    return product[key_name]


def selection_sort(items, key_name, descending=False):
    data = items.copy()  
    n = len(data)
    for i in range(n - 1):
        chosen = i
        for j in range(i + 1, n):
            value_j = get_sort_value(data[j], key_name)
            value_chosen = get_sort_value(data[chosen], key_name)
            if descending:
                if value_j > value_chosen:
                    chosen = j
            else:
                if value_j < value_chosen:
                    chosen = j
        temp = data[i]
        data[i] = data[chosen]
        data[chosen] = temp
    return data


def display_products(products):
    if len(products) == 0:
        show_info("Tidak ada produk yang ditampilkan.")
        return
    table = make_table(["ID", "Nama Produk", "Brand", "Kategori", "Harga Jual", "Stok", "Terjual", "Status"])
    for p in products:
        status = "Aktif" if p["active"] else "Nonaktif"
        table.add_row([p["id"], p["name"], p["brand"], p["category"],
        format_rupiah(p["price"]), p["stock"], p["sold"], status])
    print(table)
    print("Jumlah produk:", len(products))


def show_product_detail(product, show_cost):
    print("ID produk      :", product["id"])
    print("Nama           :", product["name"])
    print("Brand          :", product["brand"])
    print("Kategori       :", product["category"])
    if show_cost:
        print("Harga modal    :", format_rupiah(product["cost_price"]))
    print("Harga jual     :", format_rupiah(product["price"]))
    print("Stok           :", product["stock"], "(" + get_stock_status(product) + ")")
    print("Batas minimum  :", product["min_stock"])
    print("Jumlah terjual :", product["sold"])
    print("Status         :", "Aktif" if product["active"] else "Nonaktif")


def products_for_user(user, products):
    if user["role"] == "admin":
        return products
    shown = []
    for p in products:
        if p["active"]:
            shown.append(p)
    return shown


def ask_detail(user, products):
    code = input("Ketik kode produk untuk melihat detail (Enter = kembali) : ").strip()
    if code == "":
        return
    product = find_product_by_id(products, code)
    if product is None or (user["role"] == "kasir" and not product["active"]):
        show_error("Produk tidak ditemukan.")
    else:
        print()
        show_product_detail(product, user["role"] == "admin")
    pause()


def view_products(user):
    products = products_for_user(user, load_data("products.json"))
    clear_terminal()
    print_title("DAFTAR PRODUK")
    display_products(products)
    ask_detail(user, products)


def search_products_menu(user):
    products = products_for_user(user, load_data("products.json"))
    clear_terminal()
    print_title("CARI PRODUK")
    keyword = input_text("Kata kunci (kode/nama/brand/kategori) : ")
    results = search_product(products, keyword)
    if len(results) == 0:
        show_error("Produk tidak ditemukan.")
        pause()
        return
    display_products(results)
    ask_detail(user, results)


def sort_products_menu():
    products = load_data("products.json")
    clear_terminal()
    print_title("URUTKAN PRODUK")
    for option in SORT_OPTIONS:
        print("  " + option[0] + ". " + option[1])
    choice = input_choice("Pilih urutan : ", ["1", "2", "3", "4", "5", "6"])
    for option in SORT_OPTIONS:
        if option[0] == choice:
            result = selection_sort(products, option[2], option[3])
            print("\nUrutan:", option[1], "(algoritma Selection Sort)")
            display_products(result)
    pause()


def choose_category_name(categories):
    for i in range(len(categories)):
        print("  " + str(i + 1) + ". " + categories[i]["name"])
    number = input_int("Pilih nomor kategori : ", 1, len(categories))
    return categories[number - 1]["name"]


def add_product():
    products = load_data("products.json")
    categories = load_data("categories.json")
    clear_terminal()
    print_title("TAMBAH PRODUK")
    if len(categories) == 0:
        show_error("Belum ada kategori. Tambahkan kategori dulu.")
        pause()
        return
    name = input_text("Nama produk : ")
    for p in products:
        if p["name"].lower() == name.lower():
            show_error("Produk dengan nama itu sudah ada (" + p["id"] + ").")
            pause()
            return
    brand = input_text("Brand : ")
    category = choose_category_name(categories)
    cost_price = input_int("Harga modal (Rp) : ", 0)
    price = input_int("Harga jual (Rp)  : ", 1)
    if price < cost_price:
        show_info("Peringatan: harga jual lebih kecil dari harga modal.")
        if not input_yes_no("Tetap lanjutkan? (y/n) : "):
            return
    stock = input_int("Stok awal : ", 0)
    min_stock = input_int("Batas minimum stok : ", 0)
    new_product = {
        "id": get_next_id("PRD", products, 3),
        "name": name, "brand": brand, "category": category,
        "cost_price": cost_price, "price": price,
        "stock": stock, "min_stock": min_stock, "sold": 0, "active": True,
    }
    products.append(new_product)
    save_data("products.json", products)
    show_success("Produk berhasil ditambahkan dengan ID " + new_product["id"])
    pause()


def update_product():
    products = load_data("products.json")
    categories = load_data("categories.json")
    clear_terminal()
    print_title("UBAH PRODUK")
    code = input_text("Kode produk yang diubah : ")
    product = find_product_by_id(products, code)
    if product is None:
        show_error("Produk tidak ditemukan.")
        pause()
        return
    print()
    show_product_detail(product, True)
    print("\nTekan Enter jika tidak ingin mengubah bagian tersebut.")
    product["name"] = input_optional_text("Nama baru : ", product["name"])
    product["brand"] = input_optional_text("Brand baru : ", product["brand"])
    # kategori
    for i in range(len(categories)):
        print("  " + str(i + 1) + ". " + categories[i]["name"])
    while True:
        text = input("Nomor kategori baru (Enter = tidak diubah) : ").strip()
        if text == "":
            break
        try:
            number = int(text)
        except ValueError:
            show_error("Harus berupa angka.")
            continue
        if 1 <= number <= len(categories):
            product["category"] = categories[number - 1]["name"]
            break
        show_error("Nomor kategori tidak ada.")
    product["cost_price"] = input_optional_int("Harga modal baru : ", product["cost_price"], 0)
    product["price"] = input_optional_int("Harga jual baru : ", product["price"], 1)
    product["min_stock"] = input_optional_int("Batas minimum baru : ", product["min_stock"], 0)
    while True:
        status = input("Status (aktif/nonaktif, Enter = tidak diubah) : ").strip().lower()
        if status == "":
            break
        elif status == "aktif":
            product["active"] = True
            break
        elif status == "nonaktif":
            product["active"] = False
            break
        show_error("Ketik aktif atau nonaktif.")
    save_data("products.json", products)
    show_success("Produk berhasil diubah. (Riwayat transaksi lama tidak berubah.)")
    pause()


def delete_product():
    products = load_data("products.json")
    transactions = load_data("transactions.json")
    clear_terminal()
    print_title("HAPUS PRODUK")
    code = input_text("Kode produk yang dihapus : ")
    product = find_product_by_id(products, code)
    if product is None:
        show_error("Produk tidak ditemukan.")
        pause()
        return
    show_product_detail(product, True)
    used = False
    for trx in transactions:
        for item in trx["items"]:
            if item["product_id"] == product["id"]:
                used = True
    if used:
        show_info("\nProduk ini sudah pernah dipakai di transaksi, jadi TIDAK boleh dihapus.")
        if product["active"] and input_yes_no("Ubah menjadi nonaktif saja? (y/n) : "):
            product["active"] = False
            save_data("products.json", products)
            show_success("Produk diubah menjadi nonaktif.")
    else:
        if input_yes_no("\nYakin hapus produk ini? (y/n) : "):
            products.remove(product)
            save_data("products.json", products)
            show_success("Produk berhasil dihapus.")
        else:
            show_info("Penghapusan dibatalkan.")
    pause()


def product_menu(user):
    if not require_role(user, "admin"):
        return
    while True:
        clear_terminal()
        print_title("MANAJEMEN PRODUK")
        print_menu(["1. Lihat semua produk", "2. Cari produk", "3. Urutkan produk",
                    "4. Tambah produk", "5. Ubah produk", "6. Hapus produk", "0. Kembali"])
        choice = input_choice("Pilih menu : ", ["1", "2", "3", "4", "5", "6", "0"])
        if choice == "1":
            view_products(user)
        elif choice == "2":
            search_products_menu(user)
        elif choice == "3":
            sort_products_menu()
        elif choice == "4":
            add_product()
        elif choice == "5":
            update_product()
        elif choice == "6":
            delete_product()
        else:
            return
