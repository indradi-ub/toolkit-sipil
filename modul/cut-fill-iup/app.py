"""Cut and Fill Earthwork Volume - web interface.

Calculation logic: calc.py (the students' own program, steps 9-31, unchanged).
"""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from calc import calculate, check

st.set_page_config(page_title="Cut and Fill Volume", page_icon="🚧", layout="wide")

COLUMNS = ["Station", "Z_existing", "Z_design", "Ac", "Af"]
EXAMPLE = pd.read_csv("contoh_data.csv")

st.title("Cut and Fill Earthwork Volume")
st.caption("Average End Area and Prismoidal Formula methods, with automatic cut/fill transition handling.")

with st.sidebar:
    st.header("Input data")
    st.markdown("Columns: **Station** (m), **Z_existing** (m), **Z_design** (m), "
                "**Ac** cut area (m²), **Af** fill area (m²).")
    up = st.file_uploader("Upload CSV", type=["csv"])
    st.download_button("Download example CSV", EXAMPLE.to_csv(index=False).encode(),
                       "cutfill_data.csv", "text/csv", use_container_width=True)

if up is not None:
    try:
        data = pd.read_csv(up)
        data = data.iloc[:, :5]
        data.columns = COLUMNS
    except Exception:
        st.error("Unable to read the file. Use 5 columns: Station, Z_existing, Z_design, Ac, Af.")
        st.stop()
else:
    data = EXAMPLE.copy()

st.subheader("Station data")
st.caption("Edit the table directly, or upload a CSV in the left panel. The example is from Chapter IV of the report.")
data = st.data_editor(data, num_rows="dynamic", use_container_width=True, key="editor")
data = data.dropna()

try:
    S, Zex, Zde, Ac, Af = (data[c].astype(float).tolist() for c in COLUMNS)
except Exception:
    st.error("All cells must be numbers.")
    st.stop()

problems = check(S, Ac, Af)
if problems:
    st.error("Invalid data:\n\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

r = calculate(S, Zex, Zde, Ac, Af)

st.subheader("Results")
c1, c2, c3 = st.columns(3)
c1.metric("Cut volume (AEA)", f"{r['Vc_AEA']:,.2f} m³", f"Prismoidal {r['Vc_Prism']:,.2f}", delta_color="off")
c2.metric("Fill volume (AEA)", f"{r['Vf_AEA']:,.2f} m³", f"Prismoidal {r['Vf_Prism']:,.2f}", delta_color="off")
c3.metric("Net = cut − fill (AEA)", f"{r['net_AEA']:,.2f} m³", f"Prismoidal {r['net_Prism']:,.2f}", delta_color="off")

summary = pd.DataFrame({
    "": ["Total Cut (m³)", "Total Fill (m³)", "Net (m³)"],
    "Average End Area": [r["Vc_AEA"], r["Vf_AEA"], r["net_AEA"]],
    "Prismoidal": [r["Vc_Prism"], r["Vf_Prism"], r["net_Prism"]],
    "Difference": [r["diff_cut"], r["diff_fill"], r["diff_net"]],
}).round(2)

t1, t2, t3 = st.tabs(["Profile", "Tables", "Method"])
with t1:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(S, Zex, marker="o", color="#8B5E34", label="Existing ground")
    ax.plot(S, Zde, marker="s", color="#1E4A86", label="Design")
    for i, lab in enumerate(r["label"]):
        ax.annotate(lab.replace(" (Cut & Fill)", ""), (S[i], Zex[i]), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=8)
    ax.fill_between(S, Zex, Zde, where=[a >= b for a, b in zip(Zex, Zde)], color="#D62828", alpha=0.2,
                    interpolate=True, label="Cut")
    ax.fill_between(S, Zex, Zde, where=[a < b for a, b in zip(Zex, Zde)], color="#2A9D8F", alpha=0.25,
                    interpolate=True, label="Fill")
    ax.set_xlabel("Station (m)")
    ax.set_ylabel("Elevation (m)")
    ax.grid(alpha=0.3)
    ax.legend()
    st.pyplot(fig)
with t2:
    st.markdown("**Station classification**")
    st.dataframe(pd.DataFrame({"Station (m)": S, "Type": r["label"]}), hide_index=True, use_container_width=True)
    st.markdown("**Average End Area per interval**")
    st.dataframe(pd.DataFrame(r["interval_rows"],
                              columns=["From", "To", "Length (m)", "Case", "Cut (m³)", "Fill (m³)"]),
                 hide_index=True, use_container_width=True)
    st.markdown("**Comparison of methods**")
    st.dataframe(summary, hide_index=True, use_container_width=True)
    buf = io.StringIO()
    data.assign(Type=r["label"]).to_csv(buf, index=False)
    buf.write("\n")
    summary.to_csv(buf, index=False)
    st.download_button("Download results (CSV)", buf.getvalue().encode(), "cutfill_results.csv", "text/csv")
with t3:
    st.markdown(
        "- **Average End Area:** V = (A₁ + A₂)/2 × L.\n"
        "- **Transition Case A** (pure cut → pure fill): Lc = Ac₁/(Ac₁ + Af₂)·L, Vc = ½·Ac₁·Lc, Vf = ½·Af₂·(L − Lc). "
        "**Case B** is the reverse (fill → cut). **Case C** uses the normal formula.\n"
        "- **Prismoidal (Simpson 1/3):** V = d/3 (A₁ + 4A₂ + A₃) for every two intervals; "
        "one interval left over uses Average End Area.")

st.divider()
st.caption("Anthony Tobias Manalu & Mikaila Ardinsly Zeinaldo, IUP Group 3. "
           "Algorithm Computer Programming, Civil Engineering, Universitas Brawijaya. "
           "Educational tool; results do not replace checking by a certified engineer.")
