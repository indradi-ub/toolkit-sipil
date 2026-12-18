import sys, pathlib, pytest
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D))
from calc import analyse, read_parameters

def test_contoh():
    r = analyse(read_parameters((D / "contoh_data.csv").read_text(encoding="utf-8-sig").splitlines()))
    assert r["q"] == pytest.approx(4866) and r["C"] == pytest.approx(4600)
    assert r["DS"] == pytest.approx(1.0578, abs=1e-4)
