# BLUSHÉ — Beauty Store Management System

Sistem manajemen penjualan, transaksi, dan inventaris toko kosmetik berbasis terminal (console) dengan Python.
Proyek akhir mata kuliah Algoritma dan Pemrograman Dasar (APD).

## Tujuan program
Mensimulasikan operasional toko kosmetik sederhana: admin mengelola produk, kategori, stok, user, laporan, dan grafik; kasir melayani transaksi pelanggan (keranjang, diskon otomatis, pembayaran, struk).

## Fitur
- Login dengan 2 role (Admin dan Kasir), maksimal 3 kali percobaan. Pembatasan akses dicek di dalam kode (`require_role`), bukan hanya menyembunyikan menu.
- Admin: dashboard, produk (tambah/lihat/cari/urut/ubah/hapus), kategori, stok, data & detail transaksi, pembatalan transaksi, data pelanggan, laporan, grafik Matplotlib, manajemen akun kasir.
- Kasir: dashboard, transaksi baru, lihat/cari produk, riwayat transaksi miliknya sendiri.
- Diskon otomatis (tidak ditumpuk): subtotal > Rp300.000 = 5%, subtotal > Rp500.000 = 10%.
- Struk tampil di terminal dan tersimpan di folder `receipts/`.
- Data tersimpan di file JSON. Data awal: 45 produk, 6 kategori, 22 pelanggan, 42 transaksi simulasi (`is_demo = True`).


## Teknologi
Python 3 (diuji pada 3.12) · file JSON · PrettyTable · Colorama · Matplotlib (tanpa database SQL, GUI, framework, atau API).

## Struktur folder
```
BLUSHE/
├── main.py                 # program utama (menu admin & kasir)
├── modules/
│   ├── auth.py             # login + pembatasan role
│   ├── dashboard.py        # dashboard admin & kasir
│   ├── products.py         # CRUD produk, pencarian, sorting
│   ├── categories.py       # CRUD kategori
│   ├── inventory.py        # manajemen stok
│   ├── cashier.py          # transaksi, keranjang, diskon, pembayaran
│   ├── transactions.py     # data transaksi, pembatalan, struk
│   ├── customers.py        # data pelanggan
│   ├── reports.py          # laporan penjualan
│   ├── charts.py           # grafik Matplotlib
│   └── users.py            # manajemen akun kasir
├── utils/
│   ├── database.py         # baca & simpan JSON
│   ├── helpers.py          # clear_terminal, warna, format rupiah, tabel
│   └── validation.py       # input yang divalidasi
├── data/                   # users, products, categories, transactions, customers (json)
├── receipts/               # struk .txt dibuat otomatis
├── flowchart
├── generate_data.py
├── requirements.txt
├── README.md 

## Cara instalasi dan menjalankan

### MacBook (macOS) / Linux — Terminal atau VS Code Terminal
```bash
cd BLUSHE
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Windows (PowerShell / CMD)
```bat
cd BLUSHE
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
Untuk keluar dari virtual environment: `deactivate`.
Jika `python` tidak dikenali di Mac, gunakan `python3`.

### Membuat ulang data awal (opsional)
```bash
python generate_data.py
```

## Akun demo
| Role  | Username  | Password   |
|-------|-----------|------------|
| Admin | `admin`   | `admin123` |
| Kasir | `kasir01` | `kasir123` |
| Kasir | `kasir02` | `kasir123` |

(Password disimpan polos karena ini proyek praktikum.)

## Catatan tampilan
- Grafik Matplotlib terbuka di jendela baru. **Tutup jendela grafik** untuk kembali ke menu.
- Jika tabel terlihat terpotong, perlebar jendela terminal (disarankan minimal 120 kolom).
