import re  # Panggil library 're' (Regex) untuk mencari dan memotong pola teks
import pandas as pd  # Panggil library 'pandas' (pengolah tabel/Excel) disingkat 'pd'
from datetime import datetime  # Ambil fungsi 'datetime' untuk membuat format tanggal resmi

def clean_station_name(value):  # Buat fungsi untuk mengambil & merapikan nama stasiun dari teks sel Excel
    if value is None:  # Jika isi selnya kosong (None)
        return None  # Langsung kembalikan kosong (None)
    text = str(value).strip()  # Ubah isi sel jadi teks (str) lalu hapus spasi berlebih di awal/akhir (.strip)
    match = re.search(r"Nama\s*Pos\s*:\s*(.+)", text, re.IGNORECASE)  # Cari pola teks "Nama Pos : ..." tanpa peduli huruf besar/kecil (IGNORECASE)
    if match:  # Jika pola "Nama Pos :" ketemu
        return match.group(1).strip()  # Ambil teks setelah titik dua (group 1) lalu rapikan spasinya
    return None  # Jika tidak ketemu, kembalikan None

def detect_year(value):  # Buat fungsi untuk mendeteksi angka tahun dari teks sel Excel
    if value is None:  # Jika isi sel kosong
        return None  # Kembalikan None
    match = re.search(r"TAHUN\s*(20\d{2})", str(value), re.IGNORECASE)  # Cari kata "TAHUN" diikuti 4 digit angka diawali 20 (misal 2020)
    if match:  # Jika ketemu
        return int(match.group(1))  # Ambil angkanya (group 1) lalu ubah jadi bilangan bulat (int)
    return None  # Jika tidak ketemu, kembalikan None

MONTHS = {  # Buat kamus (dictionary) untuk mengubah nama bulan (Indo/Inggris) jadi angka 1-12
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,  # Januari=1, Februari=2, Maret=3, April=4
    "may": 5, "mei": 5, "jun": 6, "jul": 7,  # May/Mei=5, Juni=6, Juli=7
    "aug": 8, "agu": 8, "sep": 9, "oct": 10,  # Aug/Agu=8, September=9, Oct=10
    "okt": 10, "nov": 11, "dec": 12, "des": 12  # Okt=10, November=11, Dec/Des=12
}  # Tutup kamus MONTHS

def detect_month(value):  # Buat fungsi untuk mendeteksi nama bulan dari teks sel Excel
    if value is None:  # Jika isi sel kosong
        return None  # Kembalikan None
    text = str(value).strip().lower()  # Ubah jadi teks, hapus spasi pinggir, ubah semua ke huruf kecil (.lower)
    text = re.sub(r"[^a-z]", "", text)  # Hapus semua karakter selain huruf a-z (misal angka/simbol/spasi)
    for name, number in MONTHS.items():  # Cek satu per satu pasangan (nama, angka) di kamus MONTHS
        if text.startswith(name):  # Jika teks diawali nama bulan tersebut (misal "januari" diawali "jan")
            return number  # Kembalikan nomor bulannya (1-12)
    return None  # Jika bukan nama bulan, kembalikan None

def read_bmkg_excel(file):  # Fungsi utama untuk membaca dan membongkar format Excel asli BMKG
    excel = pd.ExcelFile(file)  # Buka file Excel agar bisa dicek daftar sheet-nya
    records = []  # List kosong untuk menampung semua baris data hujan harian
    stations_found = set()  # 'set()' = wadah unik (otomatis buang duplikat) untuk daftar nama stasiun
    years_found = set()  # Wadah unik untuk daftar tahun yang ditemukan

    for sheet_name in excel.sheet_names:  # Perulangan: baca setiap tab/sheet di dalam file Excel satu per satu
        raw = pd.read_excel(excel, sheet_name=sheet_name, header=None)  # Baca isi sheet apa adanya tanpa menganggap baris 1 sebagai judul kolom (header=None)

        # Cari baris yang memuat informasi TAHUN
        year_rows = []  # List kosong untuk menyimpan posisi (nomor_baris, tahun)
        for row_index in range(len(raw)):  # Perulangan dari baris pertama sampai baris terakhir sheet (len(raw))
            for col_index in range(raw.shape[1]):  # Perulangan dari kolom pertama sampai kolom terakhir (raw.shape[1] = jumlah kolom)
                year = detect_year(raw.iat[row_index, col_index])  # Cek isi sel di [baris, kolom] pakai '.iat', lalu deteksi tahunnya
                if year:  # Jika ketemu angka tahun
                    year_rows.append((row_index, year))  # Simpan pasangan (nomor_baris, tahun) ke list year_rows
                    break  # Berhenti cek kolom di baris ini (break), lanjut ke baris bawahnya

        # Proses setiap blok tahun
        for year_index, (year_row, year) in enumerate(year_rows):  # 'enumerate' = perulangan sambil membawa nomor urut (year_index)
            next_year_row = (  # Tentukan batas bawah blok tahun ini (sampai baris tahun berikutnya)
                year_rows[year_index + 1][0]  # Ambil nomor baris tahun berikutnya
                if year_index + 1 < len(year_rows)  # Jika masih ada tahun berikutnya di bawahnya
                else len(raw)  # Kalau ini tahun terakhir, batas bawahnya adalah baris paling akhir sheet
            )  # Tutup penentuan next_year_row
            years_found.add(year)  # Masukkan tahun ini ke wadah unik years_found (.add)

            # Cari posisi setiap stasiun (Nama Pos)
            for row_index in range(year_row + 1, min(year_row + 10, next_year_row)):  # Cari maksimal 10 baris di bawah tulisan TAHUN
                for col_index in range(raw.shape[1]):  # Cek semua kolom di baris tersebut
                    station = clean_station_name(raw.iat[row_index, col_index])  # Cek apakah sel ini berisi "Nama Pos : ..."
                    if not station:  # Jika bukan nama stasiun
                        continue  # Lewati sel ini, lanjut ke kolom sebelahnya

                    stations_found.add(station)  # Simpan nama stasiun ke wadah unik stations_found

                    # Batasi pencarian kolom bulan HANYA di sekitar kolom stasiun ini
                    col_start = max(0, col_index - 2)  # Batas kiri pencarian: 2 kolom di kiri stasiun (minimal kolom 0)
                    col_end = min(raw.shape[1], col_index + 16)  # Batas kanan pencarian: 16 kolom di kanan stasiun (maksimal batas tabel)

                    month_row = None  # Variabel penampung nomor baris header bulan (awalnya kosong)
                    month_columns = {}  # Kamus kosong untuk menyimpan pasangan {nomor_kolom: nomor_bulan}

                    for search_row in range(row_index + 1, min(row_index + 8, next_year_row)):  # Cari header bulan maksimal 8 baris di bawah Nama Pos
                        detected = {}  # Kamus sementara untuk bulan yang ketemu di baris ini
                        for c in range(col_start, col_end):  # Cek kolom dari col_start sampai col_end
                            month = detect_month(raw.iat[search_row, c])  # Cek apakah isi sel ini nama bulan
                            if month:  # Jika nama bulan ketemu
                                detected[c] = month  # Simpan {nomor_kolom: nomor_bulan}
                        if len(detected) >= 10:  # Jika dalam 1 baris minimal ketemu 10 nama bulan (berarti ini benar header tabel bulan)
                            month_row = search_row  # Tandai baris ini sebagai baris header bulan
                            month_columns = detected  # Simpan daftar posisi kolom bulannya
                            break  # Hentikan pencarian header bulan

                    if month_row is None:  # Jika header bulan tidak ketemu sama sekali
                        continue  # Lewati stasiun ini

                    first_month_col = min(month_columns.keys())  # Cari kolom bulan paling kiri (biasanya Januari)
                    day_col = first_month_col - 1  # Kolom tanggal (hari 1-31) posisinya tepat 1 kolom di sebelah kiri Januari

                    # Baca data harian khusus untuk stasiun dan tahun ini
                    for data_row in range(month_row + 1, next_year_row):  # Baca baris per baris di bawah header bulan sampai batas tahun berikutnya
                        day_value = raw.iat[data_row, day_col]  # Ambil isi sel di kolom tanggal
                        try:  # 'try' = coba jalankan kode di bawah (pengaman agar program tidak crash jika error)
                            day = int(float(day_value))  # Ubah isi sel tanggal jadi angka bulat (misal "1.0" -> 1)
                        except (ValueError, TypeError):  # 'except' = jika gagal diubah jadi angka (misal isinya teks "Jumlah" atau kosong)
                            continue  # Lewati baris ini

                        if day < 1 or day > 31:  # Jika angkanya bukan tanggal valid (kurang dari 1 atau lebih dari 31)
                            continue  # Lewati baris ini

                        for col, month in month_columns.items():  # Perulangan: baca isi curah hujan di setiap kolom bulan (Jan-Des)
                            value = raw.iat[data_row, col]  # Ambil isi sel curah hujan di baris & kolom bulan ini
                            if pd.isna(value) or str(value).strip() == "-":  # Jika sel kosong (pd.isna) atau isinya tanda strip "-"
                                rainfall = None  # Curah hujan dicatat kosong (None)
                                status = "kosong"  # Beri label status "kosong"
                            else:  # Jika sel ada isinya
                                try:  # Coba ubah isinya jadi angka desimal
                                    rainfall = float(str(value).strip().replace(",", "."))  # Ubah koma jadi titik (.replace) lalu jadikan desimal (float)
                                    status = "angka"  # Beri label status "angka" (data valid)
                                except ValueError:  # Jika gagal (misal isinya huruf "TTU" atau "x")
                                    rainfall = None  # Curah hujan dicatat kosong
                                    status = "tidak_valid"  # Beri label status "tidak_valid"

                            try:  # Coba buat tanggal resmi (Tahun, Bulan, Hari)
                                date = datetime(year, month, day)  # Gabungkan jadi objek tanggal
                            except ValueError:  # Jika tanggalnya mustahil (misal 30 Februari atau 31 April)
                                continue  # Lewati tanggal mustahil ini

                            records.append({  # Masukkan 1 data harian (berupa kamus) ke dalam list 'records'
                                "Tanggal": date,  # Simpan tanggal lengkap
                                "Tahun": year,  # Simpan angka tahun
                                "Bulan": month,  # Simpan angka bulan
                                "Hari": day,  # Simpan angka hari
                                "Stasiun": station,  # Simpan nama stasiun
                                "Curah Hujan (mm)": rainfall,  # Simpan nilai curah hujan
                                "Status Data": status,  # Simpan status data ("angka"/"kosong"/"tidak_valid")
                                "Sheet": sheet_name  # Simpan nama sheet asalnya
                            })  # Tutup kamus dan .append()

    if not records:  # Jika list 'records' masih kosong setelah semua sheet dibaca
        raise ValueError("Pola tabel hujan BMKG belum berhasil dikenali.")  # 'raise ValueError' = sengaja memunculkan pesan error agar ketahuan gagal

    result = pd.DataFrame(records)  # Ubah list 'records' jadi tabel rapi pandas (DataFrame)
    result = result.drop_duplicates(subset=["Tanggal", "Stasiun", "Sheet"])  # Hapus baris ganda jika Tanggal, Stasiun, dan Sheet sama persis
    result = result.sort_values(["Stasiun", "Tanggal"]).reset_index(drop=True)  # Urutkan tabel berdasarkan Stasiun lalu Tanggal, dan rapikan nomor barisnya dari 0

    return result, sorted(stations_found), sorted(years_found)  # Kembalikan 3 hal: tabel hasil, daftar stasiun terurut, dan daftar tahun terurut

def read_uploaded_file(file):  # Fungsi gerbang utama untuk membaca file apapun yang di-upload user (Excel/CSV)
    import io  # Panggil library 'io' agar data file di memori (bytes) bisa dibaca seolah-olah seperti file biasa
    file_name = file.name.lower()  # Ambil nama file lalu ubah semua ke huruf kecil
    if file_name.endswith((".xlsx", ".xls")):  # Cek apakah akhiran nama file adalah Excel (.xlsx atau .xls)
        file.seek(0)  # Kembalikan kursor pembacaan file ke posisi paling awal (byte ke-0)
        raw_bytes = file.read()  # Baca seluruh isi mentah file ke memori agar bisa dicoba dibaca berkali-kali

        # 1. Coba baca sebagai format asli BMKG terlebih dahulu
        try:  # Coba jalankan pembacaan format BMKG
            result = read_bmkg_excel(io.BytesIO(raw_bytes))  # Bungkus data mentah pakai io.BytesIO lalu kirim ke fungsi read_bmkg_excel
            return {  # Jika berhasil, kembalikan kamus hasil berjenis "BMKG"
                "jenis": "BMKG",  # Penanda bahwa ini file format BMKG
                "data": result[0],  # Ambil elemen ke-0 (tabel DataFrame)
                "stasiun": result[1],  # Ambil elemen ke-1 (daftar stasiun)
                "tahun": result[2]  # Ambil elemen ke-2 (daftar tahun)
            }  # Tutup kamus return
        except Exception as bmkg_error:  # Jika pembacaan BMKG gagal, tangkap pesan error-nya di 'bmkg_error' lalu coba cara ke-2
            # 2. Jika bukan format BMKG, cek semua sheet untuk Template Standar (3 kolom)
            try:  # Coba baca sebagai Excel Template biasa
                excel = pd.ExcelFile(io.BytesIO(raw_bytes))  # Buka file Excel dari memori
                for sheet_name in excel.sheet_names:  # Cek setiap sheet di file Excel
                    df = pd.read_excel(excel, sheet_name=sheet_name)  # Baca sheet sebagai tabel biasa (baris 1 jadi judul kolom)
                    df.columns = [str(c).strip() for c in df.columns]  # Rapikan spasi di semua nama judul kolom
                    kolom_wajib = {"Stasiun", "Tahun", "Curah Hujan (mm)"}  # Daftar 3 nama kolom yang wajib ada di template
                    if kolom_wajib.issubset(set(df.columns)):  # Cek apakah 3 kolom wajib itu semuanya ada di tabel (.issubset)
                        return {  # Jika ada, kembalikan kamus hasil berjenis "TEMPLATE"
                            "jenis": "TEMPLATE",  # Penanda bahwa ini file Template
                            "data": df,  # Simpan tabelnya
                            "stasiun": sorted(df["Stasiun"].dropna().astype(str).str.strip().unique().tolist()),  # Ambil daftar stasiun unik (hapus kosong, rapikan teks, urutkan jadi list)
                            "tahun": sorted(pd.to_numeric(df["Tahun"], errors="coerce").dropna().astype(int).unique().tolist())  # Ubah kolom Tahun ke angka (yg bukan angka jadi kosong), ambil daftar tahun unik terurut
                        }  # Tutup kamus return
            except Exception as tpl_error:  # Jika gagal membaca sebagai template
                raise ValueError(f"Gagal membaca Template Excel: {tpl_error}")  # Lempar pesan error template

            raise ValueError(f"File Excel belum berhasil dikenali: {bmkg_error}")  # Jika bukan BMKG dan bukan Template, lempar pesan error
    elif file_name.endswith(".csv"):  # Jika file bukan Excel, cek apakah akhirannya .csv
        file.seek(0)  # Kembalikan kursor file ke awal
        data = pd.read_csv(file, sep=None, engine="python", encoding="utf-8-sig")  # Baca CSV sambil deteksi otomatis pemisahnya koma/titik koma (sep=None)
        data.columns = [str(c).strip() for c in data.columns]  # Rapikan spasi di semua judul kolom
        return {  # Kembalikan kamus hasil berjenis "CSV"
            "jenis": "CSV",  # Penanda jenis CSV
            "data": data,  # Simpan tabel data
            "stasiun": [],  # Kosongkan daftar stasiun dulu
            "tahun": []  # Kosongkan daftar tahun dulu
        }  # Tutup kamus return
    else:  # Jika bukan .xlsx, .xls, maupun .csv
        raise ValueError("Format file belum didukung.")  # Munculkan error bahwa format file tidak didukung