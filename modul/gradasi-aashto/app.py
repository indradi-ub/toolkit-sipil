import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import streamlit as st

# Konfigurasi halaman web
st.set_page_config(page_title="Tugas Algoritma Pemrograman - Gradasi Tanah", layout="wide")

# Bukaan saringan ASTM (mm)
SIEVE = {
    '3"': 75.0, '2"': 50.0, '1.5"': 37.5, '1"': 25.0, '3/4"': 19.0, '1/2"': 12.5, '3/8"': 9.5,
    'no. 4': 4.75, 'no. 8': 2.36, 'no. 10': 2.00, 'no. 16': 1.18, 'no. 20': 0.85, 'no. 30': 0.60,
    'no. 40': 0.425, 'no. 50': 0.30, 'no. 60': 0.25, 'no. 80': 0.18, 'no. 100': 0.15,
    'no. 140': 0.106, 'no. 200': 0.075, 'pan': 0.0,
}

BAIK = "Sangat baik hingga baik"
BURUK = "Sedang hingga buruk"
AASHTO_DESC = [
    (("A-1-a", "A-1-b"), "Fragmen batu, kerikil dan pasir", BAIK),
    (("A-3",), "Pasir halus", BAIK),
    (("A-2-4", "A-2-5", "A-2-6", "A-2-7"), "Kerikil dan pasir berlanau atau berlempung", BAIK),
    (("A-4", "A-5"), "Tanah berlanau", BURUK),
    (("A-6",), "Tanah berlempung", BURUK),
    (("A-7-5",), "Tanah berlempung (plastisitas sedang relatif terhadap LL)", BURUK),
    (("A-7-6",), "Tanah berlempung (plastisitas tinggi relatif terhadap LL)", BURUK),
]


def diameter_saringan(label) -> float:
    s = str(label).strip().lower()
    for key in (s, f"no. {s}"):
        if key in SIEVE:
            return SIEVE[key]
    raise ValueError(f"Nomor saringan '{label}' tidak dikenali. Gunakan: {', '.join(SIEVE)}")


def diameter_pada(passing, diameters, persen):
    if not passing.min() <= persen <= passing.max():
        return None
    o = np.argsort(passing)
    return 10 ** np.interp(persen, passing[o], np.log10(diameters[o]))


def lolos_pada(passing, diameters, d):
    o = np.argsort(diameters)
    return float(np.interp(np.log10(d), np.log10(diameters[o]), passing[o]))


def klasifikasi_aashto(p10, p40, p200, ll, pi):
    if p10 <= 50 and p40 <= 30 and p200 <= 15 and pi <= 6:
        k = "A-1-a"
    elif p40 <= 50 and p200 <= 25 and pi <= 6:
        k = "A-1-b"
    elif round(p40) >= 51 and p200 <= 10 and pi == 0:
        k = "A-3"
    else:
        sub = ("4" if ll <= 40 else "5") if pi <= 10 else ("6" if ll <= 40 else "7")
        if p200 <= 35:
            k = f"A-2-{sub}"
        elif sub == "7":
            k = "A-7-5" if pi <= ll - 30 else "A-7-6"
        else:
            k = f"A-{sub}"
    desk, mutu = next((d, m) for grp, d, m in AASHTO_DESC if k in grp)
    return k, desk, mutu


def fmt(v, satuan="", n=3):
    return f"{v:.{n}f}{satuan}" if v else "-"


def buat_figure_semilog(dfp, dlines, info, kode):
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(12, 7.5), dpi=300)

    ax.semilogx(
        dfp["Diameter_mm"], dfp["Persen_Lolos"], marker="o", markersize=6.5, linewidth=2.2,
        color="#1B4F72", markerfacecolor="#E74C3C", markeredgecolor="#1B4F72", zorder=5
    )

    ax.set_xlim(100, 0.01)
    ax.set_ylim(0, 100)
    ax.xaxis.set_major_locator(ticker.LogLocator(base=10.0, numticks=10))
    ax.xaxis.set_minor_locator(ticker.LogLocator(base=10.0, subs=np.arange(2, 10) * 0.1, numticks=100))
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
    ax.yaxis.set_minor_locator(ticker.MultipleLocator(5))
    ax.grid(True, which="major", linestyle="-", linewidth=0.9, color="#7F8C8D", alpha=0.8)
    ax.grid(True, which="minor", linestyle=":", linewidth=0.6, color="#95A5A6", alpha=0.6)

    for x in (4.75, 0.075):
        ax.axvline(x, color="#2C3E50", linestyle="--", linewidth=1.1, alpha=0.7)
    box = dict(boxstyle="round,pad=0.25", facecolor="#F4F6F7", edgecolor="#BDC3C7", alpha=0.9)
    for x, teks, fs in (
        (22, "KERIKIL\n(> 4.75 mm)", 9),
        (0.6, "PASIR\n(0.075 - 4.75 mm)", 9),
        (0.027, "LANAU & LEMPUNG\n(< 0.075 mm)", 8.5),
    ):
        ax.text(x, 95, teks, ha="center", va="top", fontsize=fs, fontweight="bold", color="#2C3E50", bbox=box)

    for lbl, (val, pct, warna) in dlines.items():
        if val is not None:
            ax.plot([100, val, val], [pct, pct, 0], linestyle="--", linewidth=1.1, color=warna, alpha=0.85, zorder=4)
            ax.scatter([val], [pct], color=warna, s=45, zorder=6)
            ax.annotate(
                f"{lbl}={val:.3f} mm", xy=(val, pct), xytext=(val * 0.72, pct + 3.5),
                fontsize=8.5, fontweight="bold", color=warna
            )

    top = ax.twiny()
    top.set_xscale("log")
    top.set_xlim(ax.get_xlim())
    top.set_xticks(dfp["Diameter_mm"].values)
    top.set_xticklabels(dfp["Nomor_Saringan"].values, fontsize=8, rotation=45, ha="left")
    top.set_xlabel("Nomor Saringan (ASTM)", fontsize=10, fontweight="bold", labelpad=8)

    ax.text(
        0.02, 0.03, "\n".join(info), transform=ax.transAxes, fontsize=8.2, family="monospace",
        va="bottom", ha="left", zorder=7,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor="#34495E", alpha=0.93)
    )

    ax.set_xlabel("Diameter Butiran, D (mm) - Skala Logaritmik", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_ylabel("Persen Lolos Kumulatif (%)", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_title(
        f"Grafik Distribusi Ukuran Butiran Tanah — Klasifikasi AASHTO: {kode}",
        fontsize=12.5, fontweight="bold", pad=22
    )

    plt.tight_layout()
    return fig


# ================= HEADER LOGO, JUDUL & IDENTITAS PENYUSUN =================
col_logo, col_judul = st.columns([1, 6])
with col_logo:
    st.image("logo.jpg", width=200)
with col_judul:
    st.title("Tugas Algoritma Pemrograman")
    st.caption(
        "Oleh: **Ardansyah Raihan Septristano** (255060100111043) & "
        "**Christian Aprilyanto** (255060107111041)"
    )
    st.markdown(
        "Aplikasi Analisis Gradasi Tanah (*Sieve Analysis*) dan Klasifikasi Tanah Metode **AASHTO (M 145 / ASTM D3282)**."
    )
st.divider()

# ================= SIDEBAR INPUT =================
with st.sidebar:
    st.header("1. Data Uji Saringan")
    uploaded_file = st.file_uploader("Upload file CSV", type=["csv"])
    pakai_contoh = st.checkbox("Gunakan data contoh bawaan", value=(uploaded_file is None))

    st.header("2. Batas Atterberg")
    ll = st.number_input("Liquid Limit, LL (%)", min_value=0.0, max_value=200.0, value=32.0, step=0.5)
    pl = st.number_input("Plastic Limit, PL (%)", min_value=0.0, max_value=200.0, value=18.0, step=0.5)

# Validasi input
if pl > ll:
    st.error("Plastic Limit (PL) tidak boleh lebih besar dari Liquid Limit (LL). Silakan perbaiki nilai di sidebar.")
    st.stop()

# Muat data CSV (dari upload atau data contoh)
if uploaded_file is not None:
    df_raw = pd.read_csv(uploaded_file)
elif pakai_contoh:
    df_raw = pd.DataFrame({
        "Nomor_Saringan": ['3/4"', '1/2"', '3/8"', 'No. 4', 'No. 10', 'No. 20', 'No. 40', 'No. 60', 'No. 100', 'No. 200', 'Pan'],
        "Berat_Tertahan_g": [0.0, 25.0, 45.0, 80.0, 110.0, 95.0, 65.0, 40.0, 22.0, 12.0, 6.0],
    })
else:
    st.info("Silakan unggah file CSV atau centang **Gunakan data contoh bawaan** di panel kiri.")
    st.stop()

# Proses perhitungan
try:
    df = df_raw.copy()
    df.columns = df.columns.str.strip()
    if not {"Nomor_Saringan", "Berat_Tertahan_g"} <= set(df.columns):
        st.error("File CSV harus memiliki kolom `Nomor_Saringan` dan `Berat_Tertahan_g`.")
        st.stop()

    df["Diameter_mm"] = df["Nomor_Saringan"].map(diameter_saringan)
    df = df.sort_values("Diameter_mm", ascending=False).reset_index(drop=True)
    total = df["Berat_Tertahan_g"].sum()
    df["Persen_Tertahan"] = df["Berat_Tertahan_g"] / total * 100
    df["Persen_Tertahan_Kumulatif"] = df["Persen_Tertahan"].cumsum()
    df["Persen_Lolos"] = (100 - df["Persen_Tertahan_Kumulatif"]).clip(0, 100)

    dfp = df[df["Diameter_mm"] > 0]
    dia, lolos = dfp["Diameter_mm"].values, dfp["Persen_Lolos"].values

    d10, d30, d60 = (diameter_pada(lolos, dia, p) for p in (10, 30, 60))
    cu = d60 / d10 if d10 and d60 else None
    cc = d30 ** 2 / (d10 * d60) if d10 and d30 and d60 else None

    no4, no10, no40, no200 = (lolos_pada(lolos, dia, d) for d in (4.75, 2.00, 0.425, 0.075))
    kerikil, halus, pasir = 100 - no4, no200, max(0.0, no4 - no200)

    pi = ll - pl
    kode, desk, mutu = klasifikasi_aashto(no10, no40, no200, ll, pi)

    # Ringkasan Utama Klasifikasi AASHTO
    st.subheader("Ringkasan Klasifikasi AASHTO")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Kelompok AASHTO", kode)
    c2.metric("Plasticity Index (PI)", f"{pi:.2f} %")
    c3.metric("Lolos No. 200", f"{no200:.2f} %")
    c4.metric("Mutu Subgrade", "Baik" if mutu == BAIK else "Sedang–Buruk")
    st.info(f"**Jenis Material Dominan:** {desk}  |  **Penilaian Subgrade:** {mutu}")

    # ================= LAYOUT TAB RAPI =================
    tab1, tab2, tab3 = st.tabs(["📊 Grafik Semilog", "📋 Tabel Saringan", "📐 Detail Parameter Gradasi"])

    with tab1:
        info = [
            "Ringkasan Gradasi & AASHTO:",
            f"- Kerikil : {kerikil:.1f}%", f"- Pasir   : {pasir:.1f}%", f"- Halus   : {halus:.1f}%",
            f"- D10     : {fmt(d10, ' mm')}", f"- D30     : {fmt(d30, ' mm')}", f"- D60     : {fmt(d60, ' mm')}",
            f"- Cu / Cc : {fmt(cu, n=2)} / {fmt(cc, n=2)}",
            f"- LL/PL/PI: {ll:.1f}% / {pl:.1f}% / {pi:.1f}%",
            f"- AASHTO  : {kode}",
        ]
        fig = buat_figure_semilog(
            dfp,
            {"D60": (d60, 60, "#27AE60"), "D30": (d30, 30, "#D35400"), "D10": (d10, 10, "#8E44AD")},
            info,
            kode,
        )
        st.pyplot(fig)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=300)
        plt.close(fig)
        st.download_button(
            label="Download Grafik PNG (300 DPI)",
            data=buf.getvalue(),
            file_name=f"grafik_gradasi_{kode}.png",
            mime="image/png",
        )

    with tab2:
        st.dataframe(
            df.style.format({
                "Berat_Tertahan_g": "{:.2f}",
                "Diameter_mm": "{:.3f}",
                "Persen_Tertahan": "{:.2f}",
                "Persen_Tertahan_Kumulatif": "{:.2f}",
                "Persen_Lolos": "{:.2f}",
            }),
            use_container_width=True,
        )

    with tab3:
        col_kiri, col_kanan = st.columns(2)
        with col_kiri:
            st.markdown("**Komposisi Fraksi Tanah**")
            st.write(f"- Total Berat Sampel: **{total:.2f} gram**")
            st.write(f"- Fraksi Kerikil (> 4.75 mm): **{kerikil:.2f} %**")
            st.write(f"- Fraksi Pasir (0.075 – 4.75 mm): **{pasir:.2f} %**")
            st.write(f"- Fraksi Halus (< 0.075 mm): **{halus:.2f} %**")
        with col_kanan:
            st.markdown("**Parameter Gradasi (D10, D30, D60, Cu, Cc)**")
            st.write(f"- D10 = **{fmt(d10, ' mm', 4)}**")
            st.write(f"- D30 = **{fmt(d30, ' mm', 4)}**")
            st.write(f"- D60 = **{fmt(d60, ' mm', 4)}**")
            st.write(f"- Cu (Koefisien Keseragaman) = **{fmt(cu, n=2)}**")
            st.write(f"- Cc (Koefisien Kelengkungan) = **{fmt(cc, n=2)}**")

except Exception as e:
    st.error(f"Terjadi kesalahan saat memproses data: {e}")