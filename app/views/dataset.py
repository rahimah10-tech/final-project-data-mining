import pandas as pd, streamlit as st
from utils import FEATURES, load

feat, res, ev, cen = load()
st.caption("DATA  /  SUMBER DAN PERSIAPAN")
st.title("Dataset")
st.write("Data penduduk DKI Jakarta menurut kelurahan, kelompok usia, dan jenis kelamin.")
a,b,c = st.columns(3)
a.metric("Data mentah", "34.176 baris")
b.metric("Kolom", "9")
c.metric("Wilayah", "267 kelurahan")
st.caption("Sumber: Portal Satu Data Jakarta · File yang diunduh memuat tahun 2013–2016.")

st.subheader("Catatan kualitas data")
st.caption("Temuan berikut diambil dari pemeriksaan yang dijelaskan dalam laporan.")
issues = pd.DataFrame({
    "Temuan": ["Duplikat persis", "Label usia", "Label jenis kelamin", "Kelengkapan 2014–2015", "Kelompok usia di luar cakupan"],
    "Keterangan": [
        "13.423 baris duplikat ditemukan.",
        "9-MAY dan 14-OCT terbaca sebagai tanggal oleh Excel.",
        "Terdapat label LAKI LAKI dan LAKI-LAKI.",
        "Setelah duplikat dihapus: 3.103 kombinasi (2014) dan 1.001 (2015), dari 8.544 per tahun.",
        "Perempuan >75 tahun (2013): 92/267 kelurahan; laki-laki 0–4 tahun (2016): 3/267 kelurahan."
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
    st.dataframe(pd.DataFrame(rows, columns=["Fitur","Keterangan"]), hide_index=True, width="stretch")
