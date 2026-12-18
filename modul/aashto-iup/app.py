"""AASHTO Soil Classification - web interface.

Calculation logic: calc.py (the students' own functions, unchanged).
This file only replaces the console input()/print() with a web form.
"""
import streamlit as st

from calc import classify, draw_graphs, validate

st.set_page_config(page_title="AASHTO Soil Classification", page_icon="🧱", layout="wide")

EXAMPLE = {"n4": 95.0, "n10": 90.0, "n40": 80.0, "n100": 65.0, "n200": 55.0,
           "ll": 20.0, "pi": 5.0, "np": False}
for k, v in EXAMPLE.items():
    st.session_state.setdefault(k, v)


def load_example():
    for k, v in EXAMPLE.items():
        st.session_state[k] = v


st.title("AASHTO Soil Classification")
st.caption("Determines the AASHTO group, Group Index (GI), general material and subgrade rating "
           "from sieve analysis and Atterberg limits (AASHTO M 145).")

with st.sidebar:
    st.header("Input data")
    st.button("Load example (Chapter IV)", on_click=load_example, use_container_width=True)
    st.subheader("Percent passing sieve (%)")
    n4 = st.number_input("No. 4 (4.75 mm), N4", 0.0, 100.0, step=1.0, key="n4")
    n10 = st.number_input("No. 10 (2.00 mm), N10", 0.0, 100.0, step=1.0, key="n10")
    n40 = st.number_input("No. 40 (0.425 mm), N40", 0.0, 100.0, step=1.0, key="n40")
    n100 = st.number_input("No. 100 (0.150 mm), N100", 0.0, 100.0, step=1.0, key="n100")
    n200 = st.number_input("No. 200 (0.075 mm), N200", 0.0, 100.0, step=1.0, key="n200")
    st.subheader("Atterberg limits (%)")
    is_np = st.checkbox("Non-plastic (NP)", key="np")
    if is_np:
        ll, pi = 0.0, 0.0
        st.caption("NP: LL and PI are set to 0 (algorithm step 23).")
    else:
        ll = st.number_input("Liquid Limit, LL", 0.0, 200.0, step=1.0, key="ll")
        pi = st.number_input("Plasticity Index, PI", 0.0, 200.0, step=1.0, key="pi")

errors = validate(n4, n10, n40, n100, n200, ll, pi)
if errors:
    st.error("Please correct the input data:\n\n" + "\n".join(f"- {e}" for e in errors))
    st.stop()

category, rating, group, material, gi, pl = classify(n10, n40, n200, ll, pi, is_np)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Classification", f"{group}({gi})")
c2.metric("Group Index, GI", gi)
c3.metric("Subgrade rating", rating)
if n200 > 35:
    c4.metric("Plastic Limit, PL", "NP" if is_np else f"{pl:.2f} %")
else:
    c4.metric("Passing No. 200", f"{n200:g} %")

st.success(f"**{category}**  \nGeneral material: **{material}**")

st.pyplot(draw_graphs(n4, n10, n40, n100, n200, ll, pi, group, gi))

with st.expander("How the classification is decided"):
    st.markdown(
        "- **N200 ≤ 35%** → granular material (A-1, A-2, A-3); **N200 > 35%** → silt-clay material (A-4 to A-7).\n"
        "- A-1-a: N200 ≤ 15, N40 ≤ 30, N10 ≤ 50, PI ≤ 6. A-1-b: N200 ≤ 25, N40 ≤ 50, PI ≤ 6. "
        "A-3: N200 ≤ 10, N40 > 50, NP.\n"
        "- A-2-4 / A-2-5 / A-2-6 / A-2-7 and A-4 / A-5 / A-6 / A-7 from LL (40) and PI (10); "
        "A-7-5 if PL ≥ 30, otherwise A-7-6.\n"
        "- GI = (F₁ − 35)[0.2 + 0.005(LL − 40)] + 0.01(F₂ − 15)(PI − 10), F₁ ≤ 75, F₂ ≤ 55; "
        "only the second term for A-2-6 and A-2-7; GI = 0 for A-1, A-3, A-2-4, A-2-5; rounded to a whole number."
    )

st.divider()
st.caption("Valid Fridavy Eldison & Muhammad Bintang Sula Safrula, IUP Group 1. "
           "Algorithm Computer Programming, Civil Engineering, Universitas Brawijaya. "
           "Educational tool; results do not replace checking by a certified engineer.")
