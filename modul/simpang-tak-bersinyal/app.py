import streamlit as st
import pandas as pd
import csv
from pathlib import Path
import base64

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Analisis Kinerja Simpang Tak Bersinyal | PKJI 2023",
    page_icon="🛣️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# CUSTOM CSS - MODERN ACADEMIC: CIVIL ENGINEERING DASHBOARD
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #1D3557;
    --navy-dark: #14263F;
    --dusty-blue: #A9BBD8;
    --ivory: #F8F6F2;
    --white: #FFFFFF;
    --slate: #64748B;
    --text-main: #1E293B;
    --soft-green: #DDF3E3;
    --dark-green: #14532D;
    --soft-red: #FCE1E1;
    --dark-red: #991B1B;
    --soft-yellow: #FEF3C7;
    --dark-yellow: #92400E;
}

/* Background Utama */
.stApp {
    background-color: var(--ivory);
    font-family: 'Inter', sans-serif;
    color: var(--text-main);
}

.block-container {
    max-width: 1180px;
    margin: 0 auto !important;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Header Banner */
.hero-header {
    background: linear-gradient(135deg, #1D3557 0%, #24426B 100%);
    border-radius: 16px;
    padding: 28px 34px;
    color: var(--white);
    position: relative;
    overflow: hidden;
    box-shadow: 0 10px 25px rgba(29, 53, 87, 0.14);
    margin-bottom: 24px;
    border-bottom: 4px solid var(--dusty-blue);
}

.hero-content {
    display: flex;
    align-items: center;
    gap: 24px;
    position: relative;
    z-index: 2;
}

.hero-logo-box {
    width: 76px;
    height: 76px;
    min-width: 76px;
    background-color: rgba(255, 255, 255, 0.12);
    border: 1.5px solid rgba(169, 187, 216, 0.5);
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 8px;
}

.hero-logo-box img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
}

.hero-badge {
    display: inline-block;
    background-color: rgba(169, 187, 216, 0.2);
    border: 1px solid rgba(169, 187, 216, 0.45);
    color: #E2EBF8;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 10px;
}

.hero-title {
    font-size: 1.55rem;
    font-weight: 800;
    line-height: 1.25;
    margin: 0;
    color: var(--white);
    letter-spacing: -0.01em;
}

.hero-decor {
    position: absolute;
    right: -10px;
    bottom: -12px;
    opacity: 0.14;
    z-index: 1;
    pointer-events: none;
}

/* Section Title */
.section-heading {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 28px 0 14px 0;
    padding-bottom: 8px;
    border-bottom: 2px solid var(--dusty-blue);
}

.section-heading h3 {
    margin: 0;
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--navy);
    letter-spacing: 0.02em;
}

.section-bar {
    width: 6px;
    height: 22px;
    background-color: var(--navy);
    border-radius: 3px;
}

/* Card Container */
.civil-card {
    background-color: var(--white);
    border: 1px solid var(--dusty-blue);
    border-radius: 14px;
    padding: 22px 26px;
    box-shadow: 0 4px 14px rgba(29, 53, 87, 0.05);
    margin-bottom: 20px;
}

.upload-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 6px;
}

.upload-icon {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    background-color: #EEF3FA;
    border: 1px solid var(--dusty-blue);
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--navy);
    font-size: 1.2rem;
}

.upload-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--navy);
    margin: 0;
}

.upload-desc {
    font-size: 0.88rem;
    color: var(--slate);
    margin: 0;
}

/* Styling Widget Streamlit Upload */
div[data-testid="stFileUploader"] {
    background-color: #FAFBFD;
    border: 1.5px dashed var(--dusty-blue);
    border-radius: 12px;
    padding: 12px 16px;
}

/* Custom Alert Banners */
.status-banner {
    border-radius: 12px;
    padding: 14px 18px;
    font-size: 0.92rem;
    font-weight: 600;
    margin-top: 12px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 10px;
}

.status-success {
    background-color: var(--soft-green);
    color: var(--dark-green);
    border: 1px solid #A7DFB7;
}

.status-error {
    background-color: var(--soft-red);
    color: var(--dark-red);
    border: 1px solid #F5B5B5;
}

.status-info {
    background-color: #EDF3FA;
    color: var(--navy);
    border: 1px solid var(--dusty-blue);
}

/* Custom Table Styling */
.table-wrapper {
    background-color: var(--white);
    border: 1px solid var(--dusty-blue);
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(29, 53, 87, 0.05);
    margin-bottom: 22px;
}

.table-caption {
    background-color: #F1F5F9;
    color: var(--navy);
    font-weight: 700;
    font-size: 0.92rem;
    letter-spacing: 0.03em;
    padding: 12px 18px;
    border-bottom: 1px solid var(--dusty-blue);
}

.civil-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.92rem;
}

.civil-table thead tr {
    background-color: var(--navy);
    color: var(--white);
    text-align: left;
}

.civil-table th {
    padding: 13px 18px;
    font-weight: 600;
    letter-spacing: 0.02em;
    border-bottom: 2px solid var(--navy-dark);
}

.civil-table td {
    padding: 12px 18px;
    border-bottom: 1px solid #E5E9F0;
    color: var(--text-main);
}

.civil-table tbody tr:nth-child(odd) {
    background-color: var(--white);
}

.civil-table tbody tr:nth-child(even) {
    background-color: var(--ivory);
}

.civil-table tbody tr:last-child td {
    border-bottom: none;
}

/* Kartu Kapasitas (Full-Width di Paling Atas) */
.kpi-wide-card {
    background-color: var(--white);
    border: 1px solid var(--dusty-blue);
    border-left: 6px solid var(--navy);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
    box-shadow: 0 4px 14px rgba(29, 53, 87, 0.05);
}

/* KPI Metric Cards Grid (Tundaan) */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 18px;
}

.kpi-card.span-2 {
    grid-column: span 2;
    background: linear-gradient(180deg, #FFFFFF 0%, #F4F7FC 100%);
    border-top-color: #2B59C3;
}

@media (max-width: 900px) {
    .kpi-grid {
        grid-template-columns: repeat(2, 1fr);
    }
    .kpi-card.span-2 {
        grid-column: span 2;
    }
}

@media (max-width: 600px) {
    .kpi-grid {
        grid-template-columns: 1fr;
    }
    .kpi-card.span-2 {
        grid-column: span 1;
    }
}

.kpi-card {
    background-color: var(--white);
    border: 1px solid var(--dusty-blue);
    border-top: 4px solid var(--navy);
    border-radius: 12px;
    padding: 18px 18px 16px 18px;
    box-shadow: 0 4px 12px rgba(29, 53, 87, 0.05);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}

.kpi-label {
    font-size: 0.80rem;
    font-weight: 700;
    color: var(--slate);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 6px;
}

.kpi-value {
    font-size: 1.65rem;
    font-weight: 800;
    color: var(--navy);
    line-height: 1.2;
    margin-bottom: 2px;
}

.kpi-unit {
    font-size: 0.80rem;
    font-weight: 600;
    color: var(--slate);
    margin-bottom: 10px;
}

.kpi-desc {
    font-size: 0.83rem;
    line-height: 1.5;
    color: #475569;
    border-top: 1px dashed #CBD5E1;
    padding-top: 10px;
    margin-top: auto;
}

/* Evaluasi DJ & LOS Banner Berwarna */
.eval-card {
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
    box-shadow: 0 4px 14px rgba(29, 53, 87, 0.06);
}

.eval-text {
    flex: 1;
    min-width: 260px;
}

.eval-title {
    font-size: 0.80rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    opacity: 0.85;
    margin-bottom: 4px;
}

.eval-status {
    font-size: 1.25rem;
    font-weight: 800;
    margin: 0 0 6px 0;
}

.eval-desc {
    font-size: 0.90rem;
    line-height: 1.5;
    margin: 0;
    opacity: 0.95;
}

.eval-score {
    text-align: center;
    padding: 12px 20px;
    border-radius: 12px;
    background-color: rgba(255, 255, 255, 0.72);
    min-width: 145px;
}

.eval-score.navy-box {
    background-color: #EEF3FA;
    border: 1px solid var(--dusty-blue);
    color: var(--navy);
}

.eval-score span {
    display: block;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 2px;
}

.eval-score strong {
    font-size: 1.85rem;
    font-weight: 800;
    line-height: 1.1;
}

.dj-green {
    background-color: var(--soft-green);
    border: 1.5px solid #86CFA0;
    color: var(--dark-green);
}

.dj-red {
    background-color: var(--soft-red);
    border: 1.5px solid #F29C9C;
    color: var(--dark-red);
}

.dj-yellow {
    background-color: var(--soft-yellow);
    border: 1.5px solid #F5C96B;
    color: var(--dark-yellow);
}

/* Notifikasi Akhir */
.finish-card {
    background-color: var(--soft-green);
    border: 1.5px solid #86CFA0;
    color: var(--dark-green);
    border-radius: 14px;
    padding: 18px 24px;
    text-align: center;
    font-weight: 700;
    font-size: 1rem;
    letter-spacing: 0.04em;
    margin-top: 24px;
    box-shadow: 0 4px 12px rgba(20, 83, 45, 0.08);
}

/* Expander styling */
div[data-testid="stExpander"] {
    background-color: var(--white);
    border: 1px solid var(--dusty-blue);
    border-radius: 12px;
    margin-bottom: 16px;
}
</style>
""",
    unsafe_allow_html=True,
)


# 1. Mulai (Start) & Definisi Subprogram cetak_tabel
def cetak_tabel(judul, header, isi):
    header_html = "".join(f"<th>{kol}</th>" for kol in header)
    rows_html = ""
    for baris in isi:
        cells = "".join(f"<td>{sel}</td>" for sel in baris)
        rows_html += f"<tr>{cells}</tr>"

    tabel_html = (
        '<div class="table-wrapper">'
        f'<div class="table-caption">{judul}</div>'
        '<table class="civil-table">'
        f'<thead><tr>{header_html}</tr></thead>'
        f'<tbody>{rows_html}</tbody>'
        '</table>'
        '</div>'
    )
    st.markdown(tabel_html, unsafe_allow_html=True)


# Helper tampilan logo universitas
def ambil_logo_html():
    folder_script = Path(__file__).resolve().parent
    kandidat_logo = ["logo_ub.png", "logo_ub.jpg", "logo.png", "logo.jpg"]
    for nama_logo in kandidat_logo:
        jalur = folder_script / nama_logo
        if jalur.exists():
            ext = jalur.suffix.lower().replace(".", "")
            mime = "jpeg" if ext == "jpg" else ext
            encoded = base64.b64encode(jalur.read_bytes()).decode("utf-8")
            return f'<img src="data:image/{mime};base64,{encoded}" alt="Logo UB">'
    return '<svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/><path d="M9 10h.01M15 10h.01"/></svg>'


# 2. Tampilkan Judul Program (Header Akademik Teknik Sipil UB)
logo_html = ambil_logo_html()
decor_svg = '<svg width="260" height="120" viewBox="0 0 260 120" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M10 110 L250 110" stroke="#FFFFFF" stroke-width="3"/><path d="M30 110 Q130 20 230 110" stroke="#FFFFFF" stroke-width="3" fill="none"/><line x1="70" y1="78" x2="70" y2="110" stroke="#FFFFFF" stroke-width="2"/><line x1="100" y1="60" x2="100" y2="110" stroke="#FFFFFF" stroke-width="2"/><line x1="130" y1="52" x2="130" y2="110" stroke="#FFFFFF" stroke-width="2"/><line x1="160" y1="60" x2="160" y2="110" stroke="#FFFFFF" stroke-width="2"/><line x1="190" y1="78" x2="190" y2="110" stroke="#FFFFFF" stroke-width="2"/></svg>'

hero_html = (
    '<div class="hero-header">'
    '<div class="hero-content">'
    f'<div class="hero-logo-box">{logo_html}</div>'
    '<div>'
    '<div class="hero-badge">Teknik Sipil • Universitas Brawijaya</div>'
    '<h1 class="hero-title">APLIKASI ANALISIS KINERJA SIMPANG TAK BERSINYAL BERDASARKAN PKJI 2023</h1>'
    '</div>'
    '</div>'
    f'<div class="hero-decor">{decor_svg}</div>'
    '</div>'
)
st.markdown(hero_html, unsafe_allow_html=True)

# Panduan & Template Format CSV Input
template_data = [
    ["arus kendaraan total", "", "SMP/jam"],
    ["arus kendaraan mayor", "", "SMP/jam"],
    ["arus kendaraan minor", "", "SMP/jam"],
    ["kapasitas dasar", "", "SMP/jam"],
    ["faktor koreksi lebar pendekat rata-rata", "", "-"],
    ["faktor koreksi median jalan mayor", "", "-"],
    ["faktor koreksi ukuran kota", "", "-"],
    ["faktor koreksi hambatan samping", "", "-"],
    ["faktor koreksi rasio arus belok kiri", "", "-"],
    ["faktor koreksi rasio arus belok kanan", "", "-"],
    ["faktor koreksi rasio arus jalan minor", "", "-"],
    ["rasio arus belok total", "", "-"],
]

df_template = pd.DataFrame(
    template_data,
    columns=["Nama Parameter Lengkap", "Nilai", "Satuan"]
)

with st.expander("📋 Panduan & Contoh Format File Input CSV", expanded=False):
    st.markdown(
        """
        Sebelum mengunggah file, pastikan file `.csv` Anda memiliki susunan kolom dan nama parameter seperti tabel di bawah ini:
- Isi kolom **Nilai** sesuai hasil survei/perhitungan Anda (gunakan koma `,` untuk angka desimal jika mengedit di Excel).
- Jangan mengubah teks pada kolom **Nama Parameter Lengkap**.
- Simpan file dalam format **CSV (Comma delimited)** atau **CSV UTF-8**.
        """
    )
    st.dataframe(df_template, use_container_width=True, hide_index=True)

    csv_template = df_template.to_csv(index=False, sep=";").encode("utf-8-sig")
    st.download_button(
        label="Unduh Template Kosong (Data_Simpang.csv)",
        data=csv_template,
        file_name= "Data_Simpang.csv",
        mime="text/csv",
        use_container_width=True,
    )

# 3 - 6. Upload file CSV data input
st.markdown(
    '<div class="civil-card" style="padding-bottom: 14px;">'
    '<div class="upload-header">'
    '<div class="upload-icon">📂</div>'
    '<div>'
    '<p class="upload-title">Input Data Parameter Simpang (CSV)</p>'
    '<p class="upload-desc">Unggah file CSV hasil survei lalu lintas untuk memulai analisis kinerja simpang.</p>'
    '</div>'
    '</div>'
    '</div>',
    unsafe_allow_html=True,
)

uploaded_file = st.file_uploader(
    "Upload file data input CSV (contoh: Data_Simpang.csv)",
    type=["csv"],
)

data = None
if uploaded_file is not None:
    raw_bytes = uploaded_file.getvalue()
    data = raw_bytes.decode("utf-8-sig").splitlines()
    st.markdown(
        '<div class="status-banner status-success">✔ File berhasil ditemukan dan dibuka.</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        '<div class="status-banner status-info">ℹ Silakan upload file CSV data input terlebih dahulu.</div>',
        unsafe_allow_html=True,
    )

if data is None:
    st.stop()

# 7. Baca Nilai Arus Lalu Lintas & Parameter
satuan_parameter = {
    "arus kendaraan total": "SMP/jam",
    "arus kendaraan mayor": "SMP/jam",
    "arus kendaraan minor": "SMP/jam",
    "kapasitas dasar": "SMP/jam",
}

delimiter = ";" if data and ";" in data[0] else ","
pembaca = csv.reader(data, delimiter=delimiter)

parameter = {}
for baris in pembaca:
    if len(baris) < 2:
        continue
    nama = baris[0].strip().lower()
    nilai_str = baris[1].strip().replace(",", ".")
    try:
        parameter[nama] = float(nilai_str)
    except ValueError:
        continue

# 8. Tampilkan Tabel Data Parameter Input
st.markdown(
    '<div class="section-heading"><div class="section-bar"></div><h3>DATA PARAMETER INPUT</h3></div>',
    unsafe_allow_html=True,
)
baris_input = []
for nama, nilai in parameter.items():
    satuan = satuan_parameter.get(nama, "-")
    baris_input.append([nama, f"{nilai:g}", satuan])
cetak_tabel(
    "DATA PARAMETER INPUT",
    ["Parameter", "Nilai", "Satuan"],
    baris_input,
)

# Validasi kelengkapan parameter wajib
wajib_ada = [
    "arus kendaraan total",
    "arus kendaraan mayor",
    "arus kendaraan minor",
    "kapasitas dasar",
    "faktor koreksi lebar pendekat rata-rata",
    "faktor koreksi median jalan mayor",
    "faktor koreksi ukuran kota",
    "faktor koreksi hambatan samping",
    "faktor koreksi rasio arus belok kiri",
    "faktor koreksi rasio arus belok kanan",
    "faktor koreksi rasio arus jalan minor",
    "rasio arus belok total",
]
kurang = [p for p in wajib_ada if p not in parameter]
if kurang:
    st.error(
        f"Parameter berikut tidak ditemukan atau nilainya kosong/tidak valid di CSV: {', '.join(kurang)}"
    )
    st.stop()

# 9. Hitung Kapasitas (menggunakan perkalian *)
kapasitas = (
    parameter["kapasitas dasar"]
    * parameter["faktor koreksi lebar pendekat rata-rata"]
    * parameter["faktor koreksi median jalan mayor"]
    * parameter["faktor koreksi ukuran kota"]
    * parameter["faktor koreksi hambatan samping"]
    * parameter["faktor koreksi rasio arus belok kiri"]
    * parameter["faktor koreksi rasio arus belok kanan"]
    * parameter["faktor koreksi rasio arus jalan minor"]
)

# 10. Hitung Derajat Kejenuhan
derajat_kejenuhan = parameter["arus kendaraan total"] / kapasitas

# 11. Evaluasi Nilai Derajat Kejenuhan
if derajat_kejenuhan <= 0.85:
    derajat_kejenuhan_class = "dj-green"
    derajat_kejenuhan_badge_text = "MEMENUHI KRITERIA DESAIN"
    keterangan_derajat_kejenuhan = (
        "Nilai derajat kejenuhan berada pada rentang ≤ 0,85 (sesuai kriteria desain PKJI 2023). Jumlah kendaraan yang melewati simpang "
        "masih berada dalam batas kapasitas yang dapat ditampung sehingga kondisi lalu lintas tergolong terkendali."
    )
else:
    derajat_kejenuhan_class = "dj-red"
    derajat_kejenuhan_badge_text = "PERLU EVALUASI KINERJA SIMPANG"
    keterangan_derajat_kejenuhan = (
        "Nilai derajat kejenuhan > 0,85 (melebihi batas kriteria desain PKJI 2023). Arus kendaraan sudah terlalu mendekati "
        "atau melebihi kapasitas yang disarankan, sehingga berpotensi menyebabkan kepadatan dan antrean kendaraan."
    )


# 12. Hitung Tundaan Lalu Lintas 
if derajat_kejenuhan <= 0.60:
    tundaan_lalu_lintas = 2 + 8.2078 * derajat_kejenuhan - (1 - derajat_kejenuhan) ** 2
else:
    tundaan_lalu_lintas = 1.0504 / (0.2742 - 0.2042 * derajat_kejenuhan) - (1 - derajat_kejenuhan) ** 2

# 13. Hitung Tundaan Lalu Lintas Jalan Mayor
if derajat_kejenuhan <= 0.60:
    tundaan_mayor = 1.8000 + 5.8234 * derajat_kejenuhan - (1 - derajat_kejenuhan) ** 1.8
else:
    tundaan_mayor = (1.0503 / (0.3460 - 0.2460 * derajat_kejenuhan)) - (max(0, 1 - derajat_kejenuhan) ** 1.8)

# 14. Hitung Tundaan Lalu Lintas Jalan Minor
arus_total = parameter["arus kendaraan total"]
arus_mayor = parameter["arus kendaraan mayor"]
arus_minor = parameter["arus kendaraan minor"]
rasio_belok_total = parameter["rasio arus belok total"]

if arus_minor != 0:
    tundaan_minor = (arus_total * tundaan_lalu_lintas - arus_mayor * tundaan_mayor) / arus_minor
else:
    tundaan_minor = 0.0

# 15. Hitung Tundaan Geometri Rata-rata
if derajat_kejenuhan < 1:
    tundaan_geometri = (1 - derajat_kejenuhan) * (6 * rasio_belok_total + 3 * (1 - rasio_belok_total)) + 4 * derajat_kejenuhan
else:
    tundaan_geometri = 4.0

# 16. Hitung Total Tundaan
tundaan = tundaan_lalu_lintas + tundaan_geometri

# 17. Klasifikasi, Warna & Penjelasan Tingkat Pelayanan Berdasarkan Nilai Tundaan
if tundaan < 5:
    tingkat_pelayanan = "A"
    los_status = "SANGAT BAIK"
    los_style = "background-color:#DDF3E3; border:1.5px solid #86CFA0; color:#14532D;"
    rentang_tundaan = " < 5 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Waktu tunggu tambahan kendaraan sangat kecil sehingga pengendara hampir tidak tertahan lama di simpang."
    )
elif tundaan <= 15:
    tingkat_pelayanan = "B"
    los_status = "BAIK"
    los_style = "background-color:#ECFDF5; border:1.5px solid #6EE7B7; color:#065F46;"
    rentang_tundaan = "> 5 sampai 15 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Kendaraan hanya mengalami waktu tunggu ringan dan masih dapat melewati simpang dengan relatif lancar."
    )
elif tundaan <= 25:
    tingkat_pelayanan = "C"
    los_status = "CUKUP"
    los_style = "background-color:#FEF9C3; border:1.5px solid #FDE047; color:#854D0E;"
    rentang_tundaan = "> 15 sampai 25 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Tundaan mulai terasa sedang dan waktu tunggu kendaraan mulai tampak saat lalu lintas ramai."
    )
elif tundaan <= 40:
    tingkat_pelayanan = "D"
    los_status = "KURANG"
    los_style = "background-color:#FFEDD5; border:1.5px solid #FDBA74; color:#9A3412;"
    rentang_tundaan = "> 25 sampai 40 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Tundaan sudah cukup tinggi sehingga waktu tunggu dan potensi antrean mulai membebani pengendara."
    )
elif tundaan <= 60:
    tingkat_pelayanan = "E"
    los_status = "BURUK"
    los_style = "background-color:#FEE2E2; border:1.5px solid #FCA5A5; color:#991B1B;"
    rentang_tundaan = "> 40 sampai 60 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Tundaan tergolong besar dan kendaraan harus menunggu cukup lama sebelum melintas."
    )
else:
    tingkat_pelayanan = "F"
    los_status = "SANGAT BURUK"
    los_style = "background-color:#FCE1E1; border:1.5px solid #F29C9C; color:#7F1D1D;"
    rentang_tundaan = "> 60 detik/kendaraan"
    penjelasan_tp = (
        f"Tundaan sebesar {tundaan:.2f} detik/kendaraan berada pada rentang {rentang_tundaan}. "
        "Tundaan sangat besar dan waktu tunggu kendaraan sudah sangat panjang di simpang."
    )

# 18. Tampilan Hasil Analisis (Urutan PKJI 2023: Kapasitas -> DJ -> Tundaan -> LOS)
st.markdown(
    '<div class="section-heading"><div class="section-bar"></div><h3>HASIL ANALISIS KINERJA SIMPANG TAK BERSINYAL BERDASARKAN PKJI 2023</h3></div>',
    unsafe_allow_html=True,
)

# 19. Kapasitas (C)
kapasitas_html = (
    '<div class="kpi-wide-card">'
    '<div class="eval-text">'
    '<div class="eval-title" style="color: var(--slate);">Kapasitas Simpang (C)</div>'
    '<div class="eval-status" style="color: var(--navy);">KEMAMPUAN TAMPUNG SIMPANG</div>'
    '<p class="eval-desc" style="color: #475569;">Menunjukkan kemampuan simpang dalam menampung arus kendaraan berdasarkan kondisi geometrik, lingkungan, dan komposisi lalu lintas.</p>'
    '</div>'
    '<div class="eval-score navy-box">'
    '<span>Kapasitas (C)</span>'
    f'<strong>{kapasitas:.2f}</strong>'
    '<span style="margin-top:2px; font-weight:600; text-transform:none;">SMP/jam</span>'
    '</div>'
    '</div>'
)
st.markdown(kapasitas_html, unsafe_allow_html=True)

# 19B. Derajat Kejenuhan (DJ) - Persis Setelah Kapasitas & Sebelum Tundaan
derajat_kejenuhan_html = (
    f'<div class="eval-card {derajat_kejenuhan_class}">'
    '<div class="eval-text">'
    '<div class="eval-title">Evaluasi Derajat Kejenuhan (DJ)</div>'
    f'<div class="eval-status">{derajat_kejenuhan_badge_text}</div>'
    f'<p class="eval-desc">{keterangan_derajat_kejenuhan}</p>'
    '</div>'
    '<div class="eval-score">'
    '<span>Nilai DJ</span>'
    f'<strong>{derajat_kejenuhan:.2f}</strong>'
    '</div>'
    '</div>'
)
st.markdown(derajat_kejenuhan_html, unsafe_allow_html=True)

# 19C. 5 Kartu Parameter Tundaan (Hasil + Keterangan Langsung di Dalam Kartu)
tundaan_items = [
    (
        "Tundaan Lalu Lintas Simpang",
        f"{tundaan_lalu_lintas:.2f}",
        "detik/kendaraan",
        "Rata-rata waktu tunggu tambahan seluruh kendaraan akibat interaksi arus di simpang.",
        "",
    ),
    (
        "Tundaan Jalan Mayor",
        f"{tundaan_mayor:.2f}",
        "detik/kendaraan",
        "Waktu tunggu tambahan yang dialami kendaraan di ruas jalan utama/mayor.",
        "",
    ),
    (
        "Tundaan Jalan Minor",
        f"{tundaan_minor:.2f}",
        "detik/kendaraan",
        "Waktu tunggu tambahan kendaraan dari jalan minor saat menunggu celah masuk/menyeberang simpang.",
        "",
    ),
    (
        "Tundaan Geometri Rata-rata",
        f"{tundaan_geometri:.2f}",
        "detik/kendaraan",
        "Waktu tunggu tambahan akibat perlambatan dan percepatan kendaraan saat berbelok/melintasi geometri simpang.",
        "",
    ),
    (
        "Total Tundaan",
        f"{tundaan:.2f}",
        "detik/kendaraan",
        "Gabungan tundaan lalu lintas simpang dan tundaan geometri rata-rata; nilai ini yang menentukan Tingkat Pelayanan (A–F).",
        " span-2",
    ),
]

cards_html = '<div class="kpi-grid">'
for param_nama, param_nilai, param_satuan, param_ket, extra_cls in tundaan_items:
    cards_html += (
        f'<div class="kpi-card{extra_cls}">'
        '<div>'
        f'<div class="kpi-label">{param_nama}</div>'
        f'<div class="kpi-value">{param_nilai}</div>'
        f'<div class="kpi-unit">{param_satuan}</div>'
        '</div>'
        f'<div class="kpi-desc">{param_ket}</div>'
        '</div>'
    )
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

# 20. Kartu Evaluasi Tingkat Pelayanan (LOS) Berwarna Dinamis + Keterangan
los_html = (
    f'<div class="eval-card" style="{los_style}">'
    '<div class="eval-text">'
    '<div class="eval-title">Tingkat Pelayanan Simpang (Level of Service / LOS)</div>'
    f'<div class="eval-status">KELAS {tingkat_pelayanan} — {los_status}</div>'
    f'<p class="eval-desc">{penjelasan_tp}</p>'
    '</div>'
    '<div class="eval-score">'
    '<span>Tingkat Pelayanan</span>'
    f'<strong>{tingkat_pelayanan}</strong>'
    '</div>'
    '</div>'
)
st.markdown(los_html, unsafe_allow_html=True)

# 21. Selesai (End)
st.markdown(
    '<div class="finish-card">✔ ANALISIS SELESAI DILAKUKAN</div>',
    unsafe_allow_html=True,
)