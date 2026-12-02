# =====================================================
# database.py - Membaca dan menyimpan file JSON
# =====================================================
import json
import os
from utils.helpers import show_error

# Lokasi folder proyek dihitung dari lokasi file ini,
# jadi program bisa dijalankan dari folder mana saja.
BASE_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")
RECEIPT_FOLDER = os.path.join(BASE_FOLDER, "receipts")

FILE_NAMES = ["users.json", "products.json", "categories.json",
              "transactions.json", "customers.json"]


def load_data(filename):
    """Membaca file JSON dan mengembalikan list. Jika error, kembalikan list kosong."""
    path = os.path.join(DATA_FOLDER, filename)
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("isi file bukan list")
        return data
    except FileNotFoundError:
        show_error("File " + filename + " tidak ditemukan. Jalankan: python generate_data.py")
        return []
    except (json.JSONDecodeError, ValueError):
        show_error("File " + filename + " kosong atau rusak. Salinannya disimpan sebagai " + filename + ".rusak")
        try:
            os.replace(path, path + ".rusak")  # simpan file rusak agar tidak hilang
        except OSError:
            pass
        return []


def save_data(filename, data):
    """Menyimpan list ke file JSON."""
    path = os.path.join(DATA_FOLDER, filename)
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        return True
    except OSError:
        show_error("Gagal menyimpan file " + filename + ".")
        return False


def check_data_files():
    """Dicek saat program mulai. Mengembalikan daftar file yang bermasalah."""
    bad_files = []
    for filename in FILE_NAMES:
        path = os.path.join(DATA_FOLDER, filename)
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                bad_files.append(filename)
        except (FileNotFoundError, json.JSONDecodeError):
            bad_files.append(filename)
    return bad_files
