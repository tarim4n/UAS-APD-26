# =====================================================
# validation.py - Fungsi input yang sudah divalidasi
# Semua fungsi akan mengulang pertanyaan sampai input benar.
# =====================================================
from utils.helpers import show_error


def input_text(prompt):
    """Input teks, tidak boleh kosong."""
    while True:
        value = input(prompt).strip()
        if value == "":
            show_error("Input tidak boleh kosong.")
        else:
            return value


def input_int(prompt, min_value=0, max_value=None):
    """Input angka bulat. Huruf akan ditolak (try-except)."""
    while True:
        text = input(prompt).strip()
        try:
            number = int(text)
        except ValueError:
            show_error("Input harus berupa angka bulat (tanpa titik/koma/huruf).")
            continue
        if number < min_value:
            show_error("Nilai minimal adalah " + str(min_value) + ".")
        elif max_value is not None and number > max_value:
            show_error("Nilai maksimal adalah " + str(max_value) + ".")
        else:
            return number


def input_choice(prompt, valid_choices):
    """Input pilihan menu. Hanya menerima pilihan yang ada di list."""
    while True:
        value = input(prompt).strip()
        if value in valid_choices:
            return value
        show_error("Pilihan tidak valid. Pilih salah satu dari: " + ", ".join(valid_choices))


def input_yes_no(prompt):
    """Mengembalikan True jika jawaban y, False jika n."""
    while True:
        value = input(prompt).strip().lower()
        if value == "y":
            return True
        elif value == "n":
            return False
        show_error("Jawab dengan y atau n.")


def input_optional_text(prompt, old_value):
    """Untuk menu ubah data: jika hanya menekan Enter, nilai lama dipertahankan."""
    value = input(prompt).strip()
    if value == "":
        return old_value
    return value


def input_optional_int(prompt, old_value, min_value=0):
    """Sama seperti di atas, tetapi untuk angka."""
    while True:
        text = input(prompt).strip()
        if text == "":
            return old_value
        try:
            number = int(text)
        except ValueError:
            show_error("Input harus berupa angka bulat.")
            continue
        if number < min_value:
            show_error("Nilai minimal adalah " + str(min_value) + ".")
        else:
            return number
