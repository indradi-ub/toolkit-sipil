# Panduan Kontributor

Untuk mahasiswa Algoritma Pemrograman Komputer yang menambah atau mengembangkan modul toolkit.

## Pilihan tugas
1. **Modul baru**: pilih topik dari daftar topik yang belum ada (diberikan dosen di awal semester).
2. **Pengembangan modul**: perbaiki atau tambah fitur modul yang sudah ada (misalnya metode baru,
   validasi masukan, grafik, versi bahasa Inggris). Tulis perubahan di `riwayat` pada `metadata.yaml`.

## Langkah membuat modul baru
1. Salin folder `templat-modul/` menjadi `modul/<nama-modul>/` (huruf kecil, pakai tanda hubung).
2. Tulis semua hitungan di `calc.py` sebagai fungsi. Jangan memakai `input()` atau `print()` untuk interaksi.
3. Tulis tampilan di `app.py` dengan Streamlit; panggil fungsi dari `calc.py`.
4. Isi `tests/test_calc.py` dengan contoh soal dari laporan Bab IV beserta jawaban hitungan manual,
   dan minimal satu uji masukan tidak sah.
5. Isi `metadata.yaml` dan `README.md`, termasuk acuan SNI/buku dan satuan.
6. Ubah judul dan daftar file di `index.html` bila menambah file `.py`.
   Library yang didukung: numpy, pandas, matplotlib, scipy, dan library Python murni lainnya.

## Sebelum diserahkan
- `streamlit run app.py` berjalan tanpa error.
- `pytest` lolos semua.
- Ada catatan batas penggunaan (alat bantu pendidikan).

## Penyerahan
Kumpulkan folder modul ke folder Drive tugas. Dosen atau asisten memeriksa lalu memasukkannya ke repositori.
Modul tampil di katalog setelah entri ditambahkan ke `katalog.json` dengan `"modul": "modul/<nama-modul>/"`.

## Status verifikasi
`belum`: lolos uji contoh soal penyusun. `terverifikasi`: sudah diperiksa dosen bidang.
