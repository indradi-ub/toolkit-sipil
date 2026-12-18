# Penentu Ukuran Nominal Maksimum Agregat Kasar pada Balok Beton Bertulang

Menentukan ukuran nominal maksimum agregat kasar untuk balok beton bertulang berdasarkan
tiga batas SNI 2847:2019 Pasal 26.4.2.1, membulatkannya ke ukuran ayakan standar SNI 8321:2016,
lalu memeriksa jarak bersih tulangan minimum (Pasal 25.2.1) dan menampilkan gradasi Fuller.

**Masukan:** lebar balok b, tebal pelat t, selimut c, diameter sengkang ds, diameter tulangan utama db, jumlah tulangan n.
**Keluaran:** ukuran agregat terpilih, pemeriksaan jarak bersih, gambar penampang, langkah hitung, kurva gradasi.

## Contoh soal (dipakai sebagai uji)
b = 250 mm, t = 120 mm, c = 40 mm, ds = 10 mm, db = 16 mm, n = 4
→ s = 28,67 mm; batas 3/4·s = 21,50 mm; agregat terpilih **19 mm (¾ in)**; s ≥ s_min memenuhi.

## Menjalankan di komputer sendiri
```
pip install streamlit matplotlib pandas numpy
streamlit run app.py
```

## Penyusun
Marchelino Ebenhaezer Halawa dan Ricardo Julian Sibuea, Algoritma Pemrograman Komputer,
Teknik Sipil FT Universitas Brawijaya, Semester Ganjil 2026/2027.

> Alat bantu pendidikan. Hasil perhitungan bukan pengganti pemeriksaan oleh perencana bersertifikat.
