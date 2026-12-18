import numpy as np  # Panggil library numpy (alat hitung matematika/array) disingkat 'np'
import pandas as pd  # Panggil library pandas (pengolah tabel) disingkat 'pd'
from scipy.stats import norm, pearson3  # Ambil rumus statistik distribusi Normal dan Pearson III dari scipy.stats

# Tabel Reduced Mean (Yn) dan Reduced Standard Deviation (Sn) Gumbel (sesuai Lampiran)
TABEL_GUMBEL = {  # Buat kamus (dictionary) pasangan {jumlah_data_n: (nilai_Yn, nilai_Sn)}
    8: (0.4843, 0.9043), 9: (0.4902, 0.9288), 10: (0.4952, 0.9496),  # Data tabel Gumbel untuk n = 8, 9, 10
    11: (0.4996, 0.9676), 12: (0.5035, 0.9833), 13: (0.5070, 0.9971),  # Data tabel Gumbel untuk n = 11, 12, 13
    14: (0.5100, 1.0095), 15: (0.5128, 1.0206), 16: (0.5157, 1.0316),  # Data tabel Gumbel untuk n = 14, 15, 16
    17: (0.5181, 1.0411), 18: (0.5202, 1.0493), 19: (0.5220, 1.0565),  # Data tabel Gumbel untuk n = 17, 18, 19
    20: (0.5236, 1.0628), 25: (0.5309, 1.0915), 30: (0.5362, 1.1124),  # Data tabel Gumbel untuk n = 20, 25, 30
    40: (0.5436, 1.1413), 50: (0.5485, 1.1607)  # Data tabel Gumbel untuk n = 40, 50
}  # Tutup kamus TABEL_GUMBEL

def get_yn_sn(n):  # Buat fungsi untuk mencari nilai Yn dan Sn berdasarkan jumlah data 'n'
    if n in TABEL_GUMBEL:  # Jika angka 'n' ada persis di dalam kamus TABEL_GUMBEL
        return TABEL_GUMBEL[n]  # Langsung kembalikan pasangan (Yn, Sn) dari kamus
    keys = sorted(TABEL_GUMBEL.keys())  # Ambil semua angka n di kamus lalu urutkan dari kecil ke besar (sorted)
    if n < keys[0]:  # Jika n lebih kecil dari angka paling awal di tabel (keys[0] = 8)
        return TABEL_GUMBEL[keys[0]]  # Pakai nilai tabel paling kecil (n = 8)
    if n > keys[-1]:  # Jika n lebih besar dari angka paling akhir di tabel (keys[-1] = 50)
        return TABEL_GUMBEL[keys[-1]]  # Pakai nilai tabel paling besar (n = 50)
    yn = float(np.interp(n, keys, [TABEL_GUMBEL[k][0] for k in keys]))  # Interpolasi (cari nilai tengah) untuk Yn (elemen ke-0), ubah ke desimal (float)
    sn = float(np.interp(n, keys, [TABEL_GUMBEL[k][1] for k in keys]))  # Interpolasi (cari nilai tengah) untuk Sn (elemen ke-1), ubah ke desimal (float)
    return yn, sn  # Kembalikan hasil Yn dan Sn

def get_kt_lp3(cs_log, p_exceedance):  # Buat fungsi hitung faktor frekuensi (Kt) untuk Log Pearson III
    q = 1.0 - p_exceedance  # Hitung peluang tidak terlampaui (q = 1 - peluang terlampaui)
    if abs(cs_log) < 1e-6:  # Jika nilai mutlak kemencengan (abs) nyaris 0 (< 0.000001)
        return float(norm.ppf(q))  # Pakai rumus distribusi Normal biasa (norm.ppf) biar tidak error
    return float(pearson3.ppf(q, skew=cs_log))  # Hitung nilai Kt dari tabel Pearson III sesuai nilai kemencengan (skew)

def get_tabel_referensi():  # Buat fungsi untuk menyiapkan 2 tabel referensi (untuk ditampilkan di layar/UI)
    """Menyiapkan dataframe tabel referensi Yn/Sn dan Gauss KT untuk ditampilkan di UI."""  # Catatan fungsi (tidak dijalankan Python)
    df_yn_sn = pd.DataFrame([  # Buat tabel pandas (DataFrame) dari isi kamus TABEL_GUMBEL
        {"n": k, "Yn (Reduced Mean)": v[0], "Sn (Reduced Std Dev)": v[1]}  # Tiap baris berisi kolom n, Yn (v[0]), dan Sn (v[1])
        for k, v in TABEL_GUMBEL.items()  # Perulangan 1 baris untuk mengambil semua isi (kunci k, nilai v) di TABEL_GUMBEL
    ])  # Tutup pembuatan tabel df_yn_sn
    df_gauss = pd.DataFrame([  # Buat tabel pandas berisi daftar nilai KT Gauss untuk tiap kala ulang
        {"Kala Ulang (Tahun)": 2, "Peluang": 0.50, "KT (Gauss)": 0.000},  # Baris kala ulang 2 tahun
        {"Kala Ulang (Tahun)": 5, "Peluang": 0.20, "KT (Gauss)": 0.842},  # Baris kala ulang 5 tahun
        {"Kala Ulang (Tahun)": 10, "Peluang": 0.10, "KT (Gauss)": 1.282},  # Baris kala ulang 10 tahun
        {"Kala Ulang (Tahun)": 25, "Peluang": 0.04, "KT (Gauss)": 1.751},  # Baris kala ulang 25 tahun
        {"Kala Ulang (Tahun)": 50, "Peluang": 0.02, "KT (Gauss)": 2.054},  # Baris kala ulang 50 tahun
        {"Kala Ulang (Tahun)": 100, "Peluang": 0.01, "KT (Gauss)": 2.326},  # Baris kala ulang 100 tahun
    ])  # Tutup pembuatan tabel df_gauss
    return df_yn_sn, df_gauss  # Kembalikan kedua tabel referensi tersebut

def hitung_distribusi(data):  # Fungsi utama untuk menghitung curah hujan rencana (XT) dari 4 metode distribusi
    periode_ulang = [2, 5, 10, 25, 50, 100]  # List berisi daftar kala ulang T (dalam tahun) yang mau dihitung
    hasil = []  # List kosong untuk menampung semua baris hasil perhitungan

    for stasiun, grup in data.groupby("Stasiun"):  # Perulangan: pisahkan tabel berdasarkan nama Stasiun satu per satu (.groupby)
        x = grup["Curah Hujan (mm)"].dropna().astype(float).values  # Ambil kolom hujan, hapus yg kosong (dropna), ubah ke desimal (float), jadikan array (.values)
        x = x[x > 0]  # Filter: hanya ambil data curah hujan yang lebih besar dari 0 (biar log tidak error)
        n = len(x)  # Hitung jumlah data hujan (len)
        if n < 4:  # Jika jumlah data kurang dari 4
            continue  # Lewati stasiun ini, langsung lanjut ke stasiun berikutnya

        r_bar = np.sum(x) / n  # Hitung rata-rata curah hujan (np.sum = jumlahkan semua)
        s = np.sqrt(np.sum((x - r_bar) ** 2) / (n - 1))  # Hitung standar deviasi sampel (np.sqrt = akar kuadrat)

        y = np.log10(x)  # Ubah semua data hujan x menjadi logaritma basis 10 (np.log10)
        y_bar = np.sum(y) / n  # Hitung rata-rata data logaritma (y_bar)
        sy = np.sqrt(np.sum((y - y_bar) ** 2) / (n - 1))  # Hitung standar deviasi data logaritma (sy)
        cs_log = (n * np.sum((y - y_bar) ** 3)) / ((n - 1) * (n - 2) * (sy ** 3))  # Hitung koefisien kemencengan (skewness) data log

        yn, sn = get_yn_sn(n)  # Panggil fungsi get_yn_sn untuk dapat nilai Yn dan Sn sesuai jumlah data n

        for t in periode_ulang:  # Perulangan kedua: hitung untuk setiap kala ulang T (2, 5, 10, 25, 50, 100 tahun)
            p_non_exc = 1.0 - (1.0 / t)  # Hitung peluang tidak terlampaui (1 - 1/T)
            p_exc = 1.0 / t  # Hitung peluang terlampaui (1/T)

            kt_norm = float(norm.ppf(p_non_exc))  # Cari faktor frekuensi KT Normal dari tabel distribusi Normal (norm.ppf)
            xt_normal = r_bar + kt_norm * s  # Rumus hujan rencana Normal: Rbar + (KT * S)
            xt_lognormal = 10 ** (y_bar + kt_norm * sy)  # Rumus hujan rencana Log Normal: 10 pangkat (Ybar + KT * SY)

            yt = float(-np.log(-np.log(p_non_exc)))  # Hitung variabel reduksi Yt Gumbel pakai logaritma natural (np.log = ln)
            kt_gumbel = (yt - yn) / sn  # Hitung faktor frekuensi KT Gumbel: (Yt - Yn) dibagi Sn
            xt_gumbel = r_bar + kt_gumbel * s  # Rumus hujan rencana Gumbel: Rbar + (KT Gumbel * S)

            kt_lp3 = get_kt_lp3(cs_log, p_exc)  # Panggil fungsi get_kt_lp3 untuk cari faktor frekuensi KT Log Pearson III
            xt_lp3 = 10 ** (y_bar + kt_lp3 * sy)  # Rumus hujan rencana Log Pearson III: 10 pangkat (Ybar + KT LP3 * SY)

            hasil.append({  # Masukkan 1 baris hasil (berupa kamus) ke dalam list 'hasil' (.append)
                "Stasiun": stasiun,  # Simpan nama stasiun
                "Kala Ulang T (Tahun)": t,  # Simpan kala ulang T
                "Yn": round(yn, 4),  # Simpan Yn dibulatkan 4 angka di belakang koma (round)
                "Sn": round(sn, 4),  # Simpan Sn dibulatkan 4 desimal
                "KT Normal": round(kt_norm, 4),  # Simpan KT Normal dibulatkan 4 desimal
                "KT Gumbel": round(kt_gumbel, 4),  # Simpan KT Gumbel dibulatkan 4 desimal
                "KT LP3": round(kt_lp3, 4),  # Simpan KT LP3 dibulatkan 4 desimal
                "Normal (mm)": round(xt_normal, 2),  # Simpan hasil hujan Normal dibulatkan 2 desimal
                "Log Normal (mm)": round(xt_lognormal, 2),  # Simpan hasil hujan Log Normal dibulatkan 2 desimal
                "Gumbel (mm)": round(xt_gumbel, 2),  # Simpan hasil hujan Gumbel dibulatkan 2 desimal
                "Log Pearson III (mm)": round(xt_lp3, 2)  # Simpan hasil hujan Log Pearson III dibulatkan 2 desimal
            })  # Tutup kamus dan .append()

    return pd.DataFrame(hasil)  # Ubah list 'hasil' jadi tabel rapi DataFrame pandas lalu kembalikan sebagai output