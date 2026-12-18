"""TAMPILAN SAJA. Semua hitungan dipanggil dari calc.py."""
import streamlit as st
from calc import contoh_luas_persegi_panjang

st.set_page_config(page_title="Judul Modul", layout="wide")
st.title("Judul Modul")
st.caption("Acuan: … · Penyusun: … · Alprokom Teknik Sipil UB")

b = st.number_input("b: lebar (mm)", min_value=0.0, value=250.0)
h = st.number_input("h: tinggi (mm)", min_value=0.0, value=500.0)
try:
    st.metric("Luas penampang", f"{contoh_luas_persegi_panjang(b, h):,.0f} mm²")
except ValueError as e:
    st.error(str(e))

st.info("Alat bantu pendidikan. Hasil bukan pengganti pemeriksaan oleh perencana bersertifikat.")
