"""Freeway Segment Degree of Saturation (PKJI 2023) - web interface.

Calculation logic: calc.py (the students' own program, steps 8-14, unchanged).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

from calc import PARAMETER_UNITS, analyse, read_parameters

st.set_page_config(page_title="Freeway Degree of Saturation", page_icon="🛣️", layout="wide")

LABELS = {
    "n": "Number of lanes per direction, n",
    "c0": "Base capacity per lane, C0",
    "fcle": "Effective lane width adjustment factor, FC_LE",
    "mp": "Passenger cars, MP",
    "ks": "Medium vehicles, KS",
    "bb": "Large buses, BB",
    "tb": "Large trucks, TB",
    "emp_mp": "PCE passenger car, emp MP",
    "emp_ks": "PCE medium vehicle, emp KS",
    "emp_bb": "PCE large bus, emp BB",
    "emp_tb": "PCE large truck, emp TB",
}
EXAMPLE = read_parameters(open("contoh_data.csv", encoding="utf-8-sig").readlines())
for k, v in EXAMPLE.items():
    st.session_state.setdefault(k, float(v))

st.title("Freeway Segment Degree of Saturation")
st.caption("Traffic flow q, capacity C and degree of saturation DS = q / C for a freeway segment, "
           "evaluated against DS ≤ 0.85 (PKJI 2023).")

with st.sidebar:
    st.header("Input data")
    up = st.file_uploader("Upload CSV (parameter,value)", type=["csv"])
    if up is not None:
        lines = up.getvalue().decode("utf-8-sig").splitlines()
        loaded = read_parameters(lines)
        if st.button("Use values from this file", use_container_width=True):
            for k, v in loaded.items():
                if k in LABELS:
                    st.session_state[k] = float(v)
            st.rerun()
    st.download_button("Download example CSV", open("contoh_data.csv", "rb").read(), "data_freeway.csv",
                       "text/csv", use_container_width=True)
    st.subheader("Road and capacity")
    for k in ("n", "c0", "fcle"):
        st.number_input(f"{LABELS[k]} ({PARAMETER_UNITS[k]})", min_value=0.0, key=k)
    st.subheader("Traffic volume (veh/hr)")
    for k in ("mp", "ks", "bb", "tb"):
        st.number_input(LABELS[k], min_value=0.0, step=10.0, key=k)
    st.subheader("Passenger car equivalents")
    for k in ("emp_mp", "emp_ks", "emp_bb", "emp_tb"):
        st.number_input(LABELS[k], min_value=0.0, step=0.1, key=k)

params = {k: st.session_state[k] for k in LABELS}
if params["n"] <= 0 or params["c0"] <= 0 or params["fcle"] <= 0:
    st.error("n, C0 and FC_LE must be greater than 0 so that the capacity is not zero.")
    st.stop()

r = analyse(params)
ok = r["DS"] <= r["limit"]

c1, c2, c3 = st.columns(3)
c1.metric("Traffic flow, q", f"{r['q']:,.1f} PCU/hr")
c2.metric("Capacity, C", f"{r['C']:,.1f} PCU/hr")
c3.metric("Degree of saturation, DS", f"{r['DS']:.3f}")
(st.success if ok else st.error)(r["status"])

left, right = st.columns([3, 2])
with left:
    st.subheader("Working")
    st.markdown(
        f"- q = MP·empMP + KS·empKS + BB·empBB + TB·empTB = "
        f"{params['mp']:g}·{params['emp_mp']:g} + {params['ks']:g}·{params['emp_ks']:g} + "
        f"{params['bb']:g}·{params['emp_bb']:g} + {params['tb']:g}·{params['emp_tb']:g} = **{r['q']:,.1f} PCU/hr**\n"
        f"- C = n · C0 · FC_LE = {params['n']:g} · {params['c0']:g} · {params['fcle']:g} = **{r['C']:,.1f} PCU/hr**\n"
        f"- DS = q / C = **{r['DS']:.3f}** (limit 0.85)")
with right:
    fig, ax = plt.subplots(figsize=(5, 1.8))
    ax.barh([0], [min(r["DS"], 1.5)], color="#2A9D8F" if ok else "#D62828", height=0.5)
    ax.axvline(0.85, color="#13233A", linestyle="--")
    ax.text(0.85, 0.42, " limit 0.85", va="center", fontsize=9)
    ax.set_xlim(0, 1.5)
    ax.set_yticks([])
    ax.set_xlabel("DS")
    st.pyplot(fig)

st.divider()
st.caption("Irfan Haqiqi Zen & Muhammad Ariq Alhafizi, IUP Group 5. "
           "Algorithm Computer Programming, Civil Engineering, Universitas Brawijaya. "
           "Educational tool; results do not replace checking by a certified engineer.")
