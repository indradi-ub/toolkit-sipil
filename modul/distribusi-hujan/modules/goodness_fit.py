import numpy as np  # Panggil library numpy (alat hitung matematika) disingkat 'np'
import pandas as pd  # Panggil library pandas (pengolah tabel) disingkat 'pd'
from scipy.stats import norm, chi2, pearson3  # Ambil rumus statistik Normal, Chi-Square, Pearson III
from modules.distributions import get_yn_sn, get_kt_lp3  # Ambil fungsi buatan sendiri dari file distributions.py

# Tabel Delta Kritis Smirnov-Kolmogorov (alpha = 5%)
TABEL_KS_KRITIS = {  # Buat kamus (dictionary) berisi pasangan {jumlah_data: nilai_kritis}
    5: 0.56, 6: 0.52, 7: 0.49, 8: 0.46, 9: 0.43,  # Isi kamus untuk n = 5 sampai 9
    10: 0.41, 11: 0.39, 12: 0.38, 13: 0.36, 14: 0.35,  # Isi kamus untuk n = 10 sampai 14
    15: 0.34, 20: 0.29, 25: 0.27, 30: 0.24, 35: 0.23, 40: 0.21  # Isi kamus untuk n = 15 sampai 40
}  # Tutup kamus

def get_ks_kritis(n):  # Buat fungsi 'get_ks_kritis' dengan input n (jumlah data)
    if n in TABEL_KS_KRITIS:  # Cek apakah n ada di dalam kamus TABEL_KS_KRITIS
        return TABEL_KS_KRITIS[n]  # Kembalikan nilai kritis langsung dari kamus
    if n > 40:  # Jika n lebih dari 40
        return 1.36 / np.sqrt(n)  # Hitung 1.36 dibagi akar kuadrat n (np.sqrt = akar)
    keys = sorted(TABEL_KS_KRITIS.keys())  # Ambil semua angka n di kamus lalu urutkan kecil ke besar
    return float(np.interp(n, keys, [TABEL_KS_KRITIS[k] for k in keys]))  # Interpolasi (cari nilai tengah) jika n tidak ada di tabel, ubah ke desimal (float)

def hitung_xt_dari_peluang_terlampaui(p_exc, metode, stats):  # Buat fungsi hitung nilai hujan XT dari peluang p_exc
    """Menghitung batas XT pada peluang terlampaui p_exc (0 < p_exc < 1)."""  # Catatan fungsi (tidak dijalankan Python)
    p_non_exc = 1.0 - p_exc  # Hitung peluang tidak terlampaui (1 - p_exc)
    if metode == "Normal":  # Jika metode adalah Normal
        kt = norm.ppf(p_non_exc)  # Cari faktor frekuensi Kt dari tabel distribusi Normal
        return stats["r_bar"] + kt * stats["s"]  # Rumus Normal: rata-rata + (Kt * standar deviasi)
    elif metode == "Log Normal":  # Jika metode adalah Log Normal
        kt = norm.ppf(p_non_exc)  # Cari Kt dari tabel Normal
        return 10 ** (stats["y_bar"] + kt * stats["sy"])  # 10 pangkat (rata-rata log + Kt * standar deviasi log)
    elif metode == "Gumbel":  # Jika metode adalah Gumbel
        yt = -np.log(-np.log(p_non_exc))  # Hitung variabel Yt pakai logaritma natural (np.log = ln)
        kt = (yt - stats["yn"]) / stats["sn"]  # Hitung Kt Gumbel: (Yt - Yn) / Sn
        return stats["r_bar"] + kt * stats["s"]  # Rumus Gumbel: rata-rata + (Kt * standar deviasi)
    else:  # Selain ketiganya (berarti Log Pearson III)
        kt = get_kt_lp3(stats["cs_log"], p_exc)  # Cari Kt Log Pearson III pakai fungsi luar
        return 10 ** (stats["y_bar"] + kt * stats["sy"])  # 10 pangkat (rata-rata log + Kt * standar deviasi log)

def hitung_pt_terlampaui(x_val, metode, stats):  # Buat fungsi hitung Peluang Teoritis (PT) dari nilai hujan x_val
    """Menghitung Peluang Teoritis terlampaui PT (0 - 1) dari nilai hujan x_val."""  # Catatan fungsi
    if metode == "Normal":  # Jika metode Normal
        kt = (x_val - stats["r_bar"]) / stats["s"]  # Hitung nilai Z/Kt dari x_val
        return 1.0 - norm.cdf(kt)  # 1 dikurangi peluang kumulatif Normal (norm.cdf)
    elif metode == "Log Normal":  # Jika metode Log Normal
        kt = (np.log10(x_val) - stats["y_bar"]) / stats["sy"]  # Hitung Kt pakai log basis 10 (np.log10)
        return 1.0 - norm.cdf(kt)  # 1 dikurangi peluang kumulatif Normal
    elif metode == "Gumbel":  # Jika metode Gumbel
        kt = (x_val - stats["r_bar"]) / stats["s"]  # Hitung Kt dari x_val
        yt = stats["yn"] + kt * stats["sn"]  # Hitung nilai Yt
        return 1.0 - np.exp(-np.exp(-yt))  # Rumus peluang Gumbel pakai eksponen (np.exp = e pangkat)
    else:  # Selain ketiganya (Log Pearson III)
        g_smirnov = (np.log10(x_val) - stats["y_bar"]) / stats["sy"]  # Hitung nilai standar log
        if abs(stats["cs_log"]) < 1e-6:  # Jika nilai mutlak kemencengan (abs) nyaris 0 (< 0.000001)
            return 1.0 - norm.cdf(g_smirnov)  # Pakai rumus Normal biasa biar tidak error
        return 1.0 - pearson3.cdf(g_smirnov, skew=stats["cs_log"])  # 1 dikurangi peluang kumulatif Pearson III

def uji_kesesuaian(data, alpha=0.05):  # Buat fungsi utama uji kesesuaian, default alpha = 0.05 (5%)
    hasil = []  # Buat list kosong untuk menampung semua baris hasil
    metode_list = ["Normal", "Log Normal", "Gumbel", "Log Pearson III"]  # List berisi 4 nama metode yang diuji

    for stasiun, grup in data.groupby("Stasiun"):  # Perulangan: pisahkan tabel berdasarkan nama Stasiun (groupby)
        x = grup["Curah Hujan (mm)"].dropna().astype(float).values  # Ambil kolom hujan, hapus yg kosong (dropna), ubah ke desimal (float), jadikan array (.values)
        x = x[x > 0]  # Filter: ambil data yang lebih dari 0 saja
        n = len(x)  # Hitung jumlah data (len)
        if n < 4:  # Jika data kurang dari 4
            continue  # Lewati stasiun ini, lanjut ke stasiun berikutnya

        r_bar = np.sum(x) / n  # Hitung rata-rata x (np.sum = jumlahkan semua)
        s = np.sqrt(np.sum((x - r_bar) ** 2) / (n - 1))  # Hitung standar deviasi sampel (s)
        y = np.log10(x)  # Ubah semua data x ke logaritma basis 10
        y_bar = np.sum(y) / n  # Hitung rata-rata data log (y_bar)
        sy = np.sqrt(np.sum((y - y_bar) ** 2) / (n - 1))  # Hitung standar deviasi data log (sy)
        cs_log = (n * np.sum((y - y_bar) ** 3)) / ((n - 1) * (n - 2) * (sy ** 3))  # Hitung koefisien kemencengan (skewness) log
        yn, sn = get_yn_sn(n)  # Ambil nilai tabel Gumbel Yn dan Sn sesuai n

        stats = {  # Bungkus semua parameter statistik ke dalam 1 kamus (dictionary)
            "r_bar": r_bar, "s": s,  # Simpan r_bar dan s
            "y_bar": y_bar, "sy": sy, "cs_log": cs_log,  # Simpan y_bar, sy, dan cs_log
            "yn": yn, "sn": sn  # Simpan yn dan sn
        }  # Tutup kamus stats

        # Langkah 18 & 20: Jumlah kelas k dan Expected Frequency (EF)
        k = max(3, int(round(1 + 3.322 * np.log10(n))))  # Rumus Sturges cari jumlah kelas k, bulatkan (round), jadikan integer (int), minimal 3 (max)
        ef = n / k  # Hitung Frekuensi Harapan (EF) = n dibagi k

        # Langkah 29 & 30: Urutkan besar ke kecil, hitung PE = m / (n + 1)
        x_sorted = np.sort(x)[::-1]  # Urutkan data x (np.sort) lalu balik urutannya dari besar ke kecil ([::-1])
        m = np.arange(1, n + 1)  # Buat urutan angka ranking 1 sampai n (np.arange)
        pe = m / (n + 1)  # Rumus Weibull: Peluang Empiris (PE) = m / (n + 1)
        delta_kritis = get_ks_kritis(n)  # Panggil fungsi get_ks_kritis untuk dapat batas kritis K-S

        for metode in metode_list:  # Perulangan: uji 4 metode satu per satu
            # --- 1. UJI CHI-SQUARE ---
            p_param = 3 if metode == "Log Pearson III" else 2  # If-else 1 baris: LP3 punya 3 parameter, lainnya 2
            dk = max(1, k - (p_param + 1))  # Hitung Derajat Kebebasan (DK), minimal 1

            # Batas kelas berdasarkan interval probabilitas 100/k (%)
            prob_batas = [i / k for i in range(1, k)]  # For 1 baris: buat list pecahan batas peluang (misal 1/k, 2/k, dst.)
            batas_xt = sorted([hitung_xt_dari_peluang_terlampaui(p, metode, stats) for p in prob_batas])  # Hitung batas hujan XT untuk tiap peluang, lalu urutkan
            bins = [-np.inf] + batas_xt + [np.inf]  # Buat batas kotak kelas dari -tak hingga (-np.inf) sampai +tak hingga (np.inf)

            of = np.histogram(x, bins=bins)[0]  # Hitung jumlah data yang masuk di tiap kelas (OF) pakai np.histogram
            x2_hitung = float(np.sum(((ef - of) ** 2) / ef))  # Hitung Chi-Square Hitung: jumlah dari ((EF - OF)^2 / EF)
            x2_kritis = float(chi2.ppf(1.0 - alpha, dk))  # Cari nilai Chi-Square Kritis dari tabel statistik (chi2.ppf)
            lolos_chi = x2_hitung < x2_kritis  # Bernilai True jika X2 Hitung < X2 Kritis, selain itu False

            # --- 2. UJI SMIRNOV-KOLMOGOROV ---
            pt = np.array([hitung_pt_terlampaui(val, metode, stats) for val in x_sorted])  # Hitung Peluang Teoritis (PT) untuk tiap data x_sorted, ubah jadi array
            delta = np.abs(pe - pt)  # Hitung selisih mutlak (np.abs) antara PE dan PT
            delta_max = float(np.max(delta))  # Cari selisih terbesar (np.max)
            lolos_ks = delta_max < delta_kritis  # Bernilai True jika Delta Max < Delta Kritis

            status_akhir = "Lolos Kedua Uji" if (lolos_chi and lolos_ks) else "Tidak Lolos"  # Jika lolos keduanya -> "Lolos Kedua Uji", jika tidak -> "Tidak Lolos"

            hasil.append({  # Masukkan 1 baris hasil (berupa kamus) ke dalam list 'hasil' (.append)
                "Stasiun": stasiun,  # Simpan nama stasiun
                "Distribusi": metode,  # Simpan nama metode
                "Jumlah Kelas (k)": k,  # Simpan nilai k
                "DK": dk,  # Simpan nilai DK
                "X2 Hitung": round(x2_hitung, 4),  # Simpan X2 Hitung dibulatkan 4 angka di belakang koma (round)
                "X2 Kritis": round(x2_kritis, 4),  # Simpan X2 Kritis dibulatkan 4 desimal
                "Uji Chi-Square": "Lolos" if lolos_chi else "Tidak Lolos",  # Ubah True/False jadi teks "Lolos"/"Tidak Lolos"
                "Delta Max": round(delta_max, 4),  # Simpan Delta Max dibulatkan 4 desimal
                "Delta Kritis": round(delta_kritis, 4),  # Simpan Delta Kritis dibulatkan 4 desimal
                "Uji K-S": "Lolos" if lolos_ks else "Tidak Lolos",  # Ubah True/False jadi teks "Lolos"/"Tidak Lolos"
                "Status Akhir": status_akhir  # Simpan status akhir
            })  # Tutup kamus dan .append()

    return pd.DataFrame(hasil)  # Ubah list 'hasil' jadi tabel DataFrame pandas lalu kembalikan sebagai output fungsi