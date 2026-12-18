import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui import C_2013, C_TUA, C_MUDA, NAVY, card_title, chart, fmt, hero
from utils import FEATURES, LBL, PIPELINE, RAW_INFO, load

feat, res, ev, cen = load()

hero("Data · Sumber dan persiapan", "Dataset", "dan pembersihannya",
     "Data Jumlah Penduduk Provinsi DKI Jakarta Berdasarkan Kelompok Usia dan Jenis Kelamin, "
     "Portal Satu Data Jakarta (diakses 4 Desember 2026). Judul halaman menyebut 2013–2021, "
     "tetapi file yang terunduh hanya berisi 2013–2016.",
     chips=["Sumber: Satu Data Jakarta", "File mentah tidak diubah", "Diolah di Google Colab"])
st.write("")

m = st.columns(4)
m[0].metric(":material/dataset: Baris data mentah", fmt(RAW_INFO["baris"], 0))
m[1].metric(":material/content_copy: Baris duplikat", fmt(RAW_INFO["duplikat"], 0),
            help="Duplikat penuh = duplikat pada kunci tahun+wilayah+usia+jenis kelamin, jadi salinan identik.")
m[2].metric(":material/location_city: Kelurahan", feat.nama_kelurahan.nunique())
m[3].metric(":material/table_rows: Tabel fitur akhir", f"{len(feat)} × {len(feat.columns)}")

left, right = st.columns([1.15, 1])
with left:
    with st.container(border=True):
        card_title("Tahapan pengolahan data", "Jumlah baris setelah setiap tahap (Tabel 3.5 laporan)")
        labels = [p[0] for p in PIPELINE]
        vals = [p[1] for p in PIPELINE]
        fig = go.Figure(go.Funnel(
            y=labels, x=vals, textinfo="value", texttemplate="%{value:,.0f}",
            marker=dict(color=[C_TUA, C_TUA, C_TUA, C_TUA, C_MUDA]),
            connector=dict(fillcolor="#E8EFFF", line=dict(color="#E8EFFF")),
            textfont=dict(color="white"),
            hovertemplate="%{y}<br>%{x:,.0f} baris<extra></extra>"))
        chart(fig, height=320, margin=dict(l=0, r=0, t=10, b=0))
        st.caption("**Tahap terakhir mengubah bentuk tabel: 28 baris (14 usia × 2 jenis kelamin) per kelurahan "
                   "dijadikan satu baris berisi 15 fitur.**")

with right:
    with st.container(border=True):
        card_title("Kelengkapan data per tahun", "Kombinasi tersedia setelah duplikat dihapus, dari 8.544 yang diharapkan")
        yrs = list(RAW_INFO["per_tahun"].keys())
        have = list(RAW_INFO["per_tahun"].values())
        colors = [C_TUA if y in (2013, 2016) else C_2013 for y in yrs]
        fig = go.Figure(go.Bar(x=[str(y) for y in yrs], y=have, marker_color=colors,
                               text=[f"{fmt(h / RAW_INFO['harapan'] * 100)}%" for h in have], textposition="inside",
                               insidetextanchor="end", textfont=dict(color="white"),
                               hovertemplate="Tahun %{x}<br>%{y:,.0f} dari 8.544 kombinasi<extra></extra>"))
        fig.add_hline(y=RAW_INFO["harapan"], line_dash="dot", line_color=NAVY,
                      annotation_text="harapan 8.544 kombinasi", annotation_position="top right")
        fig.update_layout(yaxis=dict(range=[0, 10000], title="Kombinasi"), xaxis_title="Tahun")
        chart(fig, height=320, margin=dict(l=0, r=0, t=10, b=0))
        st.caption("**Biru tua = tahun yang dipakai (2013 dan 2016). Abu-abu = dibuang karena tidak lengkap.**")

st.write("")
with st.container(border=True):
    card_title("Catatan kualitas data", "Temuan pada Data Understanding dan cara penanganannya")
    issues = [
        ("1", "Duplikat persis", "13.423 baris duplikat; semuanya salinan identik sehingga aman dihapus."),
        ("2", "Label usia terbaca sebagai tanggal", "9-MAY diubah menjadi 5–9 dan 14-OCT menjadi 10–14 (efek format Excel)."),
        ("3", "Label jenis kelamin ganda", "LAKI LAKI dan LAKI-LAKI diseragamkan menjadi LAKI-LAKI."),
        ("4", "Tahun 2014–2015 tidak lengkap", "Hanya 3.103 dan 1.001 dari 8.544 kombinasi, sehingga tidak dipakai."),
        ("5", "Usia 0–4 dan di atas 75 hilang sebagian", "2016: laki-laki 0–4 hanya ada di 3 kelurahan; 2013: perempuan >75 hanya di 92 kelurahan."),
    ]
    html = "".join(f'<div class="issue"><div class="dot">{n}</div><div><b>{t}</b><p>{d}</p></div></div>'
                   for n, t, d in issues)
    st.markdown(html, unsafe_allow_html=True)

st.write("")
with st.container(border=True):
    top = st.columns([2, 1, 1])
    with top[0]:
        card_title("Lihat tabel fitur", "Satu baris = satu kelurahan pada satu tahun. Nilai proporsi ditampilkan dalam persen.")
    yr = top[1].segmented_control("Tahun", [2016, 2013], default=2016, key="ds_tahun")
    q = top[2].text_input("Cari kelurahan", placeholder="contoh: Glodok", key="ds_cari")
    t = feat[feat.tahun == (yr or 2016)].copy()
    if q:
        t = t[t.nama_kelurahan.str.contains(q, case=False) | t.nama_kecamatan.str.contains(q, case=False)]
    show = t.drop(columns="tahun").rename(columns={**{c: LBL[c] for c in LBL},
                                                    "nama_kabupaten_kota": "Kota/kab.", "nama_kecamatan": "Kecamatan",
                                                    "nama_kelurahan": "Kelurahan", "sex_ratio": "Rasio L/P",
                                                    "total_5_74": "Penduduk 5–74"})
    for c in LBL.values():
        show[c] = show[c] * 100
    st.dataframe(show, hide_index=True, width="stretch", height=320,
                 column_config={**{c: st.column_config.NumberColumn(c, format="%.2f%%") for c in LBL.values()},
                                "Rasio L/P": st.column_config.NumberColumn(format="%.3f"),
                                "Penduduk 5–74": st.column_config.NumberColumn(format="localized")})
    st.download_button("Unduh data (CSV)", t.to_csv(index=False).encode(), f"fitur_kelurahan_{yr or 2016}.csv",
                       "text/csv", icon=":material/download:")

with st.expander("Daftar fitur model"):
    rows = [(c, f"Proporsi penduduk usia {LBL[c]} tahun terhadap penduduk 5–74 tahun") for c in FEATURES[:-1]]
    rows.append(("sex_ratio", "Jumlah laki-laki dibagi jumlah perempuan (usia 5–74)"))
    st.dataframe(pd.DataFrame(rows, columns=["Nama kolom", "Arti"]), hide_index=True, width="stretch")
