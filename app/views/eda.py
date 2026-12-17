import plotly.express as px, streamlit as st
from utils import AGE_COLS, LBL, FEATURES, load, old_share

feat, *_ = load()
st.title("Eksplorasi Data (EDA)")

with st.sidebar:
    st.subheader("Filter")
    yr = st.radio("Tahun", [2013, 2016], index=1, horizontal=True)
    kota = st.selectbox("Kota/Kabupaten", ["Semua"] + sorted(feat.nama_kabupaten_kota.unique()))
    d = feat[feat.tahun == yr]
    if kota != "Semua":
        d = d[d.nama_kabupaten_kota == kota]
    kec = st.selectbox("Kecamatan", ["Semua"] + sorted(d.nama_kecamatan.unique()))
    if kec != "Semua":
        d = d[d.nama_kecamatan == kec]

d = d.assign(lansia=old_share(d) * 100)
st.caption(f"Tahun {yr} · {len(d)} kelurahan terpilih")

st.header("Proporsi penduduk usia 55–74")
c = st.columns(3)
c[0].metric("Rata-rata", f"{d.lansia.mean():.2f}%")
c[1].metric("Minimum", f"{d.lansia.min():.2f}%")
c[2].metric("Maksimum", f"{d.lansia.max():.2f}%")
st.plotly_chart(px.histogram(d, x="lansia", nbins=25, labels={"lansia": "Proporsi usia 55–74 (%)", "count": "Jumlah kelurahan"}),
                width="stretch")

st.header("10 kelurahan tertinggi dan terendah (usia 55–74)")
a, b = st.columns(2)
for col, df, t in [(a, d.nlargest(10, "lansia"), "Tertinggi"), (b, d.nsmallest(10, "lansia"), "Terendah")]:
    f = px.bar(df.iloc[::-1], x="lansia", y="nama_kelurahan", orientation="h", title=t,
               hover_data=["nama_kecamatan", "nama_kabupaten_kota"], labels={"lansia": "%", "nama_kelurahan": ""})
    col.plotly_chart(f, width="stretch")

st.header("Sebaran proporsi per kelompok usia")
m = d.melt(value_vars=AGE_COLS, var_name="usia", value_name="proporsi")
m["usia"] = m["usia"].map(LBL)
st.plotly_chart(px.box(m, x="usia", y="proporsi", labels={"usia": "Kelompok usia", "proporsi": "Proporsi"}), width="stretch")

st.header("Korelasi antar fitur")
corr = d[FEATURES].corr().rename(index=lambda c: LBL.get(c, c), columns=lambda c: LBL.get(c, c))
st.plotly_chart(px.imshow(corr, zmin=-1, zmax=1, color_continuous_scale="RdBu_r", aspect="auto"), width="stretch")
