# Toolkit Teknik Sipil UB

Kumpulan aplikasi perhitungan teknik sipil (struktur, geoteknik, keairan, transportasi) karya mahasiswa
mata kuliah **Algoritma Pemrograman Komputer**, Departemen Teknik Sipil FT Universitas Brawijaya.

**Alamat:** https://indradi-ub.github.io/toolkit-sipil/

## Isi repositori
| Folder/file | Fungsi |
|---|---|
| `index.html` | Halaman katalog (dibaca dari `katalog.json`) |
| `katalog.json` | Daftar semua aplikasi. Tambah satu entri = muncul di katalog |
| `modul/<nama>/` | Aplikasi yang sudah dipindah ke toolkit; berjalan langsung di browser (stlite), tidak pernah tidur |
| `templat-modul/` | Templat untuk modul baru |
| `PANDUAN-KONTRIBUTOR.md` | Aturan menambah atau memperbaiki modul |

## Cara kerja
Setiap modul adalah aplikasi Streamlit biasa (`app.py`). File `index.html` di folder modul memuat
Python di browser pengguna (Pyodide melalui stlite), sehingga tidak perlu server.
Pembukaan pertama butuh 10–30 detik.

## Lisensi
Kode: MIT (lihat `LICENSE`). Nama penyusun dicantumkan pada setiap modul dan wajib dipertahankan.

> Alat bantu pendidikan. Hasil perhitungan bukan pengganti pemeriksaan oleh perencana bersertifikat.
