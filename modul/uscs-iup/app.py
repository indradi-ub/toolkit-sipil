"""USCS Soil Classification - web interface.

Calculation logic: calc.py (the students' own program, unchanged).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

from calc import classify

st.set_page_config(page_title="USCS Soil Classification", page_icon="🪨", layout="wide")

EXAMPLE = {"F": 8.0, "P4": 98.0, "LL": 28.0, "PL": 19.0, "D10": 0.11, "D30": 0.25, "D60": 0.60}
for k, v in EXAMPLE.items():
    st.session_state.setdefault(k, v)


def load_example():
    for k, v in EXAMPLE.items():
        st.session_state[k] = v


st.title("USCS Soil Classification")
st.caption("Determines the USCS group symbol and group name (ASTM D2487) from laboratory data.")

with st.sidebar:
    st.header("Input data")
    st.button("Load example (Chapter IV)", on_click=load_example, use_container_width=True)
    F = st.number_input("% passing No. 200 sieve, F", 0.0, 100.0, step=1.0, key="F")
    P4 = st.number_input("% passing No. 4 sieve, P4", 0.0, 100.0, step=1.0, key="P4")
    LL = st.number_input("Liquid Limit, LL (%)", 0.0, 300.0, step=1.0, key="LL")
    PL = st.number_input("Plastic Limit, PL (%)", 0.0, 300.0, step=1.0, key="PL")
    st.caption("Grain sizes from the gradation curve (needed for coarse-grained soil, F < 50%).")
    D10 = st.number_input("D10 (mm)", 0.0, 100.0, step=0.01, format="%.3f", key="D10")
    D30 = st.number_input("D30 (mm)", 0.0, 100.0, step=0.01, format="%.3f", key="D30")
    D60 = st.number_input("D60 (mm)", 0.0, 100.0, step=0.01, format="%.3f", key="D60")

problems = []
if P4 < F:
    problems.append("P4 must be equal to or greater than F (P4 is between F and 100).")
if PL > LL:
    problems.append("PL cannot be greater than LL.")
if F < 50 and (D10 <= 0 or D60 <= 0):
    problems.append("For coarse-grained soil (F < 50%), D10 and D60 must be greater than 0.")
if F < 50 and D10 > 0 and not (D10 <= D30 <= D60):
    problems.append("Grain sizes must satisfy D10 ≤ D30 ≤ D60.")
if problems:
    st.error("Please correct the input data:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

PI, symbol, name = classify(F, P4, LL, PL, D10, D30, D60)

if symbol == "ERROR":
    st.error(name)
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Group symbol", symbol)
c2.metric("Group name", name)
c3.metric("Plasticity Index, PI", f"{PI:.2f}")

left, right = st.columns(2)
with left:
    st.subheader("Working")
    rows = [("PI = LL − PL", f"{PI:.2f}"),
            ("A-line: 0.73(LL − 20)", f"{0.73 * (LL - 20):.2f}"),
            ("U-line: 0.9(LL − 8)", f"{0.9 * (LL - 8):.2f}")]
    if F < 50:
        rows += [("Gravel = 100 − P4 (%)", f"{100 - P4:.2f}"),
                 ("Sand = P4 − F (%)", f"{P4 - F:.2f}"),
                 ("Cu = D60 / D10", f"{D60 / D10:.2f}"),
                 ("Cc = D30² / (D60·D10)", f"{D30 ** 2 / (D60 * D10):.2f}")]
    st.table({"Quantity": [r[0] for r in rows], "Value": [r[1] for r in rows]})
    st.markdown(
        "- **F ≥ 50%** → fine-grained (ML, CL, CL-ML, MH, CH) from the plasticity chart.\n"
        "- **F < 50%** → coarse-grained: gravel (G) or sand (S); well-graded (W) if Cu ≥ 4 (G) / Cu ≥ 6 (S) "
        "and 1 ≤ Cc ≤ 3; fines F < 5% clean, 5–12% dual symbol, > 12% silty/clayey.")
with right:
    st.subheader("Plasticity chart")
    fig, ax = plt.subplots(figsize=(6, 4.5))
    xmax = max(100, LL + 10)
    xs = [x / 2 for x in range(0, int(xmax * 2) + 1)]
    ax.plot(xs, [max(0.73 * (x - 20), 0) for x in xs], color="#1E4A86", label="A-line")
    ax.plot(xs, [max(0.9 * (x - 8), 0) for x in xs], color="#999", linestyle="--", label="U-line")
    ax.axvline(50, color="#B7791F", linestyle=":", label="LL = 50")
    ax.scatter([LL], [PI], color="#D62828", s=80, zorder=5, label=f"Sample ({symbol})")
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, max(60, PI + 10))
    ax.set_xlabel("Liquid Limit, LL (%)")
    ax.set_ylabel("Plasticity Index, PI (%)")
    ax.grid(alpha=0.3)
    ax.legend()
    st.pyplot(fig)

st.divider()
st.caption("Kaisan Nouval Ali & Fawwaz Syamil Imtiyaz, IUP Group 2. "
           "Algorithm Computer Programming, Civil Engineering, Universitas Brawijaya. "
           "Educational tool; results do not replace checking by a certified engineer.")
