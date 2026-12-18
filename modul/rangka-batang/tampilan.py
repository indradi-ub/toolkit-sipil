"""Tampilan web: warna, kartu, tombol, dan banner judul.

File ini HANYA mengatur penampilan. Tidak ada rumus atau logika perhitungan di sini,
jadi aman diubah tanpa mengganggu hasil hitungan.

GANTI WARNA CUKUP DENGAN MENGUBAH SATU KATA di bawah ini:
    TEMA = "kuning"   -> nuansa teknik sipil (kuning proyek + abu-abu tua)
    TEMA = "biru"     -> nuansa biru-tosca (tampilan sebelumnya)

Cara pakai di app.py:
    from tampilan import terapkan_tampilan, banner, footer
    terapkan_tampilan()                 # di awal main()
    banner("Judul", "Keterangan")       # pengganti st.title + st.write
    footer("Nama Anda")                 # opsional, di akhir main()
"""
import streamlit as st

TEMA = "kuning"   # pilihan: "kuning" atau "biru"

# ----------------------------------------------------------------------
# DAFTAR WARNA TIAP TEMA (boleh diubah kode warnanya)
# ----------------------------------------------------------------------
PALET = {
    "kuning": {
        "gelap": "#1F2937",          # abu-abu tua: judul bagian, kepala tabel
        "utama": "#F59E0B",          # kuning amber: garis aksen, tepi kartu
        "aksen_teks": "#B45309",     # kuning tua: tulisan/garis tombol biasa (agar terbaca)
        "latar": "#FFFBEB",          # latar halaman (krem muda)
        "hero_bg": "linear-gradient(135deg, #111827 0%, #1F2937 100%)",
        "hero_strip": ("repeating-linear-gradient(-45deg, #FACC15 0, #FACC15 14px, "
                       "#1F2937 14px, #1F2937 28px)"),   # garis marka proyek di atas banner
        "tombol_bg": "linear-gradient(135deg, #FACC15, #F59E0B)",
        "tombol_teks": "#1F2937",
        "tombol_bayangan": "rgba(245, 158, 11, 0.40)",
        "radio_bg": "#FEF3C7",
        "border": "#FDE68A",
    },
    "biru": {
        "gelap": "#1E3A8A",
        "utama": "#0EA5A4",
        "aksen_teks": "#0EA5A4",
        "latar": "#F4F7FB",
        "hero_bg": "linear-gradient(135deg, #1E3A8A 0%, #0EA5A4 100%)",
        "hero_strip": "",
        "tombol_bg": "linear-gradient(135deg, #1E3A8A, #0EA5A4)",
        "tombol_teks": "#FFFFFF",
        "tombol_bayangan": "rgba(14, 165, 164, 0.35)",
        "radio_bg": "#E6F7F6",
        "border": "#E2E8F0",
    },
}


def _rapat(html):
    """Gabungkan HTML jadi satu baris supaya tidak dianggap blok kode oleh markdown."""
    return " ".join(baris.strip() for baris in html.splitlines() if baris.strip())


def terapkan_tampilan():
    """Menyuntikkan CSS ke halaman. Panggil sekali di awal main()."""
    p = PALET.get(TEMA, PALET["kuning"])
    gelap, utama, aksen = p["gelap"], p["utama"], p["aksen_teks"]
    latar, border = p["latar"], p["border"]
    hero_bg, hero_strip = p["hero_bg"], p["hero_strip"]
    tombol_bg, tombol_teks, tombol_bayangan = p["tombol_bg"], p["tombol_teks"], p["tombol_bayangan"]
    radio_bg = p["radio_bg"]
    strip_css = (f".hero::before {{ content: ''; position: absolute; left: 0; top: 0; right: 0; "
                 f"height: 10px; background: {hero_strip}; }}") if hero_strip else ""

    css = f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

    /* ---------- huruf (span sengaja tidak diubah agar ikon tidak rusak) ---------- */
    .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button,
    .stApp th, .stApp td {{
        font-family: 'Poppins', sans-serif;
    }}

    /* ---------- latar & lebar halaman ---------- */
    .stApp {{ background: {latar}; }}
    .block-container {{ max-width: 980px; padding-top: 1.5rem; padding-bottom: 3rem; }}
    footer {{ visibility: hidden; }}
    header[data-testid="stHeader"] {{ background: transparent; }}

    /* ---------- judul bagian ---------- */
    .stApp h2, .stApp h3 {{
        color: {gelap};
        border-left: 6px solid {utama};
        padding-left: 12px;
        margin-top: 1.2rem;
    }}

    /* ---------- banner ---------- */
    .hero {{
        position: relative; overflow: hidden;
        background: {hero_bg};
        border-radius: 20px;
        padding: 2.4rem 2rem 1.6rem 2rem;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.25);
    }}
    {strip_css}
    .hero .hero-judul {{
        color: #FFFFFF; font-size: 2rem; font-weight: 700; line-height: 1.25; margin: 0 0 .5rem 0;
    }}
    .hero .hero-sub {{ color: rgba(255,255,255,.92); font-size: 1rem; margin: 0; }}
    .hero .chip {{
        display: inline-block; background: rgba(255,255,255,.18); color: #FFFFFF;
        border: 1px solid rgba(255,255,255,.35); border-radius: 999px;
        padding: 4px 14px; margin: 0 8px 6px 0; font-size: .82rem;
    }}

    /* ---------- kartu: form, expander, gambar ---------- */
    div[data-testid="stForm"] {{
        background: #FFFFFF; border: 1px solid {border}; border-radius: 16px;
        padding: 1.4rem; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
    }}
    div[data-testid="stExpander"] {{
        background: #FFFFFF; border: 1px solid {border}; border-radius: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }}
    div[data-testid="stImage"] img {{
        background: #FFFFFF; border: 1px solid {border}; border-radius: 14px;
        padding: 6px; transition: box-shadow .2s ease, transform .2s ease;
    }}
    div[data-testid="stImage"] img:hover {{
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.14); transform: translateY(-2px);
    }}

    /* ---------- kartu hasil reaksi (VA, VB, HA) ---------- */
    div[data-testid="stMetric"] {{
        background: #FFFFFF; border: 1px solid {border};
        border-left: 6px solid {utama}; border-radius: 14px;
        padding: 14px 18px; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
    }}
    div[data-testid="stMetricValue"] {{ color: {gelap}; font-weight: 700; }}

    /* ---------- tombol ---------- */
    .stButton > button,
    div[data-testid="stFormSubmitButton"] > button {{
        border-radius: 12px; font-weight: 600; padding: .5rem 1.4rem;
        border: 1.5px solid {utama}; color: {aksen}; background: #FFFFFF;
        transition: all .2s ease;
    }}
    .stButton > button:hover {{ background: {utama}; color: {tombol_teks}; }}
    button[kind="primary"],
    button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primaryFormSubmit"] {{
        background: {tombol_bg} !important;
        color: {tombol_teks} !important; border: none !important;
        box-shadow: 0 6px 16px {tombol_bayangan};
    }}
    button[kind="primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
        transform: translateY(-2px); box-shadow: 0 10px 22px {tombol_bayangan};
    }}

    /* ---------- pilihan model (radio) jadi tombol bulat ---------- */
    div[role="radiogroup"] > label {{
        background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 999px;
        padding: 6px 18px; margin-right: 6px; transition: all .2s ease;
    }}
    div[role="radiogroup"] > label:hover {{ border-color: {utama}; }}
    div[role="radiogroup"] > label:has(input:checked) {{
        background: {radio_bg}; border-color: {utama}; font-weight: 600;
    }}

    /* ---------- kolom isian ---------- */
    .stApp input {{ border-radius: 10px; }}

    /* ---------- tabel gaya batang ---------- */
    .stApp table {{
        width: 100%; border-collapse: separate; border-spacing: 0;
        border: 1px solid {border}; border-radius: 12px; overflow: hidden;
        background: #FFFFFF;
    }}
    .stApp table th {{
        background: {gelap}; color: #FFFFFF; padding: 10px 14px; text-align: left;
    }}
    .stApp table td {{ padding: 8px 14px; border-top: 1px solid {border}; }}
    .stApp table tr:nth-child(even) td {{ background: #F8FAFC; }}

    /* ---------- penutup ---------- */
    .footer-kecil {{
        text-align: center; color: #64748B; font-size: .85rem;
        margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid {border};
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def banner(judul, subjudul, chips=()):
    """Banner judul berwarna di bagian atas halaman (chips = label kecil, opsional)."""
    chip_html = ""
    if chips:
        isi = "".join(f'<span class="chip">{c}</span>' for c in chips)
        chip_html = f'<div style="margin-top:1rem">{isi}</div>'
    html = _rapat(f"""
    <div class="hero">
        <div class="hero-judul">🏗️ {judul}</div>
        <div class="hero-sub">{subjudul}</div>
        {chip_html}
    </div>
    """)
    st.markdown(html, unsafe_allow_html=True)


def footer(teks):
    """Tulisan kecil di bagian paling bawah halaman."""
    st.markdown(f'<div class="footer-kecil">{teks}</div>', unsafe_allow_html=True)
