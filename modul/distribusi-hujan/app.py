import io  # Panggil library 'io' untuk mengolah file sementara di memori (RAM) saat export gambar/Excel
import streamlit as st  # Panggil library 'streamlit' (pembuat tampilan web) disingkat 'st'
import pandas as pd  # Panggil library 'pandas' (pengolah tabel/Excel) disingkat 'pd'
import matplotlib.pyplot as plt  # Panggil library 'matplotlib.pyplot' (pembuat grafik) disingkat 'plt'

from modules.smart_reader import read_uploaded_file  # Ambil fungsi pembaca file Excel/CSV dari folder modules
from modules.statistics import hitung_statistik  # Ambil fungsi hitung statistik (Rbar, S, Cv, Cs, Ck) dari folder modules
from modules.distributions import hitung_distribusi, get_tabel_referensi  # Ambil fungsi hitung hujan rencana & tabel referensi
from modules.goodness_fit import uji_kesesuaian  # Ambil fungsi uji Chi-Square & Smirnov-Kolmogorov

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(  # Mengatur tampilan dasar tab browser dan lebar halaman web
    page_title="RainStat Studio — Rainfall Frequency Analyzer",  # Judul yang tampil di tab browser
    page_icon="🌊",  # Ikon kecil di tab browser
    layout="wide",  # Mengatur halaman web memakai lebar penuh layar (wide)
    initial_sidebar_state="expanded"  # Mengatur panel menu kiri (sidebar) langsung terbuka saat dibuka
)  # Tutup pengaturan halaman

# ==========================================
# CUSTOM CSS (PROFESSIONAL ENGINEERING THEME)
# ==========================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #F4F7FA;
        color: #1E293B;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        border-right: 1px solid #334155;
    }
    section[data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }
    section[data-testid="stSidebar"] .stRadio label {
        background-color: rgba(255, 255, 255, 0.04);
        padding: 10px 14px;
        border-radius: 10px;
        border: 1px solid transparent;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background-color: rgba(56, 189, 248, 0.12);
        border-color: rgba(56, 189, 248, 0.35);
    }

    /* Hero Header */
    .hero-box {
        background: linear-gradient(135deg, #0F172A 0%, #1D4ED8 65%, #0284C7 100%);
        padding: 28px 32px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.18);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 28px;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        font-size: 14px;
        color: #E0F2FE;
        margin: 0;
    }

    /* KPI Card */
    .kpi-card {
        background: #FFFFFF;
        padding: 20px 22px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2563EB;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
    }
    .kpi-card.teal { border-left-color: #0D9488; }
    .kpi-card.amber { border-left-color: #D97706; }
    .kpi-card.indigo { border-left-color: #4F46E5; }

    .kpi-label {
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: #64748B;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 24px;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 4px;
    }
    .kpi-desc {
        font-size: 12px;
        color: #64748B;
    }

    /* Section Card */
    .section-card {
        background: #FFFFFF;
        padding: 22px 24px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
        margin-bottom: 20px;
    }
    .section-title {
        font-size: 17px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 4px;
    }
    .section-sub {
        font-size: 13px;
        color: #64748B;
        margin-bottom: 16px;
    }

    /* Tombol Download */
    .stDownloadButton button {
        background: linear-gradient(135deg, #1D4ED8 0%, #0284C7 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 10px 20px !important;
        font-weight: 700 !important;
        width: 100%;
        box-shadow: 0 4px 12px rgba(29, 78, 216, 0.22) !important;
    }
   .stDownloadButton button:hover {
        opacity: 0.92;
    }

    /* Tombol Panduan di Sidebar */
    section[data-testid="stSidebar"] .stButton button {
        background: rgba(56, 189, 248, 0.14) !important;
        border: 1px solid rgba(56, 189, 248, 0.4) !important;
        color: #F8FAFC !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        background: rgba(56, 189, 248, 0.28) !important;
        border-color: #38BDF8 !important;
    }
/* Paksa semua label widget (termasuk File Uploader & Expander) jadi gelap dan jelas */
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    /* Kotak Upload File agar bersih dan teksnya terbaca jelas */
    [data-testid="stFileUploaderDropzone"] {
        background-color: #FFFFFF !important;
        border: 1.5px dashed #94A3B8 !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: #334155 !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #EFF6FF !important;
        color: #1D4ED8 !important;
        border: 1px solid #BFDBFE !important;
        font-weight: 600 !important;
    }

    /* Styling Tab: Jelas terlihat bahkan saat BELUM diklik */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #E2E8F0;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
    }
    .stTabs button[data-baseweb="tab"] {
        height: auto;
        padding: 9px 18px;
        border-radius: 8px;
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
    }
    .stTabs button[data-baseweb="tab"] * {
        color: #0F172A !important;
        font-size: 14px !important;
        font-weight: 600 !important;
    }
    .stTabs button[data-baseweb="tab"]:hover {
        background-color: #EFF6FF !important;
        border-color: #93C5FD !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #2563EB !important;
        border-color: #2563EB !important;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.28);
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] * {
        color: #FFFFFF !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }
</style>
""", unsafe_allow_html=True)  # Menjalankan kode CSS di atas untuk mengatur warna, font, kartu, tombol, dan tab web

def render_hero(badge, title, subtitle):  # Buat fungsi untuk menampilkan kotak header biru (banner judul) di atas tiap halaman
    st.markdown(f"""
    <div class="hero-box">
        <div class="hero-badge">{badge}</div>
        <div class="hero-title">{title}</div>
        <p class="hero-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)  # Render HTML kotak header dengan teks badge, title, dan subtitle

def render_kpi(label, value, desc, accent=""):  # Buat fungsi untuk menampilkan kartu angka ringkasan (KPI Card)
    st.markdown(f"""
    <div class="kpi-card {accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)  # Render HTML kartu KPI dengan warna garis samping sesuai 'accent'

def fig_to_png_bytes(fig):  # Buat fungsi untuk mengubah grafik Matplotlib jadi gambar PNG siap download
    """Mengonversi figure Matplotlib ke buffer PNG resolusi tinggi (300 DPI)."""  # Catatan fungsi (tidak dieksekusi)
    buf = io.BytesIO()  # Buat file sementara di memori RAM (BytesIO)
    fig.savefig(buf, format="png", dpi=300, bbox_inches="tight", facecolor="white")  # Simpan grafik ke RAM format PNG 300 DPI, latar putih
    buf.seek(0)  # Kembalikan kursor pembacaan file ke posisi paling awal (0)
    return buf.getvalue()  # Kembalikan data mentah gambar PNG-nya

def generate_template_excel():  # Buat fungsi untuk membuat file Excel Template standar (2 sheet)
    """Membuat file Excel template standar (2 sheet: Template_Data & Petunjuk_Pengisian)."""  # Catatan fungsi
    contoh_df = pd.DataFrame({  # Buat tabel pandas contoh data hujan (3 kolom)
        "Stasiun": ["Pos A", "Pos A", "Pos A", "Pos A", "Pos A",  # Isi kolom Stasiun (5 baris Pos A)
                    "Pos B", "Pos B", "Pos B", "Pos B", "Pos B"],  # Isi kolom Stasiun (5 baris Pos B)
        "Tahun": [2020, 2021, 2022, 2023, 2024,  # Isi kolom Tahun untuk Pos A
                  2020, 2021, 2022, 2023, 2024],  # Isi kolom Tahun untuk Pos B
        "Curah Hujan (mm)": [112.5, 98.0, 134.2, 87.5, 145.0,  # Isi contoh curah hujan Pos A
                             95.0, 121.4, 108.6, 139.0, 102.3]  # Isi contoh curah hujan Pos B
    })  # Tutup pembuatan tabel contoh_df

    petunjuk_df = pd.DataFrame({  # Buat tabel pandas berisi teks petunjuk pengisian template
        "Ketentuan": [  # Kolom 1: Daftar judul aturan
            "1. Nama Header Kolom",  # Aturan 1
            "2. Jenis Data yang Boleh Diisi",  # Aturan 2
            "3. Data Kosong / Tidak Ada Hujan",  # Aturan 3
            "4. Jumlah Tahun Pengamatan",  # Aturan 4
            "5. Penulisan Angka"  # Aturan 5
        ],  # Tutup kolom Ketentuan
        "Penjelasan": [  # Kolom 2: Penjelasan dari tiap aturan
            "Jangan ubah nama kolom di baris 1 sheet 'Template_Data' (Stasiun, Tahun, Curah Hujan (mm)).",  # Isi aturan 1
            "Boleh diisi data harian, maks bulanan (12 baris/tahun), atau langsung maks tahunan (1 baris/tahun). Sistem otomatis mengambil nilai tertinggi per tahun.",  # Isi aturan 2
            "Cukup biarkan kosong atau tidak perlu ditulis. Tidak perlu mengisi tanda strip (-) untuk hari yang kosong.",  # Isi aturan 3
            "Disarankan minimal 4 tahun pengamatan (n >= 4) per stasiun agar hasil uji statistik akurat.",  # Isi aturan 4
            "Gunakan angka positif (>= 0) dan titik (.) sebagai pemisah desimal. Hapus baris contoh sebelum mengunggah data Anda."  # Isi aturan 5
        ]  # Tutup kolom Penjelasan
    })  # Tutup pembuatan tabel petunjuk_df

    buf = io.BytesIO()  # Buat file Excel sementara di memori RAM
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:  # 'with' = buka penulis Excel (openpyxl), otomatis ditutup setelah selesai
        contoh_df.to_excel(writer, sheet_name="Template_Data", index=False)  # Simpan tabel contoh ke sheet "Template_Data" tanpa nomor baris (index=False)
        petunjuk_df.to_excel(writer, sheet_name="Petunjuk_Pengisian", index=False)  # Simpan tabel petunjuk ke sheet "Petunjuk_Pengisian"
    buf.seek(0)  # Kembalikan kursor file ke awal
    return buf.getvalue()  # Kembalikan data mentah file Excel

def get_demo_data():  # Buat fungsi penyedia data contoh (demo) 5 stasiun x 10 tahun
    """Menyediakan dataset contoh (5 stasiun x 10 tahun) agar user bisa langsung mencoba aplikasi."""  # Catatan fungsi
    tahun_list = list(range(2015, 2025))  # Buat list urutan tahun dari 2015 sampai 2024 (10 tahun)
    data_pos = {  # Kamus berisi 5 nama pos dan masing-masing 10 angka curah hujan
        "Pos Utara":   [98, 115, 104, 132, 89, 146, 118, 125, 110, 138],  # Data hujan Pos Utara
        "Pos Selatan": [84, 92, 110, 78, 124, 96, 135, 102, 88, 119],  # Data hujan Pos Selatan
        "Pos Timur":   [120, 105, 142, 118, 156, 128, 112, 165, 134, 148],  # Data hujan Pos Timur
        "Pos Barat":   [76, 88, 95, 108, 82, 114, 91, 103, 126, 97],  # Data hujan Pos Barat
        "Pos Pusat":   [105, 122, 114, 98, 138, 129, 144, 116, 152, 121]  # Data hujan Pos Pusat
    }  # Tutup kamus data_pos
    rows = []  # Buat list kosong untuk menampung tiap baris tabel
    for stasiun, nilai_list in data_pos.items():  # Perulangan untuk setiap pos dan daftar hujannya
        for thn, mm in zip(tahun_list, nilai_list):  # 'zip' = pasangkan tahun dan nilai hujan secara sejajar
            rows.append({"Stasiun": stasiun, "Tahun": thn, "Curah Hujan (mm)": float(mm)})  # Tambah 1 baris data ke list 'rows'
    return pd.DataFrame(rows)  # Ubah list 'rows' jadi tabel DataFrame pandas lalu kembalikan

# ==========================================
# TUTORIAL INTERAKTIF (ONBOARDING POP-UP)
# ==========================================
if "tutorial_seen" not in st.session_state:  # 'st.session_state' = memori penyimpanan web agar data tidak hilang saat klik. Cek apakah status tutorial sudah ada
    st.session_state["tutorial_seen"] = False  # Jika belum ada, set False (user belum lihat pop-up panduan)
if "tutorial_step" not in st.session_state:  # Cek apakah posisi langkah tutorial sudah tersimpan
    st.session_state["tutorial_step"] = 1  # Jika belum, mulai dari langkah 1

def _next_step():  # Buat fungsi untuk tombol "Lanjut" di pop-up panduan
    st.session_state["tutorial_step"] = min(4, st.session_state["tutorial_step"] + 1)  # Tambah langkah +1, maksimal mentok di 4 (min)

def _prev_step():  # Buat fungsi untuk tombol "Sebelumnya" di pop-up panduan
    st.session_state["tutorial_step"] = max(1, st.session_state["tutorial_step"] - 1)  # Kurangi langkah -1, minimal mentok di 1 (max)

@st.dialog("🌊 Panduan Singkat RainStat Studio", width="large")  # Dekorator '@st.dialog' = ubah fungsi di bawah jadi jendela pop-up lebar
def show_tutorial_dialog():  # Fungsi isi jendela pop-up panduan
    step = st.session_state.get("tutorial_step", 1)  # Ambil nomor langkah saat ini dari session_state (default 1)
    st.progress(step / 4, text=f"Langkah {step} dari 4")  # Tampilkan bar kemajuan (progress bar) sesuai langkah 1-4

    if step == 1:  # Jika sedang di langkah 1
        st.markdown("### 1. Apa itu RainStat Studio?")  # Tampilkan judul langkah 1
        st.write(  # 'st.write' = tampilkan teks paragraf ke layar
            "**RainStat Studio** adalah aplikasi web analisis frekuensi curah hujan untuk membantu "  # Baris 1 teks
            "perhitungan hidrologi secara otomatis—mulai dari ekstraksi hujan harian maksimum tahunan "  # Baris 2 teks
            "hingga penentuan **Curah Hujan Rancangan ($X_T$)** pada kala ulang **2, 5, 10, 25, 50, dan 100 tahun**."  # Baris 3 teks
        )  # Tutup st.write
        st.info(  # 'st.info' = tampilkan kotak catatan warna biru
            "💡 **Cocok untuk:** Tugas kuliah hidrologi, perencanaan drainase/bangunan air, "  # Baris 1 teks info
            "dan evaluasi sebaran curah hujan lintas pos stasiun secara cepat."  # Baris 2 teks info
        )  # Tutup st.info

    elif step == 2:  # Jika sedang di langkah 2
        st.markdown("### 2. Data Apa yang Harus Disiapkan?")  # Tampilkan judul langkah 2
        st.write("Siapkan file berformat **Excel (`.xlsx` / `.xls`)** atau **CSV (`.csv`)** dengan ketentuan:")  # Tampilkan teks pengantar
        st.markdown(r"""
- **Format BMKG:** File rekaman data curah hujan harian asli dari BMKG (sistem otomatis mendeteksi setiap stasiun dan mengambil nilai maksimum tahunannya).
- **Jumlah Data:** Disarankan minimal **4 tahun pengamatan ($n \ge 4$)** per stasiun agar uji statistik akurat.
- **Nilai Data:** Curah hujan harus bernilai positif ($\ge 0$). Sel kosong otomatis diabaikan oleh sistem.
        """)  # Tampilkan daftar syarat data (r""" = raw string supaya simbol matematika \ge tidak error)

    elif step == 3:  # Jika sedang di langkah 3
        st.markdown("### 3. Alur Penggunaan Menu (Panel Kiri)")  # Tampilkan judul langkah 3
        st.write("Gunakan menu di sidebar secara berurutan dari atas ke bawah:")  # Tampilkan teks pengantar
        st.markdown(r"""
1. **📂 Input Data** — Unggah file hujan Anda dan cek hasil ekstraksi maksimum tahunan.
2. **📐 Statistik Data** — Lihat parameter statistik ($\bar{R}, S, C_v, C_s, C_k$) dan kandidat distribusi awal.
3. **📈 Distribusi Probabilitas** — Bandingkan hasil hujan rancangan dari 4 metode (*Normal, Log Normal, Gumbel, Log Pearson III*).
4. **✅ Uji Kesesuaian** — Cek hasil validasi **Chi-Square** dan **Smirnov-Kolmogorov** ($\alpha = 5\%$).
5. **🎯 Hasil Analisis** — Lihat rekomendasi distribusi terbaik, grafik kurva kala ulang, dan tombol unduh laporan.
        """)  # Tampilkan daftar urutan menu analisis

    elif step == 4:  # Jika sedang di langkah 4
        st.markdown("### 4. Output yang Akan Anda Dapatkan")  # Tampilkan judul langkah 4
        st.markdown("""
- **Tabel Ringkasan & Statistik** lengkap untuk semua stasiun sekaligus.
- **Keputusan Distribusi Terbaik** yang lolos kedua uji kesesuaian.
- **Grafik Resolusi Tinggi (`.png` 300 DPI)** siap tempel ke laporan/skripsi.
- **Laporan Excel Multi-Sheet (`.xlsx`)** berisi seluruh data, perhitungan, dan hasil uji.
        """)  # Tampilkan daftar output aplikasi
        st.success("✅ Anda bisa membuka panduan ini kembali kapan saja lewat tombol **📖 Panduan Penggunaan** di panel kiri.")  # 'st.success' = kotak pesan warna hijau

    st.markdown("---")  # Tampilkan garis pemisah horizontal
    c_prev, c_skip, c_next = st.columns([1, 1, 1])  # Bagi area tombol jadi 3 kolom sama lebar

    with c_prev:  # Isi kolom kiri (tombol Sebelumnya)
        if step > 1:  # Muncul hanya jika bukan di langkah 1
            st.button("⬅️ Sebelumnya", on_click=_prev_step, use_container_width=True)  # Tombol yang memanggil _prev_step saat diklik

    with c_skip:  # Isi kolom tengah (tombol Lewati)
        if step < 4:  # Muncul hanya sebelum langkah terakhir
            if st.button("Lewati", use_container_width=True):  # Jika tombol Lewati diklik
                st.session_state["tutorial_step"] = 1  # Reset langkah ke 1
                st.rerun()  # 'st.rerun()' = muat ulang halaman agar pop-up langsung tertutup

    with c_next:  # Isi kolom kanan (tombol Lanjut / Mulai)
        if step < 4:  # Jika belum sampai langkah 4
            st.button("Lanjut ➡️", on_click=_next_step, type="primary", use_container_width=True)  # Tampilkan tombol Lanjut warna utama (biru)
        else:  # Jika sudah di langkah 4
            if st.button("🚀 Mulai Analisis", type="primary", use_container_width=True):  # Jika tombol Mulai Analisis diklik
                st.session_state["tutorial_step"] = 1  # Reset langkah ke 1
                st.rerun()  # Muat ulang halaman untuk menutup pop-up

# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
with st.sidebar:  # 'with st.sidebar' = semua elemen di blok ini ditaruh di panel menu sebelah kiri
    st.markdown("""
    <div style="padding: 8px 4px 16px 4px;">
        <div style="font-size: 22px; font-weight: 800; letter-spacing: -0.5px;">🌊 RainStat Studio</div>
        <div style="font-size: 12px; color: #94A3B8 !important; margin-top: 2px;">Hydrological Frequency System</div>
    </div>
    """, unsafe_allow_html=True)  # Tampilkan logo & subjudul aplikasi di atas sidebar

    menu = st.radio(  # 'st.radio' = buat daftar pilihan menu; pilihan yang aktif disimpan ke variabel 'menu'
        "NAVIGASI ANALISIS",  # Label menu (disembunyikan)
        [  # List 6 pilihan halaman aplikasi
            "📊  Dashboard",  # Halaman 1
            "📂  Input Data",  # Halaman 2
            "📐  Statistik Data",  # Halaman 3
            "📈  Distribusi Probabilitas",  # Halaman 4
            "✅  Uji Kesesuaian",  # Halaman 5
            "🎯  Hasil Analisis"  # Halaman 6
        ],  # Tutup list menu
        label_visibility="collapsed"  # Sembunyikan tulisan "NAVIGASI ANALISIS" agar tampilan bersih
    )  # Tutup st.radio

    st.markdown("<hr style='border-color: #334155; margin: 20px 0;'>", unsafe_allow_html=True)  # Garis pemisah tipis di sidebar
    if "data_maksimum" in st.session_state:  # Cek apakah dataset hujan sudah pernah di-upload / dimuat
        jml_st = len(st.session_state["daftar_stasiun"])  # Hitung jumlah stasiun yang tersimpan
        st.markdown(f"""
        <div style="background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(16, 185, 129, 0.35);
                    padding: 12px; border-radius: 10px; font-size: 12px;">
            <div style="font-weight: 700; color: #6EE7B7 !important;">● Dataset Aktif</div>
            <div style="margin-top: 4px; color: #CBD5E1 !important;">{jml_st} Stasiun Pengamatan siap dianalisis.</div>
        </div>
        """, unsafe_allow_html=True)  # Tampilkan kotak status warna hijau (Dataset Aktif)
    else:  # Jika belum ada dataset yang di-upload
        st.markdown("""
        <div style="background: rgba(245, 158, 11, 0.14); border: 1px solid rgba(245, 158, 11, 0.35);
                    padding: 12px; border-radius: 10px; font-size: 12px;">
            <div style="font-weight: 700; color: #FCD34D !important;">● Menunggu Dataset</div>
            <div style="margin-top: 4px; color: #CBD5E1 !important;">Unggah file BMKG di menu Input Data.</div>
        </div>
        """, unsafe_allow_html=True)  # Tampilkan kotak status warna kuning (Menunggu Dataset)

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)  # Beri jarak kosong ke bawah 12px
    if st.button("📖 Panduan Penggunaan", use_container_width=True):  # Jika tombol Panduan di sidebar diklik
        st.session_state["tutorial_step"] = 1  # Reset langkah panduan ke 1
        show_tutorial_dialog()  # Buka kembali jendela pop-up panduan

if not st.session_state["tutorial_seen"]:  # Jika user baru pertama kali membuka web (tutorial_seen masih False)
    st.session_state["tutorial_seen"] = True  # Ubah jadi True supaya pop-up tidak muncul terus tiap klik
    show_tutorial_dialog()  # Otomatis tampilkan pop-up panduan saat pertama kali masuk

# ==========================================
# 1. DASHBOARD
# ==========================================
if menu == "📊  Dashboard":  # Jika user memilih menu "Dashboard" di sidebar
    render_hero(  # Panggil fungsi render_hero untuk tampilkan banner judul biru di atas
        "Hydrological Engineering Suite",  # Teks lencana kecil (badge)
        "Dashboard Analisis Frekuensi Curah Hujan",  # Judul utama
        "Pemrosesan otomatis data hujan harian BMKG, estimasi parameter statistik, hujan rancangan kala ulang, dan uji kesesuaian distribusi."  # Subjudul
    )  # Tutup render_hero

    if "data_maksimum" not in st.session_state:  # Jika belum ada data hujan yang di-upload (tampilan awal kosong)
        c1, c2, c3, c4 = st.columns(4)  # Bagi layar jadi 4 kolom sejajar untuk 4 kartu KPI
        with c1:  # Isi kolom 1
            render_kpi("Tahap 1", "Input BMKG", "Ekstraksi hujan maksimum tahunan otomatis")  # Kartu tahap 1 (warna default biru)
        with c2:  # Isi kolom 2
            render_kpi("Tahap 2", "Parameter", "Hitung R̄, S, Cv, Cs, dan Ck", "teal")  # Kartu tahap 2 (aksen hijau toska)
        with c3:  # Isi kolom 3
            render_kpi("Tahap 3", "4 Distribusi", "Normal, Log Normal, Gumbel, LP3", "indigo")  # Kartu tahap 3 (aksen ungu)
        with c4:  # Isi kolom 4
            render_kpi("Tahap 4", "Uji Validasi", "Chi-Square & Smirnov-Kolmogorov", "amber")  # Kartu tahap 4 (aksen oranye)

        st.markdown("""
<div class="section-card">
    <div class="section-title">🌊 Tentang RainStat Studio</div>
    <div class="section-sub" style="margin-bottom: 10px;">
        <b>RainStat Studio</b> adalah sistem analisis frekuensi curah hujan berbasis web untuk mempercepat perhitungan hidrologi—mulai dari ekstraksi hujan maksimum tahunan hingga penentuan <b>Curah Hujan Rancangan (X<sub>T</sub>)</b> dan pemilihan distribusi probabilitas terbaik secara otomatis.
    </div>
    <div style="background: #EFF6FF; border-left: 4px solid #2563EB; padding: 10px 14px; border-radius: 8px; font-size: 13px; color: #1E3A8A;">
        <b>Cara Mulai:</b> Buka menu <b>📂 Input Data</b> di panel kiri untuk mengunggah file Excel/CSV Anda. Jika masih ragu dengan alurnya, klik tombol <b>📖 Panduan Penggunaan</b> di bagian bawah panel kiri.
    </div>
</div>
""", unsafe_allow_html=True)  # Tampilkan kartu penjelasan "Tentang RainStat Studio"

        col_info1, col_info2 = st.columns(2)  # Bagi layar jadi 2 kolom sejajar untuk kartu Format Input & Output
        with col_info1:  # Isi kolom kiri
            st.markdown("""
<div class="section-card" style="min-height: 255px;">
    <div class="section-title">📄 Format Input yang Didukung</div>
    <div class="section-sub" style="margin-bottom: 10px;">Sistem menerima file <b>Excel (.xlsx / .xls)</b> dan <b>CSV (.csv)</b> dengan dua pilihan format:</div>
    <ul style="font-size: 13.5px; color: #334155; padding-left: 18px; line-height: 1.75; margin: 0;">
        <li><b>Data Harian Asli BMKG:</b> Langsung unggah tanpa perlu merapikan manual; sistem otomatis mendeteksi semua pos stasiun &amp; mengambil nilai maksimum tahunannya.</li>
        <li><b>Tabel Standar (3 Kolom):</b> Cukup berisi kolom <code>Stasiun</code>, <code>Tahun</code>, dan <code>Curah Hujan (mm)</code> (bisa diisi data harian, maks bulanan, atau maks tahunan langsung).</li>
        <li><b>Ketentuan Data:</b> Disarankan minimal <b>4 tahun pengamatan (n ≥ 4)</b> per stasiun dan nilai curah hujan positif (≥ 0). Sel kosong otomatis diabaikan.</li>
    </ul>
</div>
""", unsafe_allow_html=True)  # Tampilkan kartu penjelasan Format Input

        with col_info2:  # Isi kolom kanan
            st.markdown("""
<div class="section-card" style="min-height: 255px;">
    <div class="section-title">🎯 Output yang Dihasilkan</div>
    <div class="section-sub" style="margin-bottom: 10px;">Seluruh perhitungan hidrologi diproses otomatis dalam sekali unggah:</div>
    <ul style="font-size: 13.5px; color: #334155; padding-left: 18px; line-height: 1.75; margin: 0;">
        <li><b>Ringkasan &amp; Statistik:</b> Ekstraksi hujan maks tahunan, parameter statistik (R̄, S, C<sub>v</sub>, C<sub>s</sub>, C<sub>k</sub>), dan klasifikasi kandidat distribusi awal.</li>
        <li><b>Curah Hujan Rancangan (X<sub>T</sub>):</b> Estimasi kala ulang <b>2, 5, 10, 25, 50, dan 100 tahun</b> untuk 4 metode (Normal, Log Normal, Gumbel, Log Pearson III).</li>
        <li><b>Validasi &amp; Ekspor Siap Laporan:</b> Hasil uji <b>Chi-Square</b> &amp; <b>Smirnov-Kolmogorov</b> (α = 5%), grafik kurva resolusi tinggi (<b>.png 300 DPI</b>), serta laporan <b>Excel multi-sheet (.xlsx)</b>.</li>
    </ul>
</div>
""", unsafe_allow_html=True)  # Tampilkan kartu penjelasan Output yang Dihasilkan
    else:  # Jika data hujan SUDAH di-upload (tampilkan ringkasan angka & grafik dashboard)
        data_max = st.session_state["data_maksimum"]  # Ambil tabel data hujan maksimum tahunan dari memori session_state
        df_stat = hitung_statistik(data_max)  # Hitung tabel statistik untuk semua stasiun

        c1, c2, c3, c4 = st.columns(4)  # Bagi layar jadi 4 kolom untuk kartu ringkasan data
        with c1:  # Kolom 1: Total Stasiun
            render_kpi("Total Stasiun", f"{len(df_stat)} Pos", ", ".join(df_stat["Stasiun"].tolist()))  # Tampilkan jumlah pos & daftar namanya (digabung koma pakai .join)
        with c2:  # Kolom 2: Periode Data
            rentang = f"{int(data_max['Tahun'].min())}–{int(data_max['Tahun'].max())}"  # Buat teks rentang tahun (tahun terkecil - tahun terbesar)
            render_kpi("Periode Data", rentang, f"{int(df_stat['Jumlah Data (n)'].iloc[0])} Tahun Pengamatan", "teal")  # Tampilkan rentang & lama tahun pengamatan (iloc[0] = baris pertama)
        with c3:  # Kolom 3: Hujan Tertinggi
            max_row = data_max.loc[data_max["Curah Hujan (mm)"].idxmax()]  # '.idxmax()' = cari posisi baris yang curah hujannya paling tinggi, lalu ambil 1 baris itu (.loc)
            render_kpi("Hujan Tertinggi", f"{max_row['Curah Hujan (mm)']:.0f} mm", f"Pos {max_row['Stasiun']} ({int(max_row['Tahun'])})", "indigo")  # Tampilkan rekor hujan tertinggi (:.0f = tanpa koma)
        with c4:  # Kolom 4: Rata-rata Wilayah
            avg_all = data_max["Curah Hujan (mm)"].mean()  # Hitung rata-rata (.mean) curah hujan dari semua stasiun
            render_kpi("Rata-rata Wilayah", f"{avg_all:.1f} mm", "Rerata hujan maks tahunan", "amber")  # Tampilkan rata-rata wilayah (:.1f = 1 angka di belakang koma)

        st.markdown("#### 📊 Ringkasan Visual Curah Hujan Antar Stasiun")  # Tampilkan subjudul bagian grafik

        summary_st = data_max.groupby("Stasiun", as_index=False).agg(  # Kelompokkan per Stasiun (.groupby) lalu hitung ringkasan (.agg)
            Rata_rata=("Curah Hujan (mm)", "mean"),  # Kolom baru 'Rata_rata' berisi nilai rata-rata hujan tiap pos
            Maksimum=("Curah Hujan (mm)", "max")  # Kolom baru 'Maksimum' berisi rekor hujan tertinggi tiap pos
        )  # Tutup pembuatan tabel summary_st

        n_stasiun = max(1, len(summary_st))  # Hitung jumlah stasiun (minimal 1 biar tidak error)
        tinggi_fig = max(4.5, n_stasiun * 1.05)  # Atur tinggi kanvas grafik otomatis mengikuti banyaknya stasiun
        fig_dash = plt.figure(figsize=(13, tinggi_fig), facecolor="white")  # Buat kanvas gambar Matplotlib lebar 13 inci, latar putih
        gs = fig_dash.add_gridspec(n_stasiun, 2, width_ratios=[1.15, 1], hspace=0.45, wspace=0.25)  # Bagi kanvas jadi grid 2 kolom (kiri bar chart, kanan grafik mini per pos)

        # Panel Kiri: Bar Chart
        ax_bar = fig_dash.add_subplot(gs[:, 0])  # Buat area grafik batang di seluruh baris kolom kiri (gs[:, 0])
        x = range(len(summary_st))  # Buat posisi sumbu X untuk tiap stasiun (0, 1, 2, dst.)
        width = 0.36  # Atur lebar masing-masing batang grafik

        bars1 = ax_bar.bar([i - width/2 for i in x], summary_st["Rata_rata"], width, label="Rata-rata (mm)", color="#3B82F6", zorder=3)  # Gambar batang biru (Rata-rata) geser sedikit ke kiri
        bars2 = ax_bar.bar([i + width/2 for i in x], summary_st["Maksimum"], width, label="Rekor Maksimum (mm)", color="#0F172A", zorder=3)  # Gambar batang gelap (Maksimum) geser sedikit ke kanan

        for b in bars1:  # Perulangan untuk menaruh label angka di atas setiap batang Rata-rata
            ax_bar.text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{b.get_height():.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1D4ED8")  # Tulis angka persis di tengah atas batang
        for b in bars2:  # Perulangan untuk menaruh label angka di atas setiap batang Maksimum
            ax_bar.text(b.get_x() + b.get_width()/2, b.get_height() + 3, f"{b.get_height():.0f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F172A")  # Tulis angka persis di tengah atas batang

        ax_bar.set_title("Perbandingan Rata-rata vs Rekor Maksimum", fontsize=11, fontweight="bold", color="#0F172A", pad=12)  # Beri judul grafik batang
        ax_bar.set_xticks(list(x))  # Tentukan posisi tanda sumbu X
        ax_bar.set_xticklabels(summary_st["Stasiun"], fontsize=9.5, fontweight="bold", color="#334155")  # Isi label sumbu X dengan nama-nama stasiun
        ax_bar.set_ylabel("Curah Hujan (mm)", fontsize=9.5, fontweight="bold", color="#334155")  # Beri label sumbu Y
        ax_bar.set_ylim(0, summary_st["Maksimum"].max() * 1.18)  # Atur batas atas sumbu Y dilebihkan 18% biar angka di atas batang tidak kepotong
        ax_bar.spines["top"].set_visible(False)  # Hilangkan garis bingkai atas grafik biar rapi
        ax_bar.spines["right"].set_visible(False)  # Hilangkan garis bingkai kanan grafik
        ax_bar.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)  # Tambah garis bantu (grid) putus-putus mendatar
        ax_bar.legend(frameon=False, loc="upper right", fontsize=9)  # Tampilkan legenda di pojok kanan atas tanpa kotak bingkai

        # Panel Kanan: 5 Grafik Mini Terpisah
        palette = ["#2563EB", "#0D9488", "#D97706", "#7C3AED", "#E11D48"]  # Daftar 5 kode warna berbeda untuk garis tren tiap pos
        stasiun_urut = summary_st["Stasiun"].tolist()  # Ambil daftar nama stasiun sebagai list

        for idx, stasiun in enumerate(stasiun_urut):  # Perulangan untuk menggambar grafik tren mini tiap stasiun satu per satu
            ax_sub = fig_dash.add_subplot(gs[idx, 1])  # Buat kotak grafik mini di baris ke-'idx', kolom kanan (1)
            grup = data_max[data_max["Stasiun"] == stasiun].sort_values("Tahun")  # Filter data khusus stasiun ini lalu urutkan berdasarkan Tahun
            warna = palette[idx % len(palette)]  # Pilih warna dari 'palette' (pakai modulo '%' biar warna berulang kalau stasiun > 5)

            ax_sub.plot(grup["Tahun"], grup["Curah Hujan (mm)"], color=warna, linewidth=2, marker="o", markersize=4)  # Gambar grafik garis dengan titik bulat (marker="o")
            ax_sub.fill_between(grup["Tahun"], grup["Curah Hujan (mm)"], color=warna, alpha=0.12)  # Beri arsiran warna transparan (alpha=0.12) di bawah garis
            ax_sub.set_ylabel(stasiun, fontsize=8.5, fontweight="bold", color="#1E293B", rotation=0, ha="right", va="center", labelpad=8)  # Tulis nama stasiun mendatar di sebelah kiri grafik
            ax_sub.set_yticks([])  # Sembunyikan angka sumbu Y biar grafik mini tetap bersih
            ax_sub.spines["top"].set_visible(False)  # Hilangkan bingkai atas
            ax_sub.spines["right"].set_visible(False)  # Hilangkan bingkai kanan
            ax_sub.spines["left"].set_visible(False)  # Hilangkan bingkai kiri
            ax_sub.grid(axis="x", linestyle=":", alpha=0.5, color="#CBD5E1")  # Tambah garis bantu titik-titik vertikal per tahun

            if idx == 0:  # Jika ini grafik mini paling atas (index 0)
                ax_sub.set_title(f"Pola Tren Tahunan per Pos ({rentang})", fontsize=11, fontweight="bold", color="#0F172A", pad=10)  # Beri judul di atas grafik pertama saja
            if idx < len(stasiun_urut) - 1:  # Jika bukan grafik mini yang paling bawah
                ax_sub.set_xticks(grup["Tahun"])  # Set posisi garis tahun
                ax_sub.set_xticklabels([])  # Sembunyikan tulisan angka tahunnya biar tidak numpuk
                ax_sub.spines["bottom"].set_visible(False)  # Hilangkan garis bawah
            else:  # Jika ini grafik mini paling bawah
                ax_sub.set_xticks(grup["Tahun"])  # Tampilkan posisi dan angka tahun di sumbu X paling bawah
                ax_sub.tick_params(axis="x", labelsize=8.5)  # Atur ukuran huruf angka tahun jadi 8.5

        st.pyplot(fig_dash)  # Tampilkan seluruh kanvas grafik (fig_dash) ke layar web Streamlit

        col_btn_d1, col_btn_d2 = st.columns([1, 2.5])  # Bagi area bawah grafik jadi 2 kolom (tombol download di kiri, kosong di kanan)
        with col_btn_d1:  # Isi kolom kiri
            st.download_button(  # Buat tombol untuk mengunduh grafik dashboard
                label="🖼️ Unduh Ringkasan Grafik (.png)",  # Teks di dalam tombol
                data=fig_to_png_bytes(fig_dash),  # Panggil fungsi fig_to_png_bytes untuk ubah grafik jadi file PNG
                file_name="Ringkasan_Grafik_Hujan.png",  # Nama file saat di-download
                mime="image/png"  # Tipe file (gambar PNG)
            )  # Tutup st.download_button

# ==========================================
# 2. INPUT DATA
# ==========================================
elif menu == "📂  Input Data":  # Jika user memilih menu "Input Data" di panel kiri (sidebar)
    render_hero(  # Panggil fungsi render_hero untuk menampilkan banner judul biru di bagian atas halaman
        "Data Ingestion & Validation",  # Teks lencana kecil (badge) di atas judul
        "Input & Ekstraksi Data Curah Hujan",  # Judul utama halaman
        "Unggah file data hujan harian asli BMKG atau gunakan Template Standar (3 kolom). Sistem otomatis mengambil nilai maksimum tahunan tiap pos."  # Subjudul halaman
    )  # Tutup pemanggilan fungsi render_hero

    col_t1, col_t2 = st.columns(2)  # Membagi layar menjadi 2 kolom sejajar sama lebar (kiri: download template, kanan: data demo)
    with col_t1:  # Mengisi elemen ke dalam kolom pertama (sebelah kiri)
        st.markdown("""
        <div class="section-card" style="margin-bottom: 10px;">
            <div class="section-title">📥 Belum Punya Format BMKG?</div>
            <div class="section-sub" style="margin-bottom: 0;">
                Unduh <b>Template Standar (3 Kolom)</b>. Cocok jika Anda hanya memiliki data hujan harian non-BMKG, maksimum bulanan, atau maksimum tahunan.
            </div>
        </div>
        """, unsafe_allow_html=True)  # Menampilkan kartu penjelasan untuk tombol unduh template Excel
        st.download_button(  # Membuat tombol untuk mengunduh file template Excel
            label="📥 Unduh Template Excel (.xlsx)",  # Teks yang tertulis di dalam tombol
            data=generate_template_excel(),  # Isi file yang diunduh (memanggil fungsi generate_template_excel)
            file_name="Template_Data_Hujan_RainStat.xlsx",  # Nama file otomatis saat tersimpan di komputer user
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # Tipe format resmi file Excel (.xlsx)
            use_container_width=True  # Membuat lebar tombol memenuhi seluruh lebar kolomnya
        )  # Tutup pembuatan tombol download

    with col_t2:  # Mengisi elemen ke dalam kolom kedua (sebelah kanan)
        st.markdown("""
        <div class="section-card" style="margin-bottom: 10px;">
            <div class="section-title">✨ Ingin Coba Tanpa Unggah File?</div>
            <div class="section-sub" style="margin-bottom: 0;">
                Gunakan <b>Dataset Contoh (5 Pos, 10 Tahun)</b> untuk langsung melihat seluruh hasil statistik, distribusi, uji validasi, dan grafik.
            </div>
        </div>
        """, unsafe_allow_html=True)  # Menampilkan kartu penjelasan untuk tombol Data Demo
        if st.button("✨ Muat Data Demo", type="primary", use_container_width=True):  # Jika tombol "Muat Data Demo" diklik oleh user
            demo_df = get_demo_data()  # Ambil tabel data contoh (5 stasiun x 10 tahun) dari fungsi get_demo_data()
            st.session_state["data_harian"] = demo_df  # Simpan data mentah ke memori web (session_state)
            st.session_state["data_maksimum"] = demo_df.copy()  # Salin tabel ke memori 'data_maksimum' agar bisa dipakai semua menu
            st.session_state["daftar_stasiun"] = sorted(demo_df["Stasiun"].unique().tolist())  # Ambil nama stasiun unik (.unique), ubah jadi list, lalu urutkan (sorted)
            st.session_state["sumber_data"] = "Dataset Contoh (Demo — 5 Pos Stasiun)"  # Simpan label keterangan asal data
            st.rerun()  # Muat ulang halaman web agar status dataset langsung berubah aktif

    with st.expander("❓ Lihat Contoh Struktur Tabel Standar & Aturan Pengisian"):  # Membuat kotak lipat (accordion) yang bisa diklik buka/tutup
        st.markdown("""
- **Data Asli BMKG (`.xlsx` / `.xls`):** Unggah langsung tanpa perlu diubah.
- **Template Standar (`.xlsx` / `.csv`):** Cukup berisi 3 kolom persis seperti contoh di bawah. Jika hanya punya **data maks tahunan**, cukup isi **1 baris per tahun** (tidak perlu isi tanda strip `-` untuk hari yang kosong).
        """)  # Menampilkan teks aturan pengisian data di dalam kotak lipat
        st.dataframe(pd.DataFrame({  # Menampilkan tabel contoh kecil ke layar (st.dataframe) dari kamus DataFrame
            "Stasiun": ["Pos A", "Pos A", "Pos B", "Pos B"],  # Contoh isi kolom Stasiun
            "Tahun": [2022, 2023, 2022, 2023],  # Contoh isi kolom Tahun
            "Curah Hujan (mm)": [134.2, 87.5, 108.6, 139.0]  # Contoh isi kolom Curah Hujan
        }), use_container_width=True, hide_index=True)  # Lebar tabel penuh dan sembunyikan nomor indeks baris (hide_index=True)

    st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)  # Memberi jarak spasi vertikal 12 pixel
    uploaded_file = st.file_uploader(  # Membuat kotak upload file (drag & drop); file yang diunggah disimpan ke variabel 'uploaded_file'
        "Unggah File Data Hujan — Excel (.xlsx/.xls) atau CSV (.csv)",  # Teks label di atas kotak upload
        type=["xlsx", "xls", "csv"]  # Membatasi hanya ekstensi file Excel dan CSV yang boleh diunggah
    )  # Tutup st.file_uploader

    if uploaded_file is None:  # Jika user belum mengunggah file apa pun (atau menghapus file yang diunggah)
        st.session_state["last_uploaded_key"] = None  # Kosongkan penanda file terakhir di memori
    else:  # Jika ada file yang diunggah oleh user
        file_key = f"{uploaded_file.name}_{uploaded_file.size}"  # Buat ID unik dari gabungan nama file dan ukuran file (bytes)
        if st.session_state.get("last_uploaded_key") != file_key:  # Cek apakah file ini baru (berbeda dengan yang sudah diproses sebelumnya)
            try:  # 'try' = coba jalankan proses baca file (pengaman agar program tidak crash jika file rusak)
                with st.spinner("Membaca struktur tabel dan memvalidasi data..."):  # Menampilkan animasi loading berputar selama proses membaca file
                    uploaded_file.seek(0)  # Kembalikan kursor pembacaan file ke posisi awal (byte ke-0)
                    hasil_baca = read_uploaded_file(uploaded_file)  # Panggil fungsi dari smart_reader.py untuk membongkar file Excel/CSV
                    data = hasil_baca["data"]  # Ambil tabel DataFrame hasil pembacaan dari kamus 'hasil_baca'

                if {"Stasiun", "Tahun", "Curah Hujan (mm)"}.issubset(set(data.columns)):  # Cek apakah 3 nama kolom wajib semuanya ada di tabel (.issubset)
                    data["Curah Hujan (mm)"] = pd.to_numeric(data["Curah Hujan (mm)"], errors="coerce")  # Paksa kolom hujan jadi angka; teks aneh diubah jadi kosong/NaN (errors="coerce")
                    data["Tahun"] = pd.to_numeric(data["Tahun"], errors="coerce")  # Paksa kolom Tahun jadi angka; yang bukan angka jadi kosong/NaN
                    data_valid = data.dropna(subset=["Curah Hujan (mm)", "Tahun", "Stasiun"]).copy()  # Hapus baris yang kosong pada 3 kolom wajib (.dropna) lalu salin (.copy)
                    data_valid["Tahun"] = data_valid["Tahun"].astype(int)  # Ubah tipe data kolom Tahun menjadi bilangan bulat (integer)
                    data_valid["Stasiun"] = data_valid["Stasiun"].astype(str).str.strip()  # Ubah nama Stasiun jadi teks lalu hapus spasi berlebih di pinggir (.strip)

                    if data_valid.empty:  # Jika setelah dibersihkan ternyata tabelnya kosong melompong (.empty)
                        st.error("Tidak ditemukan baris data valid. Pastikan kolom Stasiun, Tahun, dan Curah Hujan (mm) terisi angka.")  # Tampilkan kotak pesan error merah
                    elif (data_valid["Curah Hujan (mm)"] < 0).any():  # Jika ada minimal satu nilai curah hujan yang minus (< 0)
                        st.error("Curah hujan harus bernilai positif (Ri >= 0).")  # Tampilkan kotak pesan error merah
                    else:  # Jika semua data valid dan lolos pengecekan
                        maksimum_tahunan = (  # Mulai proses mencari curah hujan maksimum tahunan per stasiun
                            data_valid.groupby(["Stasiun", "Tahun"], as_index=False)["Curah Hujan (mm)"]  # Kelompokkan data berdasarkan Stasiun dan Tahun
                            .max()  # Ambil nilai curah hujan paling tinggi (.max) di setiap tahun
                            .sort_values(["Stasiun", "Tahun"])  # Urutkan tabel berdasarkan nama Stasiun lalu Tahun
                            .reset_index(drop=True)  # Rapikan ulang nomor urut baris dari 0 dan buang nomor lama (drop=True)
                        )  # Tutup pembentukan tabel maksimum_tahunan

                        st.session_state["data_harian"] = data  # Simpan data mentah lengkap ke memori session_state
                        st.session_state["data_maksimum"] = maksimum_tahunan  # Simpan tabel hujan maksimum tahunan ke memori session_state
                        st.session_state["daftar_stasiun"] = sorted(maksimum_tahunan["Stasiun"].unique().tolist())  # Simpan daftar nama stasiun yang sudah terurut
                        st.session_state["sumber_data"] = f"{uploaded_file.name} (Format: {hasil_baca['jenis']})"  # Simpan nama file & jenis formatnya (BMKG/TEMPLATE/CSV)
                        st.session_state["last_uploaded_key"] = file_key  # Catat ID file ini agar tidak dibaca ulang terus-menerus
                        st.rerun()  # Muat ulang halaman agar hasil ekstraksi langsung tampil di layar
                else:  # Jika 3 kolom wajib tidak ditemukan di dalam file
                    st.warning("Format file tidak sesuai. Pastikan unggah file BMKG asli atau Template dengan kolom 'Stasiun', 'Tahun', dan 'Curah Hujan (mm)'.")  # Tampilkan peringatan kuning
                    st.dataframe(data.head(20), use_container_width=True)  # Tampilkan 20 baris pertama (.head(20)) agar user bisa melihat isi filenya

            except Exception as e:  # 'except' = tangkap error apa pun yang terjadi saat membaca file ke dalam variabel 'e'
                st.error("File tidak terbaca. Pastikan file sesuai format BMKG atau gunakan Template Standar di atas.")  # Tampilkan pesan gagal baca
                st.code(str(e))  # Tampilkan detail teks error teknis di dalam kotak kode

    if "data_maksimum" in st.session_state:  # Jika dataset maksimum tahunan sudah tersimpan di memori (baik dari upload maupun demo)
        maksimum_tahunan = st.session_state["data_maksimum"]  # Ambil tabel maksimum tahunan dari memori
        sumber = st.session_state.get("sumber_data", "Dataset Aktif")  # Ambil keterangan sumber file dari memori

        st.success(f"Dataset aktif dari **{sumber}** — ditemukan **{len(st.session_state['daftar_stasiun'])} stasiun**.")  # Tampilkan kotak hijau konfirmasi data siap

        jumlah_per_stasiun = maksimum_tahunan.groupby("Stasiun")["Tahun"].count()  # Hitung jumlah tahun data (.count) untuk masing-masing stasiun
        if (jumlah_per_stasiun < 4).any():  # Cek apakah ada stasiun yang jumlah tahunnya kurang dari 4
            st.warning("Beberapa stasiun memiliki jumlah data kurang dari 4 tahun (n < 4).")  # Tampilkan peringatan kuning

        c1, c2, c3 = st.columns(3)  # Membagi layar menjadi 3 kolom sejajar untuk kartu ringkasan
        with c1:  # Isi kolom 1
            render_kpi("Stasiun Terdeteksi", f"{len(st.session_state['daftar_stasiun'])} Stasiun", ", ".join(st.session_state["daftar_stasiun"]))  # Tampilkan jumlah & daftar nama stasiun
        with c2:  # Isi kolom 2
            render_kpi("Total Record Maksimum", f"{len(maksimum_tahunan)} Baris", "Data hujan maksimum tahunan", "teal")  # Tampilkan total baris data tahunan
        with c3:  # Isi kolom 3
            render_kpi("Rentang Tahun", f"{int(maksimum_tahunan['Tahun'].min())} - {int(maksimum_tahunan['Tahun'].max())}", "Siap dianalisis", "indigo")  # Tampilkan tahun awal sampai tahun akhir

        tab1, tab2 = st.tabs(["📊 Tabel Ringkasan (Pivot per Tahun)", "📋 Daftar Lengkap Maksimum Tahunan"])  # Membuat 2 tab menu tabel yang bisa diklik bergantian
        with tab1:  # Isi tab pertama (Tabel Pivot)
            pivot_df = maksimum_tahunan.pivot(index="Tahun", columns="Stasiun", values="Curah Hujan (mm)")  # Mengubah bentuk tabel jadi matriks: baris=Tahun, kolom=Stasiun (.pivot)
            st.dataframe(pivot_df, use_container_width=True)  # Tampilkan tabel pivot ke layar
        with tab2:  # Isi tab kedua (Daftar Lengkap)
            st.dataframe(maksimum_tahunan, use_container_width=True, hide_index=True)  # Tampilkan tabel daftar memanjang ke bawah tanpa indeks

# ==========================================
# 3. STATISTIK DATA
# ==========================================
elif menu == "📐  Statistik Data":  # Jika user memilih menu "Statistik Data" di sidebar
    render_hero(  # Tampilkan banner judul halaman Statistik Data
        "Statistical Parameters",  # Teks badge
        "Parameter Statistik & Kriteria Distribusi",  # Judul utama
        "Perhitungan momen statistik (R̄, S, Cv, Cs, Ck) dan penentuan kandidat distribusi probabilitas berdasarkan syarat batas hidrologi."  # Subjudul
    )  # Tutup render_hero

    if "data_maksimum" not in st.session_state:  # Cek apakah user sudah memasukkan data di menu Input Data
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")  # Jika belum ada data, tampilkan peringatan
    else:  # Jika data sudah ada
        df_stat = hitung_statistik(st.session_state["data_maksimum"])  # Panggil fungsi hitung_statistik() untuk menghitung Rbar, S, Cv, Cs, Ck & kandidat distribusi

        st.markdown("""
        <div class="section-card">
            <div class="section-title">Tabel Parameter Statistik & Kandidat Terpilih</div>
            <div class="section-sub">Evaluasi otomatis syarat kemencengan (Cs) dan kurtosis (Ck) untuk setiap pos pengamatan.</div>
        </div>
        """, unsafe_allow_html=True)  # Tampilkan kartu judul di atas tabel statistik

        st.dataframe(df_stat, use_container_width=True, hide_index=True)  # Tampilkan tabel hasil perhitungan statistik ke layar

        with st.expander("ℹ️ Acuan Rumus & Syarat Batas Pemilihan Distribusi"):  # Buat kotak lipat berisi penjelasan rumus syarat distribusi
            st.markdown("""
- **Distribusi Normal:** $|C_s| \\le 0{,}5$ dan $|C_k - 3| \\le 1$
- **Distribusi Log Normal:** $|(C_v^3 + 3C_v) - C_s| \\le 0{,}5$ dan $|C_k - (C_v^8 + 6C_v^6 + 15C_v^4 + 16C_v^2 + 3)| \\le 1$
- **Distribusi Gumbel:** $|C_s - 1{,}1396| \\le 0{,}5$ dan $|C_k - 5{,}4002| \\le 1$
- **Distribusi Log Pearson Tipe III:** Digunakan apabila data tidak memenuhi ketiga kriteria di atas.
            """)  # Tampilkan daftar syarat batas matematika (LaTeX) untuk keempat metode distribusi

# ==========================================
# 4. DISTRIBUSI PROBABILITAS
# ==========================================
elif menu == "📈  Distribusi Probabilitas":  # Jika user memilih menu "Distribusi Probabilitas" di sidebar
    render_hero(  # Tampilkan banner judul halaman Distribusi Probabilitas
        "Design Rainfall Estimation",  # Teks badge
        "Perhitungan Curah Hujan Rancangan (XT)",  # Judul utama
        "Estimasi curah hujan rencana pada kala ulang T = 2, 5, 10, 25, 50, dan 100 tahun menggunakan empat metode distribusi."  # Subjudul
    )  # Tutup render_hero

    with st.expander("📋 Lihat Tabel Referensi Parameter (Yn, Sn, dan KT Gauss)", expanded=False):  # Buat kotak lipat tabel referensi (tertutup di awal: expanded=False)
        df_yn_sn, df_gauss = get_tabel_referensi()  # Ambil 2 tabel referensi (Gumbel Yn/Sn dan Gauss KT) dari fungsi get_tabel_referensi()
        col_t1, col_t2 = st.columns(2)  # Bagi isi kotak lipat jadi 2 kolom sejajar
        with col_t1:  # Kolom kiri: Tabel Gumbel
            st.markdown("**Tabel Reduced Mean ($Y_n$) & Reduced Std Dev ($S_n$)**")  # Tulis judul tabel kiri
            st.dataframe(df_yn_sn, use_container_width=True, hide_index=True)  # Tampilkan tabel Yn dan Sn
        with col_t2:  # Kolom kanan: Tabel Gauss
            st.markdown("**Tabel Faktor Frekuensi Gauss ($K_T$)**")  # Tulis judul tabel kanan
            st.dataframe(df_gauss, use_container_width=True, hide_index=True)  # Tampilkan tabel KT Gauss

    if "data_maksimum" not in st.session_state:  # Cek apakah data sudah tersedia
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")  # Tampilkan peringatan jika belum upload data
    else:  # Jika data sudah ada
        df_dist = hitung_distribusi(st.session_state["data_maksimum"])  # Panggil fungsi hitung_distribusi() untuk menghitung hujan rancangan XT semua kala ulang
        stasiun_list = sorted(df_dist["Stasiun"].unique().tolist())  # Ambil daftar nama stasiun unik dan urutkan

        tab_semua, tab_per_stasiun = st.tabs(["📑 Semua Stasiun", "🔍 Filter per Stasiun"])  # Buat 2 tab: tampilkan semua stasiun vs pilih 1 stasiun
        with tab_semua:  # Isi tab pertama
            st.dataframe(df_dist, use_container_width=True, hide_index=True)  # Tampilkan seluruh tabel hasil perhitungan distribusi
        with tab_per_stasiun:  # Isi tab kedua
            pilih = st.selectbox("Pilih Stasiun:", stasiun_list, key="dist_select")  # Buat menu dropdown (st.selectbox) untuk memilih nama stasiun
            st.dataframe(df_dist[df_dist["Stasiun"] == pilih], use_container_width=True, hide_index=True)  # Saring (filter) dan tampilkan baris khusus stasiun yang dipilih

# ==========================================
# 5. UJI KESESUAIAN
# ==========================================
elif menu == "✅  Uji Kesesuaian":  # Jika user memilih menu "Uji Kesesuaian" di sidebar
    render_hero(  # Tampilkan banner judul halaman Uji Kesesuaian
        "Goodness-of-Fit Testing",  # Teks badge
        "Uji Kesesuaian Distribusi (α = 5%)",  # Judul utama
        "Pengujian hipotesis sebaran teoretis terhadap data pengamatan menggunakan uji Chi-Square dan Smirnov-Kolmogorov."  # Subjudul
    )  # Tutup render_hero

    if "data_maksimum" not in st.session_state:  # Cek apakah data sudah tersedia
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")  # Jika belum ada, tampilkan peringatan
    else:  # Jika data sudah ada
        df_uji = uji_kesesuaian(st.session_state["data_maksimum"])  # Panggil fungsi uji_kesesuaian() untuk menghitung Chi-Square dan Smirnov-Kolmogorov
        st.dataframe(df_uji, use_container_width=True, hide_index=True)  # Tampilkan tabel hasil uji kesesuaian ke layar

# ==========================================
# 6. HASIL ANALISIS & GRAFIK
# ==========================================
elif menu == "🎯  Hasil Analisis":  # Jika user memilih menu "Hasil Analisis" di sidebar
    render_hero(  # Tampilkan banner judul halaman Hasil Akhir
        "Final Hydrological Report",  # Teks badge
        "Hasil Akhir Klasifikasi & Kurva Hujan Rancangan",  # Judul utama
        "Ringkasan keputusan distribusi terbaik per stasiun, kurva kala ulang (T vs XT), serta ekspor grafik & laporan Excel."  # Subjudul
    )  # Tutup render_hero

    if "data_maksimum" not in st.session_state:  # Cek apakah data sudah tersedia
        st.warning("Silakan unggah data terlebih dahulu di menu Input Data.")  # Jika belum ada, tampilkan peringatan
    else:  # Jika data sudah ada, jalankan seluruh rekap analisis
        data_max = st.session_state["data_maksimum"]  # Ambil tabel data maksimum tahunan dari memori
        df_stat = hitung_statistik(data_max)  # Hitung tabel parameter statistik
        df_dist = hitung_distribusi(data_max)  # Hitung tabel hujan rancangan XT
        df_uji = uji_kesesuaian(data_max)  # Hitung tabel uji kesesuaian

        stasiun_list = df_stat["Stasiun"].tolist()  # Ambil daftar nama stasiun dari tabel statistik
        pilih_stasiun = st.selectbox("Pilih Pos Stasiun Pengamatan:", stasiun_list)  # Buat menu dropdown bagi user untuk memilih pos yang ingin dilihat laporannya

        stat_row = df_stat[df_stat["Stasiun"] == pilih_stasiun].iloc[0]  # Ambil 1 baris data statistik milik stasiun yang dipilih (.iloc[0] = baris pertama hasil filter)
        kandidat = stat_row["Kandidat Distribusi"]  # Ambil nama metode kandidat distribusi terpilih dari baris tersebut
        uji_stasiun = df_uji[df_uji["Stasiun"] == pilih_stasiun]  # Filter tabel uji kesesuaian khusus untuk stasiun yang dipilih
        dist_stasiun = df_dist[df_dist["Stasiun"] == pilih_stasiun]  # Filter tabel hujan rancangan khusus untuk stasiun yang dipilih
        uji_kandidat = uji_stasiun[uji_stasiun["Distribusi"] == kandidat].iloc[0]  # Ambil baris hasil uji milik metode kandidat utama

        c1, c2, c3 = st.columns(3)  # Membagi layar menjadi 3 kolom sejajar untuk kartu status keputusan
        with c1:  # Kolom 1: Info Kandidat
            render_kpi("Kandidat Klasifikasi", kandidat, f"Cs = {stat_row['Cs']} | Ck = {stat_row['Ck']}")  # Tampilkan nama kandidat distribusi beserta nilai Cs & Ck-nya
        with c2:  # Kolom 2: Status Chi-Square
            render_kpi(  # Tampilkan kartu hasil uji Chi-Square
                "Uji Chi-Square",  # Label kartu
                uji_kandidat["Uji Chi-Square"],  # Nilai utama ("Lolos" atau "Tidak Lolos")
                f"X² Hitung ({uji_kandidat['X2 Hitung']}) vs Kritis ({uji_kandidat['X2 Kritis']})",  # Keterangan perbandingan nilai hitung vs kritis
                "teal" if uji_kandidat["Uji Chi-Square"] == "Lolos" else "amber"  # Jika Lolos warna garis hijau toska ("teal"), jika tidak warna kuning ("amber")
            )  # Tutup render_kpi Chi-Square
        with c3:  # Kolom 3: Status Smirnov-Kolmogorov
            render_kpi(  # Tampilkan kartu hasil uji Smirnov-Kolmogorov
                "Uji Smirnov-Kolmogorov",  # Label kartu
                uji_kandidat["Uji K-S"],  # Nilai utama ("Lolos" atau "Tidak Lolos")
                f"Δmax ({uji_kandidat['Delta Max']}) vs Δkritis ({uji_kandidat['Delta Kritis']})",  # Keterangan perbandingan Delta Max vs Delta Kritis
                "teal" if uji_kandidat["Uji K-S"] == "Lolos" else "amber"  # Jika Lolos warna hijau toska, jika tidak warna kuning
            )  # Tutup render_kpi K-S

        if uji_kandidat["Status Akhir"] == "Lolos Kedua Uji":  # Jika metode kandidat lolos uji Chi-Square dan K-S sekaligus
            st.success(f"Distribusi **{kandidat}** memenuhi kriteria statistik dan **LOLOS** uji Chi-Square maupun Smirnov-Kolmogorov.")  # Tampilkan kotak kesimpulan hijau
        else:  # Jika kandidat utama tidak lolos salah satu/kedua uji
            alternatif = uji_stasiun[uji_stasiun["Status Akhir"] == "Lolos Kedua Uji"]["Distribusi"].tolist()  # Cari metode lain di stasiun ini yang lolos kedua uji
            alt_text = ", ".join(alternatif) if alternatif else "Belum ada"  # Gabungkan nama metode alternatif dengan koma; jika kosong tulis "Belum ada"
            st.warning(f"Kandidat utama (**{kandidat}**) tidak lolos uji Chi-Square. Alternatif yang lolos kedua uji: **{alt_text}**.")  # Tampilkan kotak saran kuning

        col_kiri, col_kanan = st.columns([1.15, 1])  # Bagi layar jadi 2 kolom (kiri sedikit lebih lebar dengan rasio 1.15 : 1)
        with col_kiri:  # Isi kolom kiri
            st.markdown("#### 📋 Rangkuman Uji Kesesuaian")  # Tulis judul sub-bagian kiri
            st.dataframe(  # Tampilkan tabel ringkasan uji kesesuaian (hanya memilih 7 kolom penting)
                uji_stasiun[["Distribusi", "X2 Hitung", "X2 Kritis", "Uji Chi-Square", "Delta Max", "Delta Kritis", "Uji K-S"]],  # Daftar kolom yang ditampilkan
                use_container_width=True,  # Lebar tabel memenuhi kolom kiri
                hide_index=True  # Sembunyikan nomor indeks baris
            )  # Tutup st.dataframe kiri
        with col_kanan:  # Isi kolom kanan
            st.markdown("#### 💧 Curah Hujan Rancangan XT (mm)")  # Tulis judul sub-bagian kanan
            st.dataframe(  # Tampilkan tabel perbandingan hujan rancangan dari 4 metode
                dist_stasiun[["Kala Ulang T (Tahun)", "Normal (mm)", "Log Normal (mm)", "Gumbel (mm)", "Log Pearson III (mm)"]],  # Daftar kolom yang ditampilkan
                use_container_width=True,  # Lebar tabel memenuhi kolom kanan
                hide_index=True  # Sembunyikan nomor indeks baris
            )  # Tutup st.dataframe kanan

        st.markdown("#### 📈 Kurva Distribusi Hujan Rancangan (T vs XT)")  # Tulis judul bagian grafik kurva
        fig, ax = plt.subplots(figsize=(10, 4.3))  # Buat kanvas grafik (fig) dan area sumbu koordinat (ax) ukuran 10x4.3 inci
        t_vals = dist_stasiun["Kala Ulang T (Tahun)"]  # Ambil data sumbu X berupa daftar kala ulang (2, 5, 10, 25, 50, 100)

        ax.plot(t_vals, dist_stasiun["Normal (mm)"], marker="o", linewidth=2, color="#2563EB", label="Normal")  # Gambar garis kurva Normal warna biru dengan titik bulat (marker="o")
        ax.plot(t_vals, dist_stasiun["Log Normal (mm)"], marker="s", linewidth=2, color="#0D9488", label="Log Normal")  # Gambar garis kurva Log Normal warna toska dengan titik kotak (marker="s")
        ax.plot(t_vals, dist_stasiun["Gumbel (mm)"], marker="^", linewidth=2, color="#D97706", label="Gumbel")  # Gambar garis kurva Gumbel warna oranye dengan titik segitiga (marker="^")
        ax.plot(t_vals, dist_stasiun["Log Pearson III (mm)"], marker="D", linewidth=2.4, color="#7C3AED", label="Log Pearson III")  # Gambar garis kurva Log Pearson III warna ungu dengan titik wajik (marker="D")

        ax.set_xscale("log")  # Ubah skala sumbu X menjadi skala logaritmik agar jarak antar kala ulang proporsional
        ax.set_xticks(t_vals)  # Paksa tanda angka di sumbu X muncul persis di angka 2, 5, 10, 25, 50, 100
        ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())  # Ubah format angka sumbu X dari pangkat log (10^1) menjadi angka biasa (10, 100)
        ax.set_xlabel("Kala Ulang T (Tahun)", fontsize=10, fontweight="bold", color="#334155")  # Beri judul label sumbu mendatar (X)
        ax.set_ylabel("Curah Hujan Rencana XT (mm)", fontsize=10, fontweight="bold", color="#334155")  # Beri judul label sumbu tegak (Y)
        ax.set_title(f"Kurva Frekuensi Curah Hujan — Stasiun {pilih_stasiun}", fontsize=12, fontweight="bold", color="#0F172A", pad=12)  # Beri judul utama di atas grafik
        ax.spines["top"].set_visible(False)  # Hilangkan garis bingkai bagian atas grafik
        ax.spines["right"].set_visible(False)  # Hilangkan garis bingkai bagian kanan grafik
        ax.grid(True, which="both", linestyle="--", alpha=0.45, color="#CBD5E1")  # Tampilkan garis bantu (grid) putus-putus tipis di latar grafik
        ax.legend(frameon=True, facecolor="white", edgecolor="#E2E8F0", ncol=4, loc="upper left")  # Tampilkan kotak legenda 4 kolom sejajar di pojok kiri atas
        plt.tight_layout()  # Rapikan otomatis jarak pinggiran grafik agar label tidak terpotong
        st.pyplot(fig)  # Tampilkan grafik Matplotlib ke layar web Streamlit

        # Baris Tombol Export (Grafik PNG & Laporan Excel)
        buffer = io.BytesIO()  # Buat file sementara di memori RAM untuk menampung file Excel laporan
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:  # Buka penulis Excel (openpyxl) ke memori RAM; otomatis ditutup setelah blok selesai
            data_max.to_excel(writer, sheet_name="Data_Maksimum", index=False)  # Tulis tabel data maksimum ke sheet 1 ("Data_Maksimum")
            df_stat.to_excel(writer, sheet_name="Statistik_Kriteria", index=False)  # Tulis tabel statistik ke sheet 2 ("Statistik_Kriteria")
            df_dist.to_excel(writer, sheet_name="Hujan_Rancangan", index=False)  # Tulis tabel hujan rancangan ke sheet 3 ("Hujan_Rancangan")
            df_uji.to_excel(writer, sheet_name="Uji_Kesesuaian", index=False)  # Tulis tabel uji kesesuaian ke sheet 4 ("Uji_Kesesuaian")

        col_dl1, col_dl2, col_dl3 = st.columns([1, 1, 1.5])  # Bagi area tombol download jadi 3 kolom (2 tombol di kiri, 1 ruang kosong di kanan)
        with col_dl1:  # Isi kolom pertama (Tombol download grafik PNG)
            st.download_button(  # Buat tombol unduh gambar grafik
                label=f"🖼️ Unduh Grafik {pilih_stasiun} (.png)",  # Teks tombol sesuai nama stasiun yang aktif
                data=fig_to_png_bytes(fig),  # Ubah grafik 'fig' menjadi data gambar PNG 300 DPI
                file_name=f"Kurva_Distribusi_{pilih_stasiun}.png",  # Nama file gambar saat diunduh
                mime="image/png"  # Tipe format gambar PNG
            )  # Tutup tombol unduh PNG
        with col_dl2:  # Isi kolom kedua (Tombol download laporan Excel)
            st.download_button(  # Buat tombol unduh file Excel lengkap
                label="📥 Unduh Laporan Lengkap (.xlsx)",  # Teks pada tombol
                data=buffer.getvalue(),  # Ambil isi mentah file Excel 4-sheet dari memori 'buffer'
                file_name="Laporan_Analisis_Hujan.xlsx",  # Nama file Excel saat diunduh
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"  # Tipe format resmi Excel (.xlsx)
            )  # Tutup tombol unduh Excel