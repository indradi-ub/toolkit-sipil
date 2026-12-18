"""LOGIKA PERHITUNGAN SAJA (tanpa Streamlit, tanpa input()).

Aturan:
- Setiap langkah hitung = satu fungsi yang menerima angka dan mengembalikan angka/dict.
- Tulis acuan (SNI/buku) dan satuan di docstring.
- Validasi masukan di sini juga; lempar ValueError dengan pesan yang jelas.
"""

def contoh_luas_persegi_panjang(b_mm: float, h_mm: float) -> float:
    """Luas penampang persegi panjang (mm²). Acuan: geometri dasar."""
    if b_mm <= 0 or h_mm <= 0:
        raise ValueError("b dan h harus lebih besar dari nol")
    return b_mm * h_mm
