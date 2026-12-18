import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from calc import classify, validate

def test_contoh_bab_iv():   # report Chapter IV: F = 55, LL = 20, PI = 5 -> A-4
    assert classify(90, 80, 55, 20, 5, False)[2:5:2] == ("A-4", 0)

def test_group_index_worked_example():   # report: F = 58, LL = 45, PI = 18 -> GI = 8
    assert classify(95, 80, 58, 45, 18, False)[4] == 8

def test_validation():
    assert validate(90, 95, 80, 70, 60, 30, 10)   # N10 > N4
