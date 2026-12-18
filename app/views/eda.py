import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ui import C_2013, C_2016, C_TUA, LINE, NAVY, card_title, chart, fmt, hero, note
from utils import AGE_COLS, GROUPS, LBL, grouped, load

feat, *_ = load()

hero("Data · Eksplorasi", "Eksplorasi", "Komposisi Usia",
     "Pilih tahun, wilayah, dan kelompok usia untuk melihat kelurahan mana yang paling menonjol "
     "dan bagaimana komposisi usianya.")
st.write("")

# ---------- Baris filter (di halaman, seperti baris Filter/Monthly pada referensi) ----------
with st.container(border=True):
    f = st.columns([1, 1.3, 1.3, 1.6])
    yr = f[0].segmented_control("Tahun", [2016, 2013], default=2016, key="eda_tahun") or 2016
    base = feat[feat.tahun == yr]
    kota = f[1].selectbox("Kota/kabupaten", ["Semua"] + sorted(base.nama_kabupaten_kota.unique()), key="eda_kota")
    if kota != "Semua":
        base = base[base.nama_kabupaten_kota == kota]
    kec = f[2].selectbox("Kecamatan", ["Semua"] + sorted(base.nama_kecamatan.unique()), key="eda_kec")
    if kec != "Semua":
        base = base[base.nama_kecamatan == kec]
    grp = f[3].segmented_control("Kelompok usia yang disorot", list(GROUPS), default="55–74", key="eda_grp") or "55–74"

d = base.copy()
d[list(GROUPS)] = grouped(d)
d["wilayah"] = d.nama_kelurahan.str.title() + " · " + d.nama_kecamatan.str.title()
if d.empty:
    st.warning("Tidak ada data untuk pilihan filter tersebut.")
    st.stop()

hi, lo = d.loc[d[grp].idxmax()], d.loc[d[grp].idxmin()]
m = st.columns(4)
m[0].metric(":material/location_city: Kelurahan ditampilkan", len(d))
m[1].metric(f":material/functions: Rata-rata usia {grp}", f"{fmt(d[grp].mean(), 2)}%")
m[2].metric(":material/arrow_upward: Tertinggi", f"{fmt(hi[grp], 2)}%", help=f"{hi.nama_kelurahan}, {hi.nama_kecamatan}")
m[3].metric(":material/arrow_downward: Terendah", f"{fmt(lo[grp], 2)}%", help=f"{lo.nama_kelurahan}, {lo.nama_kecamatan}")
st.write("")

VIEWS = ["Peringkat kelurahan", "Komposisi usia", "Sebaran per kota", "2013 vs 2016"]
view = st.segmented_control("Tampilan", VIEWS, default=VIEWS[0], key="eda_view", label_visibility="collapsed") or VIEWS[0]

if view == VIEWS[0]:
    with st.container(border=True):
        top_cols = st.columns([3, 1])
        with top_cols[0]:
            card_title(f"Proporsi usia {grp} tahun per kelurahan", f"Tahun {yr} · arahkan kursor ke batang untuk detail")
        jumlah = top_cols[1].slider("Jumlah kelurahan", 5, 20, 10, key="eda_n")
        jumlah = min(jumlah, len(d))
        a, b = st.columns(2)
        for col, data, judul, warna in [
            (a, d.nlargest(jumlah, grp).sort_values(grp), f"{jumlah} tertinggi", C_TUA),
            (b, d.nsmallest(jumlah, grp).sort_values(grp, ascending=False), f"{jumlah} terendah", "#8AB0FF"),
        ]:
            with col:
                st.markdown(f"**{judul}**")
                fig = go.Figure(go.Bar(
                    x=data[grp], y=data.wilayah, orientation="h", marker_color=warna,
                    text=[f"{fmt(v)}%" for v in data[grp]], textposition="outside", cliponaxis=False,
                    customdata=data[["nama_kabupaten_kota", "total_5_74"]],
                    hovertemplate="<b>%{y}</b><br>%{customdata[0]}<br>Proporsi: %{x:.2f}%"
                                  "<br>Penduduk 5–74: %{customdata[1]:,.0f}<extra></extra>"))
                fig.update_layout(xaxis=dict(title="Proporsi (%)", rangemode="tozero"),
                                  yaxis=dict(tickfont=dict(size=11, color=NAVY)), showlegend=False)
                chart(fig, height=max(300, 30 * jumlah + 60), margin=dict(l=0, r=40, t=10, b=10))

elif view == VIEWS[1]:
    with st.container(border=True):
        card_title("Rata-rata dan rentang proporsi per kelompok usia lima tahunan",
                   f"Tahun {yr} · batang = rata-rata, garis = kelurahan terendah sampai tertinggi")
        s = d[AGE_COLS] * 100
        stat = pd.DataFrame({"usia": [LBL[c] for c in AGE_COLS], "rata": s.mean().values,
                             "min": s.min().values, "max": s.max().values})
        fig = go.Figure(go.Bar(
            x=stat.usia, y=stat.rata, marker_color=C_TUA,
            error_y=dict(type="data", symmetric=False, array=stat["max"] - stat.rata,
                         arrayminus=stat.rata - stat["min"], color="#7A86A8", thickness=1.2, width=5),
            customdata=stat[["min", "max"]],
            hovertemplate="Usia %{x}<br>Rata-rata: %{y:.2f}%<br>Rentang: %{customdata[0]:.2f}% – %{customdata[1]:.2f}%<extra></extra>"))
        fig.update_layout(xaxis_title="Kelompok usia (tahun)", yaxis=dict(title="Proporsi (%)", ticksuffix="%"))
        chart(fig, height=380)

elif view == VIEWS[2]:
    with st.container(border=True):
        card_title(f"Sebaran proporsi usia {grp} tahun menurut kota/kabupaten",
                   f"Tahun {yr} · setiap titik adalah satu kelurahan; kotak menunjukkan 50% kelurahan di tengah")
        dd = feat[feat.tahun == yr].copy()
        dd[grp] = grouped(dd)[grp]
        dd["Kota/kabupaten"] = dd.nama_kabupaten_kota.str.title()
        urut = dd.groupby("Kota/kabupaten")[grp].median().sort_values().index.tolist()
        fig = px.box(dd, x=grp, y="Kota/kabupaten", points="all", category_orders={"Kota/kabupaten": urut},
                     hover_name="nama_kelurahan", hover_data={grp: ":.2f", "Kota/kabupaten": False})
        fig.update_traces(marker=dict(color=C_TUA, size=5, opacity=.55), line=dict(color=C_TUA),
                          fillcolor="rgba(47,107,255,.12)", jitter=.4, pointpos=0)
        fig.update_layout(xaxis=dict(title=f"Proporsi usia {grp} (%)", ticksuffix="%"), yaxis_title="", showlegend=False)
        chart(fig, height=380)
        st.caption("Grafik ini selalu menampilkan seluruh kota/kabupaten agar bisa dibandingkan; filter wilayah tidak berlaku di sini.")

else:
    with st.container(border=True):
        card_title("Profil usia rata-rata tahun 2013 dibandingkan 2016",
                   "Mengikuti filter wilayah. Garis abu-abu = 2013, garis biru = 2016.")
        comp = feat.copy()
        if kota != "Semua":
            comp = comp[comp.nama_kabupaten_kota == kota]
        if kec != "Semua":
            comp = comp[comp.nama_kecamatan == kec]
        prof = (comp.groupby("tahun")[AGE_COLS].mean() * 100).T
        prof.index = [LBL[c] for c in prof.index]
        fig = go.Figure()
        for y, col in [(2013, C_2013), (2016, C_2016)]:
            fig.add_scatter(x=prof.index, y=prof[y], name=str(y), mode="lines+markers",
                            line=dict(color=col, width=2.5), marker=dict(size=8, line=dict(color="white", width=2)),
                            hovertemplate="Usia %{x}: %{y:.2f}%<extra>" + str(y) + "</extra>")
        fig.update_layout(hovermode="x unified", xaxis_title="Kelompok usia (tahun)",
                          yaxis=dict(title="Rata-rata proporsi (%)", ticksuffix="%"))
        chart(fig, height=380)
        old13, old16 = prof.loc["65–69":"70–74", 2013].sum(), prof.loc["65–69":"70–74", 2016].sum()
        note(f"Pada 2013, proporsi usia 65–74 tahun rata-rata <b>{fmt(old13, 2)}%</b>, sedangkan pada 2016 "
             f"<b>{fmt(old16, 2)}%</b>. Perubahan sebesar ini dalam tiga tahun sulit dijelaskan secara demografis, "
             "sehingga lebih mungkin berkaitan dengan pencatatan data 2013. Karena itu, cluster dibentuk dari data 2016.")

st.caption("Proporsi dihitung terhadap penduduk usia 5–74 tahun di masing-masing kelurahan, bukan terhadap seluruh penduduk.")
