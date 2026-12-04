
import json
import os
import random
from datetime import datetime, timedelta

random.seed(2026) 

BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")

# ---------- Akun ----------
users = [
    {"username": "admin", "password": "admin123", "role": "admin", "name": "Admin BLUSHÉ"},
    {"username": "kasir01", "password": "kasir123", "role": "kasir", "name": "Kasir Dina"},
    {"username": "kasir02", "password": "kasir123", "role": "kasir", "name": "Kasir Raka"},
]

# ---------- Kategori ----------
category_names = ["Skincare", "Makeup", "Body Care", "Hair Care", "Fragrance", "Beauty Tools"]
categories = []
for i in range(len(category_names)):
    categories.append({"id": "CAT-" + str(i + 1).zfill(3), "name": category_names[i]})


raw_products = [
    ("Wardah Lightening Day Cream", "Wardah", "Skincare", 28000, 38000, 10),
    ("Wardah Lightening Face Wash", "Wardah", "Skincare", 22000, 30000, 10),
    ("Azarine Hydrasoothe Sunscreen Gel SPF45", "Azarine", "Skincare", 42000, 55000, 10),
    ("Azarine Hydramax-C Sunscreen Serum", "Azarine", "Skincare", 45000, 60000, 10),
    ("Somethinc Niacinamide + Moisture Sabi Beet Serum", "Somethinc", "Skincare", 70000, 98000, 8),
    ("Somethinc Holyshield Sunscreen Gel SPF50+", "Somethinc", "Skincare", 70000, 95000, 8),
    ("Emina Bright Stuff Face Wash", "Emina", "Skincare", 17000, 25000, 10),
    ("Emina Sun Battle SPF30", "Emina", "Skincare", 28000, 38000, 10),
    ("Emina Ms. Pimple Acne Clear Face Wash", "Emina", "Skincare", 18000, 26000, 10),
    ("Purbasari Hyaluronic Acid Moisturizer", "Purbasari", "Skincare", 24000, 33000, 8),
    ("Viva Milk Cleanser", "Viva Cosmetics", "Skincare", 9000, 14000, 10),
    ("Make Over Powerstay Matte Powder Foundation", "Make Over", "Makeup", 105000, 145000, 8),
    ("Make Over Powerstay Demi-Matte Cover Foundation", "Make Over", "Makeup", 125000, 170000, 8),
    ("Make Over Intense Matte Lip Cream", "Make Over", "Makeup", 62000, 85000, 8),
    ("Emina Cheeky Velvet Matte Lip Cream", "Emina", "Makeup", 35000, 48000, 10),
    ("Hanasui Mattedorable Lip Cream", "Hanasui", "Makeup", 20000, 29000, 10),
    ("Hanasui Eyebrow Pencil", "Hanasui", "Makeup", 12000, 19000, 10),
    ("Implora Urban Lip Cream", "Implora", "Makeup", 15000, 23000, 10),
    ("Implora Eyebrow Pencil", "Implora", "Makeup", 10000, 16000, 10),
    ("Viva Queen Compact Powder", "Viva Cosmetics", "Makeup", 14000, 22000, 10),
    ("Purbasari Lipstick Color Matte", "Purbasari", "Makeup", 25000, 35000, 8),
    ("Somethinc Copy Paste Breathable Mood Matte Cushion", "Somethinc", "Makeup", 105000, 145000, 6),
    ("Luxcrime Lip Cream", "Luxcrime", "Makeup", 40000, 55000, 8),
    ("Dear Me Beauty Lip Cream", "Dear Me Beauty", "Makeup", 40000, 55000, 8),
    ("Wardah Lightening Body Lotion", "Wardah", "Body Care", 22000, 32000, 10),
    ("Sariayu Putih Langsat Body Scrub", "Sariayu", "Body Care", 30000, 42000, 8),
    ("Marina UV White Body Lotion", "Marina", "Body Care", 15000, 22000, 10),
    ("Citra Hand & Body Lotion", "Citra", "Body Care", 14000, 21000, 10),
    ("Mustika Ratu Lulur Mandi", "Mustika Ratu", "Body Care", 18000, 27000, 8),
    ("Emina Sweet Delight Body Mist", "Emina", "Body Care", 38000, 52000, 8),
    ("Makarizo Hair Energy Treatment", "Makarizo", "Hair Care", 40000, 55000, 8),
    ("Sunsilk Black Shine Shampoo", "Sunsilk", "Hair Care", 20000, 29000, 10),
    ("Natur Shampoo Aloe Vera", "Natur", "Hair Care", 22000, 32000, 8),
    ("Mustika Ratu Hair Tonic", "Mustika Ratu", "Hair Care", 15000, 23000, 8),
    ("Sariayu Hair Mask", "Sariayu", "Hair Care", 32000, 45000, 6),
    ("Wardah Eau de Parfum", "Wardah", "Fragrance", 58000, 80000, 6),
    ("HMNS Genie Eau de Parfum", "HMNS", "Fragrance", 140000, 195000, 5),
    ("Saff & Co Eau de Parfum", "Saff & Co", "Fragrance", 150000, 210000, 5),
    ("Mykonos Eau de Parfum", "Mykonos", "Fragrance", 75000, 105000, 5),
    ("Emina Eau de Toilette", "Emina", "Fragrance", 40000, 55000, 6),
    ("Spons Makeup Set", "Aksesoris Lokal", "Beauty Tools", 10000, 16000, 10),
    ("Eyelash Curler", "Aksesoris Lokal", "Beauty Tools", 12000, 19000, 8),
    ("Kuas Blush On", "Aksesoris Lokal", "Beauty Tools", 14000, 22000, 8),
    ("Kuas Foundation", "Aksesoris Lokal", "Beauty Tools", 15000, 24000, 8),
    ("Pouch Kosmetik", "Aksesoris Lokal", "Beauty Tools", 18000, 28000, 6),
]

products = []
for i in range(len(raw_products)):
    r = raw_products[i]
    products.append({
        "id": "PRD-" + str(i + 1).zfill(3),
        "name": r[0], "brand": r[1], "category": r[2],
        "cost_price": r[3], "price": r[4],
        "stock": 0, "min_stock": r[5], "sold": 0, "active": True,
    })
products[len(products) - 1]["active"] = False  
initial_stock = {}


customer_names = [
    "Aulia Rahma", "Bunga Citra", "Cindy Maharani", "Dewi Lestari", "Eka Putri",
    "Fitri Handayani", "Gita Permata", "Hana Safira", "Intan Pertiwi", "Jihan Aulia",
    "Kirana Larasati", "Lia Amelia", "Maya Anggraini", "Nadia Putri", "Olivia Rahayu",
    "Putri Ayu", "Qonita Zahra", "Rani Oktaviani", "Salsabila Nur", "Tiara Andini",
    "Umi Kalsum", "Vina Melati",
]
customers = []
for i in range(len(customer_names)):
    customers.append({"id": "CUS-" + str(i + 1).zfill(3), "name": customer_names[i],
                    "total_transactions": 0, "total_spent": 0})


def calculate_discount(subtotal):
    if subtotal > 500000:
        percent = 10
    elif subtotal > 300000:
        percent = 5
    else:
        percent = 0
    discount_amount = subtotal * percent // 100
    return percent, discount_amount, subtotal - discount_amount


now = datetime.now().replace(microsecond=0)
today_start = now.replace(hour=0, minute=0, second=0)
total_trx = 42
moments = []
for i in range(total_trx):
    day_offset = random.randint(0, 27)
    if i >= total_trx - 3:
        day_offset = 0  
    moment = now - timedelta(days=day_offset)
    if day_offset == 0:
        moment = now - timedelta(minutes=random.randint(5, 180))
        if moment < today_start:
            moment = today_start + timedelta(minutes=1)
    else:
        moment = moment.replace(hour=random.randint(9, 20), minute=random.randint(0, 59),
                                second=random.randint(0, 59))
    moments.append(moment)
moments.sort()  
cancelled_numbers = random.sample(range(5, total_trx - 4), 4)
cancel_reasons = ["Pelanggan membatalkan pembelian", "Salah input produk",
                "Produk dikembalikan pelanggan", "Pembayaran tidak jadi"]
cashiers = [users[1], users[2]]
active_products = []
for p in products:
    if p["active"]:
        active_products.append(p)

transactions = []
cancel_count = 0
for i in range(total_trx):
    cashier = random.choice(cashiers)
    customer = random.choice(customers)
    items = []
    chosen = random.sample(active_products, random.randint(1, 5))
    for p in chosen:
        qty = random.randint(1, 3)
        items.append({"product_id": p["id"], "name": p["name"], "brand": p["brand"],
                    "category": p["category"], "price": p["price"], "qty": qty,
                      "subtotal": p["price"] * qty})
    subtotal = 0
    for it in items:
        subtotal += it["subtotal"]
    percent, discount_amount, total = calculate_discount(subtotal)
    if random.random() < 0.3:
        paid = total
    else:
        paid = -(-total // 50000) * 50000  
    trx = {
        "id": "TRX-" + str(i + 1).zfill(4),
        "datetime": moments[i].strftime("%Y-%m-%d %H:%M:%S"),
        "customer_name": customer["name"],
        "cashier_username": cashier["username"],
        "cashier_name": cashier["name"],
        "items": items, "subtotal": subtotal,
        "discount_percent": percent, "discount_amount": discount_amount,
        "total": total, "paid": paid, "change": paid - total,
        "status": "berhasil", "is_demo": True,
        "cancel_reason": "", "cancel_date": "", "cancelled_by": "",
    }
    if i in cancelled_numbers:
        trx["status"] = "dibatalkan"
        trx["cancel_reason"] = cancel_reasons[cancel_count]
        trx["cancel_date"] = (moments[i] + timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S")
        trx["cancelled_by"] = "admin"
        cancel_count += 1
    else:
        for it in items:
            for p in products:
                if p["id"] == it["product_id"]:
                    p["sold"] += it["qty"]
        for c in customers:
            if c["name"] == customer["name"]:
                c["total_transactions"] += 1
                c["total_spent"] += total
    transactions.append(trx)

for p in products:
    initial_stock[p["id"]] = random.randint(40, 90)

sellers = []
for p in products:
    if p["sold"] >= 3:
        sellers.append(p)


def get_sold(product):
    return product["sold"]


sellers.sort(key=get_sold, reverse=True)
for p in sellers[0:2]:
    initial_stock[p["id"]] = p["sold"]           
for p in sellers[2:5]:
    initial_stock[p["id"]] = p["sold"] + 2        
    p["stock"] = initial_stock[p["id"]] - p["sold"]


if __name__ == "__main__":
    if os.path.exists(os.path.join(DATA_FOLDER, "users.json")):
        answer = input("Data lama akan DITIMPA. Ketik YA untuk melanjutkan: ")
        if answer.strip().upper() != "YA":
            print("Dibatalkan.")
            raise SystemExit
    os.makedirs(DATA_FOLDER, exist_ok=True)
    files = {"users.json": users, "categories.json": categories, "products.json": products,
            "customers.json": customers, "transactions.json": transactions}
    for name in files:
        with open(os.path.join(DATA_FOLDER, name), "w", encoding="utf-8") as f:
            json.dump(files[name], f, indent=2, ensure_ascii=False)
    print("Data awal berhasil dibuat di folder data/ (semua transaksi bertanda is_demo = True).")
    print("Produk:", len(products), "| Pelanggan:", len(customers), "| Transaksi:", len(transactions))
