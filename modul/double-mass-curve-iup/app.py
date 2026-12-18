"""Rainfall Data Correction, Double Mass Curve - web interface.

Calculation logic: calc.py (the students' own Colab program, unchanged).
"""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from calc import run

st.set_page_config(page_title="Double Mass Curve Correction", page_icon="🌧️", layout="wide")

EXAMPLE = pd.read_csv("contoh_data.csv")

st.title("Rainfall Data Correction: Double Mass Curve")
st.caption("Checks the consistency of each rain gauge against the mean of the other stations and corrects "
           "the data to the slope of a baseline period. Stations are processed one after another, so later "
           "stations use the corrected references.")

with st.sidebar:
    st.header("Input data")
    st.markdown("CSV: first column **Year**, then one column per station (annual rainfall, mm).")
    up = st.file_uploader("Upload CSV", type=["csv"])
    st.download_button("Download example CSV", EXAMPLE.to_csv(index=False).encode(), "rainfalldata.csv",
                       "text/csv", use_container_width=True)

if up is not None:
    try:
        data = pd.read_csv(up)
    except Exception:
        st.error("Unable to read the file.")
        st.stop()
else:
    data = EXAMPLE.copy()

st.subheader("Rainfall data")
data = st.data_editor(data, num_rows="dynamic", use_container_width=True, key="editor")
data = data.dropna(how="all")

years_available = pd.to_numeric(data.iloc[:, 0], errors="coerce").dropna().astype(int).tolist()
if len(years_available) < 3:
    st.error("At least 3 years of data are needed.")
    st.stop()

with st.sidebar:
    st.subheader("Baseline period")
    BY1 = st.selectbox("Baseline start year, BY1", years_available, index=0, key="by1")
    BY2 = st.selectbox("Baseline end year, BY2", years_available, index=1, key="by2")

try:
    r = run(data, BY1, BY2)
except ValueError as e:
    st.error(f"{e}. Please fix the input data.")
    st.stop()

stations = r["station_columns"]
years = list(r["years"])

st.subheader("Results")
m_cols = st.columns(len(stations))
for col, s in zip(m_cols, stations):
    m = r["metrics"][s]
    col.metric(s, f"R² = {m['R2']:.4f}", f"slope {m['m']:.3f}", delta_color="off")

t1, t2, t3 = st.tabs(["Double mass curves", "Tables", "Method"])
with t1:
    pick = st.selectbox("Station", stations)
    m = r["metrics"][pick]
    fig, ax = plt.subplots(figsize=(9, 5))
    x = r["cum_ref"][pick]
    ax.plot(x, r["cum_before"][pick], marker="o", linestyle="--", color="#D62828", label="Before correction")
    ax.plot(x, r["cum_after"][pick], marker="s", color="#2A9D8F", label="After correction")
    for i, yr in enumerate(years):
        ax.annotate(str(yr), (x[i], r["cum_before"][pick][i]), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8, color="#9b2226")
    ax.plot([], [], " ", label=f"y = {m['m']:.3f}x + ({m['c']:.3f})\nMAE = {m['MAE']:.3f}\nR² = {m['R2']:.4f}")
    ax.set_xlabel("Cumulative mean reference rainfall (mm)")
    ax.set_ylabel("Cumulative target rainfall (mm)")
    ax.set_title(f"Double Mass Curve - {pick}")
    ax.grid(alpha=0.4, linestyle="--")
    ax.legend(loc="upper left")
    st.pyplot(fig)
    st.dataframe(r["station_tables"][pick], hide_index=True, use_container_width=True)
with t2:
    st.markdown("**Corrected rainfall with regional average (mm)**")
    st.dataframe(r["final_results"].round(3), hide_index=True, use_container_width=True)
    st.markdown("**Correction factors**")
    st.dataframe(r["correction_factors"].round(3), hide_index=True, use_container_width=True)
    st.markdown("**Original rainfall (mm)**")
    st.dataframe(r["before_table"].round(3), hide_index=True, use_container_width=True)
    buf = io.StringIO()
    r["final_results"].round(3).to_csv(buf, index=False)
    st.download_button("Download corrected data (CSV)", buf.getvalue().encode(), "Corrected_Rainfall_Data.csv",
                       "text/csv")
with t3:
    st.markdown(
        "1. Missing values are filled with the mean of the other stations in the same year.\n"
        "2. For each target station: X = cumulative mean of the other stations, Y = cumulative target rainfall.\n"
        "3. Baseline slope S = ΔY/ΔX between BY1 and BY2; yearly slope s = target / mean reference.\n"
        "4. Correction factor CF = S / s (CF of the first year = 1); corrected rainfall = target × CF.\n"
        "5. The corrected station replaces the original before the next station is processed.")

st.divider()
st.caption("Joseph Evanto & Valena Moreira Pinto, IUP Group 4. "
           "Algorithm Computer Programming, Civil Engineering, Universitas Brawijaya. "
           "Educational tool; results do not replace checking by a certified engineer.")
