"""Membaca dan memeriksa isian pengguna (tanpa Streamlit, supaya mudah diuji)."""
import math

import calc


def baca_angka(teks: str) -> float:
    """Ubah teks menjadi bilangan Real (koma atau titik desimal). ValueError jika tidak valid."""
    nilai = float(str(teks).strip().replace(",", "."))
    if not math.isfinite(nilai):
        raise ValueError("bukan bilangan hingga")
    return nilai


def fmt(v: float) -> str:
    """Format tampilan 3 desimal (koma), tanpa '-0,000'."""
    if abs(v) < calc.EPS:
        v = 0.0
    return f"{v:.3f}".replace(".", ",")


def proses_input(dimensi, nodes, isian: dict):
    """Baca dan validasi isian.

    dimensi: daftar (nama, keterangan); nodes: daftar titik simpul;
    isian: dict kunci -> teks (dim_<nama>, pv_<titik>, ph_<titik>).
    Mengembalikan (dim, Pv, Ph, galat). Isian valid hanya jika galat kosong.
    Aturan: semua dimensi harus > 0; beban kosong dianggap 0.
    """
    dim, galat = {}, []
    for kode, _ in dimensi:
        teks = isian.get(f"dim_{kode}", "")
        try:
            dim[kode] = baca_angka(teks)
            if dim[kode] <= 0:
                galat.append(f"{kode} harus lebih besar dari 0.")
        except ValueError:
            galat.append(f"{kode} wajib diisi dengan angka.")

    Pv, Ph = [], []
    for n in nodes:
        for jenis, daftar in (("pv", Pv), ("ph", Ph)):
            teks = str(isian.get(f"{jenis}_{n}", "")).strip()
            if teks == "":
                daftar.append(0.0)          # kosong = tidak ada beban
                continue
            try:
                daftar.append(baca_angka(teks))
            except ValueError:
                daftar.append(0.0)
                galat.append(f"{jenis.capitalize()}{n.lower()} harus berupa angka.")
    return dim, Pv, Ph, galat


def hitung_model(model: int, dim: dict, Pv: list, Ph: list) -> dict:
    """Jalankan subprogram yang sesuai dengan model."""
    if model == 1:
        return calc.subprogram1_srb(dim["L"], dim["H"], Pv, Ph)
    elif model == 2:
        return calc.subprogram2_srb(dim["L"], dim["H1"], dim["H2"], Pv, Ph)
    else:
        return calc.subprogram3_srb(dim["L1"], dim["L2"], dim["H1"], dim["H2"], Pv, Ph)
