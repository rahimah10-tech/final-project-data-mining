import pandas as pd, streamlit as st
from utils import FEATURES, load

feat, res, ev, cen = load()
st.caption("DATA  /  SUMBER DAN PERSIAPAN")
st.title("Dataset")
st.write("Data Jumlah Penduduk Provinsi DKI Jakarta Berdasarkan Kelompok Usia dan Jenis Kelamin Tahun 2013–2021")
st.caption("SCatatan: judulnya menyebut 2013–2021, tapi isi file-nya hanya 2013–2016.")
st.caption("Sumber: Portal Satu Data Jakarta")
a,b,c = st.columns(3)
a.metric("Data mentah", "34.176 Baris")
b.metric("Kolom", "9")
c.metric("Wilayah", "267 Kelurahan")

st.subheader("Catatan kualitas data")
issues = pd.DataFrame({
    "Temuan": ["Duplikat persis", "Label usia", "Label jenis kelamin", "Data 2014–2015 tidak dipakai (tidak lengkap)", "Kelompok usia di luar cakupan"],
    "Keterangan": [
        "13.423 baris duplikat ditemukan.",
        "9-MAY dan 14-OCT terbaca sebagai tanggal oleh Excel.",
        "Terdapat label LAKI LAKI dan LAKI-LAKI.",
        "Dari seharusnya 8.544 baris per tahun, setelah duplikat dihapus tersisa 3.103 baris (2014) dan 1.001 baris (2015).",
        "Usia 0–4 tahun dan di atas 75 tahun dikeluarkan karena datanya tidak lengkap di semua kelurahan."
    ]
})
st.dataframe(issues, hide_index=True, width="stretch")

st.subheader("Data siap analisis")
a,b = st.columns(2)
a.metric("Tahun yang digunakan", "2013 dan 2016")
b.metric("Fitur", "15")
comp = feat.groupby("tahun").agg(Kelurahan=("nama_kelurahan","nunique"),
                                  Kecamatan=("nama_kecamatan","nunique"),
                                  **{"Total penduduk usia 5–74":("total_5_74","sum")}).reset_index()
st.dataframe(comp, hide_index=True, width="stretch")
st.caption("2014 dan 2015 tidak digunakan karena data tidak lengkap. Analisis dibatasi pada usia 5–74 tahun.")

with st.expander("Lihat data fitur"):
    yr = st.radio("Tahun", sorted(feat.tahun.unique()), horizontal=True)
    st.dataframe(feat[feat.tahun == yr].reset_index(drop=True), hide_index=True, width="stretch", height=300)

with st.expander("Daftar fitur model"):
    rows = [(f"share_{c.split('_')[1]}", f"Proporsi usia {c.split('_')[1].replace('-', '–')}") for c in FEATURES[:-1]]
    rows.append(("sex_ratio", "Rasio laki-laki terhadap perempuan"))
    st.dataframe(pd.DataFrame(rows, columns=["Nama kolom","Arti"]), hide_index=True, width="stretch")
