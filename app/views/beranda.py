import streamlit as st
from utils import PROJECT as P, FEATURES, load

feat, res, ev, cen = load()
st.title("Pengelompokan Kelurahan DKI Jakarta")
st.caption(f"{P['mata_kuliah']} · {P['kelompok']} · Dosen pengampu: {P['dosen']}")
st.subheader(P["judul"])
st.write("Anggota kelompok: " + ", ".join(P["anggota"]))
st.warning("Hasil ini hanya pemetaan profil usia penduduk. Bukan rekomendasi kebijakan dan bukan hubungan sebab akibat.")

c = st.columns(5)
c[0].metric("Kelurahan", res.nama_kelurahan.nunique())
c[1].metric("Kecamatan", res.nama_kecamatan.nunique())
c[2].metric("Kota/Kabupaten", res.nama_kabupaten_kota.nunique())
c[3].metric("Fitur", len(FEATURES))
c[4].metric("Jumlah cluster (k)", len(cen))

st.header("Tujuan")
st.write("Mengelompokkan kelurahan di DKI Jakarta berdasarkan profil usia penduduk 5–74 tahun pada 2016 "
         "menggunakan K-Means, lalu memeriksa pola tersebut pada data 2013.")

st.header("Alur CRISP-DM")
for n, (t, d) in enumerate([
    ("Business Understanding", "Merumuskan tujuan dan batasan penelitian."),
    ("Data Understanding", "Memeriksa data Satu Data Jakarta dan masalah kualitasnya."),
    ("Data Preparation", "Membersihkan data dan menyusun 15 fitur, lalu standardisasi (StandardScaler)."),
    ("Modeling", "K-Means untuk k = 2 sampai 6 pada data 2016 (random_state=42, n_init=10)."),
    ("Evaluation", "Elbow, Silhouette, Davies-Bouldin, ukuran cluster, dan pemeriksaan silang 2013."),
    ("Deployment", "Hasil ditampilkan pada aplikasi Streamlit ini."),
], 1):
    st.markdown(f"**{n}. {t}** — {d}")

st.header("Ringkasan Dataset dan Model")
a, b = st.columns(2)
a.markdown("**Dataset**\n- Sumber: Satu Data Jakarta\n- Tahun dianalisis: 2013 dan 2016\n"
           "- Fitur: 14 proporsi kelompok usia (5–74 tahun) dan 1 rasio jenis kelamin (laki-laki/perempuan)")
b.markdown("**Model**\n- Algoritma: K-Means, dilatih pada 2016\n- Data 2013 hanya dipakai sebagai pemeriksaan silang\n"
           "- Metrik evaluasi: Elbow, Silhouette, Davies-Bouldin")
