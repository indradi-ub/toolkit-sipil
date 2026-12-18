# Templat Modul

Salin seluruh folder ini ke `modul/<nama-modul>/`, lalu isi:

| File | Isi |
|---|---|
| `calc.py` | Logika perhitungan saja (tanpa Streamlit, tanpa `input()`) |
| `app.py` | Tampilan Streamlit; memanggil fungsi dari `calc.py` |
| `tests/test_calc.py` | Minimal 1 contoh soal + jawaban manual, dan 1 uji masukan tidak sah |
| `data/` | Contoh file masukan (CSV), bila aplikasi membaca file |
| `metadata.yaml` | Judul, bidang, acuan, penyusun, angkatan |
| `index.html` | Pemuat agar app jalan di browser; ubah judul dan daftar file bila menambah file .py |
| `README.md` | Tujuan, masukan/keluaran, contoh soal, cara menjalankan |

Cek sebelum diserahkan: `streamlit run app.py` jalan, dan `pytest` lolos.
