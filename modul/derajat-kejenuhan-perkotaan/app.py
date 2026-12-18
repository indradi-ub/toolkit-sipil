import csv
import io
import pandas as pd
import streamlit as st


CONTOH_CSV = (
    "q_MP,q_KS,q_SM,C0,FC_LJ,FC_PA,FC_HS,FC_UK,EMP_KS,EMP_SM\n"
    "1200,150,800,3300,1.00,1.00,0.95,1.00,1.20,0.25\n"
    "1850,220,1400,3300,0.96,0.97,0.90,1.00,1.20,0.25\n"
    "2400,300,2100,3300,0.92,0.94,0.86,0.95,1.20,0.25\n"
)


def evaluasi_kinerja(ds: float) -> tuple[str, str]:
    """Mengembalikan keterangan kinerja lalu lintas dan kategori warna status."""
    if ds <= 0.60:
        return "Kinerja Lalu Lintas Baik", "success"
    elif 0.60 < ds <= 0.85:
        return "Kinerja Lalu Lintas Kurang Baik", "warning"
    else:
        return "Kinerja Lalu Lintas Padat / Perlu Penanganan Segera", "error"


def tampilkan_menu_awal():
    """Menampilkan penjelasan lengkap struktur input CSV pada menu awal."""
    st.markdown("### Struktur Data yang Harus Diinput di File CSV")
    st.write(
        "File `.csv` yang diunggah wajib memiliki **10 kolom header** yang terbagi ke dalam "
        "3 kelompok data berikut:"
    )

    # 3 Kartu Ringkasan Kelompok Input
    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.markdown("#### 1. Volume Lalu Lintas")
            st.caption("Satuan: kendaraan/jam (`kend/jam`)")
            st.markdown(
                """
                - **`q_MP`** : Arus Mobil Penumpang (kendaraan ringan)
                - **`q_KS`** : Arus Kendaraan Sedang (bus / truk sedang)
                - **`q_SM`** : Arus Sepeda Motor
                """
            )

    with col2:
        with st.container(border=True):
            st.markdown("#### 2. Kapasitas & Faktor Koreksi")
            st.caption("Kapasitas dasar (`smp/jam`) & faktor pengali")
            st.markdown(
                """
                - **`C0`** : Kapasitas dasar ruas jalan perkotaan
                - **`FC_LJ`** : Faktor koreksi lebar jalur lalu lintas
                - **`FC_PA`** : Faktor koreksi pemisahan arah
                - **`FC_HS`** : Faktor koreksi hambatan samping
                - **`FC_UK`** : Faktor koreksi ukuran kota
                """
            )

    with col3:
        with st.container(border=True):
            st.markdown("#### 3. Nilai Ekivalensi (EMP)")
            st.caption("Konversi ke satuan mobil penumpang (`smp`)")
            st.markdown(
                """
                - **`EMP_KS`** : Ekivalensi Mobil Penumpang untuk Kendaraan Sedang
                - **`EMP_SM`** : Ekivalensi Mobil Penumpang untuk Sepeda Motor
                """
            )

    st.write("")

    # Tab Detail Informasi
    tab_detail, tab_rumus, tab_contoh = st.tabs([
        "Tabel Penjelasan Lengkap Kolom",
        "Rumus & Standar Penilaian DS",
        "Contoh Isi File CSV",
    ])

    with tab_detail:
        data_penjelasan = [
            {
                "Nama Kolom": "q_MP",
                "Kelompok": "Volume Lalu Lintas",
                "Keterangan Parameter": "Jumlah kendaraan ringan (mobil penumpang, pikap, minibus) per jam",
                "Satuan": "kend/jam",
                "Contoh Nilai": "1200",
            },
            {
                "Nama Kolom": "q_KS",
                "Kelompok": "Volume Lalu Lintas",
                "Keterangan Parameter": "Jumlah kendaraan sedang (bus dan truk 2 sumbu) per jam",
                "Satuan": "kend/jam",
                "Contoh Nilai": "150",
            },
            {
                "Nama Kolom": "q_SM",
                "Kelompok": "Volume Lalu Lintas",
                "Keterangan Parameter": "Jumlah kendaraan bermotor roda 2 atau 3 per jam",
                "Satuan": "kend/jam",
                "Contoh Nilai": "800",
            },
            {
                "Nama Kolom": "C0",
                "Kelompok": "Kapasitas Jalan",
                "Keterangan Parameter": "Kapasitas dasar segmen jalan pada kondisi geometrik dan lalu lintas ideal",
                "Satuan": "smp/jam",
                "Contoh Nilai": "3300",
            },
            {
                "Nama Kolom": "FC_LJ",
                "Kelompok": "Faktor Koreksi",
                "Keterangan Parameter": "Faktor penyesuaian kapasitas akibat lebar efektif jalur lalu lintas",
                "Satuan": "Faktor",
                "Contoh Nilai": "1.00",
            },
            {
                "Nama Kolom": "FC_PA",
                "Kelompok": "Faktor Koreksi",
                "Keterangan Parameter": "Faktor penyesuaian kapasitas akibat pembagian arah arus (jalan tak terbagi)",
                "Satuan": "Faktor",
                "Contoh Nilai": "1.00",
            },
            {
                "Nama Kolom": "FC_HS",
                "Kelompok": "Faktor Koreksi",
                "Keterangan Parameter": "Faktor penyesuaian kapasitas akibat aktivitas sisi jalan (pejalan kaki, parkir, dll.)",
                "Satuan": "Faktor",
                "Contoh Nilai": "0.95",
            },
            {
                "Nama Kolom": "FC_UK",
                "Kelompok": "Faktor Koreksi",
                "Keterangan Parameter": "Faktor penyesuaian kapasitas berdasarkan jumlah penduduk kota",
                "Satuan": "Faktor",
                "Contoh Nilai": "1.00",
            },
            {
                "Nama Kolom": "EMP_KS",
                "Kelompok": "Ekivalensi (EMP)",
                "Keterangan Parameter": "Faktor konversi volume kendaraan sedang menjadi satuan mobil penumpang (smp)",
                "Satuan": "smp/kend",
                "Contoh Nilai": "1.20",
            },
            {
                "Nama Kolom": "EMP_SM",
                "Kelompok": "Ekivalensi (EMP)",
                "Keterangan Parameter": "Faktor konversi volume sepeda motor menjadi satuan mobil penumpang (smp)",
                "Satuan": "smp/kend",
                "Contoh Nilai": "0.25",
            },
        ]
        st.dataframe(
            pd.DataFrame(data_penjelasan),
            use_container_width=True,
            hide_index=True,
        )
        st.caption(
            "Catatan: Pemisah kolom koma (,) maupun titik koma (;) dari Excel didukung otomatis. "
            "Gunakan tanda titik (.) untuk angka desimal."
        )

    with tab_rumus:
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            with st.container(border=True):
                st.markdown("**Tahapan Rumus Perhitungan**")
                st.markdown("1. **Arus Total ($Q$)** dalam `smp/jam`:")
                st.latex(r"Q = q_{MP} + (q_{KS} \times EMP_{KS}) + (q_{SM} \times EMP_{SM})")
                st.markdown("2. **Kapasitas Total ($C$)** dalam `smp/jam`:")
                st.latex(r"C = C_0 \times FC_{LJ} \times FC_{PA} \times FC_{HS} \times FC_{UK}")
                st.markdown("3. **Derajat Kejenuhan ($DS$)**:")
                st.latex(r"DS = \frac{Q}{C}")

        with col_r2:
            with st.container(border=True):
                st.markdown("**Kategori Evaluasi Kinerja Lalu Lintas**")
                st.success("**DS <= 0.60** — Kinerja Lalu Lintas Baik (arus lancar dan stabil)")
                st.warning("**0.60 < DS <= 0.85** — Kinerja Lalu Lintas Kurang Baik (mulai terjadi tundaan)")
                st.error("**DS > 0.85** — Kinerja Lalu Lintas Padat / Perlu Penanganan Segera")

    with tab_contoh:
        st.write("Contoh tampilan tabel untuk 3 baris data ruas jalan:")
        df_contoh = pd.read_csv(io.StringIO(CONTOH_CSV))
        st.dataframe(df_contoh, use_container_width=True, hide_index=True)

        st.write("Isi teks mentah di dalam file `.csv`:")
        st.code(CONTOH_CSV, language="csv")


def proses_csv(teks_csv: str, nama_sumber: str):
    """Membaca teks CSV, menghitung Q, C, DS, dan menampilkan hasil analisis."""
    pemisah = ";" if ";" in teks_csv[:1024] else ","
    file_io = io.StringIO(teks_csv)
    reader = csv.DictReader(file_io, delimiter=pemisah)

    if reader.fieldnames:
        reader.fieldnames = [kolom.strip() for kolom in reader.fieldnames]

    hasil_perhitungan = []
    data_input_terbaca = []

    for baris_ke, row in enumerate(reader, start=1):
        if not any(val and val.strip() for val in row.values()):
            continue

        q_mp = float(row["q_MP"])
        q_ks = float(row["q_KS"])
        q_sm = float(row["q_SM"])

        c0 = float(row["C0"])
        fc_lj = float(row["FC_LJ"])
        fc_pa = float(row["FC_PA"])
        fc_hs = float(row["FC_HS"])
        fc_uk = float(row["FC_UK"])

        emp_ks = float(row["EMP_KS"])
        emp_sm = float(row["EMP_SM"])

        data_input_terbaca.append({
            "Baris ke-": baris_ke,
            "q_MP": q_mp,
            "q_KS": q_ks,
            "q_SM": q_sm,
            "C0": c0,
            "FC_LJ": fc_lj,
            "FC_PA": fc_pa,
            "FC_HS": fc_hs,
            "FC_UK": fc_uk,
            "EMP_KS": emp_ks,
            "EMP_SM": emp_sm,
        })

        # Hitung Arus Total (Q)
        q_total = q_mp + (q_ks * emp_ks) + (q_sm * emp_sm)

        # Hitung Kapasitas Total (C)
        c_total = c0 * fc_lj * fc_pa * fc_hs * fc_uk
        if c_total == 0:
            raise ZeroDivisionError(
                f"Kapasitas Total (C) bernilai 0 pada baris ke-{baris_ke}."
            )

        # Hitung Derajat Kejenuhan (DS)
        ds = q_total / c_total

        # Evaluasi kinerja
        keterangan, status_tipe = evaluasi_kinerja(ds)

        hasil_perhitungan.append({
            "Baris ke-": baris_ke,
            "Arus Total Q (smp/jam)": round(q_total, 2),
            "Kapasitas Total C (smp/jam)": round(c_total, 2),
            "Derajat Kejenuhan (DS)": round(ds, 3),
            "Kinerja Lalu Lintas": keterangan,
            "_status": status_tipe,
        })

    if not hasil_perhitungan:
        st.warning("File CSV kosong atau tidak memiliki baris data yang valid.")
        return

    df_hasil = pd.DataFrame(hasil_perhitungan)

    st.success(
        f"Data **{nama_sumber}** berhasil diproses ({len(df_hasil)} baris data, "
        f"pemisah terdeteksi: `{pemisah}`)."
    )

    with st.expander("Lihat Data Input CSV yang Terbaca", expanded=False):
        st.dataframe(
            pd.DataFrame(data_input_terbaca),
            use_container_width=True,
            hide_index=True,
        )

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Total Data Ruas", len(df_hasil))
    col_m2.metric("Rata-rata DS", f"{df_hasil['Derajat Kejenuhan (DS)'].mean():.3f}")
    col_m3.metric("DS Tertinggi", f"{df_hasil['Derajat Kejenuhan (DS)'].max():.3f}")
    jumlah_padat = (df_hasil["Derajat Kejenuhan (DS)"] > 0.85).sum()
    col_m4.metric("Ruas Padat (DS > 0.85)", int(jumlah_padat))

    st.subheader("Ringkasan Hasil Perhitungan")
    df_tampil = df_hasil.drop(columns=["_status"])
    st.dataframe(df_tampil, use_container_width=True, hide_index=True)

    csv_output = df_tampil.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="Unduh Hasil Analisis (.csv)",
        data=csv_output,
        file_name=f"hasil_ds_{nama_sumber}",
        mime="text/csv",
    )

    st.subheader("Grafik Derajat Kejenuhan (DS) per Baris Data")
    chart_data = df_tampil.set_index("Baris ke-")[["Derajat Kejenuhan (DS)"]]
    st.bar_chart(chart_data)

    st.subheader("Detail Hasil per Baris")
    for item in hasil_perhitungan:
        with st.expander(
            f"Data Baris ke-{item['Baris ke-']} — DS: {item['Derajat Kejenuhan (DS)']:.3f}",
            expanded=True,
        ):
            c1, c2, c3 = st.columns(3)
            c1.metric("Arus Total (Q)", f"{item['Arus Total Q (smp/jam)']:.2f} smp/jam")
            c2.metric("Kapasitas Total (C)", f"{item['Kapasitas Total C (smp/jam)']:.2f} smp/jam")
            c3.metric("Derajat Kejenuhan (DS)", f"{item['Derajat Kejenuhan (DS)']:.3f}")

            if item["_status"] == "success":
                st.success(f"**Kinerja Lalu Lintas:** {item['Kinerja Lalu Lintas']}")
            elif item["_status"] == "warning":
                st.warning(f"**Kinerja Lalu Lintas:** {item['Kinerja Lalu Lintas']}")
            else:
                st.error(f"**Kinerja Lalu Lintas:** {item['Kinerja Lalu Lintas']}")


def main():
    st.set_page_config(
        page_title="Analisis Derajat Kejenuhan (DS)",
        page_icon="🚦",
        layout="wide",
    )

    # Header Utama
    st.title("🚦 Aplikasi Analisis Derajat Kejenuhan (DS)")
    st.markdown(
        "Alat bantu perhitungan **Arus Total ($Q$)**, **Kapasitas Ruas Jalan ($C$)**, dan "
        "**Derajat Kejenuhan ($DS$)** untuk mengevaluasi kinerja lalu lintas pada ruas jalan perkotaan."
    )
    st.divider()

    # Sidebar
    with st.sidebar:
        st.header("Template & Panduan Cepat")
        st.write("Belum punya file data? Unduh template CSV siap pakai di bawah ini:")
        st.download_button(
            label="Unduh Template CSV",
            data=CONTOH_CSV,
            file_name="template_data_ruas.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.divider()
        st.markdown("**Daftar 10 Header Wajib:**")
        st.code(
            "q_MP, q_KS, q_SM,\nC0, FC_LJ, FC_PA, FC_HS, FC_UK,\nEMP_KS, EMP_SM",
            language="text",
        )

    # Panel Input File & Opsi Simulasi
    with st.container(border=True):
        col_up, col_act = st.columns([3, 1])
        with col_up:
            uploaded_file = st.file_uploader(
                "Unggah File Data Ruas Jalan (.csv)",
                type=["csv"],
                help="Unggah file CSV dengan 10 kolom parameter lalu lintas dan kapasitas.",
            )
        with col_act:
            st.write("")
            st.download_button(
                label="Unduh Template CSV",
                data=CONTOH_CSV,
                file_name="template_data_ruas.csv",
                mime="text/csv",
                use_container_width=True,
            )
            pakai_contoh = st.checkbox(
                "Gunakan data simulasi (3 ruas)",
                value=False,
                help="Centang untuk melihat contoh hasil perhitungan tanpa mengunggah file.",
            )

    # Tampilkan menu awal informatif jika belum ada file yang diunggah
    if uploaded_file is None and not pakai_contoh:
        st.write("")
        tampilkan_menu_awal()
        return

    # Proses perhitungan
    try:
        if uploaded_file is not None:
            teks_csv = uploaded_file.getvalue().decode("utf-8-sig")
            proses_csv(teks_csv, uploaded_file.name)
        else:
            proses_csv(CONTOH_CSV, "data_simulasi.csv")

    except KeyError as e:
        st.error(
            f"Error: Kolom {e} tidak ditemukan di dalam file CSV. "
            "Periksa kembali kesesuaian nama header pada panduan di bawah."
        )
        tampilkan_menu_awal()
    except ValueError:
        st.error(
            "Error: Pastikan semua nilai di dalam CSV berupa angka yang valid "
            "(gunakan titik `.` untuk desimal)."
        )
    except ZeroDivisionError as e:
        st.error(f"Error: {e}")
    except UnicodeDecodeError:
        st.error("Error: Encoding file tidak didukung. Simpan file CSV dalam format UTF-8.")


if __name__ == "__main__":
    main()