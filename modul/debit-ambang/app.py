import base64
import math

import pandas as pd
import streamlit as st

G = 9.81        # percepatan gravitasi (m/detik^2)
H_MIN = 0.02    # batas bawah H yang disarankan (m)
H_MAX = 3.00    # batas atas H yang disarankan (m)

# Ganti dengan nama kelompok atau anggota, tampil di bagian bawah halaman.
NAMA_PEMBUAT = "Tugas Algoritma Pemrograman - Teknik Sipil"

NAMA_AMBANG = {
    1: "Ambang lebar",
    2: "Ambang tajam persegi panjang",
    3: "Ambang segitiga (V-notch)",
}
RUMUS_LATEX = {
    1: r"Q = C_d \cdot \frac{2}{3}\sqrt{\frac{2g}{3}} \cdot b \cdot H^{3/2}",
    2: r"Q = C_d \cdot \frac{2}{3}\sqrt{2g} \cdot b \cdot H^{3/2}",
    3: r"Q = C_d \cdot \frac{8}{15}\sqrt{2g} \cdot \tan\left(\frac{\theta}{2}\right) \cdot H^{5/2}",
}

# Ilustrasi bendungan untuk banner (potongan melintang, tidak berskala)
SVG_BENDUNGAN = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 290">
  <defs>
    <linearGradient id="langit" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9fd3ee"/>
      <stop offset="1" stop-color="#e6f4fb"/>
    </linearGradient>
    <linearGradient id="waduk" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#4aa6d8"/>
      <stop offset="1" stop-color="#1c6aa3"/>
    </linearGradient>
    <linearGradient id="beton" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#8e99a3"/>
      <stop offset="1" stop-color="#aab4bc"/>
    </linearGradient>
  </defs>

  <rect width="1100" height="290" fill="url(#langit)"/>
  <circle cx="930" cy="62" r="30" fill="#fff4c9"/>
  <circle cx="930" cy="62" r="44" fill="#fff4c9" opacity=".35"/>

  <g fill="#ffffff" opacity=".9">
    <ellipse cx="170" cy="58" rx="62" ry="14"/>
    <ellipse cx="210" cy="50" rx="40" ry="12"/>
    <ellipse cx="690" cy="46" rx="58" ry="13"/>
    <ellipse cx="728" cy="40" rx="34" ry="10"/>
  </g>

  <polygon points="0,104 60,72 150,92 250,56 360,88 450,66 524,86 524,104"
           fill="#86b9a8"/>
  <polygon points="0,104 90,86 200,98 320,78 430,96 524,90 524,104"
           fill="#6aa28c"/>
  <polygon points="735,250 800,206 880,188 990,176 1100,190 1100,250"
           fill="#5b9a69"/>
  <polygon points="735,250 830,222 940,206 1100,218 1100,250"
           fill="#4a8758"/>

  <rect x="0" y="104" width="524" height="186" fill="url(#waduk)"/>
  <g stroke="#ffffff" stroke-width="2" opacity=".45" stroke-linecap="round">
    <line x1="40" y1="124" x2="110" y2="124"/>
    <line x1="170" y1="140" x2="260" y2="140"/>
    <line x1="320" y1="120" x2="400" y2="120"/>
    <line x1="90" y1="168" x2="170" y2="168"/>
    <line x1="280" y1="182" x2="370" y2="182"/>
    <line x1="410" y1="152" x2="480" y2="152"/>
  </g>

  <rect x="500" y="250" width="240" height="40" fill="#5f6b75"/>
  <polygon points="506,250 524,120 588,120 735,250" fill="url(#beton)"/>
  <g stroke="#ffffff" stroke-width="1.5" opacity=".25">
    <line x1="513" y1="185" x2="650" y2="185"/>
    <line x1="508" y1="220" x2="696" y2="220"/>
    <line x1="518" y1="150" x2="610" y2="150"/>
  </g>
  <rect x="582" y="196" width="22" height="16" rx="3" fill="#59646e"/>

  <polygon points="524,106 566,108 596,116 748,248 735,250 588,120 524,120"
           fill="#8ccaeb" opacity=".95"/>
  <g stroke="#ffffff" stroke-width="2" opacity=".7">
    <line x1="618" y1="140" x2="640" y2="160"/>
    <line x1="650" y1="168" x2="672" y2="188"/>
    <line x1="684" y1="200" x2="706" y2="220"/>
  </g>

  <rect x="735" y="244" width="365" height="46" fill="#3d8fc4"/>
  <g fill="#ffffff" opacity=".85">
    <ellipse cx="752" cy="246" rx="18" ry="6"/>
    <ellipse cx="782" cy="248" rx="14" ry="5"/>
    <ellipse cx="812" cy="250" rx="10" ry="4"/>
  </g>
  <g stroke="#ffffff" stroke-width="2" opacity=".4" stroke-linecap="round">
    <line x1="860" y1="262" x2="930" y2="262"/>
    <line x1="980" y1="272" x2="1060" y2="272"/>
  </g>

  <g>
    <rect x="898" y="198" width="6" height="22" fill="#5b4636"/>
    <circle cx="901" cy="190" r="16" fill="#2f6e44"/>
    <rect x="958" y="190" width="6" height="22" fill="#5b4636"/>
    <circle cx="961" cy="181" r="18" fill="#357a4b"/>
    <rect x="1022" y="196" width="6" height="22" fill="#5b4636"/>
    <circle cx="1025" cy="187" r="16" fill="#2f6e44"/>
  </g>

  <line x1="480" y1="104" x2="480" y2="120" stroke="#c0392b" stroke-width="2"/>
  <polygon points="480,104 476,111 484,111" fill="#c0392b"/>
  <polygon points="480,120 476,113 484,113" fill="#c0392b"/>
  <text x="470" y="116" font-size="15" font-weight="bold" fill="#ffffff"
        font-family="sans-serif" text-anchor="end">H</text>

  <g font-family="sans-serif" font-size="13" font-weight="bold">
    <text x="30" y="206" fill="#ffffff">Hulu (waduk)</text>
    <text x="548" y="98" fill="#33414e" text-anchor="middle">Ambang pelimpah</text>
    <text x="900" y="278" fill="#ffffff">Hilir (sungai)</text>
    <text x="560" y="168" fill="#ffffff" text-anchor="middle">Tubuh bendungan</text>
  </g>
</svg>
"""

# Sketsa potongan melintang ambang (warna tetap agar terbaca di tema gelap)
SKETSA_AMBANG = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 540 230">
  <rect width="540" height="230" rx="10" fill="#f3f7fb"/>
  <polygon points="20,90 200,90 255,98 300,138 360,178 520,184 520,205 20,205"
           fill="#a9d4ee"/>
  <rect x="200" y="150" width="100" height="55" fill="#6c7c8c"/>
  <line x1="20" y1="205" x2="520" y2="205" stroke="#3b4a58" stroke-width="3"/>
  <line x1="40" y1="90" x2="200" y2="90" stroke="#1b6ca8" stroke-width="2"
        stroke-dasharray="6 4"/>
  <line x1="120" y1="150" x2="200" y2="150" stroke="#3b4a58" stroke-width="1.5"
        stroke-dasharray="4 3"/>
  <line x1="160" y1="92" x2="160" y2="148" stroke="#c0392b" stroke-width="2"/>
  <polygon points="160,90 155,100 165,100" fill="#c0392b"/>
  <polygon points="160,150 155,140 165,140" fill="#c0392b"/>
  <text x="140" y="125" font-size="18" font-weight="bold" fill="#c0392b"
        font-family="sans-serif" text-anchor="end">H</text>
  <text x="44" y="82" font-size="12" fill="#1b6ca8"
        font-family="sans-serif">Muka air</text>
  <text x="124" y="168" font-size="12" fill="#3b4a58"
        font-family="sans-serif" text-anchor="end">Mercu ambang</text>
  <text x="250" y="195" font-size="12" fill="#ffffff" text-anchor="middle"
        font-family="sans-serif">Tubuh ambang</text>
  <line x1="60" y1="190" x2="110" y2="190" stroke="#1b6ca8" stroke-width="2"/>
  <polygon points="112,190 102,185 102,195" fill="#1b6ca8"/>
  <text x="60" y="180" font-size="12" fill="#1b6ca8"
        font-family="sans-serif">Arah aliran</text>
  <text x="520" y="222" font-size="11" fill="#5b6b7a" text-anchor="end"
        font-family="sans-serif">Potongan melintang (tidak berskala)</text>
</svg>
"""


# ================================================================ bantuan
def fmt(x, desimal=4):
    """Angka -> teks dengan koma desimal, misalnya 2.2833 -> '2,2833'."""
    return f"{x:.{desimal}f}".replace(".", ",")


def ke_angka(teks):
    """Ubah masukan menjadi float; bukan angka -> None.
    Titik dan koma sama-sama diterima sebagai pemisah desimal."""
    teks = teks.strip().replace(",", ".")
    if not teks or any(c not in "0123456789+-.eE" for c in teks):
        return None
    try:
        nilai = float(teks)
    except ValueError:
        return None
    return nilai if math.isfinite(nilai) else None


def input_angka(label, key, default, tolak, pesan, bantuan=None):
    """Kolom isian angka. Mengembalikan float, atau None bila tidak valid
    (pesan kesalahan ditampilkan di bawah kolom)."""
    teks = st.text_input(label, value=default, key=key, help=bantuan)
    nilai = ke_angka(teks)
    if nilai is None or tolak(nilai):
        st.error(pesan)
        return None
    return nilai


def koef_bentuk(jenis, b, theta):
    """Mengembalikan (K, p) untuk Q = Cd x K x H^p."""
    if jenis == 1:
        return (2 / 3) * math.sqrt(2 * G / 3) * b, 1.5
    if jenis == 2:
        return (2 / 3) * math.sqrt(2 * G) * b, 1.5
    k = (8 / 15) * math.sqrt(2 * G) * math.tan(math.radians(theta) / 2)
    return k, 2.5


# ================================================================ tampilan
def pasang_gaya():
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; max-width: 1150px; }

        .hero {
            background: #0f3d62;
            border-bottom: 5px solid #2fa4a9;
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 1.4rem;
        }
        .hero-teks { padding: 1.8rem 2rem 1.3rem 2rem; }
        .hero h1 {
            color: #ffffff; margin: 0 0 .4rem 0; padding: 0;
            font-size: 2rem; letter-spacing: .2px;
        }
        .hero p {
            color: #cfe3f1; margin: 0 0 1rem 0; font-size: 1.02rem;
            max-width: 780px;
        }
        .hero img { display: block; width: 100%; height: auto; }
        .pill {
            display: inline-block; margin: 0 .5rem .3rem 0;
            padding: .22rem .8rem; border-radius: 999px;
            background: rgba(255,255,255,.12); color: #ffffff;
            font-size: .85rem; border: 1px solid rgba(255,255,255,.25);
        }

        .langkah {
            border: 1px solid rgba(128,128,128,.30);
            border-top: 4px solid #2fa4a9;
            border-radius: 8px; padding: 1rem 1.1rem; height: 100%;
        }
        .langkah .no {
            display: inline-block; width: 1.9rem; height: 1.9rem;
            line-height: 1.9rem; text-align: center; border-radius: 50%;
            background: #0f3d62; color: #fff; font-weight: 700;
            margin-bottom: .5rem;
        }
        .langkah .judul { font-weight: 700; margin-bottom: .25rem; }

        [data-testid="stMetric"] {
            background: rgba(27,108,168,.08);
            border-left: 5px solid #1b6ca8;
            border-radius: 8px; padding: .8rem 1rem;
        }
        [data-testid="stMetricLabel"] { font-weight: 600; }

        .stTabs [data-baseweb="tab-list"] { gap: .4rem; }
        .stTabs [data-baseweb="tab"] {
            font-weight: 600; padding: .55rem 1rem;
            border-radius: 8px 8px 0 0;
        }
        .stTabs [aria-selected="true"] { color: #1b6ca8; }

        h2, h3 { color: inherit; }
        .footer-kecil { color: #8a96a3; font-size: .85rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def banner():
    gambar = base64.b64encode(SVG_BENDUNGAN.encode("utf-8")).decode("ascii")
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-teks">
            <h1>Perhitungan Debit Ambang (Weir) Bendungan</h1>
            <p>Hitung debit aliran di atas ambang pelimpah, buat lengkung
            debit, cari tinggi muka air, dan periksa kapasitas pelimpah
            terhadap debit banjir rencana.</p>
            <span class="pill">Ambang lebar</span>
            <span class="pill">Ambang tajam persegi panjang</span>
            <span class="pill">Ambang segitiga (V-notch)</span>
          </div>
          <img alt="Ilustrasi bendungan dan pelimpah"
               src="data:image/svg+xml;base64,{gambar}"/>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kartu_langkah(no, judul, isi):
    st.markdown(
        f'<div class="langkah"><div class="no">{no}</div>'
        f'<div class="judul">{judul}</div><div>{isi}</div></div>',
        unsafe_allow_html=True,
    )


# ================================================================ tab
def tab_panduan(jenis, cd, k, p):
    st.subheader("Tentang program ini")
    kiri, kanan = st.columns([3, 2], vertical_alignment="center")
    with kiri:
        st.write(
            "Program ini menghitung debit air (Q) yang melewati ambang pada "
            "pelimpah bendungan berdasarkan tinggi muka air di atas mercu "
            "(H). Makin tinggi muka air di atas mercu, makin besar debit "
            "yang lewat. Hubungan keduanya berbeda untuk tiap bentuk ambang, "
            "dan itulah yang dihitung di sini."
        )
    with kanan:
        st.image(SKETSA_AMBANG, use_container_width=True)

    st.subheader("Cara memakai")
    c1, c2, c3 = st.columns(3)
    with c1:
        kartu_langkah(1, "Isi data ambang",
                      "Di panel kiri, pilih jenis ambang, isi koefisien "
                      "debit Cd, lalu lebar ambang b (untuk V-notch, isi "
                      "sudut bukaan θ).")
    with c2:
        kartu_langkah(2, "Pilih tab",
                      "Pilih tab sesuai yang ingin dihitung: Hitung Q, "
                      "Tabel dan Grafik, Cari H, atau Evaluasi Pelimpah.")
    with c3:
        kartu_langkah(3, "Baca hasil",
                      "Isi data pada tab tersebut. Hasil langsung muncul "
                      "tanpa tombol hitung.")
    st.caption("Angka desimal boleh ditulis dengan koma (0,5) maupun titik "
               "(0.5). Satuan: meter (m) dan m³/detik.")

    st.subheader("Isi tiap tab")
    st.markdown(
        "| Tab | Fungsi | Data yang diisi |\n"
        "|---|---|---|\n"
        "| Hitung Q | Debit dari satu nilai H | H |\n"
        "| Tabel dan Grafik | Lengkung debit untuk banyak nilai H, dengan "
        "grafik dan unduhan CSV | H awal, H akhir, dH |\n"
        "| Cari H | Tinggi air yang dibutuhkan untuk debit tertentu | Q |\n"
        "| Evaluasi Pelimpah | Memeriksa apakah pelimpah aman terhadap "
        "banjir rencana | Elevasi mercu, elevasi puncak, jagaan minimum, "
        "Q rencana |"
    )

    st.subheader("Rumus")
    st.write("Ketiga jenis ambang dapat ditulis dalam bentuk umum "
             "Q = Cd × K × H^p, dengan K dan p yang berbeda untuk tiap "
             "bentuk ambang.")
    t1, t2, t3 = st.tabs([NAMA_AMBANG[i] for i in (1, 2, 3)])
    for tab, j in zip((t1, t2, t3), (1, 2, 3)):
        with tab:
            st.latex(RUMUS_LATEX[j])
    st.markdown(
        "Keterangan: Q = debit (m³/detik), Cd = koefisien debit, "
        "b = lebar ambang (m), H = tinggi muka air di atas mercu (m), "
        f"θ = sudut bukaan V-notch (derajat), g = {fmt(G, 2)} m/detik²."
    )

    st.subheader("Data yang sedang dipakai")
    st.write(f"Jenis ambang: **{NAMA_AMBANG[jenis]}**")
    m1, m2, m3 = st.columns(3)
    m1.metric("Cd", fmt(cd, 3))
    m2.metric("K", fmt(k))
    m3.metric("p", fmt(p, 1))

    st.subheader("Catatan")
    st.markdown(
        f"- Rentang H yang disarankan adalah {fmt(H_MIN, 2)} sampai "
        f"{fmt(H_MAX, 2)} m. Di luar rentang itu program tetap menghitung, "
        "tetapi menampilkan peringatan.\n"
        "- Cd harus di antara 0,10 dan 1,20, sedangkan θ antara 10 dan 170 "
        "derajat.\n"
        "- Nilai Cd bergantung pada kondisi lapangan dan buku acuan, jadi "
        "sebaiknya diambil dari referensi mata kuliah.\n"
        "- Hasilnya adalah perhitungan teoritis untuk aliran bebas, bukan "
        "pengganti desain hidrolika yang lengkap."
    )


def tab_hitung_q(cd, k, p):
    st.subheader("Hitung debit Q dari tinggi muka air H")
    h = input_angka("Tinggi muka air H (m)", "m1_h", "0,5",
                    lambda v: v <= 0, "H harus lebih besar dari 0",
                    "Tinggi air di atas mercu ambang.")
    if h is None:
        return
    if h < H_MIN or h > H_MAX:
        st.warning(f"H berada di luar rentang yang disarankan "
                   f"({fmt(H_MIN, 2)} sampai {fmt(H_MAX, 2)} m).")
    hp = h ** p
    q = cd * k * hp
    c1, c2, c3 = st.columns(3)
    c1.metric(f"H^{fmt(p, 1)}", fmt(hp))
    c2.metric("Q (m³/detik)", fmt(q))
    c3.metric("Q (liter/detik)", fmt(q * 1000, 1))
    with st.expander("Lihat perhitungannya"):
        st.code(
            f"Q = Cd x K x H^p\n"
            f"  = {fmt(cd, 3)} x {fmt(k)} x {fmt(h, 3)}^{fmt(p, 1)}\n"
            f"  = {fmt(cd, 3)} x {fmt(k)} x {fmt(hp)}\n"
            f"  = {fmt(q)} m3/detik",
            language="text",
        )


def tab_tabel(cd, k, p):
    st.subheader("Tabel variasi H dan lengkung debit")
    st.write("Debit dihitung untuk setiap nilai H, mulai dari H awal sampai "
             "H akhir dengan selisih dH.")
    c1, c2, c3 = st.columns(3)
    with c1:
        h_awal = input_angka("H awal (m)", "m2_awal", "0,1",
                             lambda v: v <= 0,
                             "H awal harus lebih besar dari 0")
    with c2:
        h_akhir = input_angka(
            "H akhir (m)", "m2_akhir", "1,0",
            lambda v: h_awal is not None and v < h_awal,
            "H akhir tidak boleh lebih kecil dari H awal")
    with c3:
        dh = input_angka("Langkah dH (m)", "m2_dh", "0,1",
                         lambda v: v <= 0, "dH harus lebih besar dari 0")
    if None in (h_awal, h_akhir, dh):
        return

    n = math.floor((h_akhir - h_awal) / dh + 1e-9)
    if n > 5000:
        st.error("Baris terlalu banyak (maksimum 5000). Perbesar nilai dH.")
        return

    tampil, data = [], []
    for i in range(n + 1):
        h = h_awal + i * dh
        hp = h ** p
        q = cd * k * hp
        catatan = ("di luar rentang yang disarankan"
                   if h < H_MIN or h > H_MAX else "")
        tampil.append({"H (m)": fmt(h, 3), f"H^{fmt(p, 1)}": fmt(hp),
                       "Q (m³/detik)": fmt(q), "Catatan": catatan})
        data.append({"H (m)": h, "Q (m³/detik)": q})

    df = pd.DataFrame(data)
    kiri, kanan = st.columns([1, 1])
    with kiri:
        st.dataframe(pd.DataFrame(tampil), hide_index=True)
    with kanan:
        st.write("Grafik lengkung debit")
        st.line_chart(df, x="H (m)", y="Q (m³/detik)", color="#1b6ca8")
    csv = df.to_csv(index=False, sep=";", decimal=",").encode("utf-8")
    st.download_button("Unduh tabel (CSV)", csv,
                       file_name="lengkung_debit.csv", mime="text/csv")


def tab_cari_h(cd, k, p):
    st.subheader("Cari tinggi muka air H dari debit Q")
    q = input_angka("Debit Q (m³/detik)", "m3_q", "1,0",
                    lambda v: v <= 0, "Q harus lebih besar dari 0")
    if q is None:
        return
    h = (q / (cd * k)) ** (1 / p)
    st.metric("H (m)", fmt(h))
    if h < H_MIN or h > H_MAX:
        st.warning(f"H berada di luar rentang {fmt(H_MIN, 2)} sampai "
                   f"{fmt(H_MAX, 2)} m.")
    with st.expander("Lihat perhitungannya"):
        st.code(
            f"H = (Q / (Cd x K))^(1/p)\n"
            f"  = ({fmt(q)} / ({fmt(cd, 3)} x {fmt(k)}))^(1/{fmt(p, 1)})\n"
            f"  = {fmt(h)} m",
            language="text",
        )


def tab_evaluasi(cd, k, p):
    st.subheader("Evaluasi kapasitas pelimpah")
    st.write("Bagian ini memeriksa apakah pelimpah mampu melewatkan debit "
             "banjir rencana tanpa melanggar tinggi jagaan minimum.")
    c1, c2 = st.columns(2)
    with c1:
        e_mercu = input_angka("Elevasi mercu pelimpah, E_mercu (m)",
                              "m4_mercu", "100",
                              lambda v: False, "E_mercu harus berupa angka")
        j_min = input_angka("Tinggi jagaan minimum, J_min (m)", "m4_jmin",
                            "1", lambda v: v < 0,
                            "J_min tidak boleh negatif",
                            "Jarak aman antara muka air banjir dan puncak "
                            "bendungan.")
    with c2:
        e_puncak = input_angka(
            "Elevasi puncak bendungan, E_puncak (m)", "m4_puncak", "103",
            lambda v: e_mercu is not None and v <= e_mercu,
            "E_puncak harus lebih tinggi dari E_mercu")
        q_rencana = input_angka("Debit banjir rencana, Q_rencana (m³/detik)",
                                "m4_qr", "10", lambda v: v <= 0,
                                "Q_rencana harus lebih besar dari 0")
    if None in (e_mercu, e_puncak, j_min, q_rencana):
        return

    t = e_puncak - e_mercu
    h_maks = t - j_min
    if h_maks <= 0:
        st.error("Tidak ada ruang aliran: jagaan minimum melebihi tinggi "
                 "puncak di atas mercu.")
        return

    h_perlu = (q_rencana / (cd * k)) ** (1 / p)
    q_kap = cd * k * h_maks ** p
    j_sisa = t - h_perlu

    st.markdown("##### Hasil")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("H_maks (m)", fmt(h_maks),
              help="Tinggi air maksimum yang diizinkan, yaitu "
                   "(E_puncak - E_mercu) - J_min.")
    m2.metric("H_perlu (m)", fmt(h_perlu),
              help="Tinggi air yang dibutuhkan untuk melewatkan Q_rencana.")
    m3.metric("Q_kap (m³/detik)", fmt(q_kap),
              help="Debit maksimum yang bisa dilewatkan pada H_maks.")
    m4.metric("J_sisa (m)", fmt(j_sisa),
              help="Tinggi jagaan yang tersisa saat banjir rencana lewat.")

    st.write("")
    if h_perlu <= h_maks:
        st.success("AMAN. Pelimpah mampu melewatkan debit banjir rencana.")
    else:
        st.error("TIDAK AMAN. Kapasitas pelimpah kurang "
                 f"{fmt(q_rencana - q_kap)} m³/detik dari debit banjir "
                 "rencana.")


# ================================================================ halaman
st.set_page_config(page_title="Debit Ambang (Weir) Bendungan",
                   layout="wide")
pasang_gaya()
banner()

with st.sidebar:
    st.header("Data ambang")
    st.caption("Isi bagian ini lebih dulu sebelum memakai tab di sebelah.")
    jenis_teks = st.selectbox("Jenis ambang", [
        f"{i} = {NAMA_AMBANG[i]}" for i in (1, 2, 3)])
    jenis = int(jenis_teks[0])
    cd = input_angka("Koefisien debit Cd (0,10 sampai 1,20)", "cd", "0,6",
                     lambda v: v < 0.10 or v > 1.20,
                     "Cd harus 0,10 sampai 1,20",
                     "Ambil nilai Cd dari buku acuan atau dosen.")
    b, theta, data_ok = 0.0, 0.0, False
    if jenis == 3:
        theta = input_angka("Sudut bukaan θ (derajat, 10 sampai 170)",
                            "theta", "90", lambda v: v < 10 or v > 170,
                            "θ harus 10 sampai 170 derajat")
        data_ok = theta is not None
    else:
        b = input_angka("Lebar ambang b (m)", "b", "1,0",
                        lambda v: v <= 0, "b harus lebih besar dari 0")
        data_ok = b is not None
    data_ok = data_ok and cd is not None

    if data_ok:
        k, p = koef_bentuk(jenis, b, theta)
        st.divider()
        st.write("Rumus yang dipakai")
        st.latex(RUMUS_LATEX[jenis])
        st.caption(f"K = {fmt(k)}, p = {fmt(p, 1)}")

tabs = st.tabs(["Panduan", "Hitung Q", "Tabel dan Grafik", "Cari H",
                "Evaluasi Pelimpah"])

if not data_ok:
    for tab in tabs:
        with tab:
            st.info("Lengkapi data ambang di panel kiri dengan nilai yang "
                    "valid untuk mulai.")
else:
    with tabs[0]:
        tab_panduan(jenis, cd, k, p)
    with tabs[1]:
        tab_hitung_q(cd, k, p)
    with tabs[2]:
        tab_tabel(cd, k, p)
    with tabs[3]:
        tab_cari_h(cd, k, p)
    with tabs[4]:
        tab_evaluasi(cd, k, p)

st.divider()
st.markdown(
    f'<div class="footer-kecil">{NAMA_PEMBUAT}. '
    "Hasil berupa perhitungan teoritis.</div>",
    unsafe_allow_html=True,
)
