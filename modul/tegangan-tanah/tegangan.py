"""
tegangan.py - Inti perhitungan tegangan tanah berlapis (tanpa tampilan).
Mengikuti algoritma Bab V laporan. Bisa dijalankan sendiri:  python tegangan.py
Satuan: meter (m), berat isi kN/m3, tegangan kN/m2. Kedalaman z positif ke bawah.

Peta fungsi -> langkah algoritma Bab V (program utama):
  baca_daftar  : langkah 19 (titik tambahan dan Zw skenario)
  validasi     : langkah 2-18 (pemeriksaan semua masukan)
  susun_titik  : langkah 20 dan 23 (tebal total H, daftar titik tinjau)
  kondisi      : langkah 21 (kondisi MAT A/B/C/D)
  turunan      : langkah 22 (hc,eff dan zc)
  hitung_semua : langkah 24 (memanggil Hitung_Tegangan di tiap titik)
  evaluasi     : langkah 25 (evaluasi hasil)
  simulasi     : langkah 26 (skenario muka air tanah)
Langkah 27-29 (tampilkan hasil, simpan CSV, ulangi analisis) ada di app.py.
Subproses Hitung_Tegangan(z) = fungsi hitung_tegangan (langkah 1-12 subproses).
"""
import math
import re

EPS = 1e-9

KONDISI = {
    "A": "Air menggenang di atas permukaan tanah. Seluruh tanah jenuh dan air menambah beban.",
    "B": "Muka air tanah tepat di permukaan. Seluruh tanah jenuh.",
    "C": "Muka air tanah berada di dalam lapisan tanah. Tanah di atasnya tidak jenuh, di bawahnya jenuh.",
    "D": "Muka air tanah berada di dasar atau lebih dalam dari seluruh profil tanah.",
}


def fmt(x, d=2):
    """Format angka gaya Indonesia (koma desimal)."""
    x = 0.0 if abs(x) < 5e-9 else x
    return f"{x:.{d}f}".replace(".", ",")


def _angka(v):
    try:
        return math.isfinite(float(v))
    except (TypeError, ValueError):
        return False


def baca_daftar(teks):
    """Langkah 19: baca daftar angka. '7 10,5; 12' -> ([7.0, 10.5, 12.0], [token yang bukan angka])"""
    ok, salah = [], []
    for t in re.split(r"[;\s]+", teks.strip()):
        if not t:
            continue
        try:
            v = float(t.replace(",", "."))
            (ok if math.isfinite(v) else salah).append(v if math.isfinite(v) else t)
        except ValueError:
            salah.append(t)
    return ok, salah


def validasi(L, gw, q, hc):
    """Langkah 2-18: validasi masukan. L = [(nama, H, gamma, gamma_sat), ...]. Mengembalikan daftar pesan."""
    # Langkah 2-3: jumlah lapisan N harus >= 1
    if not L:
        return ["Isi minimal 1 lapisan tanah pada tabel."]
    err = []
    # Langkah 4-5: berat isi air harus > 0
    if not gw > 0:
        err.append("Berat isi air (γw) harus lebih dari 0.")
    # Langkah 6-7: beban permukaan tidak boleh negatif
    if q < 0:
        err.append("Beban permukaan (q) tidak boleh negatif. Isi 0 bila tidak ada.")
    # Langkah 9-10: tinggi kapiler tidak boleh negatif (Zw, langkah 8, bebas)
    if hc < 0:
        err.append("Tinggi kapiler (hc) tidak boleh negatif. Isi 0 bila diabaikan.")
    # Langkah 11-18: periksa data setiap lapisan satu per satu
    for i, (_, H, g, gs) in enumerate(L, 1):
        k = f"Lapisan {i}: "
        # Langkah 12-13: tebal Hi harus > 0
        if not _angka(H) or H <= 0:
            err.append(k + "tebal H harus berupa angka lebih dari 0.")
        # Langkah 14-15: gamma harus > 0
        if not _angka(g) or g <= 0:
            err.append(k + "berat isi γ harus berupa angka lebih dari 0.")
        # Langkah 16-17: gamma_sat harus > gamma air
        if not _angka(gs) or gs <= gw:
            err.append(k + "γsat harus berupa angka dan lebih besar dari berat isi air (γw).")
        # Langkah 17: gamma tidak boleh melebihi gamma_sat
        if _angka(g) and _angka(gs) and g > gs:
            err.append(k + "γ tidak boleh lebih besar dari γsat.")
    return err


def kondisi(Zw, H):
    """Menentukan kondisi MAT: A (genangan), B (di permukaan), C (di dalam profil), D (di dasar/bawah)."""
    # Langkah 21: bandingkan Zw dengan 0 dan dengan tebal total H
    k = "A" if Zw < 0 else "B" if Zw == 0 else "C" if Zw < H else "D"
    return k, KONDISI[k]


def turunan(Zw, hc):
    """Tinggi genangan hs, kapiler efektif hc_eff, dan batas atas zona jenuh zc."""
    # Langkah 22: hs = tinggi genangan; hc,eff = min(hc, maks(Zw, 0)); zc = Zw - hc,eff
    hs = max(-Zw, 0.0)
    hce = min(hc, max(Zw, 0.0))
    return hs, hce, Zw - hce


def susun_titik(L, Zw, zc, tambahan=()):
    """Titik tinjau: permukaan, batas lapisan, zc, Zw (bila di dalam profil), dasar, dan titik tambahan."""
    # Langkah 20: tebal total H = jumlah Hi
    H = sum(l[1] for l in L)
    # Langkah 23: titik tinjau = permukaan, dasar, dan setiap batas lapisan
    cand, t = [0.0, H], 0.0
    for l in L:
        t += l[1]
        cand.append(t)
    # zc dan Zw ikut jadi titik tinjau bila berada di dalam profil
    cand += [v for v in (zc, Zw) if 0 < v < H]
    # titik tambahan dari pengguna; yang di luar 0..H diabaikan
    cand += [v for v in tambahan if 0 <= v <= H]
    # urutkan dan hapus nilai duplikat
    out = []
    for v in sorted(cand):
        if not out or v - out[-1] > EPS:
            out.append(v)
    return out


def hitung_tegangan(L, gw, q, Zw, hc, z):
    """Subproses Hitung_Tegangan(z): mengembalikan sigma, u, sigma_eff, dan rincian segmen."""
    # Subproses langkah 2: hs, lalu sigma awal = q + gamma_w * hs; top = 0
    hs, _, zc = turunan(Zw, hc)
    sigma, top, segmen = q + gw * hs, 0.0, []
    for i, (nama, H, g, gs) in enumerate(L, 1):
        # Subproses langkah 3: ulangi per lapisan selama i <= N dan top < z
        if top >= z:
            break
        # Subproses langkah 4: batas bawah lapisan (bot) dan batas bawah segmen tinjau (seg_bot)
        bot = top + H
        sb = min(bot, z)
        # Subproses langkah 5: tebal segmen tidak jenuh (Lu) dan jenuh (Ls)
        Lu = max(min(sb, zc) - top, 0.0)      # tebal bagian tidak jenuh
        Ls = (sb - top) - Lu                  # tebal bagian jenuh
        for tebal, gam, kond, a, b in ((Lu, g, "Tidak jenuh", top, top + Lu), (Ls, gs, "Jenuh", top + Lu, sb)):
            if tebal > EPS:
                # Subproses langkah 6: sigma = sigma + gamma x tebal segmen
                sigma += gam * tebal
                segmen.append(dict(lapisan=i, nama=nama, kondisi=kond, dari=a, sampai=b,
                                   tebal=tebal, gamma=gam, dsigma=gam * tebal, sigma=sigma))
        top = bot
    # Subproses langkah 7-10: tekanan air pori menurut posisi z
    if z >= Zw - EPS:
        u = gw * (z - Zw)            # di bawah MAT (positif)
    elif z >= zc - EPS:
        u = -gw * (Zw - z)           # zona kapiler (negatif)
    else:
        u = 0.0                      # di atas zona kapiler (tidak jenuh)
    # Subproses langkah 11-12: sigma' = sigma - u, lalu kembalikan ke program utama
    return dict(z=z, sigma=sigma, u=u, sigma_eff=sigma - u, segmen=segmen)


def zona(z, Zw, hc, zc):
    if z >= Zw - EPS:
        return "Jenuh (tergenang)" if Zw < 0 else "Tepat di MAT" if abs(z - Zw) < EPS else "Di bawah MAT"
    return "Zona kapiler" if hc > 0 and z >= zc - EPS and zc < Zw else "Tidak jenuh"


def hitung_semua(L, gw, q, Zw, hc, titik):
    # Langkah 24: panggil Hitung_Tegangan(z) untuk setiap titik tinjau
    zc = turunan(Zw, hc)[2]
    hasil = []
    for z in titik:
        r = hitung_tegangan(L, gw, q, Zw, hc, z)
        r["zona"] = zona(z, Zw, hc, zc)
        hasil.append(r)
    return hasil


def evaluasi(R, hs, hce):
    """Langkah 25: evaluasi hasil dalam bahasa sederhana. Jenis: ok / bad / info / warn."""
    out = []
    # sigma harus bertambah terhadap kedalaman
    naik = all(R[i]["sigma"] >= R[i - 1]["sigma"] - EPS for i in range(1, len(R)))
    out.append(("ok", "Tegangan total terus bertambah ke bawah. Wajar, karena makin dalam makin banyak tanah di atasnya.")
               if naik else ("bad", "Tegangan total ada yang berkurang ke bawah. Periksa kembali data lapisan."))
    # sigma' harus >= 0
    positif = all(r["sigma_eff"] >= -EPS for r in R)
    out.append(("ok", "Tidak ada tegangan efektif negatif: butiran tanah tetap saling menekan, hasil masuk akal.")
               if positif else ("bad", "Ada tegangan efektif negatif. Butiran tanah akan \"mengambang\"; periksa berat isi dan posisi air."))
    # rasio u/sigma dan sigma'/sigma di dasar profil
    B = R[-1]
    out.append(("info", f"Di dasar tanah, {fmt(B['sigma_eff'] / B['sigma'] * 100, 1)}% beban ditahan butiran tanah "
                        f"(σ′/σ = {fmt(B['sigma_eff'] / B['sigma'], 3)}) dan {fmt(B['u'] / B['sigma'] * 100, 1)}% ditahan air pori "
                        f"(u/σ = {fmt(B['u'] / B['sigma'], 3)})."))
    if hce > 0:
        out.append(("warn", "Zona kapiler membuat tekanan air pori negatif (seperti \"menghisap\" butiran), "
                            "sehingga di zona itu σ′ lebih besar daripada σ."))
    if hs > 0:
        out.append(("warn", f"Genangan setinggi {fmt(hs)} m menambah σ dan u sama besar, sehingga σ′ tidak berubah oleh genangan."))
    return out


def sigma_eff_acuan(L, gw, q, Zw, hc, zref):
    return hitung_tegangan(L, gw, q, Zw, hc, zref)["sigma_eff"]


def simulasi(L, gw, q, Zw, hc, skenario, zref):
    """Langkah 26: bandingkan sigma' pada kedalaman acuan untuk tiap Zw skenario terhadap kondisi awal."""
    awal = sigma_eff_acuan(L, gw, q, Zw, hc, zref)
    baris = []
    for w in [Zw] + list(skenario):
        r = hitung_tegangan(L, gw, q, w, hc, zref)
        d = r["sigma_eff"] - awal
        baris.append(dict(Zw=w, sigma=r["sigma"], u=r["u"], sigma_eff=r["sigma_eff"], delta=d,
                          persen=d / awal * 100 if awal else 0.0))
    return baris


def arti(d):
    if abs(d) < 5e-9:
        return "Tidak berubah"
    return "Tanah lebih terbebani, berisiko turun (terutama lempung)" if d > 0 else "Beban pada butiran tanah berkurang"


if __name__ == "__main__":  # uji cepat dengan contoh soal Bab IV: sigma' dasar harus 156,71
    CONTOH = [("Lempung berpasir", 2, 17, 19), ("Pasir halus", 3, 16.5, 19.5),
              ("Lempung lunak", 4, 16, 17.5), ("Pasir padat", 3, 18.5, 20.5)]
    Zw, hc, q, gw = 3.0, 1.5, 20.0, 9.81
    H = sum(l[1] for l in CONTOH)
    print("Kondisi MAT:", kondisi(Zw, H)[0])
    print(f"{'z':>6}{'sigma':>10}{'u':>9}{'sigma_eff':>11}  zona")
    for r in hitung_semua(CONTOH, gw, q, Zw, hc, susun_titik(CONTOH, Zw, turunan(Zw, hc)[2], [7])):
        print(f"{r['z']:6.2f}{r['sigma']:10.2f}{r['u']:9.2f}{r['sigma_eff']:11.2f}  {r['zona']}")
    for s in simulasi(CONTOH, gw, q, Zw, hc, [5, 9, 12], H)[1:]:
        print(f"Zw={s['Zw']:>4}: sigma'={s['sigma_eff']:.2f}  delta={s['delta']:.2f}")
