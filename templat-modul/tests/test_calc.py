"""Minimal satu contoh soal dari laporan Bab IV, dengan jawaban hitungan manual."""
import sys, pathlib, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from calc import contoh_luas_persegi_panjang

def test_contoh_soal():
    assert contoh_luas_persegi_panjang(250, 500) == pytest.approx(125000)

def test_masukan_tidak_sah():
    with pytest.raises(ValueError):
        contoh_luas_persegi_panjang(0, 500)
