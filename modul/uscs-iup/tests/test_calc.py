import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from calc import classify

def test_contoh_bab_iv():   # report Chapter IV -> SP-SC
    PI, sym, name = classify(8, 98, 28, 19, 0.11, 0.25, 0.60)
    assert (PI, sym) == (9, "SP-SC")

def test_fat_clay():
    assert classify(70, 95, 60, 25, 0, 0, 0)[1] == "CH"
