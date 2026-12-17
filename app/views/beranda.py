import streamlit as st
from utils import PROJECT as P, FEATURES, load

feat, res, ev, cen = load()
st.caption("DATA MINING  /  DKI JAKARTA  /  2016")
st.title("Profil Usia Penduduk per Kelurahan di DKI Jakarta")
st.markdown("267 kelurahan dikelompokkan menjadi dua cluster berdasarkan kemiripan komposisi usia penduduknya, menggunakan metode **K-Means**.")
st.caption("Sumber data: Portal Satu Data Jakarta")

m = st.columns(4)
m[0].metric("Kelurahan", f"{res.nama_kelurahan.nunique():,}".replace(",", "."))
m[1].metric("Kecamatan", f"{res.nama_kecamatan.nunique():,}".replace(",", "."))
m[2].metric("Fitur model", len(FEATURES))
m[3].metric("Cluster terpilih", len(cen))

left, right = st.columns([1.35, 1])
with left:
    with st.container(border=True):
        st.subheader("Tentang analisis")
        st.write("Kelurahan dikelompokkan berdasarkan kemiripan proporsi penduduk usia 5–74 tahun.")
        st.write("Pengelompokan utama menggunakan data 2016. Data 2013 digunakan untuk memeriksa kesamaan pola.    ")
with right:
    with st.container(border=True):
        st.subheader("Ringkasan metode")
        st.markdown("- **Algoritma:** K-Means\n- **Fitur:** 14 proporsi usia + rasio jenis kelamin\n- **Skala:** StandardScaler\n- **Evaluasi:** Elbow, Silhouette, Davies-Bouldin")

st.subheader("Alur analisis")
steps = st.columns(6)
for col, title, desc in zip(steps,
    ["Business","Data","Preparation","Modeling","Evaluation","Deployment"],
    ["Tujuan","Pemeriksaan","Pembersihan","K-Means","Penilaian","Streamlit"]):
    with col:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(desc)

with st.expander("Tim penyusun"):
    st.write("**" + P["kelompok"] + "**")
    for person in P["anggota"]:
        st.write("· " + person)
    st.caption("Dosen pengampu: " + P["dosen"])

st.caption("Hasil merupakan pemetaan profil usia. Tidak digunakan untuk menyimpulkan sebab-akibat atau menetapkan kebijakan.")
