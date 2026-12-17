import pandas as pd
import plotly.express as px
import streamlit as st
from utils import AGE_COLS, LBL, load, old_share

feat, *_ = load()

st.caption("DATA  /  EKSPLORASI")
st.title("Eksplorasi data")
st.write("Lihat komposisi usia penduduk dan perbedaan proporsinya antar kelurahan.")

# Filter data
with st.sidebar:
    st.subheader("Filter")
    yr = st.radio("Tahun", [2016, 2013], index=0, horizontal=True)
    base = feat[feat.tahun == yr]
    kota_list = ["Semua"] + sorted(base.nama_kabupaten_kota.dropna().unique().tolist())
    kota = st.selectbox("Kota/kabupaten", kota_list)
    if kota != "Semua":
        base = base[base.nama_kabupaten_kota == kota]
    kec_list = ["Semua"] + sorted(base.nama_kecamatan.dropna().unique().tolist())
    kec = st.selectbox("Kecamatan", kec_list)
    if kec != "Semua":
        base = base[base.nama_kecamatan == kec]

d = base.copy()
d["proporsi_55_74"] = old_share(d) * 100
d["nama_wilayah"] = d["nama_kelurahan"] + " · " + d["nama_kecamatan"]

if d.empty:
    st.warning("Tidak ada data untuk pilihan filter tersebut.")
    st.stop()

# Angka ringkas yang langsung menjelaskan data yang sedang dipilih
highest = d.loc[d.proporsi_55_74.idxmax()]
lowest = d.loc[d.proporsi_55_74.idxmin()]
st.caption(f"Tahun {yr} · {len(d)} kelurahan ditampilkan")

k1, k2, k3, k4 = st.columns(4)
k1.metric("Kelurahan", f"{len(d):,}".replace(",", "."))
k2.metric("Rata-rata usia 55–74", f"{d.proporsi_55_74.mean():.2f}%")
k3.metric("Tertinggi", f"{highest.proporsi_55_74:.2f}%", help=f"{highest.nama_kelurahan}, {highest.nama_kecamatan}")
k4.metric("Terendah", f"{lowest.proporsi_55_74:.2f}%", help=f"{lowest.nama_kelurahan}, {lowest.nama_kecamatan}")

st.subheader("Proporsi usia 55–74 per kelurahan")
st.caption("Kelurahan dengan proporsi tertinggi dan terendah pada pilihan filter.")
left, right = st.columns(2)

top = d.nlargest(min(10, len(d)), "proporsi_55_74").sort_values("proporsi_55_74")
bottom = d.nsmallest(min(10, len(d)), "proporsi_55_74").sort_values("proporsi_55_74", ascending=False)

with left:
    st.markdown("**10 tertinggi**")
    fig_top = px.bar(
        top, x="proporsi_55_74", y="nama_wilayah", orientation="h",
        labels={"proporsi_55_74": "Proporsi usia 55–74 (%)", "nama_wilayah": ""},
        hover_data={"nama_kelurahan": True, "nama_kecamatan": True,
                    "nama_kabupaten_kota": True, "proporsi_55_74": ":.2f"},
    )
    fig_top.update_traces(marker_color="#c58bd5", texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False)
    fig_top.update_layout(template="plotly_dark", height=390, margin=dict(l=8,r=35,t=10,b=10),
                          xaxis=dict(rangemode="tozero", title="Proporsi (%)"),
                          yaxis_title="", showlegend=False)
    st.plotly_chart(fig_top, use_container_width=True)

with right:
    st.markdown("**10 terendah**")
    fig_bottom = px.bar(
        bottom, x="proporsi_55_74", y="nama_wilayah", orientation="h",
        labels={"proporsi_55_74": "Proporsi usia 55–74 (%)", "nama_wilayah": ""},
        hover_data={"nama_kelurahan": True, "nama_kecamatan": True,
                    "nama_kabupaten_kota": True, "proporsi_55_74": ":.2f"},
    )
    fig_bottom.update_traces(marker_color="#82b9e8", texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False)
    fig_bottom.update_layout(template="plotly_dark", height=390, margin=dict(l=8,r=35,t=10,b=10),
                             xaxis=dict(rangemode="tozero", title="Proporsi (%)"),
                             yaxis_title="", showlegend=False)
    st.plotly_chart(fig_bottom, use_container_width=True)

st.subheader("Rata-rata proporsi setiap kelompok usia")
st.caption("Persentase dihitung dari jumlah penduduk usia 5–74 tahun di masing-masing kelurahan.")
age_mean = (d[AGE_COLS].mean() * 100).rename("Rata-rata proporsi").reset_index()
age_mean["Kelompok usia"] = age_mean["index"].map(LBL)
age_mean = age_mean.sort_values("Rata-rata proporsi")
fig_age = px.bar(
    age_mean, x="Rata-rata proporsi", y="Kelompok usia", orientation="h",
    labels={"Rata-rata proporsi": "Rata-rata proporsi (%)"},
)
fig_age.update_traces(marker_color="#b58acb", texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False)
fig_age.update_layout(template="plotly_dark", height=470, margin=dict(l=8,r=45,t=10,b=10),
                      xaxis=dict(rangemode="tozero"), yaxis_title="", showlegend=False)
st.plotly_chart(fig_age, use_container_width=True)

with st.expander("Lihat data seluruh kelurahan"):
    view = d[["nama_kabupaten_kota", "nama_kecamatan", "nama_kelurahan", "proporsi_55_74"]].copy()
    view = view.rename(columns={"nama_kabupaten_kota": "Kota/kabupaten",
                                "nama_kecamatan": "Kecamatan",
                                "nama_kelurahan": "Kelurahan",
                                "proporsi_55_74": "Proporsi usia 55–74 (%)"})
    view["Proporsi usia 55–74 (%)"] = view["Proporsi usia 55–74 (%)"].round(2)
    st.dataframe(view.sort_values("Proporsi usia 55–74 (%)", ascending=False),
                 hide_index=True, use_container_width=True, height=360)

st.caption("Catatan: proporsi usia 55–74 merupakan bagian dari penduduk usia 5–74 tahun, bukan jumlah penduduk lanjut usia seluruhnya.")
