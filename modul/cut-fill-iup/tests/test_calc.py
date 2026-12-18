import sys, pathlib, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from calc import calculate

def test_contoh_bab_iv():   # report Chapter IV: AEA 490 / 260, Prismoidal 500 / 346.67
    r = calculate([0, 20, 40, 60, 80], [102.5, 101.5, 100, 98.5, 103], [100] * 5,
                  [12, 10, 4, 0, 15], [0, 0, 6, 10, 0])
    assert r["Vc_AEA"] == pytest.approx(490) and r["Vf_AEA"] == pytest.approx(260)
    assert r["Vc_Prism"] == pytest.approx(500) and r["Vf_Prism"] == pytest.approx(346.67, abs=0.01)
