"""Uji contoh soal: jalankan dengan  pytest  dari folder modul ini."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")

def test_contoh_soal_bab_iv():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    metrik = {m.label: m.value for m in at.metric}
    assert metrik["Jarak bersih tulangan, s"] == "28,67 mm"
    assert metrik["Dagg hitung"] == "21,50 mm"
    assert metrik["Dagg terpilih (ayakan SNI)"] == "19 mm"
    assert metrik["Verifikasi s ≥ s_min"] == "Memenuhi"
