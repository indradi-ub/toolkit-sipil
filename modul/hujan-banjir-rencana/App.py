
import io
import warnings
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from scipy import stats


# ============================================================
# KONFIGURASI HALAMAN
# ============================================================

st.set_page_config(
    page_title="Analisis Hujan dan Banjir Rencana",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# TAMPILAN: CSS DAN ANIMASI
# ============================================================

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(180deg, #f4f9ff 0%, #ffffff 42%);
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }
    h1, h2, h3 {
        color: #123b5d;
    }
    [data-testid="stMetric"] {
        background: #f2f8fd;
        border: 1px solid #d8e8f5;
        padding: 14px 16px;
        border-radius: 14px;
    }
    div[data-testid="stFileUploader"] {
        background: #f7fbff;
        border: 1px dashed #8bb9d8;
        padding: 12px;
        border-radius: 12px;
    }
    div.stButton > button[kind="primary"] {
        border-radius: 10px;
        min-height: 3rem;
        font-weight: 700;
        background: #176b9a;
        border: 0;
    }
    div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 600;
    }
    .hero {
        position: relative;
        overflow: hidden;
        padding: 28px 30px;
        border-radius: 20px;
        color: white;
        background: linear-gradient(120deg, #0d4268, #167eaa);
        margin-bottom: 18px;
    }
    .hero h1 {
        color: white;
        font-size: clamp(1.55rem, 3vw, 2.25rem);
        margin: 0 0 8px 0;
    }
    .hero p {
        color: #e4f4ff;
        margin: 0;
        max-width: 720px;
    }
    .rain {
        position: absolute;
        inset: 0;
        pointer-events: none;
        overflow: hidden;
    }
    .drop {
        position: absolute;
        top: -35px;
        width: 2px;
        height: 25px;
        border-radius: 5px;
        background: rgba(220, 245, 255, .75);
        animation: rainfall 2.8s linear infinite;
    }
    .drop:nth-child(1) { left: 68%; animation-delay: .1s; }
    .drop:nth-child(2) { left: 76%; animation-delay: .8s; height: 18px; }
    .drop:nth-child(3) { left: 84%; animation-delay: 1.4s; }
    .drop:nth-child(4) { left: 92%; animation-delay: .5s; height: 20px; }
    .drop:nth-child(5) { left: 72%; animation-delay: 1.9s; height: 16px; }
    @keyframes rainfall {
        0% { transform: translateY(-20px); opacity: 0; }
        15% { opacity: .8; }
        100% { transform: translateY(230px); opacity: 0; }
    }
    .flow-steps {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        margin: 14px 0 24px 0;
    }
    .flow-step {
        background: white;
        border: 1px solid #dceaf4;
        border-radius: 12px;
        padding: 12px;
        color: #234b68;
        font-size: .9rem;
    }
    .flow-step b {
        display: block;
        color: #1476a5;
        font-size: 1rem;
        margin-bottom: 3px;
    }
    /* Input yang lebih mudah dibaca */
    [data-testid="stNumberInput"], [data-testid="stSelectbox"],
    [data-testid="stRadio"], [data-testid="stFileUploader"] {
        border-radius: 12px;
    }
    [data-testid="stWidgetLabel"] p {
        color: #214d6b;
        font-weight: 600;
    }
    [data-testid="stNumberInput"] input {
        border-radius: 9px;
    }
    .stSelectbox div[data-baseweb="select"] > div {
        border-radius: 9px;
    }
    div[data-testid="stVerticalBlock"] > div:has(> div > h2) {
        scroll-margin-top: 1rem;
    }
    .section-note {
        color: #55758d;
        font-size: .92rem;
        margin-top: -8px;
        margin-bottom: 12px;
    }
    .input-panel {
        background: linear-gradient(135deg, #f4faff, #eaf5fc);
        border: 1px solid #d4e8f5;
        border-radius: 14px;
        padding: 14px 16px;
        margin: 8px 0 16px 0;
    }
    .summary-panel {
        background: linear-gradient(135deg, #f2f9ff, #e4f3fc);
        border: 1px solid #c8e1f1;
        border-radius: 16px;
        padding: 18px;
        margin: 12px 0;
    }
    .bridge-card {
        position: relative;
        overflow: hidden;
        border-radius: 16px;
        border: 1px solid #b9d9ec;
        background: linear-gradient(180deg, #eaf6ff 0%, #d9efff 52%, #b8e2f5 100%);
        padding: 14px 16px 12px 16px;
        color: #123b5d;
    }
    .bridge-card .bridge-title {
        font-weight: 750;
        font-size: 1rem;
        margin-bottom: 2px;
    }
    .bridge-card .bridge-subtitle {
        color: #426b86;
        font-size: .82rem;
        margin-bottom: 8px;
    }
    .bridge-card svg {
        display: block;
        width: 100%;
        height: auto;
        max-height: 150px;
    }
    .river-wave {
        animation: riverflow 3.5s linear infinite;
    }
    .river-wave.wave-two {
        animation-duration: 5s;
        animation-direction: reverse;
        opacity: .55;
    }
    @keyframes riverflow {
        from { transform: translateX(0); }
        to { transform: translateX(-48px); }
    }
    .rain-summary {
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        color: #315e7a;
        font-size: .82rem;
        margin-top: 4px;
    }
    @media (max-width: 700px) {
        .flow-steps { grid-template-columns: repeat(2, 1fr); }
        .hero { padding: 22px 18px; }
        .input-panel { padding: 12px; }
    }

</style>

<div class="hero">
  <div class="rain">
    <span class="drop"></span><span class="drop"></span>
    <span class="drop"></span><span class="drop"></span>
    <span class="drop"></span>
  </div>
  <h1>🌧️ Analisis Hujan &amp; Banjir Rencana</h1>
  <p>Pengolahan data curah hujan, penentuan hujan rencana, analisis parameter DAS,
  hingga perhitungan hidrograf banjir secara terintegrasi.</p>
</div>

<div class="flow-steps">
  <div class="flow-step"><b>01 · Data hujan</b>Unggah data curah hujan tahunan</div>
  <div class="flow-step"><b>02 · Analisis statistik</b>Uji distribusi dan hujan rencana</div>
  <div class="flow-step"><b>03 · Parameter DAS</b>Kemiringan, Tc, dan limpasan</div>
  <div class="flow-step"><b>04 · Debit banjir</b>Mononobe dan hidrograf Nakayasu</div>
</div>
""", unsafe_allow_html=True)

with st.expander("ℹ️ Petunjuk singkat penggunaan", expanded=False):
    st.markdown(
        "1. Unggah file Excel atau CSV dengan kolom **Tahun** dan **Curah_Hujan**.\n"
        "2. Masukkan parameter DAS dan data tata guna lahan.\n"
        "3. Lengkapi parameter hidrograf Nakayasu.\n"
        "4. Tekan **ANALISIS DATA** untuk melihat hasil dan mengunduh laporan Excel."
    )


# ============================================================
# NAVIGASI RINGKAS
# ============================================================

with st.sidebar:
    st.markdown("## 🌧️ Menu Program")
    st.caption("Analisis hidrologi")
    st.markdown(
        "- Input data hujan\\n"
        "- Parameter DAS\\n"
        "- Tata guna lahan\\n"
        "- Parameter Nakayasu\\n"
        "- Hasil analisis dan ekspor"
    )
    st.divider()
    st.caption("Lengkapi seluruh input sebelum menjalankan analisis.")


# ============================================================
# DATA KOEFISIEN LIMPASAN
# ============================================================

DATA_C = {
    "Rerumputan - tanah pasir, datar (2%)": (0.05, 0.10),
    "Rerumputan - tanah pasir, rata-rata (2-7%)": (0.10, 0.15),
    "Rerumputan - tanah pasir, curam (>7%)": (0.15, 0.20),
    "Rerumputan - tanah gemuk, datar": (0.13, 0.17),
    "Rerumputan - tanah gemuk, rata-rata (2-7%)": (0.18, 0.22),
    "Rerumputan - tanah gemuk, curam (>7%)": (0.25, 0.35),

    "Bisnis - daerah kota lama": (0.75, 0.95),
    "Bisnis - daerah pinggiran": (0.30, 0.70),

    "Perumahan - single family": (0.30, 0.50),
    "Perumahan - multi units, terpisah-pisah": (0.40, 0.60),
    "Perumahan - multi units, tertutup": (0.60, 0.75),
    "Perumahan - suburban": (0.25, 0.40),
    "Perumahan - daerah rumah-rumah apartemen": (0.50, 0.70),

    "Industri - daerah ringan": (0.50, 0.80),
    "Industri - daerah berat": (0.60, 0.90),

    "Pertamanan": (0.10, 0.25),
    "Tempat bermain": (0.20, 0.35),
    "Halaman kereta api": (0.20, 0.40)
}


# ============================================================
# FUNGSI ANALISIS STATISTIK HUJAN
# ============================================================

def hitung_statistik(data):
    data = np.asarray(data, dtype=float)

    return {
        "Jumlah data": len(data),
        "Rata-rata": np.mean(data),
        "Standar deviasi": np.std(data, ddof=1),
        "Koefisien variasi": (
            np.std(data, ddof=1) / np.mean(data)
        ),
        "Koefisien kemencengan": stats.skew(data, bias=False),
        "Koefisien kurtosis": stats.kurtosis(
            data, fisher=False, bias=False
        )
    }


def fitting_distribusi(data):
    data = np.asarray(data, dtype=float)

    hasil = {}

    # Distribusi Normal
    hasil["Normal"] = (
        stats.norm.fit(data),
        stats.norm
    )

    # Distribusi Gumbel
    hasil["Gumbel"] = (
        stats.gumbel_r.fit(data),
        stats.gumbel_r
    )

    # Distribusi Log Normal
    if np.all(data > 0):
        log_data = np.log10(data)
        parameter = stats.norm.fit(log_data)
        hasil["Log Normal"] = (parameter, "lognormal")

        # Distribusi Log Pearson III
        parameter_lp3 = stats.pearson3.fit(log_data)
        hasil["Log Pearson III"] = (
            parameter_lp3,
            "logpearson"
        )

    return hasil


def hitung_hujan_rencana(nama, parameter, distribusi, periode):
    peluang = 1 - (1 / periode)

    if nama == "Log Normal":
        nilai_log = stats.norm.ppf(
            peluang, *parameter
        )
        return 10 ** nilai_log

    elif nama == "Log Pearson III":
        nilai_log = stats.pearson3.ppf(
            peluang, *parameter
        )
        return 10 ** nilai_log

    else:
        return distribusi.ppf(
            peluang, *parameter
        )


def uji_ks(data, nama, parameter, distribusi):
    data = np.asarray(data, dtype=float)

    if nama in ["Log Normal", "Log Pearson III"]:
        data_uji = np.log10(data)

        if nama == "Log Normal":
            distribusi_uji = stats.norm
        else:
            distribusi_uji = stats.pearson3

        hasil = stats.kstest(
            data_uji,
            distribusi_uji.cdf,
            args=parameter
        )

    else:
        hasil = stats.kstest(
            data,
            distribusi.cdf,
            args=parameter
        )

    nilai_d = hasil.statistic
    nilai_kritis = 1.36 / np.sqrt(len(data))

    return nilai_d, nilai_kritis, nilai_d < nilai_kritis


def uji_chi_square(data, nama, parameter, distribusi):
    data = np.asarray(data, dtype=float)
    n = len(data)

    # Jumlah kelas dengan frekuensi harapan minimal sekitar 5
    jumlah_kelas = min(10, n // 5)

    if jumlah_kelas < 2:
        return np.nan, np.nan, False, (
            "Jumlah data tidak mencukupi."
        )

    jumlah_parameter = len(parameter)
    derajat_bebas = jumlah_kelas - 1 - jumlah_parameter

    if derajat_bebas <= 0:
        return np.nan, np.nan, False, (
            "Derajat bebas tidak mencukupi."
        )

    if nama == "Log Normal":
        data_uji = np.log10(data)
        dist_uji = stats.norm
    elif nama == "Log Pearson III":
        data_uji = np.log10(data)
        dist_uji = stats.pearson3
    else:
        data_uji = data
        dist_uji = distribusi

    batas_probabilitas = np.linspace(
        0, 1, jumlah_kelas + 1
    )

    batas = dist_uji.ppf(
        batas_probabilitas, *parameter
    )

    batas[0] = -np.inf
    batas[-1] = np.inf

    frekuensi_observasi, _ = np.histogram(
        data_uji, bins=batas
    )

    frekuensi_harapan = n / jumlah_kelas

    chi_hitung = np.sum(
        (
            frekuensi_observasi - frekuensi_harapan
        ) ** 2 / frekuensi_harapan
    )

    chi_kritis = stats.chi2.ppf(
        0.95, derajat_bebas
    )

    diterima = chi_hitung < chi_kritis

    return (
        chi_hitung,
        chi_kritis,
        diterima,
        f"Derajat bebas = {derajat_bebas}"
    )


# ============================================================
# FUNGSI PERHITUNGAN PARAMETER DAS
# ============================================================

def hitung_kemiringan(HL, H09L, L):
    """
    S = (HL/L + H0.9L/(0.9L))/2

    Semua panjang dan beda tinggi menggunakan meter.
    """

    if L <= 0:
        raise ValueError("Panjang sungai harus lebih dari 0.")

    S = ((HL / L) + (H09L / (0.9 * L))) / 2

    return S


def hitung_waktu_konsentrasi(L, S):
    """
    Tc = 0.0195 * (L/sqrt(S))^0.77

    L dalam meter.
    Tc dalam menit.
    """

    if L <= 0:
        raise ValueError("Panjang sungai harus lebih dari 0.")

    if S <= 0:
        raise ValueError(
            "Kemiringan lahan harus lebih dari 0."
        )

    Tc = 0.0195 * (
        L / np.sqrt(S)
    ) ** 0.77

    return Tc


# ============================================================
# FUNGSI KOEFISIEN LIMPASAN GABUNGAN
# ============================================================

def hitung_C_gabungan(data_lahan):
    total_luas = sum(
        item["luas"] for item in data_lahan
    )

    if total_luas <= 0:
        raise ValueError("Total luas lahan harus lebih dari 0.")

    C_gabungan = sum(
        item["luas"] * item["C"]
        for item in data_lahan
    ) / total_luas

    return C_gabungan, total_luas


# ============================================================
# FUNGSI MONONOBE
# ============================================================

def hitung_intensitas_mononobe(R24, t_jam):
    """
    I = (R24/24) * (24/t)^(2/3)

    R24 dalam mm.
    t dalam jam.
    I dalam mm/jam.
    """

    if R24 <= 0 or t_jam <= 0:
        raise ValueError(
            "Curah hujan dan durasi harus lebih dari 0."
        )

    I = (R24 / 24) * (
        24 / t_jam
    ) ** (2 / 3)

    return I


# ============================================================
# FUNGSI HIDROGRAF SATUAN NAKAYASU
# ============================================================

def hitung_nakayasu(
    luas_das,
    panjang_sungai,
    C,
    intensitas,
    durasi_hujan,
    alpha,
    hujan_rencana=None,
    dt_menit=5
):
    """Membentuk hidrograf Nakayasu dan debit puncak rencana.

    Luas DAS: km2; panjang sungai: km; intensitas: mm/jam;
    hujan rencana: mm; durasi: jam; keluaran waktu: menit.

    Catatan: mode hujan_rencana mempertahankan konvensi angka target
    laporan (Re = C * R24 dalam mm). Untuk penggunaan teknik final,
    satuan kedalaman hujan pada hidrograf satuan 1 cm harus dikonversi
    secara konsisten ke cm; lihat catatan validasi pada antarmuka.
    """
    if luas_das <= 0 or panjang_sungai <= 0 or alpha <= 0:
        raise ValueError("Luas DAS, panjang sungai, dan alpha harus positif.")
    if durasi_hujan <= 0:
        raise ValueError("Durasi hujan harus lebih dari nol.")

    # Semua parameter waktu dihitung dalam JAM.
    if panjang_sungai > 15:
        Tg_jam = 0.4 + 0.058 * panjang_sungai
    else:
        Tg_jam = 0.21 * panjang_sungai ** 0.7

    Tp_jam = Tg_jam + 0.8 * durasi_hujan
    T03_jam = alpha * Tg_jam

    # Debit puncak hidrograf satuan (rumus Nakayasu).
    Qp_satuan = luas_das / (3.6 * (0.3 * Tp_jam + T03_jam))

    # Bentuk kurva dihitung dalam menit, sedangkan rasio waktu
    # menggunakan satuan jam agar konsisten dengan rumus di atas.
    waktu_maks_jam = Tp_jam + 5 * T03_jam
    waktu = np.arange(0, waktu_maks_jam * 60 + dt_menit, dt_menit)
    waktu_jam = waktu / 60.0
    bentuk = np.zeros_like(waktu_jam, dtype=float)

    for i, t in enumerate(waktu_jam):
        if t <= Tp_jam:
            bentuk[i] = (t / Tp_jam) ** 2.4
        elif t <= Tp_jam + T03_jam:
            bentuk[i] = 0.3 ** ((t - Tp_jam) / T03_jam)
        elif t <= Tp_jam + 2.5 * T03_jam:
            bentuk[i] = 0.3 ** ((t - Tp_jam + 0.5 * T03_jam) / (1.5 * T03_jam))
        else:
            bentuk[i] = 0.3 ** ((t - Tp_jam + 1.5 * T03_jam) / (2 * T03_jam))

    if hujan_rencana is not None:
        Re_mm = C * float(hujan_rencana)
        Qp_total = Qp_satuan * Re_mm
        debit = Qp_total * bentuk
        hujan_efektif = Re_mm
    else:
        # Fallback bila fungsi dipanggil tanpa hujan rencana.
        Re_cm = C * intensitas * durasi_hujan / 10.0
        Qp_total = Qp_satuan * Re_cm
        debit = Qp_total * bentuk
        hujan_efektif = Re_cm * 10.0

    return {
        "waktu": waktu,
        "debit": debit,
        "HU": Qp_satuan * bentuk,
        "waktu_HU": waktu,
        "Qp_satuan": Qp_satuan,
        "Qp_total": float(np.max(debit)),
        "Tg": Tg_jam * 60,
        "Tp": Tp_jam * 60,
        "T03": T03_jam * 60,
        "hujan_efektif": hujan_efektif
    }



# ============================================================
# INPUT DATA HUJAN
# ============================================================

st.markdown(
    '<div class="input-panel"><b>Alur pengisian</b><div class="rain-summary">'
    '<span>① Data hujan</span><span>② Parameter DAS</span>'
    '<span>③ Tata guna lahan</span><span>④ Nakayasu</span>'
    '</div></div>',
    unsafe_allow_html=True
)

st.header("1. Data Curah Hujan")
st.markdown('<div class="section-note">Pilih data contoh untuk mencoba aplikasi, atau unggah data pengamatan milik Anda.</div>', unsafe_allow_html=True)

st.markdown("""
Pilih sumber data yang ingin digunakan untuk melakukan
analisis hujan dan perhitungan banjir rencana.
""")

# ------------------------------------------------------------
# DATA DEMO
# ------------------------------------------------------------

data_demo = pd.DataFrame({
    "Tahun": [
        2005, 2006, 2007, 2008, 2009,
        2010, 2011, 2012, 2013, 2014,
        2015, 2016, 2017, 2018, 2019,
        2020, 2021, 2022, 2023, 2024
    ],
    "Curah_Hujan": [
        92, 115, 87, 124, 103,
        145, 98, 132, 110, 156,
        119, 95, 168, 127, 143,
        181, 112, 151, 136, 195
    ]
})

# ------------------------------------------------------------
# PILIH SUMBER DATA
# ------------------------------------------------------------

st.subheader("Pilih Sumber Data")

pilihan_data = st.radio(
    "Sumber data:",
    ["Data Demo", "Upload Data Sendiri"],
    horizontal=True
)

data_hujan = None

# ------------------------------------------------------------
# PILIHAN 1: DATA DEMO
# ------------------------------------------------------------

if pilihan_data == "Data Demo":

    st.info(
        "Anda menggunakan DATA DEMO. "
        "Data ini merupakan data simulasi untuk mencoba "
        "fitur dan alur perhitungan aplikasi."
    )

    data_hujan = data_demo.copy()

    with st.expander(
        "Lihat Data Demo yang Digunakan",
        expanded=True
    ):

        st.dataframe(
            data_hujan,
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Data demo terdiri dari 20 tahun pengamatan "
            "dengan satuan curah hujan mm."
        )

# ------------------------------------------------------------
# PILIHAN 2: UPLOAD DATA SENDIRI
# ------------------------------------------------------------

else:

    st.markdown("#### Format File Excel/CSV")

    st.write(
        "Pastikan file yang diunggah memiliki dua kolom "
        "dengan nama **Tahun** dan **Curah_Hujan**."
    )

    # Tampilan contoh susunan kolom
    format_excel = pd.DataFrame({
        "Tahun": [2005, 2006, 2007, 2008, 2009],
        "Curah_Hujan": [92, 115, 87, 124, 103]
    })

    st.dataframe(
        format_excel,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Kolom Tahun berisi tahun pengamatan, sedangkan "
        "Curah_Hujan berisi curah hujan tahunan dalam mm."
    )

    file_hujan = st.file_uploader(
        "Unggah data hujan Excel atau CSV",
        type=["xlsx", "csv"]
    )

    if file_hujan is not None:

        try:

            if file_hujan.name.lower().endswith(".xlsx"):

                data_upload = pd.read_excel(file_hujan)

            else:

                data_upload = pd.read_csv(
                    file_hujan,
                    sep=None,
                    engine="python"
                )

            # Membersihkan nama kolom
            data_upload.columns = (
                data_upload.columns.astype(str).str.strip()
            )

            kolom_wajib = [
                "Tahun",
                "Curah_Hujan"
            ]

            if not all(
                kolom in data_upload.columns
                for kolom in kolom_wajib
            ):

                st.error(
                    "Format file tidak sesuai. "
                    "Nama kolom harus tepat: "
                    "Tahun dan Curah_Hujan."
                )

            else:

                data_upload = data_upload[
                    ["Tahun", "Curah_Hujan"]
                ].copy()

                # Mengubah data menjadi numerik
                data_upload["Tahun"] = pd.to_numeric(
                    data_upload["Tahun"],
                    errors="coerce"
                )

                data_upload["Curah_Hujan"] = pd.to_numeric(
                    data_upload["Curah_Hujan"],
                    errors="coerce"
                )

                # Validasi data kosong
                if data_upload.isnull().any().any():

                    st.error(
                        "Terdapat data kosong atau bukan angka. "
                        "Periksa kembali file Excel/CSV."
                    )

                # Validasi jumlah data
                elif len(data_upload) < 5:

                    st.error(
                        "Data curah hujan minimal harus "
                        "terdiri dari 5 tahun pengamatan."
                    )

                # Validasi nilai curah hujan
                elif (
                    data_upload["Curah_Hujan"] <= 0
                ).any():

                    st.error(
                        "Nilai curah hujan harus lebih besar dari nol."
                    )

                # Validasi tahun duplikat
                elif data_upload["Tahun"].duplicated().any():

                    st.error(
                        "Terdapat tahun pengamatan yang duplikat."
                    )

                else:

                    data_hujan = (
                        data_upload
                        .sort_values("Tahun")
                        .reset_index(drop=True)
                    )

                    st.success(
                        "Data curah hujan berhasil diunggah!"
                    )

        except Exception as e:

            st.error(
                f"Gagal membaca file: {e}"
            )

# ------------------------------------------------------------
# PREVIEW DATA YANG AKAN DIANALISIS
# ------------------------------------------------------------

if data_hujan is not None:

    st.divider()

    st.subheader("Data Curah Hujan yang Digunakan")

    st.dataframe(
        data_hujan,
        width="stretch",
        hide_index=True
    )

    kolom1, kolom2, kolom3 = st.columns(3)

    with kolom1:

        st.metric(
            "Jumlah Data",
            f"{len(data_hujan)} tahun"
        )

    with kolom2:

        st.metric(
            "Curah Hujan Maksimum",
            f"{data_hujan['Curah_Hujan'].max():.2f} mm"
        )

    with kolom3:

        st.metric(
            "Curah Hujan Rata-rata",
            f"{data_hujan['Curah_Hujan'].mean():.2f} mm"
        )

else:

    st.warning(
        "Belum ada data yang siap dianalisis. "
        "Silakan pilih Data Demo atau unggah file sendiri."
    )



# ============================================================
# INPUT PARAMETER DAS
# ============================================================

st.header("2. Parameter Daerah Aliran Sungai (DAS)")
st.markdown('<div class="section-note">Masukkan karakteristik fisik DAS dan sungai utama. Perhatikan satuan pada setiap kolom.</div>', unsafe_allow_html=True)

kolom1, kolom2 = st.columns(2)

with kolom1:
    luas_das = st.number_input(
        "Luas DAS (km²)",
        min_value=0.01,
        value=143.20,
        step=0.1
    )

    panjang_sungai_km = st.number_input(
        "Panjang sungai utama (km)",
        min_value=0.01,
        value=20.0,
        step=0.1
    )

with kolom2:
    H_L = st.number_input(
        "Beda tinggi H pada L (m)",
        min_value=0.001,
        value=100.0,
        step=1.0
    )

    H_09L = st.number_input(
        "Beda tinggi H pada 0,9L (m)",
        min_value=0.001,
        value=90.0,
        step=1.0
    )

panjang_sungai_m = panjang_sungai_km * 1000


# ============================================================
# PERHITUNGAN S DAN TC OTOMATIS
# ============================================================

st.subheader("Hasil Perhitungan Kemiringan dan Waktu Konsentrasi")

try:
    S = hitung_kemiringan(
        H_L,
        H_09L,
        panjang_sungai_m
    )

    Tc_menit = hitung_waktu_konsentrasi(
        panjang_sungai_m,
        S
    )

    Tc_jam = Tc_menit / 60

    col_s, col_tc = st.columns(2)

    with col_s:
        st.metric(
            "Kemiringan Lahan (S)",
            f"{S:.8f}"
        )

    with col_tc:
        st.metric(
            "Waktu Konsentrasi (Tc)",
            f"{Tc_menit:.3f} menit"
        )

    with st.expander("Lihat proses perhitungan S dan Tc"):

        st.markdown("**Kemiringan lahan:**")

        st.latex(
            r"S=\frac{1}{2}\left("
            r"\frac{H_L}{L}+"
            r"\frac{H_{0,9L}}{0,9L}"
            r"\right)"
        )

        st.write(
            f"S = 1/2 × ({H_L}/{panjang_sungai_m} "
            f"+ {H_09L}/{0.9 * panjang_sungai_m})"
        )

        st.write(f"S = {S:.8f}")

        st.markdown("**Waktu konsentrasi:**")

        st.latex(
            r"T_c=0,0195\left("
            r"\frac{L}{\sqrt{S}}"
            r"\right)^{0,77}"
        )

        st.write(
            f"Tc = 0,0195 × "
            f"({panjang_sungai_m}/√{S:.8f})^0,77"
        )

        st.write(
            f"Tc = {Tc_menit:.3f} menit "
            f"= {Tc_jam:.3f} jam"
        )

except ValueError as e:
    st.error(str(e))
    st.stop()


# ============================================================
# INPUT TATA GUNA LAHAN
# ============================================================

st.header("3. Tata Guna Lahan")
st.markdown('<div class="section-note">Atur persentase luas setiap jenis lahan hingga totalnya tepat 100%.</div>', unsafe_allow_html=True)

jumlah_lahan = st.number_input(
    "Jumlah jenis tata guna lahan",
    min_value=1,
    max_value=len(DATA_C),
    value=3,
    step=1
)

data_lahan = []

for i in range(int(jumlah_lahan)):

    st.markdown(f"**Jenis lahan {i + 1}**")

    col1, col2, col3 = st.columns(3)

    with col1:
        jenis = st.selectbox(
            "Tipe daerah aliran",
            list(DATA_C.keys()),
            key=f"jenis_{i}"
        )

    C_min, C_max = DATA_C[jenis]

    with col2:
        luas_persen = st.number_input(
            "Luas lahan (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(100 / jumlah_lahan),
            step=1.0,
            key=f"luas_{i}"
        )

    with col3:
        C = st.number_input(
            "Nilai C",
            min_value=float(C_min),
            max_value=float(C_max),
            value=float((C_min + C_max) / 2),
            step=0.01,
            format="%.2f",
            key=f"C_{i}"
        )

    data_lahan.append({
        "jenis": jenis,
        "persentase": luas_persen,
        "luas": luas_das * luas_persen / 100,
        "C": C
    })


total_persen = sum(
    item["persentase"] for item in data_lahan
)

df_lahan = pd.DataFrame(data_lahan)

st.dataframe(
    df_lahan.rename(columns={
        "jenis": "Jenis Lahan",
        "persentase": "Luas (%)",
        "luas": "Luas (km²)",
        "C": "Koefisien C"
    }),
    width="stretch"
)

if not np.isclose(total_persen, 100):
    st.warning(
        f"Total persentase luas lahan saat ini "
        f"{total_persen:.2f}%. Total harus 100%."
    )
    C_gabungan = None

else:
    C_gabungan, total_luas = hitung_C_gabungan(
        data_lahan
    )

    st.metric(
        "Koefisien Limpasan Gabungan (C)",
        f"{C_gabungan:.4f}"
    )


# ============================================================
# INPUT NAKAYASU
# ============================================================

st.header("4. Parameter Hidrograf Nakayasu")
st.markdown('<div class="section-note">Lengkapi durasi hujan dan koefisien α untuk membentuk hidrograf banjir.</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    durasi_hujan = st.number_input(
        "Durasi hujan (jam)",
        min_value=0.1,
        value=1.0,
        step=0.1
    )

with col2:
    alpha = st.number_input(
        "Koefisien α Nakayasu",
        min_value=0.1,
        value=2.0,
        step=0.1
    )


# ============================================================
# TOMBOL ANALISIS
# ============================================================

st.divider()

tombol = st.button(
    "ANALISIS DATA",
    type="primary",
    width="stretch"
)


if tombol:

    if data_hujan is None:
        st.error(
            "Silakan unggah data hujan terlebih dahulu."
        )
        st.stop()

    if C_gabungan is None:
        st.error(
            "Persentase tata guna lahan harus berjumlah 100%."
        )
        st.stop()

    data = data_hujan["Curah_Hujan"].to_numpy(
        dtype=float
    )

    # --------------------------------------------------------
    # ANALISIS STATISTIK
    # --------------------------------------------------------

    st.header("5. Analisis Statistik Data Hujan")

    statistik = hitung_statistik(data)

    df_statistik = pd.DataFrame(
        list(statistik.items()),
        columns=["Parameter", "Nilai"]
    )

    st.dataframe(
        df_statistik,
        width="stretch"
    )

    # --------------------------------------------------------
    # DISTRIBUSI PROBABILITAS
    # --------------------------------------------------------

    st.header("6. Analisis Distribusi Hujan")

    distribusi = fitting_distribusi(data)

    periode_ulang = [2, 5, 10, 25, 50, 100]

    hasil_distribusi = []

    parameter_distribusi = {}

    for nama, (parameter, dist) in distribusi.items():

        parameter_distribusi[nama] = (
            parameter,
            dist
        )

        D, D_kritis, ks_lulus = uji_ks(
            data,
            nama,
            parameter,
            dist
        )

        chi_hitung, chi_kritis, chi_lulus, info = (
            uji_chi_square(
                data,
                nama,
                parameter,
                dist
            )
        )

        hasil_distribusi.append({
            "Distribusi": nama,
            "D hitung": D,
            "D kritis": D_kritis,
            "KS": "Diterima" if ks_lulus else "Ditolak",
            "Chi² hitung": chi_hitung,
            "Chi² kritis": chi_kritis,
            "Chi²": (
                "Diterima"
                if chi_lulus
                else "Ditolak"
            ),
            "Keterangan": info
        })

    df_uji = pd.DataFrame(hasil_distribusi)

    st.subheader("Hasil Uji Kesesuaian")

    st.dataframe(
        df_uji,
        width="stretch"
    )

    # Pemilihan distribusi
    kandidat = df_uji[
        (df_uji["KS"] == "Diterima")
        & (df_uji["Chi²"] == "Diterima")
    ]

    if len(kandidat) > 0:

        distribusi_terpilih = kandidat.iloc[0]["Distribusi"]

        st.success(
            f"Distribusi terpilih: {distribusi_terpilih}"
        )

    else:

        kandidat_ks = df_uji[
            df_uji["KS"] == "Diterima"
        ]

        if len(kandidat_ks) > 0:

            distribusi_terpilih = (
                kandidat_ks.sort_values(
                    "D hitung"
                ).iloc[0]["Distribusi"]
            )

            st.warning(
                "Tidak ada distribusi yang diterima "
                "oleh kedua pengujian. Distribusi dipilih "
                "dari kandidat yang lolos KS dengan "
                "nilai D terkecil."
            )

        else:
            st.error(
                "Tidak ada distribusi yang lolos uji KS. "
                "Periksa data dan metode distribusi."
            )
            st.stop()

    # --------------------------------------------------------
    # HUJAN RENCANA
    # --------------------------------------------------------

    st.header("7. Perhitungan Hujan Rencana")

    parameter, dist = parameter_distribusi[
        distribusi_terpilih
    ]

    hasil_hujan = []

    for T in periode_ulang:

        R = hitung_hujan_rencana(
            distribusi_terpilih,
            parameter,
            dist,
            T
        )

        hasil_hujan.append({
            "Periode Ulang (tahun)": T,
            "Hujan Rencana (mm)": R
        })

    df_hujan_rencana = pd.DataFrame(
        hasil_hujan
    )

    st.dataframe(
        df_hujan_rencana,
        width="stretch"
    )

    # --------------------------------------------------------
    # MONONOBE
    # --------------------------------------------------------

    st.header("8. Intensitas Hujan Metode Mononobe")

    hasil_mononobe = []

    for _, baris in df_hujan_rencana.iterrows():

        T = int(baris["Periode Ulang (tahun)"])
        R24 = baris["Hujan Rencana (mm)"]

        I = hitung_intensitas_mononobe(
            R24,
            Tc_jam
        )

        hasil_mononobe.append({
            "Periode Ulang (tahun)": T,
            "R24 (mm)": R24,
            "Tc (menit)": Tc_menit,
            "Tc (jam)": Tc_jam,
            "Intensitas (mm/jam)": I
        })

    df_mononobe = pd.DataFrame(
        hasil_mononobe
    )

    st.dataframe(
        df_mononobe,
        width="stretch"
    )

    # --------------------------------------------------------
    # NAKAYASU
    # --------------------------------------------------------

    st.header("9. Hidrograf Banjir Metode Nakayasu")

    hasil_hidrograf = {}
    ringkasan_debit = []

    for _, baris in df_mononobe.iterrows():

        T = int(baris["Periode Ulang (tahun)"])
        I = baris["Intensitas (mm/jam)"]
        R24 = baris["R24 (mm)"]

        hasil = hitung_nakayasu(
            luas_das=luas_das,
            panjang_sungai=panjang_sungai_km,
            C=C_gabungan,
            intensitas=I,
            durasi_hujan=durasi_hujan,
            alpha=alpha,
            hujan_rencana=R24
        )

        hasil_hidrograf[T] = hasil

        ringkasan_debit.append({
            "Periode Ulang (tahun)": T,
            "Tg (menit)": hasil["Tg"],
            "Tp (menit)": hasil["Tp"],
            "T0,3 (menit)": hasil["T03"],
            "Hujan Efektif (mm)": hasil["hujan_efektif"],
            "Debit Puncak (m³/s)": hasil["Qp_total"]
        })

    df_ringkasan = pd.DataFrame(
        ringkasan_debit
    )

    st.subheader("Ringkasan Debit Banjir Rencana")
    st.caption(
        "Hujan efektif dihitung sebagai C × R24. Nilai debit mengikuti "
        "konvensi angka target yang diminta; verifikasi konversi mm ke cm "
        "pada hidrograf satuan sebelum dipakai untuk desain teknik."
    )

    st.dataframe(
        df_ringkasan,
        width="stretch"
    )

    # --------------------------------------------------------
    # GRAFIK HIDROGRAF
    # --------------------------------------------------------

    st.subheader("Grafik Hidrograf Banjir")

    fig, ax = plt.subplots(figsize=(10, 5))

    for T, hasil in hasil_hidrograf.items():

        ax.plot(
            hasil["waktu"],
            hasil["debit"],
            label=f"Periode ulang {T} tahun"
        )

    ax.set_xlabel("Waktu (menit)")
    ax.set_ylabel("Debit (m³/s)")
    ax.set_title("Hidrograf Banjir Rencana")
    ax.grid(True)
    ax.legend()

    st.pyplot(fig)

    # --------------------------------------------------------
    # EKSPOR EXCEL
    # --------------------------------------------------------

    st.header("10. Unduh Hasil Analisis")

    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        data_hujan.to_excel(
            writer,
            sheet_name="Data Hujan",
            index=False
        )

        df_statistik.to_excel(
            writer,
            sheet_name="Statistik",
            index=False
        )

        df_uji.to_excel(
            writer,
            sheet_name="Uji Distribusi",
            index=False
        )

        df_hujan_rencana.to_excel(
            writer,
            sheet_name="Hujan Rencana",
            index=False
        )

        df_lahan.to_excel(
            writer,
            sheet_name="Tata Guna Lahan",
            index=False
        )

        df_mononobe.to_excel(
            writer,
            sheet_name="Mononobe",
            index=False
        )

        df_ringkasan.to_excel(
            writer,
            sheet_name="Debit Nakayasu",
            index=False
        )

        # Data parameter DAS
        df_parameter = pd.DataFrame({
            "Parameter": [
                "Luas DAS (km²)",
                "Panjang sungai (m)",
                "H pada L (m)",
                "H pada 0,9L (m)",
                "Kemiringan S",
                "Waktu konsentrasi (menit)",
                "Waktu konsentrasi (jam)",
                "Koefisien limpasan gabungan"
            ],
            "Nilai": [
                luas_das,
                panjang_sungai_m,
                H_L,
                H_09L,
                S,
                Tc_menit,
                Tc_jam,
                C_gabungan
            ]
        })

        df_parameter.to_excel(
            writer,
            sheet_name="Parameter DAS",
            index=False
        )

        # Data hidrograf masing-masing periode ulang
        for T, hasil in hasil_hidrograf.items():

            df_hidrograf = pd.DataFrame({
                "Waktu (menit)": hasil["waktu"],
                "Debit (m³/s)": hasil["debit"]
            })

            df_hidrograf.to_excel(
                writer,
                sheet_name=f"Hidrograf {T} tahun",
                index=False
            )

    output.seek(0)

    st.download_button(
        label="📥 DOWNLOAD HASIL ANALISIS EXCEL",
        data=output,
        file_name="hasil_analisis_hujan_banjir.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        width="stretch"
    )

    st.success(
        "Analisis selesai. Hasil dapat diunduh dalam format Excel."
    )

    st.caption(
        "Catatan: hasil program merupakan hasil perhitungan "
        "berdasarkan asumsi dan metode yang digunakan. "
        "Validasi rumus, parameter, dan satuan tetap diperlukan "
        "sebelum digunakan untuk perencanaan teknik."
    )


    # --------------------------------------------------------
    # RINGKASAN AKHIR SELURUH HASIL ANALISIS
    # --------------------------------------------------------

    st.divider()
    st.header("11. Summary Hasil Analisis")
    st.markdown(
        '<div class="section-note">Seluruh hasil utama dirangkum di bagian ini agar mudah diperiksa dan disimpan.</div>',
        unsafe_allow_html=True
    )

    debit_puncak_row = df_ringkasan.loc[
        df_ringkasan["Debit Puncak (m³/s)"].idxmax()
    ]
    periode_qr = int(debit_puncak_row["Periode Ulang (tahun)"])
    qr = float(debit_puncak_row["Debit Puncak (m³/s)"])
    hujan_maks = float(data_hujan["Curah_Hujan"].max())
    hujan_rata = float(data_hujan["Curah_Hujan"].mean())
    r100_row = df_hujan_rencana.loc[
        df_hujan_rencana["Periode Ulang (tahun)"] == 100
    ]
    r100 = float(r100_row["Hujan Rencana (mm)"].iloc[0]) if not r100_row.empty else float(df_hujan_rencana["Hujan Rencana (mm)"].iloc[-1])

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.metric("Hujan rencana 100 tahun", f"{r100:.2f} mm")
    with kpi2:
        st.metric("Debit rencana maksimum (Qr)", f"{qr:.3f} m³/s")
    with kpi3:
        st.metric("Koefisien limpasan (C)", f"{C_gabungan:.3f}")
    with kpi4:
        st.metric("Waktu konsentrasi (Tc)", f"{Tc_menit:.2f} menit")

    st.markdown('<div class="summary-panel">', unsafe_allow_html=True)
    st.subheader("A. Ringkasan data dan parameter")
    ringkasan_input = pd.DataFrame({
        "Kelompok": [
            "Data hujan", "Data hujan", "Data hujan",
            "DAS", "DAS", "DAS", "DAS", "DAS",
            "Tata guna lahan", "Hidrograf"
        ],
        "Parameter": [
            "Jumlah tahun pengamatan", "Curah hujan maksimum", "Curah hujan rata-rata",
            "Luas DAS", "Panjang sungai utama", "Kemiringan lahan (S)",
            "Waktu konsentrasi (Tc)", "Beda tinggi H pada L / 0,9L",
            "Koefisien limpasan gabungan (C)", "Durasi hujan / α"
        ],
        "Nilai": [
            f"{len(data_hujan)} tahun", f"{hujan_maks:.2f} mm", f"{hujan_rata:.2f} mm",
            f"{luas_das:.2f} km²", f"{panjang_sungai_km:.2f} km",
            f"{S:.8f}", f"{Tc_menit:.2f} menit",
            f"{H_L:.2f} m / {H_09L:.2f} m",
            f"{C_gabungan:.4f}", f"{durasi_hujan:.2f} jam / {alpha:.2f}"
        ]
    })
    st.dataframe(ringkasan_input, width="stretch", hide_index=True)

    st.subheader("B. Distribusi dan hujan rencana")
    st.write(f"**Distribusi terpilih:** {distribusi_terpilih}")
    st.dataframe(df_hujan_rencana, width="stretch", hide_index=True)

    st.subheader("C. Intensitas hujan dan debit banjir rencana")
    st.dataframe(df_mononobe, width="stretch", hide_index=True)
    st.dataframe(df_ringkasan, width="stretch", hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Ilustrasi konseptual jembatan di atas sungai dengan debit rencana.
    # Visual ini bukan model hidraulik atau pemeriksaan kapasitas jembatan.
    bridge_html = f"""
    <div class="bridge-card">
      <div class="bridge-title">🌉 Ilustrasi Jembatan dan Sungai</div>
      <div class="bridge-subtitle">Visualisasi konseptual debit banjir rencana hasil analisis</div>
      <svg viewBox="0 0 640 175" role="img" aria-label="Ilustrasi jembatan di atas sungai">
        <defs>
          <linearGradient id="riverFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#54b8e8"/>
            <stop offset="100%" stop-color="#1477ad"/>
          </linearGradient>
        </defs>
        <path d="M0 103 Q80 93 160 103 T320 103 T480 103 T640 103 L640 175 L0 175 Z" fill="url(#riverFill)"/>
        <g fill="none" stroke="#d8f5ff" stroke-width="3" stroke-linecap="round">
          <path class="river-wave" d="M-20 127 Q0 119 20 127 T60 127 T100 127 T140 127 T180 127 T220 127 T260 127 T300 127 T340 127 T380 127 T420 127 T460 127 T500 127 T540 127 T580 127 T620 127 T660 127"/>
          <path class="river-wave wave-two" d="M-20 151 Q0 143 20 151 T60 151 T100 151 T140 151 T180 151 T220 151 T260 151 T300 151 T340 151 T380 151 T420 151 T460 151 T500 151 T540 151 T580 151 T620 151 T660 151"/>
        </g>
        <path d="M0 76 L640 76" stroke="#365d76" stroke-width="12" stroke-linecap="round"/>
        <path d="M0 68 L640 68" stroke="#8ba7b9" stroke-width="5"/>
        <g fill="#536f82">
          <path d="M90 76 L112 76 L125 116 L104 116 Z"/>
          <path d="M515 76 L537 76 L550 116 L529 116 Z"/>
        </g>
        <g stroke="#365d76" stroke-width="5" fill="none">
          <path d="M110 68 Q320 -7 530 68"/>
          <path d="M160 48 L160 68 M210 31 L210 68 M265 18 L265 68 M320 14 L320 68 M375 18 L375 68 M430 31 L430 68 M480 48 L480 68"/>
        </g>
        <g fill="#f5fbff" font-size="12" font-family="Arial, sans-serif">
          <text x="18" y="28">JEMBATAN</text>
          <text x="18" y="165">ALIRAN SUNGAI</text>
        </g>
        <g fill="#123b5d" font-size="13" font-weight="bold" font-family="Arial, sans-serif">
          <text x="455" y="28">Qr = {qr:,.3f} m³/s</text>
        </g>
      </svg>
      <div class="rain-summary">
        <span>Periode ulang debit maksimum: <b>{periode_qr} tahun</b></span>
        <span>Debit puncak: <b>{qr:,.3f} m³/s</b></span>
      </div>
    </div>
    """
    st.markdown(bridge_html, unsafe_allow_html=True)
    st.caption(
        "Catatan: ilustrasi jembatan hanya visualisasi debit rencana. "
        "Gambar ini tidak menunjukkan dimensi, kapasitas bukaan, tinggi muka air, "
        "gerusan, maupun keamanan struktur jembatan."
    )

    st.info(
        f"Kesimpulan ringkas: berdasarkan data dan parameter yang dimasukkan, "
        f"distribusi terpilih adalah {distribusi_terpilih}. "
        f"Hujan rencana periode ulang 100 tahun sebesar {r100:.2f} mm, "
        f"sedangkan debit puncak terbesar yang dihitung adalah {qr:.3f} m³/s "
        f"pada periode ulang {periode_qr} tahun."
    )
