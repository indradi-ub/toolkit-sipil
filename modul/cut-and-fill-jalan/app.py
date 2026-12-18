"""
Galian dan Timbunan Jalan (Cut & Fill) - Departemen Teknik Sipil UB

Jalankan:
    streamlit run cut_and_fill_informatif_v3.py

Saran tema: buat file .streamlit/config.toml di folder proyek
    [theme]
    base = "light"
    primaryColor = "#14213D"
"""

import html as html_lib
import textwrap

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from matplotlib import font_manager

st.set_page_config(
    page_title="Galian dan Timbunan Jalan",
    page_icon="🛣️",
    layout="wide",
)

EPS = 1e-6

# Palet: dipilih dari dunia gambar kerja dan survei
TINTA = "#14213D"       # tinta gambar, garis rencana
TANAH = "#6B4F3A"       # garis tanah asli
GALIAN = "#B5303A"      # galian (cut)
TIMBUNAN = "#1F7A6D"    # timbunan (fill)
KUNING = "#F2B705"      # penanda titik nol (patok survei)
GARIS = "#D3DAE4"       # garis kisi
ABU = "#5B6577"         # teks sekunder

DATA_DEFAULT = [
    {"titik": "AS1", "jarak": 0.00, "elv_tanah": 491.70},
    {"titik": "AS2", "jarak": 8.00, "elv_tanah": 492.18},
    {"titik": "AS3", "jarak": 10.00, "elv_tanah": 492.90},
    {"titik": "AS4", "jarak": 12.00, "elv_tanah": 493.70},
    {"titik": "AS5", "jarak": 10.00, "elv_tanah": 494.00},
    {"titik": "AS6", "jarak": 6.00, "elv_tanah": 494.07},
    {"titik": "AS7", "jarak": 8.00, "elv_tanah": 494.20},
    {"titik": "AS8", "jarak": 12.00, "elv_tanah": 494.50},
    {"titik": "AS9", "jarak": 10.00, "elv_tanah": 495.30},
    {"titik": "AS10", "jarak": 14.00, "elv_tanah": 496.30},
    {"titik": "AS11", "jarak": 10.00, "elv_tanah": 497.00},
    {"titik": "AS12", "jarak": 6.00, "elv_tanah": 496.92},
    {"titik": "AS13", "jarak": 8.00, "elv_tanah": 497.00},
    {"titik": "AS14", "jarak": 12.00, "elv_tanah": 497.30},
    {"titik": "AS15", "jarak": 10.00, "elv_tanah": 498.05},
]

# ==============================================================================
# GAYA TAMPILAN
# ==============================================================================
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@500;600;700&display=swap');

html, body, .stApp {{ font-family: 'Barlow', system-ui, -apple-system, 'Segoe UI', sans-serif; }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
    font-family: 'Barlow Condensed', 'Barlow', system-ui, sans-serif;
    letter-spacing: 0.2px;
}}
.block-container {{ padding-top: 1.4rem; padding-bottom: 2.4rem; max-width: 1280px; }}

/* Kop gambar */
.cf-kop {{
    display: grid;
    grid-template-columns: 2.6fr 1.7fr 1fr 1fr 1fr;
    background: #FFFFFF; color: {TINTA};
    border: 2px solid {TINTA}; border-bottom: 6px solid {KUNING};
    border-radius: 4px; margin-bottom: 1.1rem;
}}
.cf-kop > div {{ padding: 0.7rem 0.95rem; border-left: 1px solid {TINTA}; }}
.cf-kop > div:first-child {{ border-left: none; }}
.cf-kop h1 {{
    font-size: 2rem; font-weight: 700; line-height: 1.05;
    margin: 0 0 0.3rem 0; padding: 0; color: {TINTA};
}}
.cf-kop p {{ margin: 0; font-size: 0.92rem; color: {ABU}; line-height: 1.35; }}
.cf-kop .cf-label {{ display: block; font-size: 0.78rem; color: {ABU}; margin-bottom: 0.15rem; }}
.cf-kop .cf-nilai {{ font-size: 1.02rem; font-weight: 600; font-variant-numeric: tabular-nums; }}

/* Panduan pemula */
.cf-panduan {{
    background: #F8FAFC; color: {TINTA};
    border: 1px solid {GARIS}; border-left: 5px solid {KUNING};
    border-radius: 4px; padding: 0.95rem 1.2rem; margin-bottom: 0.9rem;
}}
.cf-panduan-grid {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin-top: 0.45rem;
}}
.cf-panduan-step {{
    background: #FFFFFF; border: 1px solid {GARIS}; border-radius: 4px;
    padding: 0.75rem 0.9rem;
}}
.cf-panduan-step .cf-step-badge {{
    display: inline-block; background: {TINTA}; color: #FFFFFF;
    font-family: 'Barlow Condensed', sans-serif; font-weight: 600;
    font-size: 0.8rem; padding: 0.1rem 0.45rem; border-radius: 3px;
    margin-bottom: 0.35rem;
}}
.cf-panduan-step b {{ display: block; font-size: 0.95rem; margin-bottom: 0.25rem; color: {TINTA}; }}
.cf-panduan-step p {{ margin: 0; font-size: 0.85rem; color: {ABU}; line-height: 1.4; }}

/* Papan hasil */
.cf-papan {{
    background: #FFFFFF; color: {TINTA};
    border: 1px solid {GARIS}; border-left: 6px solid {TINTA};
    border-radius: 4px; padding: 1rem 1.25rem; height: 100%;
}}
.cf-hasil-judul {{
    font-family: 'Barlow Condensed', 'Barlow', sans-serif;
    font-size: 1.65rem; font-weight: 600; line-height: 1.15; margin-bottom: 0.3rem;
}}
.cf-hasil-desc {{ font-size: 0.95rem; color: {ABU}; margin-bottom: 0.9rem; }}
.cf-angka-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; }}
.cf-angka span {{ display: block; font-size: 0.85rem; color: {ABU}; }}
.cf-angka b {{
    display: block; font-family: 'Barlow Condensed', 'Barlow', sans-serif;
    font-size: 2rem; font-weight: 700; line-height: 1.1;
    font-variant-numeric: tabular-nums;
}}
.cf-angka b small {{ font-size: 1rem; font-weight: 500; color: {ABU}; }}
.cf-angka em {{ display: block; font-style: normal; font-size: 0.82rem; color: {ABU}; }}

/* Neraca tanah */
.cf-neraca {{
    background: #FFFFFF; color: {TINTA};
    border: 1px solid {GARIS}; border-radius: 4px;
    padding: 1rem 1.25rem; height: 100%;
}}
.cf-neraca h4 {{ margin: 0 0 0.15rem 0; font-size: 1.15rem; font-weight: 600; }}
.cf-neraca .cf-sub {{ font-size: 0.85rem; color: {ABU}; margin-bottom: 0.8rem; }}
.cf-baris {{ font-size: 0.86rem; margin: 0.55rem 0 0.2rem 0; font-variant-numeric: tabular-nums; }}
.cf-bar {{ display: flex; height: 16px; background: #EEF1F5; border-radius: 3px; overflow: hidden; }}
.cf-bar i {{ display: block; height: 100%; }}
.cf-legenda {{ margin-top: 0.8rem; font-size: 0.84rem; line-height: 1.55; font-variant-numeric: tabular-nums; }}
.cf-legenda div {{ display: flex; gap: 0.5rem; align-items: baseline; }}
.cf-legenda i {{
    display: inline-block; width: 10px; height: 10px;
    border-radius: 2px; flex: none; transform: translateY(1px);
}}

/* Fakta ringkas */
.cf-stats {{
    display: grid; grid-template-columns: repeat(4, 1fr);
    background: #FFFFFF; color: {TINTA};
    border: 1px solid {GARIS}; border-radius: 4px; margin: 1rem 0 1.2rem 0;
}}
.cf-stats > div {{ padding: 0.75rem 1rem; border-left: 1px solid {GARIS}; }}
.cf-stats > div:first-child {{ border-left: none; }}
.cf-stats span {{ display: block; font-size: 0.82rem; color: {ABU}; }}
.cf-stats b {{
    display: block; font-family: 'Barlow Condensed', 'Barlow', sans-serif;
    font-size: 1.45rem; font-weight: 600; font-variant-numeric: tabular-nums;
}}
.cf-stats em {{ display: block; font-style: normal; font-size: 0.8rem; color: {ABU}; }}

@media (max-width: 900px) {{
    .cf-kop {{ grid-template-columns: 1fr 1fr; }}
    .cf-kop > div:first-child {{ grid-column: 1 / -1; border-bottom: 1px solid {TINTA}; }}
    .cf-kop > div {{ border-left: none; }}
    .cf-panduan-grid {{ grid-template-columns: 1fr; }}
    .cf-angka-grid {{ grid-template-columns: 1fr; }}
    .cf-stats {{ grid-template-columns: 1fr 1fr; }}
    .cf-stats > div:nth-child(odd) {{ border-left: none; }}
}}
</style>
"""


def rapikan_html(s: str) -> str:
    """Hapus indentasi dan baris kosong supaya tidak dibaca sebagai blok kode markdown."""
    return "\n".join(l.strip() for l in textwrap.dedent(s).splitlines() if l.strip())


def esc(s) -> str:
    return html_lib.escape(str(s))


# ==============================================================================
# PERHITUNGAN
# ==============================================================================
def hitung_cut_and_fill(df: pd.DataFrame, s_persen: float, B: float, elv_awal: float):
    if len(df) < 2:
        raise ValueError("Minimal masukkan 2 titik survei.")
    if B <= 0:
        raise ValueError("Lebar jalan (B) harus lebih dari 0.00 m.")

    df = df.reset_index(drop=True)
    for kolom, nama in (("titik", "Titik"), ("elv_tanah", "Elv. Tanah")):
        kosong = df.index[df[kolom].isna()].tolist()
        if kosong:
            raise ValueError(
                f"Kolom {nama} kosong pada baris ke-{kosong[0] + 1}. Isi sel tersebut atau hapus barisnya."
            )
    kosong = [k for k in df.index[df["jarak"].isna()].tolist() if k > 0]
    if kosong:
        raise ValueError(
            f"Jarak kosong pada baris ke-{kosong[0] + 1}. Isi sel tersebut atau hapus barisnya."
        )

    s = s_persen / 100.0
    n = len(df)
    titik = df["titik"].astype(str).tolist()
    jarak = df["jarak"].fillna(0.00).astype(float).tolist()
    elv_tanah = df["elv_tanah"].astype(float).tolist()
    jarak[0] = 0.00

    for i in range(1, n):
        if jarak[i] <= 0:
            raise ValueError(f"Jarak pada {titik[i]} harus lebih dari 0.00 m.")

    sta = [0.00] * n
    elv_rencana = [elv_awal] + [0.00] * (n - 1)
    for i in range(1, n):
        sta[i] = sta[i - 1] + jarak[i]
        elv_rencana[i] = elv_rencana[i - 1] + (s * jarak[i])

    dh, luas, ket, tanda = [], [], [], []
    for i in range(n):
        selisih = elv_tanah[i] - elv_rencana[i]
        if abs(selisih) <= EPS:
            selisih = 0.00
        dh.append(selisih)
        luas.append(B * abs(selisih))
        if selisih > 0:
            ket.append("Galian")
            tanda.append(1)
        elif selisih < 0:
            ket.append("Timbunan")
            tanda.append(-1)
        else:
            ket.append("Nol")
            tanda.append(0)

    df_titik = pd.DataFrame({
        "Titik": titik,
        "Jarak (m)": jarak,
        "STA (m)": sta,
        "Elv. Tanah (m)": elv_tanah,
        "Elv. Rencana (m)": elv_rencana,
        "Beda Tinggi Δh (m)": dh,
        "Luas A (m²)": luas,
        "Keterangan": ket,
    })

    total_cut, total_fill, kumulatif = 0.00, 0.00, 0.00
    segmen_list = []

    for i in range(n - 1):
        j = i + 1
        L = sta[j] - sta[i]
        t1, t2 = tanda[i], tanda[j]

        if t1 * t2 < 0:
            a_cut = luas[i] if t1 > 0 else luas[j]
            a_fill = luas[j] if t1 > 0 else luas[i]
            v_cut = (a_cut ** 2) / (2.0 * (a_fill + a_cut)) * L
            v_fill = (a_fill ** 2) / (2.0 * (a_fill + a_cut)) * L
            x_nol = (luas[i] / (luas[i] + luas[j])) * L
            metode = "Piramida / Wedge"
            pos_nol = f"{x_nol:.2f} m dari {titik[i]}"
            sta_nol = sta[i] + x_nol
        else:
            v = ((luas[i] + luas[j]) / 2.0) * L
            v_cut = v if (t1 > 0 or t2 > 0) else 0.00
            v_fill = v if (t1 < 0 or t2 < 0) else 0.00
            metode = "Average End Area"
            pos_nol = "0.00 m (di stasiun)" if (t1 == 0 or t2 == 0) else "—"
            sta_nol = np.nan

        total_cut += v_cut
        total_fill += v_fill
        kumulatif += (v_cut - v_fill)

        segmen_list.append({
            "Segmen": f"{titik[i]}–{titik[j]}",
            "STA Awal (m)": sta[i],
            "STA Akhir (m)": sta[j],
            "L (m)": L,
            "Metode": metode,
            "Titik Nol": pos_nol,
            "STA Nol (m)": sta_nol,
            "V Galian (m³)": v_cut,
            "V Timbunan (m³)": v_fill,
            "Kumulatif Netto (m³)": kumulatif,
        })

    df_segmen = pd.DataFrame(segmen_list)
    netto = total_cut - total_fill

    if abs(netto) < 0.005:
        status = "SEIMBANG"
    elif netto > 0:
        status = f"SURPLUS Galian (+{netto:,.2f} m³ dibuang / disposal)"
    else:
        status = f"DEFISIT Galian ({netto:,.2f} m³ perlu timbunan tambahan / borrow)"

    return df_titik, df_segmen, total_cut, total_fill, netto, status


# ==============================================================================
# GRAFIK
# ==============================================================================
def _gaya_grafik():
    tersedia = {f.name for f in font_manager.fontManager.ttflist}
    pilihan = next(
        (n for n in ("Barlow", "Segoe UI", "Helvetica Neue", "Arial") if n in tersedia),
        "DejaVu Sans",
    )
    plt.rcParams.update({
        "font.family": [pilihan, "DejaVu Sans"],
        "axes.edgecolor": "#8A94A6",
        "axes.labelcolor": TINTA,
        "xtick.color": ABU,
        "ytick.color": ABU,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def buat_grafik_profil(df_titik: pd.DataFrame, df_segmen: pd.DataFrame, s_persen: float):
    """Profil memanjang dengan tabel elevasi dan volume di bawahnya, seperti lembar gambar profil."""
    _gaya_grafik()
    sta = df_titik["STA (m)"].to_numpy(float)
    tanah = df_titik["Elv. Tanah (m)"].to_numpy(float)
    rencana = df_titik["Elv. Rencana (m)"].to_numpy(float)
    dh = df_titik["Beda Tinggi Δh (m)"].to_numpy(float)
    nama = df_titik["Titik"].tolist()
    n = len(sta)

    baris = ["Titik", "STA (m)", "Elv. tanah (m)", "Elv. rencana (m)",
             "Δh (m)", "Galian (m³)", "Timbunan (m³)"]
    h_profil, h_baris = 4.1, 0.42
    lebar = max(11.0, 0.5 * n)
    fig = plt.figure(figsize=(lebar, h_profil + h_baris * len(baris) + 0.15))
    gs = fig.add_gridspec(2, 1, height_ratios=[h_profil, h_baris * len(baris)], hspace=0.03)
    ax = fig.add_subplot(gs[0])
    strip = fig.add_subplot(gs[1], sharex=ax)

    # --- Profil ---
    rentang_x = max(sta[-1] - sta[0], 1.0)
    ax.set_xlim(sta[0] - 0.035 * rentang_x, sta[-1] + 0.035 * rentang_x)
    y_min, y_max = min(tanah.min(), rencana.min()), max(tanah.max(), rencana.max())
    pad = max((y_max - y_min) * 0.14, 0.2)
    ax.set_ylim(y_min - pad, y_max + pad * 1.7)

    ax.fill_between(sta, tanah, rencana, where=(tanah >= rencana), interpolate=True,
                    color=GALIAN, alpha=0.28, linewidth=0, label="Galian")
    ax.fill_between(sta, tanah, rencana, where=(tanah < rencana), interpolate=True,
                    color=TIMBUNAN, alpha=0.28, linewidth=0, label="Timbunan")
    ax.plot(sta, tanah, color=TANAH, linewidth=2.3, marker="o", markersize=3.6,
            label="Tanah asli", zorder=4)
    ax.plot(sta, rencana, color=TINTA, linewidth=2.0, linestyle=(0, (6, 3)),
            label=f"Rencana (s = {s_persen:.2f}%)", zorder=4)

    nol = df_segmen["STA Nol (m)"].dropna().to_numpy(float)
    if len(nol):
        ax.plot(nol, np.interp(nol, sta, rencana), linestyle="none", marker="D",
                markersize=8, markerfacecolor=KUNING, markeredgecolor=TINTA,
                markeredgewidth=1.2, zorder=6, label="Titik nol")

    ax.set_xticks(sta)
    ax.tick_params(labelbottom=False, length=0)
    ax.grid(axis="x", color=GARIS, linewidth=0.6)
    ax.grid(axis="y", color=GARIS, linestyle=":", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.set_ylabel("Elevasi (m)")
    ax.yaxis.set_major_formatter("{x:.2f}")
    ax.legend(loc="upper left", ncol=3, fontsize=9, frameon=False)

    # --- Tabel di bawah profil ---
    strip.set_ylim(0, len(baris))
    strip.axis("off")
    for k in range(len(baris) + 1):
        strip.axhline(k, color=GARIS, linewidth=0.8)
    strip.vlines(sta, 0, len(baris), color=GARIS, linewidth=0.6)

    fs = 7.6 if n <= 20 else 6.6

    def tulis(x, idx_baris, teks, warna=TINTA, tebal=False):
        y = len(baris) - idx_baris - 0.5
        strip.text(x, y, teks, rotation=90, ha="center", va="center", fontsize=fs,
                   color=warna, fontweight="bold" if tebal else "normal")

    for k, label in enumerate(baris):
        strip.text(-0.008, len(baris) - k - 0.5, label,
                   transform=strip.get_yaxis_transform(), ha="right", va="center",
                   fontsize=8.6, color=TINTA, fontweight="bold")

    for i in range(n):
        tulis(sta[i], 0, nama[i], tebal=True)
        tulis(sta[i], 1, f"{sta[i]:.2f}")
        tulis(sta[i], 2, f"{tanah[i]:.2f}", TANAH)
        tulis(sta[i], 3, f"{rencana[i]:.2f}")
        warna = GALIAN if dh[i] > 0 else (TIMBUNAN if dh[i] < 0 else TINTA)
        tulis(sta[i], 4, f"{dh[i]:+.2f}", warna, tebal=True)

    for k in range(len(df_segmen)):
        tengah = (sta[k] + sta[k + 1]) / 2.0
        g = float(df_segmen["V Galian (m³)"].iloc[k])
        t = float(df_segmen["V Timbunan (m³)"].iloc[k])
        if g > 0:
            tulis(tengah, 5, f"{g:.2f}", GALIAN)
        if t > 0:
            tulis(tengah, 6, f"{t:.2f}", TIMBUNAN)

    fig.subplots_adjust(left=0.135, right=0.99, top=0.99, bottom=0.01)
    return fig


def buat_grafik_massa(df_segmen: pd.DataFrame):
    """Diagram massa: volume netto kumulatif sepanjang trase."""
    _gaya_grafik()
    x = np.array([float(df_segmen["STA Awal (m)"].iloc[0])] + df_segmen["STA Akhir (m)"].astype(float).tolist())
    y = np.array([0.00] + df_segmen["Kumulatif Netto (m³)"].astype(float).tolist())

    fig, ax = plt.subplots(figsize=(10, 3.9))
    ax.axhline(0, color="#8A94A6", linewidth=1)
    ax.fill_between(x, y, 0, where=(y >= 0), interpolate=True, color=GALIAN, alpha=0.20, linewidth=0)
    ax.fill_between(x, y, 0, where=(y < 0), interpolate=True, color=TIMBUNAN, alpha=0.20, linewidth=0)
    ax.plot(x, y, color=TINTA, linewidth=2.2, marker="o", markersize=4)
    ax.annotate(f"{y[-1]:+,.2f} m³", (x[-1], y[-1]), textcoords="offset points",
                xytext=(-6, 10 if y[-1] >= 0 else -16), ha="right", fontsize=9,
                fontweight="bold", color=TINTA)
    ax.set_xlabel("STA (m)")
    ax.set_ylabel("Volume netto kumulatif (m³)")
    ax.xaxis.set_major_formatter("{x:.2f}")
    ax.yaxis.set_major_formatter("{x:,.2f}")
    ax.grid(True, color=GARIS, linestyle=":", linewidth=0.7)
    fig.tight_layout()
    return fig


def buat_grafik_segmen(df_segmen: pd.DataFrame):
    """Volume per segmen: galian ke atas, timbunan ke bawah, titik hitam = netto."""
    _gaya_grafik()
    x = np.arange(len(df_segmen))
    g = df_segmen["V Galian (m³)"].to_numpy(float)
    t = df_segmen["V Timbunan (m³)"].to_numpy(float)

    fig, ax = plt.subplots(figsize=(10, 3.9))
    ax.axhline(0, color="#8A94A6", linewidth=1)
    ax.bar(x, g, width=0.62, color=GALIAN, label="Galian")
    ax.bar(x, -t, width=0.62, color=TIMBUNAN, label="Timbunan")
    ax.plot(x, g - t, linestyle="none", marker="D", markersize=5, color=TINTA,
            markeredgecolor="white", label="Netto (galian − timbunan)")
    ax.set_xticks(x)
    ax.set_xticklabels(df_segmen["Segmen"], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("Volume (m³)")
    ax.yaxis.set_major_formatter("{x:,.2f}")
    ax.grid(axis="y", color=GARIS, linestyle=":", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.legend(loc="best", fontsize=8.5, frameon=False)
    fig.tight_layout()
    return fig


# ==============================================================================
# KOMPONEN TAMPILAN
# ==============================================================================
def html_kop(s_persen, B, elv_awal) -> str:
    return rapikan_html(f"""
    <div class="cf-kop">
      <div>
        <h1>Galian dan Timbunan Jalan</h1>
        <p>Hitung volume tanah dari data survei profil memanjang, lengkap dengan rincian tiap segmen.</p>
      </div>
      <div><span class="cf-label">Metode</span><span class="cf-nilai">Average End Area dan Piramida (Wedge)</span></div>
      <div><span class="cf-label">Kelandaian rencana</span><span class="cf-nilai">{s_persen:+.2f} %</span></div>
      <div><span class="cf-label">Lebar jalan</span><span class="cf-nilai">{B:.2f} m</span></div>
      <div><span class="cf-label">Elevasi awal AS1</span><span class="cf-nilai">{elv_awal:.2f} m</span></div>
    </div>
    """)


def html_panduan_awal() -> str:
    return rapikan_html(f"""
    <div class="cf-panduan">
      <div style="font-weight:600; font-size:0.98rem; color:{TINTA};">
        👋 Baru pertama kali menggunakan? Ikuti 3 langkah cepat berikut:
      </div>
      <div class="cf-panduan-grid">
        <div class="cf-panduan-step">
          <span class="cf-step-badge">LANGKAH 1</span>
          <b>Atur Parameter Desain (Sidebar Kiri)</b>
          <p>Isi <b>Kelandaian rencana (s)</b> dalam %, <b>Lebar jalan (B)</b> dalam meter, dan <b>Elevasi awal titik pertama</b>. Perubahan otomatis memperbarui hasil.</p>
        </div>
        <div class="cf-panduan-step">
          <span class="cf-step-badge">LANGKAH 2</span>
          <b>Masukkan Data Survei</b>
          <p>Ketik langsung pada tabel di tab <b>Data survei</b> di bawah (klik <b>+</b> untuk menambah baris), atau unggah file <b>CSV</b> berkolom <code>titik, jarak, elv_tanah</code> di sidebar kiri.</p>
        </div>
        <div class="cf-panduan-step">
          <span class="cf-step-badge">LANGKAH 3</span>
          <b>Baca &amp; Unduh Hasil Perhitungan</b>
          <p>Ringkasan volume dan grafik profil langsung tampil di halaman ini. Buka tab <b>Tabel titik</b>, <b>Tabel segmen</b>, atau <b>Rincian hitung</b> untuk melihat langkah rumus dan unduh CSV.</p>
        </div>
      </div>
    </div>
    """)


def html_papan(total_cut, total_fill, netto, jml_galian, jml_timbunan) -> str:
    if abs(netto) < 0.005:
        judul = "Galian dan timbunan seimbang"
        desc = "Seluruh tanah galian bisa dipakai untuk timbunan."
        warna = TINTA
    elif netto > 0:
        judul = f"Galian lebih banyak {netto:,.2f} m³ dari timbunan"
        desc = "Kelebihan tanah perlu dibuang ke lokasi pembuangan (disposal)."
        warna = GALIAN
    else:
        judul = f"Timbunan lebih banyak {-netto:,.2f} m³ dari galian"
        desc = "Kekurangan tanah perlu didatangkan dari luar lokasi (borrow)."
        warna = TIMBUNAN

    return rapikan_html(f"""
    <div class="cf-papan" style="border-left-color:{warna}">
      <div class="cf-hasil-judul">{judul}</div>
      <div class="cf-hasil-desc">{desc}</div>
      <div class="cf-angka-grid">
        <div class="cf-angka"><span>Total galian (cut)</span>
          <b style="color:{GALIAN}">{total_cut:,.2f}<small> m³</small></b>
          <em>dari {jml_galian} titik galian</em></div>
        <div class="cf-angka"><span>Total timbunan (fill)</span>
          <b style="color:{TIMBUNAN}">{total_fill:,.2f}<small> m³</small></b>
          <em>dari {jml_timbunan} titik timbunan</em></div>
        <div class="cf-angka"><span>Netto (galian − timbunan)</span>
          <b>{netto:+,.2f}<small> m³</small></b>
          <em>positif berarti surplus galian</em></div>
      </div>
    </div>
    """)


def html_neraca(total_cut, total_fill, netto) -> str:
    maks = max(total_cut, total_fill)
    pakai = min(total_cut, total_fill)
    buang = max(netto, 0.00)
    datang = max(-netto, 0.00)

    def w(v):
        return 0.00 if maks <= 0 else v / maks * 100.0

    persen_galian = pakai / total_cut * 100.0 if total_cut > 0 else 0.00
    persen_timbunan = pakai / total_fill * 100.0 if total_fill > 0 else 0.00

    legenda = [
        f'<div><i style="background:{TINTA}"></i><span>Galian yang dipakai jadi timbunan: '
        f'<b>{pakai:,.2f} m³</b> ({persen_galian:.2f}% dari galian, memenuhi {persen_timbunan:.2f}% kebutuhan timbunan)</span></div>'
    ]
    if buang > 0.005:
        legenda.append(
            f'<div><i style="background:{GALIAN}"></i><span>Dibuang: <b>{buang:,.2f} m³</b></span></div>')
    if datang > 0.005:
        legenda.append(
            f'<div><i style="background:{TIMBUNAN}"></i><span>Perlu didatangkan: <b>{datang:,.2f} m³</b></span></div>')

    return rapikan_html(f"""
    <div class="cf-neraca">
      <h4>Neraca tanah</h4>
      <div class="cf-sub">Ke mana tanah galian pergi dan dari mana timbunan dipenuhi.</div>
      <div class="cf-baris">Galian {total_cut:,.2f} m³</div>
      <div class="cf-bar"><i style="width:{w(pakai):.2f}%;background:{TINTA}"></i><i style="width:{w(buang):.2f}%;background:{GALIAN}"></i></div>
      <div class="cf-baris">Timbunan {total_fill:,.2f} m³</div>
      <div class="cf-bar"><i style="width:{w(pakai):.2f}%;background:{TINTA}"></i><i style="width:{w(datang):.2f}%;background:{TIMBUNAN}"></i></div>
      <div class="cf-legenda">{''.join(legenda)}</div>
    </div>
    """)


def html_stats(df_titik, df_segmen) -> str:
    n = len(df_titik)
    panjang = float(df_titik["STA (m)"].iloc[-1])
    dh = df_titik["Beda Tinggi Δh (m)"]

    if dh.max() > 0:
        r = df_titik.loc[dh.idxmax()]
        galian_max = f"{dh.max():.2f} m"
        galian_ket = f"di {esc(r['Titik'])}, STA {r['STA (m)']:.2f}"
    else:
        galian_max, galian_ket = "tidak ada", "tidak ada titik galian"

    if dh.min() < 0:
        r = df_titik.loc[dh.idxmin()]
        timbunan_max = f"{-dh.min():.2f} m"
        timbunan_ket = f"di {esc(r['Titik'])}, STA {r['STA (m)']:.2f}"
    else:
        timbunan_max, timbunan_ket = "tidak ada", "tidak ada titik timbunan"

    nol = df_segmen["STA Nol (m)"].dropna().tolist()
    if nol:
        nol_ket = "di STA " + ", ".join(f"{v:.2f}" for v in nol[:3]) + (" dan lainnya" if len(nol) > 3 else "")
    else:
        nol_ket = "tidak ada peralihan galian ke timbunan"

    return rapikan_html(f"""
    <div class="cf-stats">
      <div><span>Panjang trase</span><b>{panjang:.2f} m</b><em>{n} titik, {n - 1} segmen</em></div>
      <div><span>Galian terdalam</span><b>{galian_max}</b><em>{galian_ket}</em></div>
      <div><span>Timbunan tertinggi</span><b>{timbunan_max}</b><em>{timbunan_ket}</em></div>
      <div><span>Titik nol</span><b>{len(nol)}</b><em>{nol_ket}</em></div>
    </div>
    """)


def tx(nama) -> str:
    """Nama titik aman untuk LaTeX."""
    bersih = "".join(c for c in str(nama) if c.isalnum())
    return bersih or "x"


def tampilkan_rincian(df_titik: pd.DataFrame, df_segmen: pd.DataFrame, B: float):
    opsi = df_segmen["Segmen"].tolist()
    k = st.selectbox("Pilih segmen yang ingin dilihat hitungannya", range(len(opsi)),
                     format_func=lambda i: opsi[i])
    a, b, seg = df_titik.iloc[k], df_titik.iloc[k + 1], df_segmen.iloc[k]
    na, nb = tx(a["Titik"]), tx(b["Titik"])
    dha, dhb = float(a["Beda Tinggi Δh (m)"]), float(b["Beda Tinggi Δh (m)"])
    La, Lb = float(a["Luas A (m²)"]), float(b["Luas A (m²)"])
    L = float(seg["L (m)"])

    st.markdown(f"**Langkah 1. Beda tinggi dan luas penampang di tiap titik** (luas = B × |Δh|, B = {B:.2f} m)")
    c1, c2 = st.columns(2)
    for kolom, t, nm, dh, A in ((c1, a, na, dha, La), (c2, b, nb, dhb, Lb)):
        with kolom:
            ket = t["Keterangan"].lower()
            st.markdown(f"Titik **{esc(t['Titik'])}** (STA {t['STA (m)']:.2f} m), {ket}")
            st.latex(rf"\Delta h_{{\text{{{nm}}}}} = {t['Elv. Tanah (m)']:.2f} - {t['Elv. Rencana (m)']:.2f} = {dh:+.2f}\ \text{{m}}")
            st.latex(rf"A_{{\text{{{nm}}}}} = {B:.2f} \times {abs(dh):.2f} = {A:.2f}\ \text{{m}}^2")

    st.markdown("**Langkah 2. Panjang segmen**")
    st.latex(rf"L = {seg['STA Akhir (m)']:.2f} - {seg['STA Awal (m)']:.2f} = {L:.2f}\ \text{{m}}")

    st.markdown(f"**Langkah 3. Volume dengan metode {seg['Metode']}**")
    if seg["Metode"] == "Piramida / Wedge":
        st.caption("Dua titik berlawanan jenis (satu galian, satu timbunan), jadi di dalam segmen ada titik nol "
                   "dan tanah dihitung sebagai dua bentuk piramida.")
        if dha > 0:
            Ag, At, ng, nt = La, Lb, na, nb
        else:
            Ag, At, ng, nt = Lb, La, nb, na
        st.latex(rf"V_{{galian}} = \frac{{A_{{\text{{{ng}}}}}^2}}{{2\,(A_{{\text{{{ng}}}}} + A_{{\text{{{nt}}}}})}}\,L"
                 rf" = \frac{{{Ag:.2f}^2}}{{2\,({Ag:.2f} + {At:.2f})}} \times {L:.2f} = {seg['V Galian (m³)']:.2f}\ \text{{m}}^3")
        st.latex(rf"V_{{timbunan}} = \frac{{A_{{\text{{{nt}}}}}^2}}{{2\,(A_{{\text{{{ng}}}}} + A_{{\text{{{nt}}}}})}}\,L"
                 rf" = \frac{{{At:.2f}^2}}{{2\,({Ag:.2f} + {At:.2f})}} \times {L:.2f} = {seg['V Timbunan (m³)']:.2f}\ \text{{m}}^3")
        st.markdown("Letak titik nol dari titik awal segmen:")
        st.latex(rf"x_0 = \frac{{A_{{\text{{{na}}}}}}}{{A_{{\text{{{na}}}}} + A_{{\text{{{nb}}}}}}}\",L"
                 rf" = \frac{{{La:.2f}}}{{{La:.2f} + {Lb:.2f}}} \times {L:.2f} = {seg['STA Nol (m)'] - seg['STA Awal (m)']:.2f}\ \text{{m}}"
                 rf" \quad (\text{{STA}}\ {seg['STA Nol (m)']:.2f})")
    else:
        st.caption("Kedua titik sejenis (atau salah satunya nol), jadi penampang dianggap berubah linear "
                   "dan volumenya dihitung dari rata-rata luas kedua ujung.")
        v = (La + Lb) / 2.0 * L
        st.latex(rf"V = \frac{{A_{{\text{{{na}}}}} + A_{{\text{{{nb}}}}}}}{{2}}\,L"
                 rf" = \frac{{{La:.2f} + {Lb:.2f}}}{{2}} \times {L:.2f} = {v:.2f}\ \text{{m}}^3")

    g, t = float(seg["V Galian (m³)"]), float(seg["V Timbunan (m³)"])
    st.info(f"Hasil segmen {seg['Segmen']}: galian {g:,.2f} m³ dan timbunan {t:,.2f} m³. "
            f"Kumulatif netto sampai segmen ini {seg['Kumulatif Netto (m³)']:+,.2f} m³.")


def tampilkan_metode():
    st.markdown("#### Cara membaca hasil")
    st.markdown(
        "- **Δh positif**: tanah asli lebih tinggi dari rencana, jadi tanah harus digali (galian).\n"
        "- **Δh negatif**: tanah asli lebih rendah dari rencana, jadi perlu ditimbun.\n"
        "- **Titik nol**: tempat garis tanah asli memotong garis rencana, di mana galian berganti timbunan.\n"
        "- **Diagram massa naik**: galian lebih banyak dari timbunan di bagian itu. Turun berarti sebaliknya."
    )
    st.markdown("#### Rumus yang dipakai")
    st.markdown("Elevasi rencana, beda tinggi, dan luas penampang di tiap titik:")
    st.latex(r"E_{rencana,i} = E_{rencana,i-1} + s \cdot \Delta x_i \qquad \Delta h_i = E_{tanah,i} - E_{rencana,i} \qquad A_i = B \cdot |\Delta h_i|")
    st.markdown("**Average End Area**, dipakai bila dua titik sejenis:")
    st.latex(r"V = \frac{A_1 + A_2}{2}\,L")
    st.markdown("**Piramida (Wedge)**, dipakai bila dua titik berlawanan jenis, dengan $A_G$ luas galian dan $A_T$ luas timbunan:")
    st.latex(r"V_{galian} = \frac{A_G^2}{2\,(A_G + A_T)}\,L \qquad V_{timbunan} = \frac{A_T^2}{2\,(A_G + A_T)}\,L \qquad x_0 = \frac{A_1}{A_1 + A_2}\,L")
    st.markdown("#### Asumsi yang dipakai")
    st.markdown(
        "- Penampang melintang berbentuk persegi panjang selebar B, tanpa talud dan tanpa kemiringan melintang.\n"
        "- Kelandaian rencana seragam sepanjang trase, dan jarak antar titik diukur horizontal sepanjang sumbu jalan.\n"
        "- Volume dihitung dalam kondisi padat di tempat, tanpa faktor kembang atau susut tanah.\n"
        "- Volume netto positif berarti surplus galian (dibuang), negatif berarti kekurangan (didatangkan)."
    )


def gaya_titik(df: pd.DataFrame):
    def warna_ket(v):
        if v == "Galian":
            return f"color:{GALIAN};font-weight:600"
        if v == "Timbunan":
            return f"color:{TIMBUNAN};font-weight:600"
        return f"color:{ABU}"

    def warna_dh(v):
        if v > 0:
            return f"color:{GALIAN}"
        if v < 0:
            return f"color:{TIMBUNAN}"
        return ""

    sty = df.style.format({
        "Jarak (m)": "{:.2f}",
        "STA (m)": "{:.2f}",
        "Elv. Tanah (m)": "{:.2f}",
        "Elv. Rencana (m)": "{:.2f}",
        "Beda Tinggi Δh (m)": "{:+.2f}",
        "Luas A (m²)": "{:.2f}",
    })
    petakan = sty.map if hasattr(sty, "map") else sty.applymap
    sty = petakan(warna_ket, subset=["Keterangan"])
    petakan = sty.map if hasattr(sty, "map") else sty.applymap
    return petakan(warna_dh, subset=["Beda Tinggi Δh (m)"])


def gaya_segmen(df: pd.DataFrame):
    return df.style.format({
        "STA Awal (m)": "{:.2f}",
        "STA Akhir (m)": "{:.2f}",
        "L (m)": "{:.2f}",
        "STA Nol (m)": "{:.2f}",
        "V Galian (m³)": "{:.2f}",
        "V Timbunan (m³)": "{:.2f}",
        "Kumulatif Netto (m³)": "{:+.2f}",
    }, na_rep="—")


# ==============================================================================
# STATE
# ==============================================================================
if "df_data" not in st.session_state:
    st.session_state.df_data = pd.DataFrame(DATA_DEFAULT)
if "versi_data" not in st.session_state:
    st.session_state.versi_data = 0
if "csv_terakhir" not in st.session_state:
    st.session_state.csv_terakhir = None

# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown("### Parameter desain")
    s_persen = st.number_input(
        "Kelandaian rencana, s (%)", value=4.50, step=0.10, format="%.2f",
        help="Naik bernilai positif (+), turun negatif (-). Dipakai menghitung elevasi rencana di tiap titik.",
    )
    B = st.number_input(
        "Lebar jalan rencana, B (m)", min_value=0.10, value=11.70, step=0.10, format="%.2f",
        help="Lebar badan jalan dalam meter. Luas penampang dihitung sebagai B × |Δh|.",
    )
    elv_awal = st.number_input(
        "Elevasi awal titik ke-1 (m)", value=492.00, step=0.10, format="%.2f",
        help="Elevasi rencana di titik pertama (misal AS1). Titik berikutnya mengikuti kelandaian s.",
    )

    st.divider()
    st.markdown("### Data survei")
    with st.expander("📖 Panduan format CSV & input data", expanded=False):
        st.markdown(
            "**1. Format File CSV:**\n"
            "- Gunakan pemisah koma (`,`) dan baris pertama berisi header wajib: `titik,jarak,elv_tanah`\n"
            "- **titik**: nama patok/stasiun (contoh: `AS1`, `AS2`, `STA 0+000`).\n"
            "- **jarak**: jarak interval (Δx) dari titik sebelumnya dalam meter (contoh: `10.00`). Baris ke-1 otomatis dianggap `0.00`.\n"
            "- **elv_tanah**: elevasi muka tanah asli hasil ukur dalam meter (contoh: `491.70`).\n\n"
            "**2. Contoh isi file CSV:**\n"
            "```csv\n"
            "titik,jarak,elv_tanah\n"
            "AS1,0.00,491.70\n"
            "AS2,8.00,492.18\n"
            "AS3,10.00,492.90\n"
            "```\n\n"
            "**3. Tips:**\n"
            "- Gunakan tanda titik (`.`) untuk angka desimal, bukan koma.\n"
            "- Untuk mulai dari tabel kosong, klik **Mulai tabel kosong** di bawah."
        )

    uploaded_csv = st.file_uploader(
        "Unggah CSV", type=["csv"],
        help="Kolom wajib: titik, jarak, elv_tanah. Jarak adalah selisih dari titik sebelumnya (m).",
    )
    if uploaded_csv is not None:
        id_csv = (uploaded_csv.name, uploaded_csv.size)
        if st.session_state.csv_terakhir != id_csv:
            try:
                df_csv = pd.read_csv(uploaded_csv)
                df_csv.columns = [c.strip().lower() for c in df_csv.columns]
                if {"titik", "jarak", "elv_tanah"}.issubset(df_csv.columns):
                    df_csv = df_csv[["titik", "jarak", "elv_tanah"]].copy()
                    df_csv["jarak"] = pd.to_numeric(df_csv["jarak"], errors="coerce")
                    df_csv["elv_tanah"] = pd.to_numeric(df_csv["elv_tanah"], errors="coerce")
                    st.session_state.df_data = df_csv
                    st.session_state.versi_data += 1
                    st.session_state.csv_terakhir = id_csv
                    st.success(f"CSV dimuat: {len(df_csv)} baris.")
                else:
                    st.error("Kolom CSV wajib: titik, jarak, elv_tanah.")
            except Exception as e:
                st.error(f"CSV tidak bisa dibaca: {e}")
    else:
        st.session_state.csv_terakhir = None

    st.download_button(
        "Unduh contoh format CSV",
        data=pd.DataFrame(DATA_DEFAULT).to_csv(index=False, float_format="%.2f").encode("utf-8"),
        file_name="contoh_data_survei.csv",
        mime="text/csv",
        width="stretch",
    )
    if st.button("Mulai tabel kosong (input baru)", width="stretch"):
        st.session_state.df_data = pd.DataFrame([
            {"titik": "AS1", "jarak": 0.00, "elv_tanah": 0.00},
            {"titik": "AS2", "jarak": 10.00, "elv_tanah": 0.00},
        ])
        st.session_state.versi_data += 1
        st.rerun()
    if st.button("Pakai data contoh (Bab IV)", width="stretch"):
        st.session_state.df_data = pd.DataFrame(DATA_DEFAULT)
        st.session_state.versi_data += 1
        st.rerun()

# ==============================================================================
# HALAMAN UTAMA
# ==============================================================================
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(html_kop(s_persen, B, elv_awal), unsafe_allow_html=True)

with st.expander("🧭 Panduan Penggunaan Pertama Kali (Klik untuk membuka/menutup)", expanded=True):
    st.markdown(html_panduan_awal(), unsafe_allow_html=True)
    st.markdown(
        "**Penjelasan Kolom Input Data Survei:**\n"
        "- **Titik**: Nama atau kode patok survei secara berurutan dari awal hingga akhir trase (contoh: `AS1`, `AS2`, `AS3`).\n"
        "- **Jarak Δx (m)**: Jarak mendatar **dari titik sebelumnya** ke titik tersebut (bukan jarak kumulatif/STA). Untuk titik pertama otomatis dihitung `0.00 m`.\n"
        "- **Elv. Tanah (m)**: Ketinggian/elevasi permukaan tanah asli di titik tersebut dalam satuan meter (contoh: `491.70`)."
    )

hasil_box = st.container()

tab_data, tab_grafik, tab_titik, tab_segmen, tab_rincian, tab_metode = st.tabs([
    "Data survei", "Grafik volume", "Tabel titik", "Tabel segmen", "Rincian hitung", "Metode dan asumsi",
])

with tab_data:
    st.info(
        "💡 **Cara mengisi tabel:** Klik dua kali pada sel untuk mengubah angka (gunakan tanda titik `.` untuk desimal). "
        "Arahkan kursor ke bagian bawah tabel dan klik ikon **`+`** untuk menambah baris titik baru, "
        "atau centang kotak di sebelah kiri baris lalu tekan ikon tempat sampah untuk menghapus baris."
    )
    df_edited = st.data_editor(
        st.session_state.df_data,
        num_rows="dynamic",
        width="stretch",
        key=f"editor_{st.session_state.versi_data}",
        column_config={
            "titik": st.column_config.TextColumn(
                "Titik",
                help="Nama/kode patok survei (contoh: AS1, AS2)",
                required=True,
            ),
            "jarak": st.column_config.NumberColumn(
                "Jarak Δx (m)",
                help="Jarak interval dari titik sebelumnya dalam meter (baris 1 otomatis 0.00 m)",
                min_value=0.00,
                step=0.10,
                format="%.2f",
                required=True,
            ),
            "elv_tanah": st.column_config.NumberColumn(
                "Elv. Tanah (m)",
                help="Elevasi muka tanah asli hasil pengukuran dalam meter",
                step=0.01,
                format="%.2f",
                required=True,
            ),
        },
    )

try:
    df_titik, df_segmen, total_cut, total_fill, netto, status = hitung_cut_and_fill(
        df_edited, s_persen, B, elv_awal
    )
    ok, pesan = True, ""
except Exception as err:
    ok, pesan = False, str(err)

with hasil_box:
    if ok:
        jml_galian = int((df_titik["Keterangan"] == "Galian").sum())
        jml_timbunan = int((df_titik["Keterangan"] == "Timbunan").sum())

        kiri, kanan = st.columns([1.15, 1])
        with kiri:
            st.markdown(html_papan(total_cut, total_fill, netto, jml_galian, jml_timbunan),
                        unsafe_allow_html=True)
        with kanan:
            st.markdown(html_neraca(total_cut, total_fill, netto), unsafe_allow_html=True)

        st.markdown(html_stats(df_titik, df_segmen), unsafe_allow_html=True)

        st.markdown("#### Profil memanjang")
        fig_profil = buat_grafik_profil(df_titik, df_segmen, s_persen)
        st.pyplot(fig_profil, clear_figure=True)
        plt.close(fig_profil)
        st.caption("Merah adalah galian, hijau tua adalah timbunan, dan belah ketupat kuning menandai titik nol. "
                   "Tabel di bawah grafik memuat elevasi, Δh, dan volume tiap segmen pada stasiun yang sama.")
    else:
        st.error(f"Perhitungan belum bisa dijalankan. {pesan}")
        st.caption("Perbaiki data di tab Data survei, hasilnya akan langsung muncul di sini.")

if ok:
    with tab_grafik:
        st.markdown("#### Diagram massa")
        fig_massa = buat_grafik_massa(df_segmen)
        st.pyplot(fig_massa, clear_figure=True)
        plt.close(fig_massa)
        st.caption("Kurva naik berarti galian lebih banyak dari timbunan pada bagian itu, kurva turun berarti sebaliknya. "
                   "Nilai akhir kurva sama dengan volume netto seluruh trase.")

        st.markdown("#### Volume per segmen")
        fig_segmen = buat_grafik_segmen(df_segmen)
        st.pyplot(fig_segmen, clear_figure=True)
        plt.close(fig_segmen)
        st.caption("Galian digambar ke atas, timbunan ke bawah, dan belah ketupat hitam menunjukkan netto tiap segmen.")

    with tab_titik:
        st.dataframe(gaya_titik(df_titik), width="stretch", hide_index=True)
        st.download_button(
            "Unduh tabel titik (CSV)",
            data=df_titik.to_csv(index=False, float_format="%.2f").encode("utf-8"),
            file_name="hasil_titik_cut_and_fill.csv",
            mime="text/csv",
        )

    with tab_segmen:
        st.dataframe(gaya_segmen(df_segmen), width="stretch", hide_index=True)
        st.download_button(
            "Unduh tabel segmen (CSV)",
            data=df_segmen.to_csv(index=False, float_format="%.2f").encode("utf-8"),
            file_name="hasil_cut_and_fill.csv",
            mime="text/csv",
        )

    with tab_rincian:
        tampilkan_rincian(df_titik, df_segmen, B)
else:
    for tab in (tab_grafik, tab_titik, tab_segmen, tab_rincian):
        with tab:
            st.info("Belum ada hasil. Lengkapi data di tab Data survei terlebih dahulu.")

with tab_metode:
    tampilkan_metode()
