import streamlit as st
from utils import PROJECT as P, FEATURES, load, old_share

feat, res, ev, cen = load()
st.caption("DATA MINING  /  DKI JAKARTA  /  2016")
st.title("Profil usia penduduk per kelurahan")
st.markdown("Pengelompokan 267 kelurahan menggunakan **K-Means**.")
st.caption("Sumber data: Portal Satu Data Jakarta · Perbandingan tahun 2013 dan 2016")

# Ringkasan angka yang berkaitan langsung dengan objek analisis
res = res.copy()
res["proporsi_55_74"] = old_share(res) * 100
m = st.columns(4)
m[0].metric("Kelurahan dianalisis", f"{res.nama_kelurahan.nunique():,}".replace(",", "."))
m[1].metric("Kelompok usia", "14")
m[2].metric("Rata-rata usia 55–74", f"{res.proporsi_55_74.mean():.2f}%")
m[3].metric("Cluster terbentuk", str(len(cen)))

left, right = st.columns([1.35, 1])
with left:
    with st.container(border=True):
        st.subheader("Tentang analisis")
        st.write("Kelurahan dikelompokkan berdasarkan kemiripan komposisi penduduk usia 5–74 tahun.")
        st.write("Model dibentuk dari data 2016. Data 2013 digunakan untuk pemeriksaan silang.")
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
