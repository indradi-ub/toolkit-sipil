"""
PROGRAM PERHITUNGAN TEGANGAN LENTUR BALOK
Gelagar sederhana dengan tumpuan sendi-rol

Satu file, dua cara menjalankan:
  1. Terminal : python SYADDA.py
  2. Web      : python -m streamlit run SYADDA.py
                (perlu: pip install streamlit matplotlib pandas numpy)
"""

import sys

# Mode web aktif hanya kalau file ini dijalankan lewat "streamlit run".
# Pada mode terminal, library web tidak dimuat sama sekali.
_MODE_WEB = "streamlit" in sys.modules

if _MODE_WEB:
    import numpy as np
    import streamlit as st
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle


# ============================================================
# BAGIAN 1: MODE TERMINAL (program asli)
# ============================================================

TEKS_PEMBUKA = r"""
APA FUNGSI PROGRAM INI?
  Program ini menghitung tegangan lentur, yaitu seberapa besar
  "tekanan" di dalam bahan saat sebuah balok melengkung karena
  menahan beban. Hasilnya dipakai untuk menilai apakah balok
  cukup kuat atau tidak.

BALOK YANG DIHITUNG
  Balok sederhana (gelagar) dengan dua tumpuan:

           beban (merata atau terpusat)
             | | | | | | | |
      A ===============================  B
      /\                                  o
     /__\      <----- L (panjang) ----->  -
    sendi                                rol

LANGKAH PENGGUNAAN
  1. Pilih jenis beban: merata (tersebar di sepanjang balok)
     atau terpusat (bekerja di satu titik).
  2. Isi panjang balok dan besar beban.
  3. Pilih bentuk penampang: persegi panjang atau lingkaran pejal.
  4. Isi ukuran penampang.
  5. Hasil muncul otomatis. Anda bisa menghitung ulang.

SATUAN YANG DIPAKAI
  Panjang balok (L) dan jarak beban (x) : meter (m)
  Beban merata (w)                      : kN/m
  Beban terpusat (P)                    : kN
  Ukuran penampang (b, h, d)            : milimeter (mm)

CARA MEMBACA HASIL
  RA, RB : gaya penahan di tumpuan kiri (A) dan kanan (B)
  Mmax   : momen lentur terbesar pada balok
  I      : momen inersia, ukuran kekakuan bentuk penampang
  TL     : tegangan lentur maksimum (MPa). Makin kecil makin aman.

CATATAN PENTING
  - Gunakan TITIK untuk desimal (contoh: 2.5), bukan koma.
  - Isi dengan angka lebih dari 0.
  - Jika salah mengisi, tenang saja: program akan bertanya lagi.
  - Berat sendiri balok tidak ikut dihitung.
  - Program ini alat bantu hitung, bukan pengganti perencanaan
    oleh ahli struktur.

VERSI WEB (OPSIONAL)
  Program yang sama punya tampilan web lengkap dengan gambar.
  Jalankan dengan:
      python -m streamlit run SYADDA.py
"""


def mode_terminal():
    print("=" * 65)
    print("       PROGRAM PERHITUNGAN TEGANGAN LENTUR")
    print("   BERDASARKAN BENTUK PENAMPANG BALOK DAN LINGKARAN")
    print("=" * 65)
    print(TEKS_PEMBUKA)
    input("Tekan Enter untuk mulai... ")

    while True:
        print("\nJENIS PEMBEBANAN")
        print("1. Beban Merata")
        print("2. Beban Terpusat")

        while True:
            try:
                jenis_beban = int(input("\nPilih jenis pembebanan (1/2): "))
                if jenis_beban == 1 or jenis_beban == 2:
                    break
                else:
                    print("Pilihan tidak valid! Masukkan 1 atau 2.")
            except ValueError:
                print("Input harus berupa angka!")

        while True:
            try:
                L = float(input("\nMasukkan panjang bentang L (m): "))
                if L > 0:
                    break
                else:
                    print("Panjang bentang harus lebih dari 0!")
            except ValueError:
                print("Input harus berupa angka!")

        if jenis_beban == 1:
            print("\n--- BEBAN MERATA ---")
            while True:
                try:
                    w = float(input("Masukkan beban merata w (kN/m): "))
                    if w > 0:
                        break
                    else:
                        print("Beban harus lebih dari 0!")
                except ValueError:
                    print("Input harus berupa angka!")

            RA = (w * L) / 2
            RB = (w * L) / 2
            Mmax = (w * L**2) / 8
            nama_beban = "Beban Merata"

        else:
            print("\n--- BEBAN TERPUSAT ---")
            while True:
                try:
                    P = float(input("Masukkan beban terpusat P (kN): "))
                    if P > 0:
                        break
                    else:
                        print("Beban harus lebih dari 0!")
                except ValueError:
                    print("Input harus berupa angka!")

            while True:
                try:
                    x = float(input(
                        "Masukkan jarak beban dari tumpuan kiri A (m): "
                    ))
                    if 0 < x < L:
                        break
                    else:
                        print("Jarak harus memenuhi 0 < x < L!")
                except ValueError:
                    print("Input harus berupa angka!")

            jarak_B = L - x
            RA = (P * jarak_B) / L
            RB = (P * x) / L
            Mmax = (P * x * jarak_B) / L
            nama_beban = "Beban Terpusat"

        print("\nBENTUK PENAMPANG")
        print("1. Persegi Panjang")
        print("2. Lingkaran Pejal")

        while True:
            try:
                jenis_penampang = int(
                    input("\nPilih bentuk penampang (1/2): ")
                )
                if jenis_penampang == 1 or jenis_penampang == 2:
                    break
                else:
                    print("Pilihan tidak valid! Masukkan 1 atau 2.")
            except ValueError:
                print("Input harus berupa angka!")

        if jenis_penampang == 1:
            print("\n--- PENAMPANG PERSEGI PANJANG ---")
            while True:
                try:
                    b = float(input("Masukkan lebar penampang b (mm): "))
                    h = float(input("Masukkan tinggi penampang h (mm): "))
                    if b > 0 and h > 0:
                        break
                    else:
                        print("Dimensi harus lebih dari 0!")
                except ValueError:
                    print("Input harus berupa angka!")

            I = (b * h**3) / 12
            y = h / 2
            nama_penampang = "Persegi Panjang"

        else:
            print("\n--- PENAMPANG LINGKARAN PEJAL ---")
            while True:
                try:
                    d = float(input("Masukkan diameter penampang d (mm): "))
                    if d > 0:
                        break
                    else:
                        print("Diameter harus lebih dari 0!")
                except ValueError:
                    print("Input harus berupa angka!")

            I = (3.14 * d**4) / 64
            y = d / 2
            nama_penampang = "Lingkaran Pejal"

        M = Mmax * 1000000
        TL = (M * y) / I

        print("\n")
        print("=" * 65)
        print("                 HASIL PERHITUNGAN")
        print("=" * 65)
        print("\nDATA PEMBEBANAN")
        print("-" * 65)
        print(f"Jenis Pembebanan       : {nama_beban}")
        print(f"Panjang Bentang (L)    : {L:.2f} m")

        if jenis_beban == 1:
            print(f"Beban Merata (w)       : {w:.2f} kN/m")
        else:
            print(f"Beban Terpusat (P)     : {P:.2f} kN")
            print(f"Jarak dari Kiri (x)    : {x:.2f} m")
            print(f"Jarak dari Kanan       : {jarak_B:.2f} m")

        print("\nHASIL ANALISIS STRUKTUR")
        print("-" * 65)
        print(f"Reaksi Tumpuan A (RA)  : {RA:.2f} kN")
        print(f"Reaksi Tumpuan B (RB)  : {RB:.2f} kN")
        print(f"Momen Maksimum (Mmax)  : {Mmax:.2f} kN.m")

        print("\nDATA PENAMPANG")
        print("-" * 65)
        print(f"Bentuk Penampang      : {nama_penampang}")
        print(f"Momen Inersia (I)     : {I:,.2f} mm4")

        print("\nHASIL PERHITUNGAN TEGANGAN")
        print("-" * 65)
        print(f"Momen (M)             : {M:,.2f} N.mm")
        print(f"Tegangan Lentur (TL)  : {TL:.2f} MPa")
        print("=" * 65)

        if jenis_beban == 1:
            kontrol = RA + RB - (w * L)
        else:
            kontrol = RA + RB - P

        print("\nKONTROL KESEIMBANGAN")
        print("-" * 65)
        print(f"Sigma Fy = {kontrol:.6f} kN")

        if abs(kontrol) < 0.000001:
            print("Status keseimbangan: OK")
        else:
            print("Status keseimbangan: TIDAK OK")

        print("=" * 65)

        while True:
            ulang = input(
                "\nApakah ingin melakukan perhitungan lagi? (y/n): "
            ).lower()
            if ulang == "y" or ulang == "n":
                break
            else:
                print("Masukkan y untuk ya atau n untuk tidak!")

        if ulang == "n":
            print("\nProgram selesai. Terima kasih!")
            break


# ============================================================
# BAGIAN 2: MODE WEB (Streamlit)
# ============================================================

# Palet Warna Tema Konstruksi
BIRU = "#1D4ED8"     # Blueprint / Gaya Reaksi & Tekan
MERAH = "#DC2626"    # Beban & Tegangan Tarik
ABU = "#1E293B"      # Gelap (Slate)
KUNING = "#D97706"   # Aksen Safety Construction


# ============================================================
# CSS TEMA KONSTRUKSI
# ============================================================
def terapkan_tema_konstruksi():
    st.markdown(
        """
        <style>
        /* Latar belakang utama bernuansa beton terang */
        .stApp {
            background-color: #F4F6F9;
        }

        /* Strip hazard konstruksi hitam-kuning di paling atas */
        .construction-banner {
            height: 10px;
            width: 100%;
            background: repeating-linear-gradient(
                -45deg,
                #F59E0B,
                #F59E0B 16px,
                #1E293B 16px,
                #1E293B 32px
            );
            border-radius: 4px;
            margin-bottom: 14px;
        }

        /* Sidebar bernuansa panel kontrol gelap */
        [data-testid="stSidebar"] {
            background-color: #1E293B;
            border-right: 4px solid #F59E0B;
        }
        [data-testid="stSidebar"] * {
            color: #F8FAFC !important;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #FBBF24 !important;
        }
        [data-testid="stSidebar"] input {
            background-color: #0F172A !important;
            color: #F8FAFC !important;
            border: 1px solid #475569 !important;
        }
        [data-testid="stSidebar"] [data-baseweb="input"] {
            background-color: #0F172A !important;
            border-color: #475569 !important;
        }
        [data-testid="stSidebar"] button {
            background-color: #334155 !important;
            color: #FBBF24 !important;
            border-color: #475569 !important;
        }

        /* Kartu metrik hasil dengan aksen safety yellow */
        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-left: 6px solid #F59E0B;
            padding: 14px 16px;
            border-radius: 6px;
            box-shadow: 0 2px 4px rgba(15, 23, 42, 0.06);
        }
        [data-testid="stMetricLabel"] {
            color: #475569 !important;
            font-weight: 600;
        }
        [data-testid="stMetricValue"] {
            color: #0F172A !important;
            font-weight: 700;
        }

        /* Tombol utama berwarna Safety Amber / Kuning Alat Berat */
        .stButton > button[kind="primary"] {
            background-color: #F59E0B !important;
            color: #0F172A !important;
            font-weight: 700 !important;
            border: 1px solid #D97706 !important;
        }
        .stButton > button[kind="primary"]:hover {
            background-color: #D97706 !important;
            color: #FFFFFF !important;
        }

        /* Tombol sekunder */
        .stButton > button[kind="secondary"] {
            background-color: #1E293B !important;
            color: #FBBF24 !important;
            border: 1px solid #F59E0B !important;
            font-weight: 600 !important;
        }
        .stButton > button[kind="secondary"]:hover {
            background-color: #0F172A !important;
            color: #FFFFFF !important;
        }

        /* Styling Tab navigasi */
        .stTabs [data-baseweb="tab-list"] {
            background-color: #E2E8F0;
            padding: 6px 8px 0 8px;
            border-radius: 6px 6px 0 0;
            border-bottom: 2px solid #94A3B8;
        }
        .stTabs [data-baseweb="tab"] {
            font-weight: 600;
            color: #334155;
        }
        .stTabs [aria-selected="true"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-top: 3px solid #F59E0B !important;
            border-radius: 4px 4px 0 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# FUNGSI GAMBAR
# ============================================================
def gambar_balok(merata, L, beban, x, RA, RB):
    fig, ax = plt.subplots(figsize=(8, 3.6))
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#F8FAFC")
    ax.set_xlim(-0.22 * L, 1.22 * L)
    ax.set_ylim(-1.7, 1.7)
    ax.axis("off")

    # Profil balok
    ax.plot([0, L], [0, 0], lw=9, color=ABU, solid_capstyle="butt", zorder=3)
    ax.plot([0, L], [0, 0], lw=1.5, color="#F59E0B", ls="--", zorder=4)

    # Tumpuan sendi & rol
    ax.plot(0, -0.22, "^", ms=20, mfc="#F59E0B", mec="#0F172A", mew=1.5, zorder=4)
    ax.plot([-0.05 * L, 0.05 * L], [-0.45, -0.45], color="#0F172A", lw=2)
    ax.plot(L, -0.22, "o", ms=15, mfc="#F59E0B", mec="#0F172A", mew=1.5, zorder=4)
    ax.plot([L - 0.05 * L, L + 0.05 * L], [-0.45, -0.45], color="#0F172A", lw=2)
    ax.text(-0.07 * L, -0.15, "A (sendi)", ha="right", va="center", fontsize=9, fontweight="bold", color=ABU)
    ax.text(L + 0.07 * L, -0.15, "B (rol)", ha="left", va="center", fontsize=9, fontweight="bold", color=ABU)

    if merata:
        n = 13
        for xi in np.linspace(0.02 * L, 0.98 * L, n):
            ax.annotate("", xy=(xi, 0.12), xytext=(xi, 0.9),
                        arrowprops=dict(arrowstyle="-|>", color=MERAH, lw=1.2))
        ax.plot([0.02 * L, 0.98 * L], [0.9, 0.9], color=MERAH, lw=1.8)
        ax.text(L / 2, 1.0, f"w = {beban:g} kN/m (beban merata)", ha="center",
                va="bottom", color=MERAH, fontsize=10, fontweight="bold")
    else:
        ax.annotate("", xy=(x, 0.12), xytext=(x, 1.1),
                    arrowprops=dict(arrowstyle="-|>", color=MERAH, lw=2.5))
        ax.text(x, 1.18, f"P = {beban:g} kN (beban terpusat)", ha="center",
                va="bottom", color=MERAH, fontsize=10, fontweight="bold")
        ax.annotate("", xy=(0, 0.55), xytext=(x, 0.55),
                    arrowprops=dict(arrowstyle="<->", color=ABU, lw=1))
        ax.text(x / 2, 0.6, f"x = {x:g} m", ha="center", va="bottom", fontsize=9, color=ABU)

    for px, nilai, nama in [(0, RA, "RA"), (L, RB, "RB")]:
        ax.annotate("", xy=(px, -0.5), xytext=(px, -1.05),
                    arrowprops=dict(arrowstyle="-|>", color=BIRU, lw=2.2))
        ax.text(px, -1.12, f"{nama} = {nilai:,.2f} kN", ha="center", va="top",
                color=BIRU, fontsize=10, fontweight="bold")

    ax.annotate("", xy=(0, -1.55), xytext=(L, -1.55),
                arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.2))
    ax.text(L / 2, -1.5, f"L = {L:g} m", ha="center", va="bottom", fontsize=10, fontweight="bold")
    fig.tight_layout()
    return fig


def gambar_diagram(merata, L, beban, x, RA):
    s = np.linspace(0, L, 400)
    if not merata:
        s = np.sort(np.concatenate([s, [x - 1e-9, x + 1e-9]]))
        V = np.where(s < x, RA, RA - beban)
        M = np.where(s <= x, RA * s, RA * s - beban * (s - x))
    else:
        V = RA - beban * s
        M = RA * s - beban * s**2 / 2
    s_mmax = L / 2 if merata else x

    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
    fig.patch.set_facecolor("#FFFFFF")

    a1.set_facecolor("#F8FAFC")
    a1.fill_between(s, V, 0, color=BIRU, alpha=0.22)
    a1.plot(s, V, color=BIRU, lw=2.2)
    a1.axhline(0, color=ABU, lw=1.2)
    a1.set_ylabel("Gaya geser / lintang (kN)", fontweight="bold", color=ABU)
    a1.set_title("Bidang N (Gaya Geser)", fontsize=11, fontweight="bold", color=ABU)
    a1.grid(alpha=0.35, linestyle="--", color="#94A3B8")

    a2.set_facecolor("#F8FAFC")
    a2.fill_between(s, M, 0, color=KUNING, alpha=0.28)
    a2.plot(s, M, color=MERAH, lw=2.2)
    a2.axhline(0, color=ABU, lw=1.2)
    a2.plot(s_mmax, M.max(), "o", color="#0F172A", ms=6)
    a2.annotate(f"Mmax = {M.max():,.2f} kN·m", xy=(s_mmax, M.max()),
                xytext=(0, 12), textcoords="offset points", ha="center",
                fontsize=10, fontweight="bold", color="#0F172A")
    a2.set_ylim(0, M.max() * 1.3)
    a2.set_ylabel("Momen lentur M (kN·m)", fontweight="bold", color=ABU)
    a2.set_xlabel("Posisi dari tumpuan A (m)", fontweight="bold", color=ABU)
    a2.set_title("Bidang M (Momen Lentur)", fontsize=11, fontweight="bold", color=ABU)
    a2.grid(alpha=0.35, linestyle="--", color="#94A3B8")
    fig.tight_layout()
    return fig


def gambar_penampang(persegi, b, h, d, y, TL):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.8))
    fig.patch.set_facecolor("#FFFFFF")

    lebar = b if persegi else d
    tinggi = h if persegi else d
    batas = max(lebar, tinggi) * 0.75
    if persegi:
        a1.add_patch(Rectangle((-b / 2, -h / 2), b, h, fc="#CBD5E1", ec=ABU, lw=2, hatch="///"))
        a1.annotate("", xy=(-b / 2, -h / 2 - batas * 0.12), xytext=(b / 2, -h / 2 - batas * 0.12),
                    arrowprops=dict(arrowstyle="<->", lw=1.2, color=ABU))
        a1.text(0, -h / 2 - batas * 0.2, f"b = {b:g} mm", ha="center", va="top", fontsize=10, fontweight="bold")
        a1.annotate("", xy=(b / 2 + batas * 0.15, -h / 2), xytext=(b / 2 + batas * 0.15, h / 2),
                    arrowprops=dict(arrowstyle="<->", lw=1.2, color=ABU))
        a1.text(b / 2 + batas * 0.2, 0, f"h = {h:g} mm", ha="left", va="center",
                fontsize=10, fontweight="bold", rotation=90)
    else:
        a1.add_patch(Circle((0, 0), d / 2, fc="#CBD5E1", ec=ABU, lw=2, hatch="///"))
        a1.annotate("", xy=(-d / 2, -d / 2 - batas * 0.12), xytext=(d / 2, -d / 2 - batas * 0.12),
                    arrowprops=dict(arrowstyle="<->", lw=1.2, color=ABU))
        a1.text(0, -d / 2 - batas * 0.2, f"d = {d:g} mm", ha="center", va="top", fontsize=10, fontweight="bold")
    a1.plot([-lebar * 0.75, lebar * 0.75], [0, 0], color=KUNING, ls="--", lw=1.8)
    a1.text(-lebar * 0.78, 0, "sumbu\nnetral", color=KUNING, ha="right", va="center", fontsize=9, fontweight="bold")
    a1.annotate("", xy=(0, y), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=BIRU, lw=2.2))
    a1.text(-batas * 0.07, y / 2, "y", color=BIRU, fontsize=12, fontweight="bold", va="center", ha="right")
    a1.set_xlim(-batas * 1.35, batas * 1.35)
    a1.set_ylim(-batas * 1.3, batas * 1.0)
    a1.set_aspect("equal")
    a1.axis("off")
    a1.set_title(f"Penampang (y = {y:g} mm)", fontsize=11, fontweight="bold", color=ABU)

    a2.fill([0, -TL, 0], [y, y, 0], color=BIRU, alpha=0.35)
    a2.fill([0, TL, 0], [-y, -y, 0], color=MERAH, alpha=0.35)
    a2.plot([-TL, TL], [y, -y], color=ABU, lw=1.8)
    a2.axvline(0, color=ABU, lw=1.2)
    a2.axhline(0, color=KUNING, ls="--", lw=1.8)
    a2.text(-TL, y, f"tekan\n{TL:,.2f} MPa", ha="center", va="bottom", fontsize=9, fontweight="bold", color=BIRU)
    a2.text(TL, -y, f"tarik\n{TL:,.2f} MPa", ha="center", va="top", fontsize=9, fontweight="bold", color=MERAH)
    a2.set_xlim(-TL * 1.9, TL * 1.9)
    a2.set_ylim(-y * 1.5, y * 1.5)
    a2.axis("off")
    a2.set_title("Sebaran tegangan lentur", fontsize=11, fontweight="bold", color=ABU)
    fig.tight_layout()
    return fig


# ============================================================
# POP-UP PANDUAN AWAL
# ============================================================
if _MODE_WEB:
    @st.dialog("👷 Selamat Datang! Panduan Singkat Penggunaan", width="large")
    def tampilkan_popup_panduan():
        st.markdown(
            """
            Aplikasi ini membantu menghitung **tegangan lentur pada balok sederhana** (tumpuan sendi–rol)
            secara otomatis beserta visualisasi grafiknya, bahkan jika Anda baru pertama kali menggunakannya.
            """
        )

        col_in, col_out = st.columns(2)

        with col_in:
            st.warning("### 📥 1. Apa yang Perlu Diinput?\n*(Isi melalui panel di sebelah kiri)*")
            st.markdown(
                """
                * **Jenis & Besar Beban:**
                  * *Beban merata ($w$)*: beban tersebar di sepanjang balok (satuan **kN/m**).
                  * *Beban terpusat ($P$)*: beban di satu titik tertentu (satuan **kN**) beserta jaraknya ($x$) dari tumpuan kiri.
                * **Panjang Bentang ($L$):** jarak total antar tumpuan balok (satuan **meter**).
                * **Bentuk & Ukuran Penampang:**
                  * *Persegi panjang*: masukkan lebar ($b$) dan tinggi ($h$) dalam **mm**.
                  * *Lingkaran pejal*: masukkan diameter ($d$) dalam **mm**.
                """
            )

        with col_out:
            st.success("### 📤 2. Apa Saja Outputnya?\n*(Muncul otomatis di layar utama)*")
            st.markdown(
                """
                * **Tab Hasil:**
                  * Reaksi tumpuan ($R_A$, $R_B$), momen maksimum ($M_{max}$), momen inersia ($I$), tegangan lentur ($TL$), dan kontrol keseimbangan.
                * **Tab Gambar:**
                  * Sketsa pembebanan balok, grafik **Bidang N** (gaya geser), **Bidang M** (momen lentur), dan sebaran tegangan tekan–tarik.
                * **Tab Langkah Hitung:**
                  * Penjabaran rumus langkah demi langkah sesuai angka yang Anda masukkan.
                """
            )

        st.caption("💡 **Tips:** Jika menggunakan HP dan panel input kiri tidak terlihat, tekan ikon panah **`>`** di pojok kiri atas layar.")

        if st.button("Mengerti, Mulai Menghitung 🏗️", type="primary", use_container_width=True):
            st.session_state["sudah_lihat_panduan"] = True
            st.rerun()


# ============================================================
# TAMPILAN UTAMA WEB
# ============================================================
def mode_web():
    st.set_page_config(page_title="Tegangan Lentur Balok", page_icon="🏗️", layout="wide")
    terapkan_tema_konstruksi()

    # Strip pembatas gaya konstruksi di bagian paling atas
    st.markdown('<div class="construction-banner"></div>', unsafe_allow_html=True)

    # Tampilkan pop-up otomatis hanya saat pertama kali halaman dibuka
    if "sudah_lihat_panduan" not in st.session_state:
        st.session_state["sudah_lihat_panduan"] = False

    _popup_dibuka = False
    if not st.session_state["sudah_lihat_panduan"]:
        st.session_state["sudah_lihat_panduan"] = True  # tampil sekali saja walau ditutup dengan tanda X
        tampilkan_popup_panduan()
        _popup_dibuka = True

    col_judul, col_tombol = st.columns([4, 1])
    with col_judul:
        st.title("🏗️ Perhitungan Tegangan Lentur Balok")
        st.caption("Analisis Struktur Gelagar Sederhana dengan Tumpuan Sendi–Rol")
    with col_tombol:
        st.write("")
        if st.button("📖 Panduan Input & Output", use_container_width=True) and not _popup_dibuka:
            tampilkan_popup_panduan()

    # ---------------- INPUT (panel kiri) ----------------
    with st.sidebar:
        st.header("⚙️ Parameter Struktur")

        st.subheader("1. Beban")
        jenis_beban = st.radio(
            "Jenis beban",
            ["Beban merata", "Beban terpusat"],
            help="Merata: tersebar di sepanjang balok. Terpusat: bekerja di satu titik.",
        )
        merata = jenis_beban == "Beban merata"
        L = st.number_input("Panjang bentang L (m)", min_value=0.1, value=6.0, step=0.5, format="%.2f")
        if merata:
            w = st.number_input("Beban merata w (kN/m)", min_value=0.01, value=10.0, step=1.0, format="%.2f")
            beban = w
            x = None
        else:
            P = st.number_input("Beban terpusat P (kN)", min_value=0.01, value=20.0, step=1.0, format="%.2f")
            batas_x = max(L - 0.01, 0.02)
            x = st.number_input(
                "Jarak beban dari tumpuan A, x (m)",
                min_value=0.01,
                max_value=batas_x,
                value=min(L / 2, batas_x),
                step=0.5,
                format="%.2f",
                help="Harus lebih dari 0 dan kurang dari L.",
            )
            beban = P

        st.subheader("2. Penampang")
        bentuk = st.radio("Bentuk penampang", ["Persegi panjang", "Lingkaran pejal"])
        persegi = bentuk == "Persegi panjang"
        b = h = d = None
        if persegi:
            b = st.number_input("Lebar b (mm)", min_value=1.0, value=200.0, step=10.0, format="%.1f")
            h = st.number_input("Tinggi h (mm)", min_value=1.0, value=400.0, step=10.0, format="%.1f")
        else:
            d = st.number_input("Diameter d (mm)", min_value=1.0, value=300.0, step=10.0, format="%.1f")

    # ---------------- PERHITUNGAN ----------------
    if merata:
        RA = RB = w * L / 2
        Mmax = w * L**2 / 8
        total_beban = w * L
    else:
        jarak_B = L - x
        RA = P * jarak_B / L
        RB = P * x / L
        Mmax = P * x * jarak_B / L
        total_beban = P

    if persegi:
        I = b * h**3 / 12
        y = h / 2
    else:
        I = 3.14 * d**4 / 64
        y = d / 2

    M = Mmax * 1_000_000  # kN.m -> N.mm
    TL = M * y / I        # N/mm2 = MPa

    st.info("👷 Isi parameter beban dan penampang di **panel kiri**. Jika tertutup di layar HP, tekan tanda panah di pojok kiri atas.")

    tab_hasil, tab_gambar, tab_langkah, tab_panduan = st.tabs(
        ["📊 Hasil", "📐 Gambar", "🧮 Langkah hitung", "📘 Panduan"]
    )

    # ---------------- TAB HASIL ----------------
    with tab_hasil:
        c1, c2, c3 = st.columns(3)
        c1.metric("Reaksi tumpuan A (RA)", f"{RA:,.2f} kN")
        c2.metric("Reaksi tumpuan B (RB)", f"{RB:,.2f} kN")
        c3.metric("Momen maksimum (Mmax)", f"{Mmax:,.2f} kN·m")

        c4, c5 = st.columns(2)
        c4.metric("Momen inersia (I)", f"{I:,.0f} mm⁴")
        c5.metric("Tegangan lentur maksimum", f"{TL:,.2f} MPa")

        st.write("")
        kontrol = RA + RB - total_beban
        if abs(kontrol) < 1e-6:
            st.success(f"✅ Kontrol keseimbangan gaya vertikal: ΣFy = {kontrol:.6f} kN (Status: OK)")
        else:
            st.error(f"⚠️ Kontrol keseimbangan gaya vertikal: ΣFy = {kontrol:.6f} kN (Status: TIDAK OK)")

    # ---------------- TAB GAMBAR ----------------
    with tab_gambar:
        st.subheader("Model balok")
        st.write("Beban (merah) bekerja ke bawah, reaksi tumpuan (biru) menahan ke atas.")
        fig = gambar_balok(merata, L, beban, x, RA, RB)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Bidang N dan Bidang M")
        st.write("Grafik **Bidang N** menunjukkan distribusi gaya geser di sepanjang balok, sedangkan **Bidang M** menunjukkan momen lentur. "
                 "Momen lentur terbesar menentukan tegangan lentur maksimum ("
                 + ("pada beban merata, letaknya di tengah bentang)." if merata
                    else "pada beban terpusat, letaknya tepat di titik beban)."))
        fig = gambar_diagram(merata, L, beban, x, RA)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Penampang dan sebaran tegangan")
        st.write("Balok melengkung ke bawah: serat atas **tertekan**, serat bawah **tertarik**. "
                 "Tegangan nol di sumbu netral dan terbesar di serat terluar (jarak y).")
        fig = gambar_penampang(persegi, b, h, d, y, TL)
        st.pyplot(fig)
        plt.close(fig)

    # ---------------- TAB LANGKAH HITUNG ----------------
    with tab_langkah:
        st.write("Setiap langkah ditulis dengan rumus, lalu angka yang kamu masukkan.")
        st.markdown("**Langkah 1. Reaksi tumpuan dan momen maksimum**")
        if merata:
            st.latex(rf"R_A = R_B = \frac{{wL}}{{2}} = \frac{{{w:g} \times {L:g}}}{{2}} = {RA:,.2f}\ \text{{kN}}")
            st.latex(rf"M_{{max}} = \frac{{wL^2}}{{8}} = \frac{{{w:g} \times {L:g}^2}}{{8}} = {Mmax:,.2f}\ \text{{kN·m}}")
        else:
            st.latex(rf"R_A = \frac{{P(L-x)}}{{L}} = \frac{{{P:g} \times ({L:g}-{x:g})}}{{{L:g}}} = {RA:,.2f}\ \text{{kN}}")
            st.latex(rf"R_B = \frac{{Px}}{{L}} = \frac{{{P:g} \times {x:g}}}{{{L:g}}} = {RB:,.2f}\ \text{{kN}}")
            st.latex(rf"M_{{max}} = \frac{{Px(L-x)}}{{L}} = \frac{{{P:g} \times {x:g} \times ({L:g}-{x:g})}}{{{L:g}}} = {Mmax:,.2f}\ \text{{kN·m}}")

        st.markdown("**Langkah 2. Momen inersia dan jarak serat terluar**")
        if persegi:
            st.latex(rf"I = \frac{{bh^3}}{{12}} = \frac{{{b:g} \times {h:g}^3}}{{12}} = {I:,.0f}\ \text{{mm}}^4")
            st.latex(rf"y = \frac{{h}}{{2}} = \frac{{{h:g}}}{{2}} = {y:g}\ \text{{mm}}")
        else:
            st.latex(rf"I = \frac{{\pi d^4}}{{64}} = \frac{{3{{,}}14 \times {d:g}^4}}{{64}} = {I:,.0f}\ \text{{mm}}^4")
            st.latex(rf"y = \frac{{d}}{{2}} = \frac{{{d:g}}}{{2}} = {y:g}\ \text{{mm}}")

        st.markdown("**Langkah 3. Ubah satuan momen** (kN·m menjadi N·mm)")
        st.latex(rf"M = M_{{max}} \times 10^6 = {Mmax:,.2f} \times 10^6 = {M:,.0f}\ \text{{N·mm}}")

        st.markdown("**Langkah 4. Tegangan lentur maksimum**")
        st.latex(rf"\sigma = \frac{{M \cdot y}}{{I}} = \frac{{{M:,.0f} \times {y:g}}}{{{I:,.0f}}} = {TL:,.2f}\ \text{{MPa}}")
        st.caption("1 MPa = 1 N/mm². Karena momen dalam N·mm dan ukuran dalam mm, hasilnya langsung dalam MPa.")

    # ---------------- TAB PANDUAN ----------------
    with tab_panduan:
        st.markdown(
            """
**Apa fungsi aplikasi ini?**
Menghitung **tegangan lentur**, yaitu seberapa besar "tekanan" di dalam bahan saat balok melengkung
karena menahan beban. Hasilnya dipakai untuk menilai apakah balok cukup kuat.

**Balok yang dihitung**
Balok sederhana dengan dua tumpuan: A (sendi) di kiri dan B (rol) di kanan.

**Cara pakai**
1. Isi jenis beban, panjang balok, dan besar beban di panel kiri.
2. Pilih bentuk penampang dan isi ukurannya.
3. Lihat hasil di tab **Hasil**, gambarnya di tab **Gambar**, dan cara hitungnya di tab **Langkah hitung**.

**Satuan**
- Panjang bentang L dan jarak beban x: meter (m)
- Beban merata w: kN/m
- Beban terpusat P: kN
- Ukuran penampang b, h, d: milimeter (mm)

**Cara membaca hasil**
- **RA, RB**: gaya penahan di tumpuan kiri dan kanan.
- **Mmax**: momen lentur terbesar pada balok.
- **I**: momen inersia, ukuran kekakuan bentuk penampang. Makin besar, makin kaku.
- **Tegangan lentur maksimum**: makin kecil makin aman.

**Catatan penting**
- Berat sendiri balok tidak ikut dihitung.
- Hanya pengecekan lentur. Geser, lendutan, dan tekuk belum dihitung.
- Aplikasi ini alat bantu belajar, bukan pengganti perencanaan oleh ahli struktur.
"""
        )


# ============================================================
# PENGENDALI: pilih mode otomatis
# ============================================================

if _MODE_WEB:
    mode_web()
elif __name__ == "__main__":
    mode_terminal()