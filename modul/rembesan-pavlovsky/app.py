
import math
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import streamlit.components.v1 as components

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Pavlovsky | Seepage Analysis",
    page_icon="💧",
    layout="wide"
)

# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: #F3F6FA;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.hero {
    background: linear-gradient(115deg, #183B56 0%, #245B70 65%, #287F80 100%);
    padding: 35px 38px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(24,59,86,0.12);
}

.hero-label {
    color: #A9E6DC;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.hero h1 {
    color: white;
    font-size: 35px;
    font-weight: 800;
    margin: 0;
    letter-spacing: 1px;
}

.hero-subtitle {
    color: #E0EDF2;
    font-size: 16px;
    font-weight: 600;
    margin-top: 5px;
}

.hero-description {
    color: #D1E2E9;
    font-size: 13px;
    margin-top: 14px;
    line-height: 1.8;
}

.section-heading {
    color: #193B55;
    font-size: 20px;
    font-weight: 800;
    margin-top: 15px;
    margin-bottom: 5px;
}

.section-caption {
    color: #8292A2;
    font-size: 12px;
    margin-bottom: 18px;
}

div[data-testid="stForm"] {
    background: white;
    padding: 25px;
    border-radius: 17px;
    border: 1px solid #E4EAF0;
    box-shadow: 0 4px 15px rgba(30,60,80,0.035);
}

div[data-testid="stFormSubmitButton"] button {
    background: #247B7B;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 48px;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: #195F64;
    color: white;
}

div[data-testid="stNumberInput"] input {
    border-radius: 9px;
}

.metric-card {
    background: white;
    border: 1px solid #E5EAF0;
    border-radius: 15px;
    padding: 19px;
    min-height: 118px;
    box-shadow: 0 3px 12px rgba(30,60,80,0.035);
}

.metric-label {
    color: #7C8D9E;
    font-size: 12px;
    font-weight: 600;
}

.metric-value {
    color: #193B55;
    font-size: 25px;
    font-weight: 800;
    margin-top: 10px;
}

.metric-unit {
    color: #9AA8B5;
    font-size: 11px;
    margin-top: 3px;
}

.result-banner {
    background: linear-gradient(110deg, #193F59, #247B7B);
    padding: 25px 28px;
    border-radius: 16px;
    color: white;
    margin-top: 15px;
    margin-bottom: 20px;
}

.result-banner-label {
    color: #C5E8E3;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.result-banner-value {
    color: #83E5D3;
    font-size: 34px;
    font-weight: 800;
    margin-top: 7px;
}

.result-banner-description {
    color: #D6E8E9;
    font-size: 12px;
    margin-top: 5px;
}

.info-card {
    background: #E9F3F5;
    border-left: 4px solid #318B8A;
    padding: 15px 18px;
    border-radius: 8px;
    color: #31596A;
    font-size: 13px;
    line-height: 1.7;
    margin: 12px 0 18px 0;
}

.guide-card {
    background: white;
    border: 1px solid #E4EAF0;
    border-radius: 13px;
    padding: 19px;
    min-height: 145px;
    margin-bottom: 12px;
}

.guide-number {
    color: #247B7B;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1px;
}

.guide-title {
    color: #193B55;
    font-size: 15px;
    font-weight: 800;
    margin-top: 9px;
    margin-bottom: 7px;
}

.guide-description {
    color: #718396;
    font-size: 12px;
    line-height: 1.7;
}

.footer {
    text-align: center;
    color: #8797A6;
    font-size: 11px;
    padding: 25px 10px;
    border-top: 1px solid #E1E8EE;
    margin-top: 40px;
}

div[data-testid="stExpander"] {
    background: white;
    border: 1px solid #E4EAF0;
    border-radius: 12px;
}

.stDownloadButton button {
    background: #E8F2F3;
    color: #205E68;
    border: 1px solid #C9E0E1;
    border-radius: 9px;
    font-weight: 700;
}

.stDownloadButton button:hover {
    background: #D5E9E9;
    color: #194D56;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <div class="hero-label">CIVIL ENGINEERING · COMPUTATIONAL PROJECT</div>
    <h1>💧 PAVLOVSKY</h1>
    <div class="hero-subtitle">Soil Dam Seepage Analysis</div>
    <div class="hero-description">
        Aplikasi analisis rembesan bendungan tanah menggunakan
        Metode Pavlovsky dengan pendekatan Trial and Error.
        <br><br>
        Masukkan parameter bendungan dan tentukan pengaturan
        iterasi untuk memperoleh hasil perhitungan.
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 4. ANIMATED DAM ILLUSTRATION
# ==========================================

st.markdown("""
<div class="section-heading">01. Ilustrasi Penampang Bendungan</div>
<div class="section-caption">
    Skema penampang bendungan tanah.
</div>
""", unsafe_allow_html=True)

dam_svg = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    padding: 10px;
    background: transparent;
    font-family: Arial, sans-serif;
}

.diagram {
    width: 100%;
    max-width: 1000px;
    margin: auto;
    background: #ffffff;
    border: 1px solid #e5eaf0;
    border-radius: 16px;
    overflow: hidden;
}

svg {
    display: block;
    width: 100%;
    height: auto;
}

/* WATER WAVE ANIMATION */

.wave {
    fill: none;
    stroke: #FFFFFF;
    stroke-width: 2.5;
    stroke-linecap: round;
    opacity: 0.85;
    animation: waveMove 3s ease-in-out infinite alternate;
}

.wave2 {
    animation-delay: 1s;
}

.wave3 {
    animation-delay: 1.7s;
}

@keyframes waveMove {
    from {
        transform: translateX(-9px);
    }
    to {
        transform: translateX(12px);
    }
}

/* SEEPAGE FLOW ANIMATION */

.seepage {
    fill: none;
    stroke: #168FC1;
    stroke-width: 4;
    stroke-dasharray: 10 9;
    stroke-linecap: round;
    animation: flowMove 1.2s linear infinite;
}

@keyframes flowMove {
    to {
        stroke-dashoffset: -38;
    }
}

/* WATER OUTLET ANIMATION */

.outlet {
    fill: none;
    stroke: #168FC1;
    stroke-width: 3;
    stroke-linecap: round;
    stroke-dasharray: 5 5;
    animation: outletFlow 1s linear infinite;
}

@keyframes outletFlow {
    to {
        stroke-dashoffset: -20;
    }
}

/* DOWNSTREAM RIPPLE ANIMATION */

.ripple {
    fill: none;
    stroke: #49B5D3;
    stroke-width: 2;
    opacity: 0;
    transform-box: fill-box;
    transform-origin: center;
    animation: rippleEffect 2s ease-out infinite;
}

.ripple:nth-child(2) {
    animation-delay: 0.7s;
}

.ripple:nth-child(3) {
    animation-delay: 1.4s;
}

@keyframes rippleEffect {
    0% {
        opacity: 0;
        transform: scaleX(0.5);
    }

    40% {
        opacity: 0.8;
    }

    100% {
        opacity: 0;
        transform: scaleX(1.5);
    }
}

</style>
</head>

<body>
<div class="diagram">

<svg viewBox="0 0 1000 430"
     xmlns="http://www.w3.org/2000/svg">

<defs>

    <linearGradient id="waterFill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#9BDCF1"/>
        <stop offset="100%" stop-color="#D8F1F9"/>
    </linearGradient>

    <linearGradient id="damFill" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#E3C99F"/>
        <stop offset="100%" stop-color="#B28B5D"/>
    </linearGradient>

    <pattern id="soilTexture" width="20" height="20"
             patternUnits="userSpaceOnUse">
        <circle cx="5" cy="5" r="1" fill="#98784F" opacity="0.25"/>
        <circle cx="15" cy="14" r="1" fill="#98784F" opacity="0.25"/>
    </pattern>

    <clipPath id="damClip">
        <polygon points="340,330 440,100 560,100 660,330"/>
    </clipPath>

    <clipPath id="waterClip">
        <path d="M75 170 L409.57 170 L340 330 L75 330 Z"/>
    </clipPath>

    <marker id="dimensionArrow"
            markerWidth="7" markerHeight="7"
            refX="3.5" refY="3.5"
            orient="auto-start-reverse">
        <path d="M0 0 L7 3.5 L0 7 Z" fill="#526879"/>
    </marker>

</defs>

<!-- BACKGROUND -->
<rect width="1000" height="430" fill="#ffffff"/>

<!-- FOUNDATION -->
<rect x="70" y="330" width="860" height="65"
      fill="#E9DFCE"/>

<rect x="70" y="330" width="860" height="65"
      fill="url(#soilTexture)"/>

<line x1="70" y1="330" x2="930" y2="330"
      stroke="#9B815E" stroke-width="2"/>

<!-- WATER BODY -->
<path d="M75 170 L409.57 170 L340 330 L75 330 Z"
      fill="url(#waterFill)"/>

<!-- WATER SURFACE -->
<line x1="75" y1="170" x2="409.57" y2="170"
      stroke="#2396BB"
      stroke-width="3"/>

<!-- ANIMATED WAVES -->
<g clip-path="url(#waterClip)">

    <path class="wave"
          d="M100 200 Q120 190 140 200 T180 200 T220 200 T260 200"/>

    <path class="wave wave2"
          d="M170 235 Q190 225 210 235 T250 235 T290 235"/>

    <path class="wave wave3"
          d="M100 275 Q120 265 140 275 T180 275 T220 275"/>

</g>

<!-- SYMMETRICAL TRAPEZOID DAM -->
<polygon points="340,330 440,100 560,100 660,330"
         fill="url(#damFill)"
         stroke="#8F704D"
         stroke-width="2.5"/>

<!-- DAM TEXTURE -->
<rect x="335" y="95" width="330" height="240"
      fill="url(#soilTexture)"
      clip-path="url(#damClip)"/>

<!-- CREST -->
<line x1="440" y1="100" x2="560" y2="100"
      stroke="#80603E"
      stroke-width="5"
      stroke-linecap="round"/>

<!-- ANIMATED SEEPAGE FLOW -->
<path class="seepage"
      d="M410 170
         C445 190 465 215 500 240
         C540 270 590 300 635 318"/>

<!-- SEEPAGE OUTLET -->
<path class="outlet"
      d="M635 318 Q650 324 665 330"/>

<!-- DOWNSTREAM WATER RIPPLE -->
<g>
    <ellipse class="ripple"
             cx="680" cy="330"
             rx="17" ry="4"/>

    <ellipse class="ripple"
             cx="680" cy="330"
             rx="24" ry="5"/>

    <ellipse class="ripple"
             cx="680" cy="330"
             rx="31" ry="6"/>
</g>

<!-- H DIMENSION -->
<line x1="285" y1="170" x2="285" y2="330"
      stroke="#526879"
      stroke-width="1.5"
      marker-start="url(#dimensionArrow)"
      marker-end="url(#dimensionArrow)"/>

<line x1="285" y1="170" x2="409.57" y2="170"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<line x1="285" y1="330" x2="340" y2="330"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<text x="270" y="255"
      fill="#176B8A"
      font-size="19"
      font-weight="bold"
      text-anchor="end">H</text>

<!-- Hd DIMENSION -->
<line x1="715" y1="100" x2="715" y2="330"
      stroke="#526879"
      stroke-width="1.5"
      marker-start="url(#dimensionArrow)"
      marker-end="url(#dimensionArrow)"/>

<line x1="560" y1="100" x2="715" y2="100"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<line x1="660" y1="330" x2="715" y2="330"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<text x="735" y="220"
      fill="#28475B"
      font-size="19"
      font-weight="bold">Hd</text>

<!-- B DIMENSION -->
<line x1="440" y1="65" x2="560" y2="65"
      stroke="#526879"
      stroke-width="1.5"
      marker-start="url(#dimensionArrow)"
      marker-end="url(#dimensionArrow)"/>

<line x1="440" y1="65" x2="440" y2="100"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<line x1="560" y1="65" x2="560" y2="100"
      stroke="#94A3B8"
      stroke-dasharray="4 4"/>

<text x="500" y="53"
      fill="#28475B"
      font-size="19"
      font-weight="bold"
      text-anchor="middle">B</text>

</svg>

</div>
</body>
</html>
"""

components.html(
    dam_svg,
    height=450,
    scrolling=False
)

# ==========================================
# 5. USER GUIDE
# ==========================================

st.markdown("""
<div class="section-heading">02. Panduan Penggunaan Aplikasi</div>
<div class="section-caption">
    Panduan singkat untuk membantu pengguna mengoperasikan aplikasi.
</div>
""", unsafe_allow_html=True)

panduan = [
    (
        "01",
        "Akses Aplikasi",
        "Buka tautan web aplikasi Pavlovsky melalui browser pada perangkat Anda."
    ),
    (
        "02",
        "Masukkan Parameter",
        "Isi data geometri bendungan dan karakteristik tanah pada kolom input."
    ),
    (
        "03",
        "Atur Perhitungan",
        "Tentukan nilai awal h1, toleransi kesalahan, interval kenaikan, dan iterasi maksimum."
    ),
    (
        "04",
        "Jalankan Aplikasi",
        "Tekan tombol Mulai Perhitungan untuk memproses data yang telah dimasukkan."
    ),
    (
        "05",
        "Amati Hasil",
        "Periksa tabel iterasi, hasil perhitungan, dan grafik yang ditampilkan."
    ),
    (
        "06",
        "Unduh Data",
        "Tekan tombol Download Data Iterasi untuk menyimpan hasil dalam format CSV."
    )
]

for i in range(0, len(panduan), 2):

    col1, col2 = st.columns(2)

    for col, item in zip([col1, col2], panduan[i:i+2]):

        with col:

            st.markdown(f"""
            <div class="guide-card">
                <div class="guide-number">STEP {item[0]}</div>
                <div class="guide-title">{item[1]}</div>
                <div class="guide-description">{item[2]}</div>
            </div>
            """, unsafe_allow_html=True)

st.divider()

# ==========================================
# 6. INPUT PARAMETERS
# ==========================================

st.markdown("""
<div class="section-heading">03. Input Parameter</div>
<div class="section-caption">
    Masukkan data teknis bendungan dan pengaturan perhitungan.
</div>
""", unsafe_allow_html=True)

with st.form("calculation_form"):

    st.markdown("### 🏗️ Geometri Bendungan")

    c1, c2, c3 = st.columns(3)

    with c1:
        H = st.number_input(
            "Tinggi muka air hulu, H (m)",
            min_value=0.000001,
            value=32.0,
            step=0.5
        )

    with c2:
        Hd = st.number_input(
            "Tinggi bendungan, Hd (m)",
            min_value=0.000001,
            value=35.0,
            step=0.5
        )

    with c3:
        B = st.number_input(
            "Lebar puncak bendungan, B (m)",
            min_value=0.000001,
            value=7.0,
            step=0.5
        )

    c4, c5 = st.columns(2)

    with c4:
        cot_beta1 = st.number_input(
            "Kemiringan lereng hulu, cot β1",
            min_value=0.000001,
            value=2.5,
            step=0.1
        )

    with c5:
        cot_beta2 = st.number_input(
            "Kemiringan lereng hilir, cot β2",
            min_value=0.000001,
            value=2.5,
            step=0.1
        )

    st.divider()

    st.markdown("### 🌱 Karakteristik Tanah")

    k = st.number_input(
        "Koefisien permeabilitas, k (m/detik)",
        min_value=0.000000001,
        value=0.000004,
        format="%.9f"
    )

    st.divider()

    st.markdown("### ⚙️ Pengaturan Iterasi")

    c6, c7 = st.columns(2)

    with c6:

        h1_awal = st.number_input(
            "Nilai awal h1 (m)",
            min_value=0.000001,
            value=0.5,
            step=0.5
        )

        epsilon = st.number_input(
            "Toleransi kesalahan ε (m)",
            min_value=0.000001,
            value=0.02,
            format="%.4f"
        )

    with c7:

        interval_h1 = st.number_input(
            "Interval kenaikan h1 (m)",
            min_value=0.000001,
            value=0.1,
            step=0.1,
            format="%.4f"
        )

        iterasi_maks = st.number_input(
            "Iterasi maksimum",
            min_value=1,
            value=1000,
            step=100
        )

    st.markdown("""
    <div class="info-card">
    <b>Petunjuk pengaturan iterasi</b><br>
    Interval kenaikan h1 dapat ditentukan sendiri oleh pengguna.
    Semakin kecil interval, semakin rapat nilai h1 yang diperiksa,
    sehingga jumlah iterasi yang diperlukan dapat bertambah.
    </div>
    """, unsafe_allow_html=True)

    calculate = st.form_submit_button(
        "🔍  MULAI PERHITUNGAN",
        use_container_width=True
    )

# ==========================================
# 7. CALCULATION PROCESS
# ==========================================

if calculate:

    if H > Hd:

        st.error(
            "Tinggi muka air hulu (H) tidak boleh melebihi "
            "tinggi bendungan (Hd)."
        )

    elif not (0 < h1_awal < Hd):

        st.error(
            "Nilai awal h1 harus memenuhi ketentuan 0 < h1 < Hd."
        )

    else:

        h1 = float(h1_awal)
        kenaikan = float(interval_h1)

        iterasi = 0
        solusi = False
        kesalahan_perhitungan = False

        hasil = []

        h2 = None
        q = None
        h21 = None
        h22 = None
        e = None

        # ==================================
        # PAVLOVSKY TRIAL AND ERROR
        # ==================================

        while h1 < Hd and iterasi < iterasi_maks:

            try:

                h21 = (
                    (B / cot_beta2) + Hd
                    - math.sqrt(
                        ((B / cot_beta2) + Hd) ** 2 - h1 ** 2
                    )
                )

                h22 = (
                    (cot_beta2 / cot_beta1)
                    * (H - h1)
                    * math.log(Hd / (Hd - h1))
                )

                e = abs(h21 - h22)

            except (
                ValueError,
                ZeroDivisionError,
                OverflowError
            ):

                kesalahan_perhitungan = True
                break

            memenuhi = e <= epsilon

            hasil.append({
                "Iterasi": iterasi + 1,
                "h1 (m)": h1,
                "h21 (m)": h21,
                "h22 (m)": h22,
                "e (m)": e,
                "Keterangan": (
                    "Memenuhi toleransi"
                    if memenuhi else "Belum memenuhi"
                )
            })

            if memenuhi:

                h2 = (h21 + h22) / 2
                q = (k * h2) / cot_beta2

                solusi = True
                break

            h1 = round(h1 + kenaikan, 10)
            iterasi += 1

        # ==================================
        # 8. ITERATION HISTORY
        # ==================================

        st.divider()

        st.markdown("""
        <div class="section-heading">04. Riwayat Iterasi</div>
        <div class="section-caption">
            Rekaman proses pencarian solusi menggunakan metode Trial and Error.
        </div>
        """, unsafe_allow_html=True)

        if hasil:

            df = pd.DataFrame(hasil)

            st.dataframe(
                df.style.format({
                    "h1 (m)": "{:.4f}",
                    "h21 (m)": "{:.4f}",
                    "h22 (m)": "{:.4f}",
                    "e (m)": "{:.6f}"
                }),
                use_container_width=True,
                hide_index=True,
                height=420
            )

            col_a, col_b = st.columns(2)

            with col_a:
                st.caption(f"Jumlah iterasi: {len(hasil)}")

            with col_b:
                st.caption(
                    f"Interval yang digunakan: {interval_h1:g} m"
                )

        # ==================================
        # 9. RESULT SUMMARY
        # ==================================

        st.divider()

        st.markdown("""
        <div class="section-heading">05. Hasil Perhitungan</div>
        <div class="section-caption">
            Ringkasan hasil analisis rembesan bendungan tanah.
        </div>
        """, unsafe_allow_html=True)

        if solusi:

            st.success(
                "Solusi ditemukan. Selisih kesalahan telah memenuhi toleransi."
            )

            def metric_card(label, value, unit):

                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                    <div class="metric-unit">{unit}</div>
                </div>
                """, unsafe_allow_html=True)

            a, b, c = st.columns(3)

            with a:
                metric_card(
                    "Kedalaman h1",
                    f"{h1:.4f}",
                    "meter"
                )

            with b:
                metric_card(
                    "Kedalaman h21",
                    f"{h21:.4f}",
                    "meter"
                )

            with c:
                metric_card(
                    "Kedalaman h22",
                    f"{h22:.4f}",
                    "meter"
                )

            st.write("")

            a, b, c = st.columns(3)

            with a:
                metric_card(
                    "Kedalaman h2",
                    f"{h2:.4f}",
                    "meter"
                )

            with b:
                metric_card(
                    "Selisih kesalahan",
                    f"{e:.6f}",
                    "meter"
                )

            with c:
                metric_card(
                    "Jumlah iterasi",
                    str(len(hasil)),
                    "iterasi"
                )

            st.markdown(f"""
            <div class="result-banner">
                <div class="result-banner-label">
                    FINAL SEEPAGE DISCHARGE
                </div>
                <div class="result-banner-value">
                    {q:.4e}
                </div>
                <div class="result-banner-description">
                    Debit rembesan per satuan lebar,
                    q (m²/detik per meter lebar bendungan)
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="info-card">
            <b>Interpretasi debit rembesan</b><br>
            Tidak ada satu angka batas debit rembesan yang otomatis berlaku
            untuk semua bendungan. Hasil perlu dinilai berdasarkan kriteria
            desain dan kondisi bendungan, termasuk jenis tanah, geometri,
            kondisi fondasi, sistem drainase, gradien hidraulik, serta potensi
            erosi internal (piping). Karena itu, angka debit tidak bisa
            langsung dinyatakan aman atau tidak aman tanpa konteks desain.
            </div>
            """, unsafe_allow_html=True)

            with st.expander(
                "Bagaimana memahami satuan dan batas debit rembesan?"
            ):

                st.markdown("""
                **Satuan hasil program**

                Dengan k dalam m/detik dan h2 dalam meter, persamaan
                `q = (k × h2) / cot β2` menghasilkan debit per satuan
                lebar dengan satuan **m²/detik** (setara m³/detik
                per meter lebar).

                **Apakah debit tertentu dapat diterima?**

                Tidak dapat diputuskan hanya dari angka debit.
                Perlu dipastikan terlebih dahulu apakah angka tersebut
                merupakan debit total (m³/detik) atau debit per satuan
                lebar (m²/detik), lalu dibandingkan dengan kriteria
                desain dan evaluasi keamanan bendungan yang relevan.

                Program ini menghitung debit rembesan berdasarkan
                persamaan yang diterapkan. Program tidak dengan sendirinya
                menyatakan bendungan aman atau tidak aman.
                """)

            # ==================================
            # CONVERGENCE GRAPH
            # ==================================

            st.markdown("### 📈 Grafik Konvergensi")

            st.caption(
                "Perbandingan nilai h21 dan h22 terhadap perubahan h1."
            )

            grafik = go.Figure()

            grafik.add_trace(go.Scatter(
                x=df["h1 (m)"],
                y=df["h21 (m)"],
                mode="lines+markers",
                name="h21",
                line=dict(
                    color="#247B7B",
                    width=3
                ),
                marker=dict(size=7)
            ))

            grafik.add_trace(go.Scatter(
                x=df["h1 (m)"],
                y=df["h22 (m)"],
                mode="lines+markers",
                name="h22",
                line=dict(
                    color="#E5A34D",
                    width=3
                ),
                marker=dict(size=7)
            ))

            grafik.update_layout(
                template="plotly_white",
                height=420,
                xaxis_title="Nilai h1 (m)",
                yaxis_title="Kedalaman aliran (m)",
                hovermode="x unified",
                legend=dict(
                    orientation="h",
                    y=1.12
                ),
                margin=dict(
                    l=20,
                    r=20,
                    t=35,
                    b=20
                )
            )

            st.plotly_chart(
                grafik,
                use_container_width=True
            )

            # ==================================
            # DOWNLOAD DATA
            # ==================================

            st.markdown("### 📥 Unduh Hasil")

            csv = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="⬇️ DOWNLOAD DATA ITERASI (CSV)",
                data=csv,
                file_name="hasil_iterasi_pavlovsky.csv",
                mime="text/csv",
                use_container_width=True
            )

        elif not kesalahan_perhitungan:

            st.warning(
                "Solusi tidak ditemukan dalam proses iterasi."
            )

            if h1 >= Hd:

                st.write(
                    "Pencarian berhenti karena nilai h1 "
                    "telah mencapai atau melebihi Hd."
                )

            else:

                st.write(
                    "Jumlah iterasi maksimum tercapai "
                    "sebelum toleransi kesalahan terpenuhi."
                )

        else:

            st.error(
                "Perhitungan terhenti karena nilai yang dimasukkan "
                "menghasilkan operasi matematika yang tidak valid. "
                "Periksa kembali parameter."
            )

# ==========================================
# 10. ABOUT THE APPLICATION
# ==========================================

st.divider()

with st.expander("ℹ️ Tentang Aplikasi dan Metode Pavlovsky"):

    st.markdown("""
    ### Pavlovsky — Soil Dam Seepage Analysis

    Aplikasi ini dikembangkan untuk membantu analisis
    rembesan pada bendungan tanah menggunakan Metode Pavlovsky.

    **Metode perhitungan**

    Program menggunakan pendekatan Trial and Error dengan
    membandingkan nilai kedalaman aliran h21 dan h22 pada
    setiap percobaan nilai h1.

    **Kriteria penghentian**

    Proses iterasi dihentikan apabila selisih absolut
    antara h21 dan h22 telah memenuhi toleransi kesalahan
    yang ditentukan pengguna, atau ketika batas iterasi tercapai.

    **Debit rembesan**

    Debit dihitung menggunakan persamaan:

    `q = (k × h2) / cot β2`

    Nilai q merupakan debit per satuan lebar,
    bukan debit total bendungan.
    """)

# ==========================================
# 11. FOOTER
# ==========================================

st.markdown("""
<div class="footer">
    <b>PAVLOVSKY | SOIL DAM SEEPAGE ANALYSIS</b>
    <br>
    Civil Engineering Computational Application
    <br>
    Engineering · Numerical Computation · Soil Mechanics
</div>
""", unsafe_allow_html=True)
