"""Perhitungan gaya batang struktur rangka batang (SRB).

Modul ini murni perhitungan (tanpa Flask/HTML) dan mengikuti dokumen ALPRO:
nama variabel, urutan langkah, dan rumus sama dengan dokumen. Nomor langkah
pada komentar merujuk ke nomor langkah di tiap Subprogram pada dokumen.

Konvensi tanda (Program Utama langkah 3):
  - Beban vertikal  Pv positif ke bawah.
  - Beban horizontal Ph positif ke kiri.
  - Reaksi vertikal VA, VB positif ke atas.
  - Reaksi horizontal HA, HB positif ke kanan.
  - Gaya batang positif = Tarik, negatif = Tekan.
Satuan: gaya dalam kN, panjang dalam m (bebas, asal konsisten).
"""
from math import sqrt

EPS = 1e-6  # toleransi untuk membandingkan bilangan Real dengan nol


def status_batang(S: float) -> str:
    """Kondisi batang: Tarik / Tekan / Tidak ada gaya (dengan toleransi EPS)."""
    if S > EPS:
        return "Tarik"
    elif S < -EPS:
        return "Tekan"
    else:
        return "Tidak ada gaya"


def _susun_hasil(reaksi: dict, sudut: dict, S: list) -> dict:
    """Susun keluaran: reaksi, sudut, dan daftar gaya batang beserta kondisinya."""
    batang = []
    for i, nilai in enumerate(S, start=1):
        batang.append({"nama": f"S{i}", "nilai": nilai, "status": status_batang(nilai)})
    return {"reaksi": reaksi, "sudut": sudut, "batang": batang}


# ---------------------------------------------------------------------------
# Subprogram1_SRB : Warren Truss
# ---------------------------------------------------------------------------
NODE_1 = ["A", "B", "C", "D", "E", "F", "G", "H"]


def subprogram1_srb(L, H, Pv, Ph):
    """Warren Truss. Pv, Ph: daftar beban di titik A, B, C, D, E, F, G, H."""
    Pva, Pvb, Pvc, Pvd, Pve, Pvf, Pvg, Pvh = Pv
    Pha, Phb, Phc, Phd, Phe, Phf, Phg, Phh = Ph

    # Langkah 8: VA (momen terhadap B)
    VA = ((Pva * 2 * L) + (Pvb * 0) + (Pvc * 1.5 * L) + (Pvd * L) + (Pve * 0.5 * L)
          + (Pvf * 1.5 * L) + (Phf * H) + (Pvg * L) + (Phg * H) + (Pvh * 0.5 * L)
          + (Phh * H)) / (2 * L)
    # Langkah 9: VB
    VB = Pva + Pvb + Pvc + Pvd + Pve + Pvf + Pvg + Pvh - VA
    # Langkah 10: HA
    HA = Pha + Phb + Phc + Phd + Phe + Phf + Phg + Phh
    # Langkah 11: sudut
    Xa = H / sqrt(H ** 2 + (0.5 * L) ** 2)        # sin alfa
    Ya = 0.5 * L / sqrt(H ** 2 + (0.5 * L) ** 2)  # cos alfa

    S5 = (Pva - VA) / Xa                           # langkah 12
    S1 = Pha - HA - S5 * Ya                        # langkah 13
    S2 = S1 + Phc                                  # langkah 14
    S6 = Pvc                                       # langkah 15
    S7 = (-S5 * Xa - S6 - Pvf) / Xa                # langkah 16
    S12 = S5 * Ya - S7 * Ya + Phf                  # langkah 17
    S8 = -Pvg                                      # langkah 18
    S13 = S12 + Phg                                # langkah 19
    S11 = (Pvb - VB) / Xa                          # langkah 20
    S4 = -S11 * Ya - Phb                           # langkah 21
    S3 = S4 - Phe                                  # langkah 22
    S10 = Pve                                      # langkah 23
    S9 = (-S11 * Xa - S10 - Pvh) / Xa              # langkah 24

    S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13]
    return _susun_hasil({"VA": VA, "VB": VB, "HA": HA}, {"sin α": Xa, "cos α": Ya}, S)


# ---------------------------------------------------------------------------
# Subprogram2_SRB : Puncak di bagian tengah
# ---------------------------------------------------------------------------
NODE_2 = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]


def subprogram2_srb(L, H1, H2, Pv, Ph):
    """Rangka batang puncak tengah. Pv, Ph: beban di titik A sampai L."""
    Pva, Pvb, Pvc, Pvd, Pve, Pvf, Pvg, Pvh, Pvi, Pvj, Pvk, Pvl = Pv
    Pha, Phb, Phc, Phd, Phe, Phf, Phg, Phh, Phi, Phj, Phk, Phl = Ph

    # Langkah 8: VA (momen terhadap B)
    VA = ((Pva * 6 * L) + (Pvc * 5 * L) + (Pvd * 4 * L) + (Pve * 3 * L) + (Pvf * 2 * L)
          + (Pvg * L) + (Pvh * 5 * L) + (Pvi * 4 * L) + (Pvj * 3 * L) + (Pvk * 2 * L)
          + (Pvl * L) + (Phh * H1) + (Phi * (H1 + H2)) + (Phj * (H1 + 2 * H2))
          + (Phk * (H1 + H2)) + (Phl * H1)) / (6 * L)
    # Langkah 9: VB
    VB = Pva + Pvb + Pvc + Pvd + Pve + Pvf + Pvg + Pvh + Pvi + Pvj + Pvk + Pvl - VA
    # Langkah 10: HA
    HA = Pha + Phb + Phc + Phd + Phe + Phf + Phg + Phh + Phi + Phj + Phk + Phl
    # Langkah 11: sudut
    Xa = H1 / sqrt(H1 ** 2 + L ** 2)
    Ya = L / sqrt(H1 ** 2 + L ** 2)
    Xb = H2 / sqrt(H2 ** 2 + L ** 2)
    Yb = L / sqrt(H2 ** 2 + L ** 2)
    Xt = (H1 + 2 * H2) / sqrt((H1 + 2 * H2) ** 2 + L ** 2)
    Yt = L / sqrt((H1 + 2 * H2) ** 2 + L ** 2)

    S7 = (Pva - VA) / Xa                                            # langkah 12
    S1 = Pha - HA - S7 * Ya                                         # langkah 13
    S2 = S1 + Phc                                                   # langkah 14
    S8 = Pvc                                                        # langkah 15
    S18 = ((2 * L * (Pva - VA)) + (Pvc * L) + (Pvh * L) + (Phh * H1)) / (
        (Xb * L) + (Yb * H1))                                       # langkah 16
    S9 = (Phh + S7 * Ya - S18 * Yb) / Ya                            # langkah 17
    S19 = (S18 * Yb + Phi) / Yb                                     # langkah 18
    S10 = S19 * Xb - S18 * Xb - Pvi                                 # langkah 19
    S11 = (Pvd - S9 * Xa - S10) / Xt                                # langkah 20
    S3 = S2 + Phd + S9 * Ya - S11 * Yt                              # langkah 21
    S12 = Pve                                                       # langkah 22
    S4 = S3 + Phe                                                   # langkah 23
    S17 = (Pvb - VB) / Xa                                           # langkah 24
    S6 = -Phb - S17 * Ya                                            # langkah 25
    S5 = S6 - Phg                                                   # langkah 26
    S16 = Pvg                                                       # langkah 27
    S21 = ((-2 * L * VB) + (2 * L * Pvb) + (Pvg * L) + (Pvl * L) - (Phl * H1)) / (
        (Xb * L) + (Yb * H1))                                       # langkah 28
    S15 = (S17 * Ya - S21 * Yb - Phl) / Ya                          # langkah 29
    S20 = (S21 * Yb - Phk) / Yb                                     # langkah 30
    S14 = S20 * Xb - S21 * Xb - Pvk                                 # langkah 31
    S13 = (Pvf - S14 - S15 * Xa) / Xt                               # langkah 32

    S = [S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16,
         S17, S18, S19, S20, S21]
    sudut = {"sin α": Xa, "cos α": Ya, "sin β": Xb, "cos β": Yb, "sin θ": Xt, "cos θ": Yt}
    return _susun_hasil({"VA": VA, "VB": VB, "HA": HA}, sudut, S)


# ---------------------------------------------------------------------------
# Subprogram3_SRB : Segitiga siku-siku
# ---------------------------------------------------------------------------
NODE_3 = ["A", "B", "C", "D", "E", "F"]


def subprogram3_srb(L1, L2, H1, H2, Pv, Ph):
    """Segitiga siku-siku. Pv, Ph: beban di titik A sampai F."""
    Pva, Pvb, Pvc, Pvd, Pve, Pvf = Pv
    Pha, Phb, Phc, Phd, Phe, Phf = Ph

    # Langkah 8: HB (momen terhadap A)
    HB = ((Phb * (H1 + H2)) + (Phc * H1) + (Phe * H1) - (Pvd * L1) - (Pve * L1)
          - (Pvf * (L1 + L2))) / (H1 + H2)
    # Langkah 9: HA
    HA = Pha + Phb + Phc + Phd + Phe + Phf - HB
    # Langkah 10: VA
    VA = Pva + Pvb + Pvc + Pvd + Pve + Pvf
    # Langkah 11: sudut
    Xa = H1 / sqrt(H1 ** 2 + L1 ** 2)
    Ya = L1 / sqrt(H1 ** 2 + L1 ** 2)
    Xb = H2 / sqrt(H2 ** 2 + L1 ** 2)
    Yb = L1 / sqrt(H2 ** 2 + L1 ** 2)
    Xt = H1 / sqrt(H1 ** 2 + L2 ** 2)
    Yt = L2 / sqrt(H1 ** 2 + L2 ** 2)

    S9 = (Phb - HB) / Yb          # langkah 12
    S8 = -S9 * Xb - Pvb           # langkah 13
    S3 = S8 - Pvc                 # langkah 14
    S7 = Phc                      # langkah 15
    S6 = Pvf / Xt                 # langkah 16
    S2 = -S6 * Yt - Phf           # langkah 17
    S5 = Pvd                      # langkah 18
    S1 = S2 - Phd                 # langkah 19
    S4 = (Pva - VA - S3) / Xa     # langkah 20

    S = [S1, S2, S3, S4, S5, S6, S7, S8, S9]
    sudut = {"sin α": Xa, "cos α": Ya, "sin β": Xb, "cos β": Yb, "sin θ": Xt, "cos θ": Yt}
    return _susun_hasil({"HB": HB, "HA": HA, "VA": VA}, sudut, S)


# ---------------------------------------------------------------------------
# Geometri model (untuk gambar dan pengujian): simpul, batang, tumpuan
# ---------------------------------------------------------------------------
def geometri(model: int, d: dict) -> dict:
    """Koordinat simpul, daftar batang (nama, simpul1, simpul2), dan tumpuan."""
    if model == 1:
        L, H = d["L"], d["H"]
        nodes = {"A": (0, 0), "B": (2 * L, 0), "C": (0.5 * L, 0), "D": (L, 0),
                 "E": (1.5 * L, 0), "F": (0.5 * L, H), "G": (L, H), "H": (1.5 * L, H)}
        pairs = [("A", "C"), ("C", "D"), ("D", "E"), ("E", "B"), ("A", "F"), ("C", "F"),
                 ("F", "D"), ("G", "D"), ("D", "H"), ("E", "H"), ("H", "B"), ("F", "G"),
                 ("G", "H")]
        support = {"A": "sendi", "B": "rol"}
    elif model == 2:
        L, H1, H2 = d["L"], d["H1"], d["H2"]
        nodes = {"A": (0, 0), "C": (L, 0), "D": (2 * L, 0), "E": (3 * L, 0),
                 "F": (4 * L, 0), "G": (5 * L, 0), "B": (6 * L, 0),
                 "H": (L, H1), "I": (2 * L, H1 + H2), "J": (3 * L, H1 + 2 * H2),
                 "K": (4 * L, H1 + H2), "L": (5 * L, H1)}
        pairs = [("A", "C"), ("C", "D"), ("D", "E"), ("E", "F"), ("F", "G"), ("G", "B"),
                 ("A", "H"), ("C", "H"), ("H", "D"), ("I", "D"), ("D", "J"), ("E", "J"),
                 ("F", "J"), ("F", "K"), ("F", "L"), ("G", "L"), ("L", "B"), ("H", "I"),
                 ("I", "J"), ("J", "K"), ("K", "L")]
        support = {"A": "sendi", "B": "rol"}
    else:
        L1, L2, H1, H2 = d["L1"], d["L2"], d["H1"], d["H2"]
        nodes = {"A": (0, 0), "D": (L1, 0), "F": (L1 + L2, 0), "E": (L1, H1),
                 "C": (0, H1), "B": (0, H1 + H2)}
        pairs = [("A", "D"), ("D", "F"), ("A", "C"), ("A", "E"), ("D", "E"), ("E", "F"),
                 ("C", "E"), ("C", "B"), ("B", "E")]
        support = {"A": "sendi", "B": "rol_dinding"}
    members = [(f"S{i}", a, b) for i, (a, b) in enumerate(pairs, start=1)]
    return {"nodes": nodes, "members": members, "support": support}
