"""Aplikasi Streamlit: perhitungan gaya batang struktur rangka batang (SRB).

Alur mengikuti Program Utama pada dokumen ALPRO:
  langkah 3  : judul, penjelasan, dan konvensi tanda
  langkah 4-5: tampil pilihan model dan minta pilihan
  langkah 6  : periksa pilihan dengan if / else (fungsi pilih_model)
  Subprogram : input -> validasi -> hitung -> tampil hasil

Jalankan:  python -m streamlit run app.py
"""
import streamlit as st

import calc
from gambar import gambar_svg
from konfigurasi import CONTOH, GAMBAR_MENU, GAMBAR_MODEL, KONVENSI, MODEL, kunci_isian
from validasi import fmt, hitung_model, proses_input

st.set_page_config(page_title="Gaya Batang SRB", page_icon="🏗️", layout="centered")


def _svg_contoh(model):
    """Gambar model dari data contoh (pengganti gambar assets yang tidak tersedia)."""
    info = MODEL[model]
    isian = {k: CONTOH[model].get(k, "") for k in kunci_isian(model)}
    dim, Pv, Ph, galat = proses_input(info["dimensi"], info["node"], isian)
    if galat:
        return None
    hasil = hitung_model(model, dim, Pv, Ph)
    geo = calc.geometri(model, dim)
    return gambar_svg(geo, hasil["batang"], dict(zip(info["node"], Pv)), dict(zip(info["node"], Ph)))


def _tampil_gambar(wadah, path, model, caption=None):
    import os
    if os.path.exists(path):
        wadah.image(path, caption=caption)
        return
    svg = _svg_contoh(model)
    if svg:
        wadah.image(svg, caption=caption)
    elif caption:
        wadah.markdown(f"**{caption}**")


def pilih_model(pilih_srb):
    """Program Utama langkah 6: periksa pilihan dengan if / else bersarang.

    Mengembalikan nomor model yang dijalankan, atau None bila pilihan tidak valid.
    """
    if pilih_srb == 1:
        return 1          # jalankan Subprogram1_SRB
    else:
        if pilih_srb == 2:
            return 2      # jalankan Subprogram2_SRB
        else:
           return 3  # jalankan Subprogram3_SRB
           


def _isi_contoh(model):
    """Isi semua kolom dengan contoh (dipanggil sebagai callback tombol)."""
    for kunci in kunci_isian(model):
        st.session_state[f"m{model}_{kunci}"] = CONTOH[model].get(kunci, "")


def _kosongkan(model):
    for kunci in kunci_isian(model):
        st.session_state[f"m{model}_{kunci}"] = ""


def tampil_hasil(model, info, dim, Pv, Ph):
    """Hitung lalu tampilkan gambar, reaksi perletakan, dan gaya batang."""
    nodes = info["node"]
    hasil = hitung_model(model, dim, Pv, Ph)

    st.subheader("Hasil perhitungan")
    geo = calc.geometri(model, dim)
    svg = gambar_svg(geo, hasil["batang"], dict(zip(nodes, Pv)), dict(zip(nodes, Ph)))
    st.image(svg)
    st.markdown("#### :blue[■ Tarik]   :red[■ Tekan]   :gray[■ Tidak ada gaya]   :orange[■ Beban]")

    st.markdown("**Reaksi perletakan**")
    kolom = st.columns(len(hasil["reaksi"]))
    for k, (nama, nilai) in zip(kolom, hasil["reaksi"].items()):
        k.metric(nama, f"{fmt(nilai)} kN")

    st.markdown("**Gaya batang**")
    warna = {"Tarik": ":blue[**Tarik**]", "Tekan": ":red[**Tekan**]",
             "Tidak ada gaya": ":gray[**Tidak ada gaya**]"}
    baris = ["| Batang | Gaya (kN) | Kondisi |", "|:--|--:|:--|"]
    for b in hasil["batang"]:
        baris.append(f"| {b['nama']} | {fmt(b['nilai'])} | {warna[b['status']]} |")
    st.markdown("\n".join(baris))
    st.success("Perhitungan selesai. Ubah beban/tinggi rangka/panjang bentang lalu tekan Hitung untuk menghitung ulang, "
               "atau pilih model lain di atas.")


def halaman_model(model):
    """Subprogram: tampil model, minta input, validasi, hitung, tampil hasil."""
    info = MODEL[model]
    nodes = info["node"]

    st.header(f"Model {model}: {info['nama']}")
    _tampil_gambar(st, GAMBAR_MODEL[model], model)

    st.button("Isi contoh", on_click=_isi_contoh, args=(model,), key=f"contoh_{model}")
    st.button("Kosongkan isian", on_click=_kosongkan, args=(model,), key=f"kosong_{model}")

    with st.form(f"form_{model}"):
        st.markdown("**Dimensi struktur (m)**")
        kolom = st.columns(len(info["dimensi"]))
        for k, (kode, ket) in zip(kolom, info["dimensi"]):
            k.text_input(kode, key=f"m{model}_dim_{kode}", help=ket)

        st.markdown("**Beban pada titik simpul (kN)**")
        st.caption("Masukkan 0 (atau kosongkan) jika tidak ada beban. Gunakan tanda (−) untuk arah "
                   "yang berlawanan dengan arah positif: Pv positif ke bawah, Ph positif ke kiri.")
        judul = st.columns([1, 2, 2])
        judul[0].markdown("**Titik**")
        judul[1].markdown("**Pv (kN) ↓**")
        judul[2].markdown("**Ph (kN) ←**")
        for n in nodes:
            kol = st.columns([1, 2, 2])
            kol[0].markdown(f"**{n}**")
            kol[1].text_input(f"Pv{n.lower()}", key=f"m{model}_pv_{n}", placeholder="0",
                              label_visibility="collapsed")
            kol[2].text_input(f"Ph{n.lower()}", key=f"m{model}_ph_{n}", placeholder="0",
                              label_visibility="collapsed")
        kirim = st.form_submit_button("Hitung", type="primary")

    if kirim:
        isian = {kunci: st.session_state.get(f"m{model}_{kunci}", "") for kunci in kunci_isian(model)}
        dim, Pv, Ph, galat = proses_input(info["dimensi"], nodes, isian)
        if galat:
            for pesan in galat:
                st.error(pesan)
        else:
            tampil_hasil(model, info, dim, Pv, Ph)


def main():
    # Langkah 3: judul, penjelasan singkat, konvensi tanda
    st.title("Perhitungan Gaya Batang pada Struktur Rangka Batang")
    st.write("Program ini menghitung reaksi perletakan dan gaya batang dari beban yang bekerja "
             "pada titik simpul. Pilih salah satu dari tiga model struktur.")
    with st.expander("Konvensi tanda"):
        for k in KONVENSI:
            st.markdown(f"- {k}")

    # Langkah 4-5: tampilkan pilihan model dan minta pilihan
    st.subheader("Pilihan model struktur")
    kolom = st.columns(3)
    for k, no in zip(kolom, (1, 2, 3)):
        _tampil_gambar(k, GAMBAR_MENU[no], no, caption=f"{no}. {MODEL[no]['nama']}")
    pilih_srb = st.radio("Pilih model struktur", [1, 2, 3], horizontal=True,
                         format_func=lambda n: f"{n}. {MODEL[n]['nama']}", key="pilih_srb")    # Langkah 6: periksa pilihan dengan if / else
    model = pilih_model(pilih_srb)
    if model is None:
        st.error("Pilihan tidak valid. Pilih model 1, 2, atau 3.")
    else:
        st.divider()
        halaman_model(model)


main()
