import pandas as pd, streamlit as st
from utils import FEATURES, load

feat, res, ev, cen = load()
st.title("Dataset dan Kualitas Data")
st.write("Sumber: **Satu Data Jakarta**. Data mentah berisi jumlah penduduk per kelurahan, kelompok usia, dan jenis kelamin.")

st.header("Permasalahan kualitas data")
st.caption("Angka pada tabel ini dikutip dari laporan (data mentah tidak dimuat di aplikasi).")
st.table(pd.DataFrame({
    "Masalah": [
        "Baris duplikat persis",
        "Label kelompok usia terbaca sebagai tanggal oleh Excel",
        "Label jenis kelamin tidak konsisten",
        "Kelengkapan data tahun 2014 dan 2015",
        "Kelengkapan kelompok usia di luar rentang analisis",
    ],
    "Temuan berdasarkan laporan": [
        "13.423 baris duplikat persis ditemukan pada dataset mentah.",
        "Label 9-MAY untuk usia 5–9 tahun dan 14-OCT untuk usia 10–14 tahun.",
        "Ditemukan dua variasi label: LAKI LAKI dan LAKI-LAKI.",
        "Setelah duplikat dihapus, kombinasi unik tahun 2014 sebanyak 3.103 dan tahun 2015 sebanyak 1.001, jauh di bawah 8.544 baris awal per tahun.",
        "Perempuan usia di atas 75 tahun pada 2013 hanya tersedia di 92 dari 267 kelurahan; laki-laki usia 0–4 tahun pada 2016 hanya tersedia di 3 dari 267 kelurahan.",
    ],
}).set_index("Masalah"))

st.header("Sebelum dan sesudah pembersihan")
a, b = st.columns(2)
a.metric("Data mentah", "34.176 baris × 9 kolom", help="Sesuai laporan; hanya memuat 2013–2016.")
b.metric("Tabel fitur siap model", f"{len(feat):,} baris × {feat.shape[1]} kolom".replace(",", "."))

st.header("Kelengkapan data per tahun")
comp = feat.groupby("tahun").agg(jumlah_kelurahan=("nama_kelurahan", "nunique"),
                                  jumlah_kecamatan=("nama_kecamatan", "nunique"),
                                  total_penduduk_5_74=("total_5_74", "sum")).reset_index()
comp["tahun"] = comp["tahun"].astype(str)
st.dataframe(comp, hide_index=True, width="stretch")
st.caption("Hanya 2013 dan 2016 yang lengkap untuk seluruh kelurahan. Data 2014 dan 2015 tidak lengkap sehingga tidak dipakai.")

st.header("Preview dataset fitur")
yr = st.radio("Tahun", sorted(feat.tahun.unique()), horizontal=True)
st.dataframe(feat[feat.tahun == yr].reset_index(drop=True), width="stretch", height=320)

st.header("Daftar 15 fitur")
rows = [(f"share_{c.split('_')[1]}", f"Proporsi penduduk usia {c.split('_')[1].replace('-', '–')} terhadap total penduduk usia 5–74")
        for c in FEATURES[:-1]]
rows.append(("sex_ratio", "Jumlah laki-laki dibagi jumlah perempuan"))
st.dataframe(pd.DataFrame(rows, columns=["Fitur", "Rumus / makna"]), hide_index=True, width="stretch")
