import plotly.express as px, streamlit as st
from utils import AGE_COLS, LBL, FEATURES, load, old_share

feat, *_ = load()
st.caption("DATA  /  EKSPLORASI")
st.title("Eksplorasi data")
with st.sidebar:
    st.subheader("Filter data")
    yr = st.radio("Tahun", [2013, 2016], index=1, horizontal=True)
    kota = st.selectbox("Kota/kabupaten", ["Semua"] + sorted(feat.nama_kabupaten_kota.unique()))
    d = feat[feat.tahun == yr]
    if kota != "Semua": d = d[d.nama_kabupaten_kota == kota]
    kec = st.selectbox("Kecamatan", ["Semua"] + sorted(d.nama_kecamatan.unique()))
    if kec != "Semua": d = d[d.nama_kecamatan == kec]

d = d.assign(lansia=old_share(d) * 100)
st.caption(f"Tahun {yr} · {len(d)} kelurahan")
a,b,c = st.columns(3)
a.metric("Rata-rata usia 55–74", f"{d.lansia.mean():.2f}%")
b.metric("Terendah", f"{d.lansia.min():.2f}%")
c.metric("Tertinggi", f"{d.lansia.max():.2f}%")

st.subheader("Sebaran proporsi usia 55–74")
st.plotly_chart(px.histogram(d, x="lansia", nbins=25,
    labels={"lansia":"Proporsi usia 55–74 (%)","count":"Jumlah kelurahan"}),
    width="stretch")
a,b = st.columns(2)
for col, df, title in [(a,d.nlargest(10,"lansia"),"10 tertinggi"),(b,d.nsmallest(10,"lansia"),"10 terendah")]:
    f=px.bar(df.iloc[::-1],x="lansia",y="nama_kelurahan",orientation="h",
        hover_data=["nama_kecamatan","nama_kabupaten_kota"],
        labels={"lansia":"Proporsi (%)","nama_kelurahan":""},title=title)
    col.plotly_chart(f,width="stretch")

with st.expander("Sebaran seluruh kelompok usia"):
    m=d.melt(value_vars=AGE_COLS,var_name="usia",value_name="proporsi")
    m["usia"]=m["usia"].map(LBL)
    st.plotly_chart(px.box(m,x="usia",y="proporsi",
        labels={"usia":"Kelompok usia","proporsi":"Proporsi"}),width="stretch")
with st.expander("Korelasi antarfitur"):
    corr=d[FEATURES].corr().rename(index=lambda x:LBL.get(x,x),columns=lambda x:LBL.get(x,x))
    st.plotly_chart(px.imshow(corr,zmin=-1,zmax=1,color_continuous_scale="RdBu_r",aspect="auto"),width="stretch")
