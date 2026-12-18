import pandas as pd  # Panggil library pandas (pengolah tabel) disingkat 'pd'
import numpy as np  # Panggil library numpy (alat hitung matematika/array) disingkat 'np'

def hitung_statistik(data):  # Buat fungsi 'hitung_statistik' yang menerima input tabel 'data'
    hasil = []  # Buat list kosong untuk menampung hasil perhitungan tiap stasiun

    for stasiun, grup in data.groupby("Stasiun"):  # Perulangan: pisahkan tabel berdasarkan nama Stasiun satu per satu (.groupby)
        x = grup["Curah Hujan (mm)"].dropna().astype(float).values  # Ambil kolom hujan, hapus yg kosong (dropna), ubah ke desimal (float), jadikan array (.values)
        n = len(x)  # Hitung jumlah data hujan (len)

        if n < 4 or np.any(x < 0):  # Jika jumlah data kurang dari 4 ATAU ada angka minus ('np.any' = cek apakah ada minimal 1 yg memenuhi)
            continue  # Lewati stasiun ini, langsung lanjut ke stasiun berikutnya

        # Langkah 8 - 12: Rumus persis sesuai algoritma
        r_bar = np.sum(x) / n  # Hitung Rata-rata (Rbar): jumlah seluruh data x (np.sum) dibagi n
        s = np.sqrt(np.sum((x - r_bar) ** 2) / (n - 1))  # Hitung Simpangan Baku / Standar Deviasi (S) pakai akar kuadrat (np.sqrt)
        cv = s / r_bar if r_bar != 0 else np.nan  # Hitung Koefisien Variasi (Cv) = S / Rbar; kalau Rbar=0 isi kosong (np.nan) biar tidak error bagi 0
        cs = (n * np.sum((x - r_bar) ** 3)) / ((n - 1) * (n - 2) * (s ** 3))  # Hitung Koefisien Kemencengan / Skewness (Cs)
        ck = ((n ** 2) * np.sum((x - r_bar) ** 4)) / ((n - 1) * (n - 2) * (n - 3) * (s ** 4))  # Hitung Koefisien Kurtosis (Ck)

        # Parameter Logaritmik (untuk Log Normal & Log Pearson III)
        x_pos = x[x > 0]  # Filter: hanya ambil data x yang lebih dari 0 (karena log(0) bakal error)
        y = np.log10(x_pos)  # Ubah semua data x_pos menjadi logaritma basis 10 (np.log10)
        y_bar = np.sum(y) / len(y)  # Hitung rata-rata dari data logaritma (Ybar)
        sy = np.sqrt(np.sum((y - y_bar) ** 2) / (len(y) - 1))  # Hitung simpangan baku dari data logaritma (SY)
        cs_log = (len(y) * np.sum((y - y_bar) ** 3)) / ((len(y) - 1) * (len(y) - 2) * (sy ** 3))  # Hitung koefisien kemencengan dari data logaritma (Cs Log)

        # Langkah 13 - 16: Cek Syarat Distribusi
        syarat_normal = (abs(cs) <= 0.5) and (abs(ck - 3) <= 1)  # Bernilai True jika Cs dekat 0 (toleransi 0.5) DAN Ck dekat 3 (toleransi 1); abs() = nilai mutlak
        syarat_lognormal = (abs((cv**3 + 3*cv) - cs) <= 0.5) and (  # Cek syarat pertama Log Normal: selisih (Cv^3 + 3Cv) dengan Cs <= 0.5, DAN...
            abs(ck - (cv**8 + 6*cv**6 + 15*cv**4 + 16*cv**2 + 3)) <= 1  # ...cek syarat kedua Log Normal: selisih Ck dengan rumus polinomial Cv <= 1
        )  # Tutup kurung syarat_lognormal
        syarat_gumbel = (abs(cs - 1.1396) <= 0.5) and (abs(ck - 5.4002) <= 1)  # Bernilai True jika Cs dekat 1.1396 DAN Ck dekat 5.4002

        if syarat_normal:  # Jika syarat_normal bernilai True
            kandidat = "Normal"  # Pilih kandidat distribusi "Normal"
        elif syarat_lognormal:  # Jika tidak, cek apakah syarat_lognormal True
            kandidat = "Log Normal"  # Pilih kandidat distribusi "Log Normal"
        elif syarat_gumbel:  # Jika tidak, cek apakah syarat_gumbel True
            kandidat = "Gumbel"  # Pilih kandidat distribusi "Gumbel"
        else:  # Jika ketiga syarat di atas tidak ada yang terpenuhi
            kandidat = "Log Pearson III"  # Otomatis pilih "Log Pearson III" (karena paling fleksibel)

        hasil.append({  # Masukkan 1 baris hasil (berupa kamus/dictionary) ke dalam list 'hasil' (.append)
            "Stasiun": stasiun,  # Simpan nama stasiun
            "Jumlah Data (n)": n,  # Simpan jumlah data n
            "Rata-rata (Rbar)": round(r_bar, 4),  # Simpan Rbar dibulatkan 4 angka di belakang koma (round)
            "Simpangan Baku (S)": round(s, 4),  # Simpan Simpangan Baku dibulatkan 4 desimal
            "Cv": round(cv, 4),  # Simpan Cv dibulatkan 4 desimal
            "Cs": round(cs, 4),  # Simpan Cs dibulatkan 4 desimal
            "Ck": round(ck, 4),  # Simpan Ck dibulatkan 4 desimal
            "Ybar (Log)": round(y_bar, 4),  # Simpan Ybar Log dibulatkan 4 desimal
            "SY (Log)": round(sy, 4),  # Simpan SY Log dibulatkan 4 desimal
            "Cs (Log)": round(cs_log, 4),  # Simpan Cs Log dibulatkan 4 desimal
            "Syarat Normal": "Memenuhi" if syarat_normal else "Tidak",  # Ubah True/False jadi teks "Memenuhi" atau "Tidak"
            "Syarat Log Normal": "Memenuhi" if syarat_lognormal else "Tidak",  # Ubah True/False jadi teks "Memenuhi" atau "Tidak"
            "Syarat Gumbel": "Memenuhi" if syarat_gumbel else "Tidak",  # Ubah True/False jadi teks "Memenuhi" atau "Tidak"
            "Kandidat Distribusi": kandidat  # Simpan nama kandidat distribusi terpilih
        })  # Tutup kamus dan .append()

    return pd.DataFrame(hasil)  # Ubah list 'hasil' menjadi tabel rapi DataFrame pandas lalu kembalikan sebagai output