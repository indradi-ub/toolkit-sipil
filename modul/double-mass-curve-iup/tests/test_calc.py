import sys, pathlib, pytest
import pandas as pd
D = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(D))
from calc import run

def test_contoh():
    r = run(pd.read_csv(D / "contoh_data.csv"), 2009, 2010)
    last = r["final_results"].iloc[-1]
    assert last["Regional Average (mm)"] == pytest.approx(114.606, abs=1e-3)

def test_invalid_baseline():
    with pytest.raises(ValueError):
        run(pd.read_csv(D / "contoh_data.csv"), 2010, 2010)
