"""Data tetap program: daftar model, konvensi tanda, contoh isian, dan gambar model."""
import calc

MODEL = {
    1: {
        "nama": "Warren Truss",
        "node": calc.NODE_1,
        "dimensi": [("L", "Panjang satu bentang (A–D dan D–B); total 2L"),
                    ("H", "Tinggi struktur rangka batang")],
    },
    2: {
        "nama": "Struktur Rangka Batang dengan Puncak di Bagian Tengah",
        "node": calc.NODE_2,
        "dimensi": [("L", "Jarak dua titik simpul bawah berurutan; total 6L"),
                    ("H1", "Tinggi titik H dan L dari garis tumpuan"),
                    ("H2", "Selisih tinggi dua simpul atas berurutan")],
    },
    3: {
        "nama": "Struktur Rangka Batang Segitiga Siku-Siku",
        "node": calc.NODE_3,
        "dimensi": [("L1", "Jarak titik A ke D (sama dengan C ke E)"),
                    ("L2", "Jarak titik D ke F"),
                    ("H1", "Jarak titik A ke C"),
                    ("H2", "Jarak titik C ke B")],
    },
}

KONVENSI = [
    "Beban vertikal (Pv) bernilai positif jika arahnya ke bawah.",
    "Beban horizontal (Ph) bernilai positif jika arahnya ke kiri.",
    "Reaksi vertikal (VA, VB) bernilai positif jika arahnya ke atas.",
    "Reaksi horizontal (HA, HB) bernilai positif jika arahnya ke kanan.",
    "Gaya batang bernilai positif jika Tarik dan negatif jika Tekan.",
    "Seluruh beban bekerja pada titik simpul dan struktur merupakan struktur statis tertentu.",
]

# Gambar dari dokumen ALPRO: pilihan menu dan tampilan model pada tiap subprogram
GAMBAR_MENU = {1: "assets/model_1.jpg", 2: "assets/model_2.jpg", 3: "assets/model_3.jpg"}
GAMBAR_MODEL = {1: "assets/model_4.jpg", 2: "assets/model_5.jpg", 3: "assets/model_6.jpg"}

# Contoh isian untuk tombol "Isi contoh" (kunci: dim_<nama>, pv_<titik>, ph_<titik>)
CONTOH = {
    1: {"dim_L": "4", "dim_H": "3", "pv_C": "10", "pv_D": "20", "pv_E": "10", "ph_F": "5"},
    2: {"dim_L": "2", "dim_H1": "2", "dim_H2": "1", "pv_H": "10", "pv_I": "10",
        "pv_J": "20", "pv_K": "10", "pv_L": "10", "ph_H": "4"},
    3: {"dim_L1": "3", "dim_L2": "3", "dim_H1": "3", "dim_H2": "3",
        "pv_D": "10", "pv_F": "20", "ph_E": "5", "ph_C": "2"},
}


def kunci_isian(model: int) -> list:
    """Semua kunci isian untuk satu model (dimensi, Pv, Ph)."""
    info = MODEL[model]
    kunci = [f"dim_{kode}" for kode, _ in info["dimensi"]]
    for n in info["node"]:
        kunci += [f"pv_{n}", f"ph_{n}"]
    return kunci
