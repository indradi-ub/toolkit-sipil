import streamlit as st
import pandas as pd

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="HydroCalc - Estimasi Curah Hujan Hilang",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. INISIALISASI STATE METODE AKTIF (AWALNYA BELUM DIPILIH / None)
DAFTAR_METODE = [
    "1. Metode Rata-Rata Aritmatika (Arithmetic Mean Method)",
    "2. Metode Rasio Normal (Normal Ratio Method)",
    "3. Metode Inverse Square Distance (ISD)"
]

if "metode" not in st.session_state:
    st.session_state.metode = None
elif st.session_state.metode is not None and st.session_state.metode not in DAFTAR_METODE:
    st.session_state.metode = None

# 3. CUSTOM CSS (BANNER HEADER + BADGE SYARAT METODE)
st.markdown("""
    <style>
    /* Hilangkan sidebar sebelah kiri */
    section[data-testid="stSidebar"],
    button[data-testid="collapsedControl"] {
        display: none !important;
    }

    /* Kotak Banner Biru */
    .hero-banner {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        padding: 2rem 2.2rem;
        border-radius: 16px;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
        margin-bottom: 1.5rem;
        text-align: center;
    }

    .hero-title {
        color: #ffffff !important;
        margin: 0 0 0.5rem 0 !important;
        font-size: 2.2rem !important;
        font-weight: 700 !important;
    }

    .hero-desc {
        color: #d1e8ff !important;
        font-size: 1.02rem !important;
        margin: 0 auto !important;
        max-width: 780px;
    }

    /* Badge syarat pada masing-masing kartu metode */
    .syarat-badge {
        display: inline-block;
        background-color: rgba(56, 189, 248, 0.15);
        color: #0284c7;
        border: 1px solid rgba(56, 189, 248, 0.45);
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.7rem;
    }

    .card-desc {
        font-size: 0.92rem;
        line-height: 1.5;
        min-height: 78px;
    }
    </style>
""", unsafe_allow_html=True)

# 4. HEADER UTAMA
st.markdown("""
    <div class="hero-banner">
        <h1 class="hero-title">🌧️ HydroCalc: Estimasi Curah Hujan Hilang</h1>
        <p class="hero-desc">
            Alat bantu analisis hidrologi untuk melengkapi data curah hujan yang kosong pada Stasiun X
            berdasarkan data stasiun pembanding di sekitarnya (A, B, dan C).
        </p>
    </div>
""", unsafe_allow_html=True)

# 5. BAGIAN INFORMASI KETIGA METODE (DITAMPILKAN TERLEBIH DAHULU)
st.subheader("📚 Kenali & Pilih Metode Hidrologi")
st.caption("Pelajari syarat dan rumus dari ketiga metode di bawah ini terlebih dahulu, lalu klik tombol **Pilih Metode** yang sesuai dengan kondisi data Anda.")

col_m1, col_m2, col_m3 = st.columns(3)

# Kartu Informasi Metode 1
with col_m1:
    with st.container(border=True):
        st.markdown("#### 📊 1. Metode Rata-Rata Aritmatika")
        st.caption("*(Arithmetic Mean Method)*")
        st.markdown('<span class="syarat-badge">Syarat: Selisih Normal Tahunan ≤ 10%</span>', unsafe_allow_html=True)
        st.markdown(
            '<p class="card-desc">Cocok digunakan apabila stasiun pembanding (A, B, C) memiliki '
            'karakteristik iklim seragam dan perbedaan curah hujan normal tahunannya tidak lebih '
            'dari <b>10%</b> terhadap Stasiun X.</p>',
            unsafe_allow_html=True
        )
        st.latex(r"P_X = \frac{P_A + P_B + P_C}{3}")

        is_m1 = st.session_state.metode == DAFTAR_METODE[0]
        if st.button(
            "✅ Metode Sedang Dipilih" if is_m1 else "Pilih Metode Rata-Rata Aritmatika",
            key="btn_m1",
            type="primary" if is_m1 else "secondary",
            use_container_width=True
        ):
            st.session_state.metode = DAFTAR_METODE[0]
            st.rerun()

# Kartu Informasi Metode 2
with col_m2:
    with st.container(border=True):
        st.markdown("#### ⚖️ 2. Metode Rasio Normal")
        st.caption("*(Normal Ratio Method)*")
        st.markdown('<span class="syarat-badge">Syarat: Selisih Normal Tahunan > 10%</span>', unsafe_allow_html=True)
        st.markdown(
            '<p class="card-desc">Digunakan apabila perbedaan curah hujan normal tahunan antar '
            'stasiun <b>lebih dari 10%</b>. Perhitungan membobotkan curah hujan tahunan dengan '
            'rasio curah hujan normal tahunannya.</p>',
            unsafe_allow_html=True
        )
        st.latex(r"P_X = \frac{1}{3} \left( P_A \frac{N_X}{N_A} + P_B \frac{N_X}{N_B} + P_C \frac{N_X}{N_C} \right)")

        is_m2 = st.session_state.metode == DAFTAR_METODE[1]
        if st.button(
            "✅ Metode Sedang Dipilih" if is_m2 else "Pilih Metode Rasio Normal",
            key="btn_m2",
            type="primary" if is_m2 else "secondary",
            use_container_width=True
        ):
            st.session_state.metode = DAFTAR_METODE[1]
            st.rerun()

# Kartu Informasi Metode 3
with col_m3:
    with st.container(border=True):
        st.markdown("#### 📍 3. Metode Inverse Square Distance")
        st.caption("*(ISD)*")
        st.markdown('<span class="syarat-badge">Syarat: Dipengaruhi Jarak Geografis</span>', unsafe_allow_html=True)
        st.markdown(
            '<p class="card-desc">Digunakan ketika pos hujan indeks (A, B, C) berada di kuadran '
            'sekitar titik X dan <b>jarak geografis</b> memengaruhi bobot perhitungan '
            '(semakin dekat jaraknya, pengaruhnya semakin besar).</p>',
            unsafe_allow_html=True
        )
        st.latex(r"P_X = \frac{\frac{P_A}{D_A^2} + \frac{P_B}{D_B^2} + \frac{P_C}{D_C^2}}{\frac{1}{D_A^2} + \frac{1}{D_B^2} + \frac{1}{D_C^2}}")

        is_m3 = st.session_state.metode == DAFTAR_METODE[2]
        if st.button(
            "✅ Metode Sedang Dipilih" if is_m3 else "Pilih Metode ISD",
            key="btn_m3",
            type="primary" if is_m3 else "secondary",
            use_container_width=True
        ):
            st.session_state.metode = DAFTAR_METODE[2]
            st.rerun()


# FUNGSI BANTU UNTUK MENAMPILKAN HASIL & GRAFIK
def tampilkan_hasil(pa, pb, pc, px, rumus_langkah, nama_metode):
    p_rata_rata = (pa + pb + pc + px) / 4.0
    selisih = px - p_rata_rata

    st.toast("Perhitungan estimasi berhasil!", icon="🌧️")
    st.divider()
    st.subheader("📈 Hasil Analisis & Visualisasi")

    m1, m2, m3 = st.columns(3)
    m1.metric(
        label="Estimasi Curah Hujan Hilang (PX)",
        value=f"{px:.2f} mm",
        delta=f"{selisih:+.2f} mm dari rata-rata wilayah"
    )
    m2.metric(
        label="Curah Hujan Rata-rata Wilayah (P̄)",
        value=f"{p_rata_rata:.2f} mm"
    )
    m3.metric(
        label="Total Curah Hujan (4 Stasiun)",
        value=f"{(pa + pb + pc + px):.2f} mm"
    )

    col_chart, col_table = st.columns([2, 1])

    df_hasil = pd.DataFrame({
        "Stasiun": ["Stasiun A", "Stasiun B", "Stasiun C", "Stasiun X (Estimasi)"],
        "Curah Hujan (mm)": [pa, pb, pc, round(px, 2)]
    })

    with col_chart:
        st.markdown("**Perbandingan Curah Hujan Antar Stasiun**")
        st.bar_chart(df_hasil.set_index("Stasiun"), color="#38bdf8")

    with col_table:
        st.markdown("**Ringkasan Data**")
        st.dataframe(df_hasil, use_container_width=True, hide_index=True)

        csv = df_hasil.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Unduh Hasil (CSV)",
            data=csv,
            file_name=f"estimasi_hujan_{nama_metode.lower()}.csv",
            mime="text/csv",
            use_container_width=True
        )

    with st.expander("🔍 Lihat Rincian Langkah Perhitungan"):
        st.latex(rumus_langkah)
        st.latex(rf"\bar{{P}} = \frac{{{pa} + {pb} + {pc} + {px:.2f}}}{{4}} = {p_rata_rata:.2f}\text{{ mm}}")


# 6. AREA FORMULIR PERHITUNGAN (MUNCUL SETELAH USER MEMILIH METODE)
st.divider()
metode = st.session_state.metode

if metode is None:
    st.info(
        "👆 **Belum ada metode yang dipilih.** Silakan baca informasi dari ketiga metode di atas, "
        "lalu klik salah satu tombol **Pilih Metode** untuk memunculkan formulir perhitungan."
    )
else:
    col_judul, col_reset = st.columns([4, 1])
    with col_judul:
        st.subheader(f"🧮 Kalkulator: {metode}")
    with col_reset:
        if st.button("🔄 Tutup / Reset Pilihan", use_container_width=True):
            st.session_state.metode = None
            st.rerun()

    # ==========================================
    # METODE 1: RATA-RATA ARITMATIKA
    # ==========================================
    if metode == DAFTAR_METODE[0]:
        with st.container(border=True):
            st.markdown("#### 📝 Input Data Curah Hujan Tahunan")
            c1, c2, c3 = st.columns(3)
            with c1:
                PA = st.number_input("Stasiun A (PA) [mm]", min_value=0.0, value=100.0, step=1.0)
            with c2:
                PB = st.number_input("Stasiun B (PB) [mm]", min_value=0.0, value=110.0, step=1.0)
            with c3:
                PC = st.number_input("Stasiun C (PC) [mm]", min_value=0.0, value=105.0, step=1.0)

            if st.button("🚀 Hitung Estimasi", type="primary", use_container_width=True):
                PX = (PA + PB + PC) / 3.0
                langkah = rf"P_X = \frac{{{PA} + {PB} + {PC}}}{{3}} = {PX:.2f}\text{{ mm}}"
                tampilkan_hasil(PA, PB, PC, PX, langkah, "rata_rata_aritmatika")

    # ==========================================
    # METODE 2: RASIO NORMAL
    # ==========================================
    elif metode == DAFTAR_METODE[1]:
        with st.container(border=True):
            st.markdown("#### 📝 1. Data Curah Hujan Tahunan")
            c1, c2, c3 = st.columns(3)
            with c1:
                PA = st.number_input("Stasiun A (PA) [mm]", min_value=0.0, value=120.0, step=1.0)
            with c2:
                PB = st.number_input("Stasiun B (PB) [mm]", min_value=0.0, value=150.0, step=1.0)
            with c3:
                PC = st.number_input("Stasiun C (PC) [mm]", min_value=0.0, value=130.0, step=1.0)

            st.markdown("#### ⚖️ 2. Data Curah Hujan Normal Tahunan (> 0)")
            n1, n2, n3, n4 = st.columns(4)
            with n1:
                NA = st.number_input("Normal A (NA) [mm]", min_value=0.1, value=110.0, step=1.0)
            with n2:
                NB = st.number_input("Normal B (NB) [mm]", min_value=0.1, value=140.0, step=1.0)
            with n3:
                NC = st.number_input("Normal C (NC) [mm]", min_value=0.1, value=125.0, step=1.0)
            with n4:
                NX = st.number_input("Normal X (NX) [mm]", min_value=0.1, value=135.0, step=1.0)

            if st.button("🚀 Hitung Estimasi", type="primary", use_container_width=True):
                PX = (1.0 / 3.0) * (PA * (NX / NA) + PB * (NX / NB) + PC * (NX / NC))
                langkah = (
                    rf"P_X = \frac{{1}}{{3}} \left( {PA}\frac{{{NX}}}{{{NA}}} + "
                    rf"{PB}\frac{{{NX}}}{{{NB}}} + {PC}\frac{{{NX}}}{{{NC}}} \right) = {PX:.2f}\text{{ mm}}"
                )
                tampilkan_hasil(PA, PB, PC, PX, langkah, "rasio_normal")

    # ==========================================
    # METODE 3: INVERSE SQUARE DISTANCE (ISD)
    # ==========================================
    elif metode == DAFTAR_METODE[2]:
        with st.container(border=True):
            st.markdown("#### 📝 1. Data Curah Hujan Tahunan")
            c1, c2, c3 = st.columns(3)
            with c1:
                PA = st.number_input("Stasiun A (PA) [mm]", min_value=0.0, value=100.0, step=1.0)
            with c2:
                PB = st.number_input("Stasiun B (PB) [mm]", min_value=0.0, value=120.0, step=1.0)
            with c3:
                PC = st.number_input("Stasiun C (PC) [mm]", min_value=0.0, value=110.0, step=1.0)

            st.markdown("#### 📍 2. Jarak Stasiun ke Titik X (> 0)")
            d1, d2, d3 = st.columns(3)
            with d1:
                DA = st.number_input("Jarak A ke X (DA) [km]", min_value=0.1, value=5.0, step=0.5)
            with d2:
                DB = st.number_input("Jarak B ke X (DB) [km]", min_value=0.1, value=8.0, step=0.5)
            with d3:
                DC = st.number_input("Jarak C ke X (DC) [km]", min_value=0.1, value=6.0, step=0.5)

            if st.button("🚀 Hitung Estimasi", type="primary", use_container_width=True):
                pembilang = (PA / (DA ** 2)) + (PB / (DB ** 2)) + (PC / (DC ** 2))
                penyebut = (1.0 / (DA ** 2)) + (1.0 / (DB ** 2)) + (1.0 / (DC ** 2))
                PX = pembilang / penyebut
                langkah = (
                    rf"P_X = \frac{{\frac{{{PA}}}{{{DA}^2}} + \frac{{{PB}}}{{{DB}^2}} + \frac{{{PC}}}{{{DC}^2}}}}"
                    rf"{{\frac{{1}}{{{DA}^2}} + \frac{{1}}{{{DB}^2}} + \frac{{1}}{{{DC}^2}}}} = {PX:.2f}\text{{ mm}}"
                )
                tampilkan_hasil(PA, PB, PC, PX, langkah, "inverse_square_distance_isd")