"""
app.py - Tampilan web GeoStress (Streamlit).
Jalankan di terminal VS Code:  streamlit run app.py

Berisi langkah 27-29 algoritma Bab V: menampilkan tabel/grafik/evaluasi (langkah 27),
unduh CSV (langkah 28), dan analisis ulang (langkah 29, otomatis setiap isian diubah).
Perhitungan inti ada di tegangan.py.
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from tegangan import (arti, baca_daftar, evaluasi, fmt, hitung_semua, hitung_tegangan, kondisi,
                      sigma_eff_acuan, simulasi, susun_titik, turunan, validasi)

st.set_page_config(page_title="GeoStress - Tegangan Tanah Berlapis", page_icon="🪨", layout="wide")

PRI, WATER, SOIL, OK = "#17506b", "#1f7fb8", "#7a5c3e", "#2d8a5b"
WARNA = ["#d9c3a0", "#e6d6b2", "#bfa782", "#cfb68a", "#b09878", "#dcc9a3"]
KOLOM = ["Jenis tanah", "Tebal H (m)", "γ (kN/m³)", "γsat (kN/m³)"]
CONTOH_L = [("Lempung berpasir", 2, 17, 19), ("Pasir halus", 3, 16.5, 19.5),
            ("Lempung lunak", 4, 16, 17.5), ("Pasir padat", 3, 18.5, 20.5)]
CONTOH = dict(zw=3.0, hc=1.5, q=20.0, gw=9.81, pts="7", sc="5 9 12", ref="")
KOSONG = dict(zw=1.0, hc=0.0, q=0.0, gw=9.81, pts="", sc="", ref="")

st.markdown("""<style>
.hero{background:linear-gradient(120deg,#17506b,#1f7fb8 62%,#3aa6a0);color:#fff;padding:26px 30px;border-radius:16px;margin-bottom:16px}
.hero h1{margin:0;color:#fff;font-size:2.4rem;padding:0} .hero p{margin:.4rem 0 0;color:#e3f2f8;max-width:68ch;font-size:1.05rem}
.step{background:#fff;color:#1d2b34;border:1px solid #d5e2e8;border-left:6px solid #1f7fb8;border-radius:10px;padding:12px 16px;height:100%}
.kartu{background:#fff;color:#1d2b34;border:1px solid #d5e2e8;border-top:6px solid;border-radius:10px;padding:12px 16px}
.kartu b{display:block;font-size:2.1rem;font-family:Georgia,serif}.kartu small{color:#5d6f7a}
.ban{background:#eef7fc;color:#1d2b34;border-left:6px solid #1f7fb8;border-radius:0 10px 10px 0;padding:12px 16px;margin:6px 0 14px}
</style>""", unsafe_allow_html=True)


def muat(nilai, lapisan):
    """Mengisi ulang seluruh masukan (dipakai tombol contoh / kosongkan)."""
    st.session_state.update(nilai)
    st.session_state.base = pd.DataFrame(lapisan, columns=KOLOM)
    st.session_state.ver = st.session_state.get("ver", 0) + 1


if "ver" not in st.session_state:
    muat(CONTOH, CONTOH_L)


def kartu(judul, nilai, ket, warna):
    return f"<div class='kartu' style='border-top-color:{warna}'><small>{judul}</small><b>{nilai}</b><small>{ket}</small></div>"


def tabel_hasil(R):
    return pd.DataFrame({"z (m)": [fmt(r["z"]) for r in R], "σ (kN/m²)": [fmt(r["sigma"]) for r in R],
                         "u (kN/m²)": [fmt(r["u"]) for r in R], "σ′ (kN/m²)": [fmt(r["sigma_eff"]) for r in R],
                         "Posisi titik": [r["zona"] for r in R]})


# ---------- Gambar ----------
def profil_fig(L, Zw, hc, q):
    H = sum(l[1] for l in L)
    hs, hce, zc = turunan(Zw, hc)
    f = go.Figure()
    top = 0.0
    for i, (nm, h, g, gs) in enumerate(L):
        f.add_shape(type="rect", x0=0, x1=1, y0=top, y1=top + h, fillcolor=WARNA[i % 6], line=dict(color=SOIL, width=1))
        f.add_annotation(x=.5, y=top + h / 2, showarrow=False, font=dict(size=11, color="#3b2d1d"),
                         text=f"<b>{nm}</b><br>H = {fmt(h, 1)} m | γ = {fmt(g, 1)} / {fmt(gs, 1)}")
        top += h
    if max(Zw, 0) < H:
        f.add_shape(type="rect", x0=0, x1=1, y0=max(Zw, 0), y1=H, fillcolor="rgba(31,127,184,.28)", line_width=0)
    if hce > 0:
        f.add_shape(type="rect", x0=0, x1=1, y0=zc, y1=Zw, fillcolor="rgba(31,127,184,.2)", line=dict(color=WATER, dash="dot", width=1))
        f.add_annotation(x=1.04, y=zc + hce / 2, text="zona kapiler", showarrow=False, xanchor="left", font=dict(color=WATER))
    if hs > 0:
        f.add_shape(type="rect", x0=0, x1=1, y0=-hs, y1=0, fillcolor="rgba(120,190,230,.65)", line_width=0)
        f.add_annotation(x=.5, y=-hs / 2, text="air tergenang", showarrow=False)
    f.add_shape(type="line", x0=-.08, x1=1.04, y0=Zw, y1=Zw, line=dict(color=WATER, width=3, dash="dash"))
    f.add_annotation(x=1.04, y=Zw, text=f"<b>MAT</b> {fmt(Zw, 1)} m", showarrow=False, xanchor="left", yanchor="bottom", font=dict(color=WATER))
    if q > 0:
        f.add_shape(type="line", x0=0, x1=1, y0=-hs, y1=-hs, line=dict(color="#44525b", width=5))
        f.add_annotation(x=.5, y=-hs - .35, text=f"▼ beban q = {fmt(q)} kN/m² ▼", showarrow=False)
    f.update_layout(height=470, margin=dict(l=50, r=10, t=10, b=10), plot_bgcolor="white",
                    xaxis=dict(visible=False, range=[-.1, 1.45]),
                    yaxis=dict(title="Kedalaman z (m)", range=[max(H, Zw) + .3, -hs - .9]))
    return f


def tegangan_fig(R, Zw, H):
    f = go.Figure()
    for key, nama, warna in (("sigma", "σ total", SOIL), ("u", "u air pori", WATER), ("sigma_eff", "σ′ efektif", OK)):
        f.add_trace(go.Scatter(x=[r[key] for r in R], y=[r["z"] for r in R], mode="lines+markers", name=nama,
                               line=dict(color=warna, width=3), hovertemplate="%{x:.2f} kN/m²"))
    if 0 < Zw < H:
        f.add_hline(y=Zw, line_dash="dash", line_color=WATER, annotation_text="MAT")
    f.add_vline(x=0, line_color="#44525b", line_width=1)
    f.update_layout(height=470, hovermode="y unified", margin=dict(l=10, r=10, t=30, b=10), legend=dict(orientation="h", y=1.1),
                    yaxis=dict(autorange="reversed", title="Kedalaman z (m)"), xaxis=dict(title="Tegangan (kN/m²)"))
    return f


def sensitivitas_fig(L, gw, q, Zw, hc, zref, H, skenario):
    n = int(round((H + 4) / .25))
    xs = [-2 + .25 * i for i in range(n + 1)]
    f = go.Figure(go.Scatter(x=xs, y=[sigma_eff_acuan(L, gw, q, x, hc, zref) for x in xs], mode="lines",
                             line=dict(color=OK, width=3), name="σ′ untuk setiap Zw", hovertemplate="Zw = %{x:.2f} m → σ′ = %{y:.2f}"))
    f.add_trace(go.Scatter(x=[Zw], y=[sigma_eff_acuan(L, gw, q, Zw, hc, zref)], mode="markers", name="Kondisi awal",
                           marker=dict(size=14, color="#c0392b", symbol="star")))
    if skenario:
        f.add_trace(go.Scatter(x=skenario, y=[sigma_eff_acuan(L, gw, q, w, hc, zref) for w in skenario], mode="markers",
                               name="Skenario", marker=dict(size=11, color=WATER, symbol="diamond")))
    f.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=1.12),
                    xaxis=dict(title="Kedalaman muka air tanah Zw (m)"), yaxis=dict(title=f"σ′ pada z = {fmt(zref)} m (kN/m²)"))
    return f


# ---------- Tampilan ----------
st.markdown("""<div class="hero"><h1>🪨 GeoStress</h1>
<p>Hitung tekanan di dalam tanah berlapis: berapa beban yang ditahan butiran tanah dan berapa yang ditahan air.
Isi datanya, hasil muncul otomatis. Lalu geser muka air tanah untuk melihat dampaknya pada tanah.</p></div>""", unsafe_allow_html=True)

c = st.columns(3)
for col, (j, t) in zip(c, [("1 · Isi data lapisan tanah", "Tulis dari lapisan paling atas ke bawah: tebal dan berat isinya."),
                           ("2 · Isi kondisi air dan beban", "Kedalaman muka air tanah, kenaikan kapiler, dan beban di permukaan."),
                           ("3 · Baca hasil", "Hasil langsung tampil di bawah. Buka tab <b>Simulasi MAT</b> untuk menggeser air tanah.")]):
    col.markdown(f"<div class='step'><b>{j}</b><br>{t}</div>", unsafe_allow_html=True)
st.caption("Satuan: panjang dalam meter (m), berat isi dalam kN/m³, tegangan dalam kN/m². Belum punya data? Coba tombol contoh.")
b1, b2, _ = st.columns([1, 1, 3])
b1.button("📘 Muat contoh dari laporan", on_click=muat, args=(CONTOH, CONTOH_L))
b2.button("🧹 Kosongkan", on_click=muat, args=(KOSONG, [("", None, None, None)] * 1))

st.subheader("1 · Data lapisan tanah")
st.caption("Klik sel untuk mengisi, klik baris kosong di bawah tabel untuk menambah lapisan, pilih baris lalu tekan Delete untuk menghapus. "
           "γ = berat isi tanah di atas air (tidak jenuh). γsat = berat isi saat seluruh pori terisi air (nilainya ≥ γ dan > γw). "
           "Nilai umum 14-22 kN/m³ dari uji laboratorium.")
df = st.data_editor(st.session_state.base, key=f"ed{st.session_state.ver}", num_rows="dynamic", hide_index=True,
                    column_config={KOLOM[0]: st.column_config.TextColumn(help="Nama bebas, boleh dikosongkan"),
                                   KOLOM[1]: st.column_config.NumberColumn(min_value=0.0, format="%.2f", help="Tebal lapisan (m), harus > 0"),
                                   KOLOM[2]: st.column_config.NumberColumn(min_value=0.0, format="%.2f", help="Berat isi di atas muka air (kN/m³)"),
                                   KOLOM[3]: st.column_config.NumberColumn(min_value=0.0, format="%.2f", help="Berat isi jenuh (kN/m³)")})

st.subheader("2 · Kondisi air dan beban")
a, b, cc, d = st.columns(4)
Zw = a.number_input("Kedalaman muka air tanah Zw (m)", key="zw", step=0.5, format="%.2f",
                    help="Jarak dari permukaan tanah ke air tanah. 3 = air 3 m di bawah tanah. Isi negatif (mis. -1) bila air menggenang di atas tanah.")
hc = b.number_input("Kenaikan kapiler hc (m)", key="hc", min_value=0.0, step=0.5, format="%.2f",
                    help="Tinggi air yang merambat naik di atas muka air tanah. Isi 0 bila diabaikan. Lempung biasanya lebih tinggi dari pasir.")
q = cc.number_input("Beban permukaan q (kN/m²)", key="q", min_value=0.0, step=5.0, format="%.2f",
                    help="Beban merata di atas tanah, misalnya timbunan atau pondasi. Isi 0 bila tidak ada.")
gw = d.number_input("Berat isi air γw (kN/m³)", key="gw", min_value=0.0, step=0.01, format="%.2f",
                    help="Biarkan 9,81 untuk air tawar pada kondisi normal.")

with st.expander("3 · Pilihan tambahan (boleh dilewati)"):
    e1, e2, e3 = st.columns(3)
    pts_txt = e1.text_input("Titik tinjau tambahan z (m)", key="pts", placeholder="mis. 7 10,5",
                            help="Kedalaman lain yang ingin dihitung. Pisahkan dengan spasi atau titik-koma. Titik di luar tebal tanah diabaikan.")
    sc_txt = e2.text_input("Skenario Zw (m)", key="sc", placeholder="mis. 5 9 12",
                           help="Daftar posisi muka air tanah baru untuk dibandingkan dengan kondisi awal.")
    ref_txt = e3.text_input("Kedalaman acuan skenario (m)", key="ref", placeholder="kosong = dasar tanah",
                            help="Kedalaman tempat perbandingan dilakukan.")

# ---------- Validasi ----------
sub = df.dropna(subset=KOLOM[1:], how="all")
L = [((str(r[KOLOM[0]]).strip() if pd.notna(r[KOLOM[0]]) and str(r[KOLOM[0]]).strip() else f"Lapisan {i}"),
      r[KOLOM[1]], r[KOLOM[2]], r[KOLOM[3]]) for i, (_, r) in enumerate(sub.iterrows(), 1)]
err = validasi(L, gw, q, hc)
tambahan, salah1 = baca_daftar(pts_txt)
skenario, salah2 = baca_daftar(sc_txt)
H = float(sum(l[1] for l in L)) if not err else 0.0
if not err:
    ref, salah3 = (baca_daftar(ref_txt) if ref_txt.strip() else ([H], []))
    if salah3 or len(ref) != 1 or not 0 <= ref[0] <= H:
        err.append(f"Kedalaman acuan harus satu angka antara 0 dan {fmt(H)} m (tebal total tanah).")
if err:
    st.error("**Data belum bisa dihitung. Perbaiki hal berikut:**\n\n" + "\n".join(f"- {m}" for m in err))
    st.stop()
if salah1 or salah2:
    st.warning("Ada isian yang bukan angka dan diabaikan: " + ", ".join(salah1 + salah2))
zref = ref[0]

# ---------- Perhitungan ----------
hs, hce, zc = turunan(Zw, hc)
kode, ket = kondisi(Zw, H)
R = hitung_semua(L, gw, q, Zw, hc, susun_titik(L, Zw, zc, tambahan))
B = R[-1]

st.divider()
t1, t2, t3, t4 = st.tabs(["📊 Hasil", "🧮 Langkah hitung", "🌊 Simulasi MAT", "📚 Belajar"])

with t1:
    st.markdown(f"<div class='ban'><b>Kondisi {kode}.</b> {ket}<br><small>Tebal total H = {fmt(H)} m | kapiler efektif = {fmt(hce)} m | "
                f"batas atas zona jenuh zc = {fmt(zc)} m</small></div>", unsafe_allow_html=True)
    k = st.columns(3)
    for col, (j, v, kt, w) in zip(k, [("Tegangan total σ", B["sigma"], "Beban total di dasar tanah", SOIL),
                                      ("Tekanan air pori u", B["u"], "Bagian yang ditahan air", WATER),
                                      ("Tegangan efektif σ′", B["sigma_eff"], "Bagian yang ditahan butiran tanah", OK)]):
        col.markdown(kartu(f"{j} pada z = {fmt(H)} m", fmt(v), f"kN/m² · {kt}", w), unsafe_allow_html=True)
    st.markdown("#### Evaluasi dengan bahasa sederhana")
    for jenis, teks in evaluasi(R, hs, hce):
        {"ok": st.success, "bad": st.error, "warn": st.warning, "info": st.info}[jenis](teks)
    g1, g2 = st.columns(2)
    g1.markdown("#### Potongan tanah")
    g1.plotly_chart(profil_fig(L, Zw, hc, q), theme=None, key="pf")
    g1.caption("Garis putus-putus biru = muka air tanah. Area bergaris/biru muda = zona kapiler dan tanah jenuh air.")
    g2.markdown("#### Grafik tegangan")
    g2.plotly_chart(tegangan_fig(R, Zw, H), theme=None, key="tf")
    g2.caption("Arahkan kursor ke grafik untuk melihat nilai σ, u, dan σ′ di tiap kedalaman.")
    st.markdown("#### Tabel hasil per titik tinjau")
    st.dataframe(tabel_hasil(R), hide_index=True)
    csv = pd.DataFrame({"z_m": [r["z"] for r in R], "sigma_kNm2": [r["sigma"] for r in R], "u_kNm2": [r["u"] for r in R],
                        "sigma_efektif_kNm2": [r["sigma_eff"] for r in R], "posisi": [r["zona"] for r in R]}).round(4)
    st.download_button("⬇️ Unduh tabel (CSV)", csv.to_csv(index=False).encode("utf-8"), "hasil_tegangan_tanah.csv", "text/csv")

with t2:
    st.markdown("Pilih satu kedalaman untuk melihat **cara angkanya didapat**, langkah demi langkah.")
    zp = st.selectbox("Kedalaman yang ditinjau", [r["z"] for r in R], index=len(R) - 1, format_func=lambda v: f"z = {fmt(v)} m")
    r = hitung_tegangan(L, gw, q, Zw, hc, zp)
    st.markdown(f"**① Tegangan total σ.** Mulai dari beban permukaan: σ awal = q + γw·hs = {fmt(q)} + {fmt(gw)} × {fmt(hs)} = **{fmt(q + gw * hs)}** kN/m². "
                "Lalu tambahkan berat tiap potongan tanah (Δσ = γ × tebal):")
    if r["segmen"]:
        st.dataframe(pd.DataFrame([{"Lapisan": s["lapisan"], "Kedalaman (m)": f"{fmt(s['dari'])} - {fmt(s['sampai'])}", "Tebal (m)": fmt(s["tebal"]),
                                    "Kondisi": s["kondisi"], "γ dipakai (kN/m³)": fmt(s["gamma"]), "Δσ (kN/m²)": fmt(s["dsigma"]),
                                    "σ kumulatif (kN/m²)": fmt(s["sigma"])} for s in r["segmen"]]), hide_index=True)
    else:
        st.caption("Titik ini di permukaan, belum ada tanah di atasnya.")
    if zp >= Zw - 1e-9:
        rumus = f"di bawah MAT: u = γw·(z − Zw) = {fmt(gw)} × ({fmt(zp)} − {fmt(Zw)})"
    elif zp >= zc - 1e-9:
        rumus = f"di zona kapiler (air menghisap): u = −γw·(Zw − z) = −{fmt(gw)} × ({fmt(Zw)} − {fmt(zp)})"
    else:
        rumus = "di atas zona kapiler tanah tidak jenuh, jadi u = 0"
    st.markdown(f"**② Tekanan air pori u.** Titik ini {rumus} = **{fmt(r['u'])}** kN/m².")
    st.markdown(f"**③ Tegangan efektif σ′.** σ′ = σ − u = {fmt(r['sigma'])} − ({fmt(r['u'])}) = **{fmt(r['sigma_eff'])}** kN/m².")

with t3:
    st.markdown("Geser slider untuk **menaikkan atau menurunkan muka air tanah**. Gambar dan angka berubah langsung. "
                f"Perbandingan dihitung pada kedalaman z = {fmt(zref)} m.")
    zs = st.slider("Muka air tanah Zw (m)", -3.0, H + 3.0, float(min(max(Zw, -3.0), H + 3.0)), 0.1)
    s1, s2 = st.columns([1, 1])
    rs = hitung_tegangan(L, gw, q, zs, hc, zref)
    d0 = rs["sigma_eff"] - sigma_eff_acuan(L, gw, q, Zw, hc, zref)
    s1.plotly_chart(profil_fig(L, zs, hc, q), theme=None, key="ps")
    s2.markdown(kartu("σ′ pada Zw yang dipilih", fmt(rs["sigma_eff"]), f"kN/m² · σ = {fmt(rs['sigma'])}, u = {fmt(rs['u'])}", OK), unsafe_allow_html=True)
    s2.markdown(kartu("Selisih terhadap kondisi awal", ("+" if d0 > 0 else "") + fmt(d0), f"kN/m² · {arti(d0)}", "#c98a1b"), unsafe_allow_html=True)
    s2.info("Makin dalam muka air tanah (air turun), σ′ makin besar. Pada lempung lunak ini dapat memicu penurunan tanah (konsolidasi).")
    st.markdown("#### Kurva pengaruh muka air tanah")
    st.plotly_chart(sensitivitas_fig(L, gw, q, Zw, hc, zref, H, skenario), theme=None, key="sf")
    if skenario:
        st.markdown("#### Tabel skenario")
        st.dataframe(pd.DataFrame([{"Zw (m)": fmt(s["Zw"]) + (" (awal)" if i == 0 else ""), "σ": fmt(s["sigma"]), "u": fmt(s["u"]),
                                    "σ′": fmt(s["sigma_eff"]), "Δσ′": "-" if i == 0 else fmt(s["delta"]),
                                    "Perubahan (%)": "-" if i == 0 else fmt(s["persen"], 1), "Artinya": "Kondisi awal" if i == 0 else arti(s["delta"])}
                                   for i, s in enumerate(simulasi(L, gw, q, Zw, hc, skenario, zref))]), hide_index=True)
    else:
        st.caption("Isi 'Skenario Zw' pada langkah 3 untuk menampilkan tabel perbandingan.")

with t4:
    st.markdown("""**Tegangan total (σ)** adalah seluruh beban di atas titik yang ditinjau: berat tanah, berat air, dan beban permukaan.\n
**Tekanan air pori (u)** adalah tekanan air di ruang antar butiran. Positif di bawah muka air tanah, nol di tanah kering, dan **negatif** di zona kapiler.\n
**Tegangan efektif (σ′ = σ − u)** adalah bagian beban yang benar-benar ditahan butiran tanah. Inilah yang menentukan kekuatan, penurunan, dan kestabilan tanah (prinsip Terzaghi, 1925).""")
    st.markdown("#### Empat kondisi muka air tanah")
    st.dataframe(pd.DataFrame([("A", "Zw < 0", "Air menggenang di atas tanah"), ("B", "Zw = 0", "Air tepat di permukaan tanah"),
                               ("C", "0 < Zw < H", "Air di dalam lapisan tanah"), ("D", "Zw ≥ H", "Air di dasar atau di bawah profil")],
                              columns=["Kondisi", "Syarat", "Artinya"]), hide_index=True)
    st.caption("Alat bantu perhitungan awal, bukan pengganti analisis geoteknik lengkap. Dasar: prinsip tegangan efektif Terzaghi (1925).")
