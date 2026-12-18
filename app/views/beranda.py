import plotly.graph_objects as go
import streamlit as st
from ui import C_MUDA, C_TUA, MUTED, card_title, chart, fmt, hero, progress
from utils import FEATURES, PROJECT as P, grouped, k_decision, load, old_share, profiles

feat, res, ev, cen = load()
older, NAMA = profiles()
younger = 1 - older
dec, k_best, _ = k_decision()
best = ev.set_index("k").loc[k_best]
n = len(res)
size = res.cluster.value_counts()
lansia = (old_share(res) * 100).groupby(res.cluster).mean()

hero("Data Mining · DKI Jakarta · 2016", "Profil Usia Penduduk", "Per Kelurahan",
     f"{n} kelurahan di DKI Jakarta dikelompokkan dengan <b>K-Means</b> berdasarkan kemiripan komposisi "
     "usia penduduk 5–74 tahun. Data 2016 dipakai untuk membentuk cluster, data 2013 sebagai cek silang.",
     chips=[f"k = {k_best} cluster", "Data 2016", "Cek silang 2013", f"{len(FEATURES)} fitur"])
st.write("")

m = st.columns(4)
m[0].metric(":material/location_city: Kelurahan", n)
m[1].metric(":material/map: Kecamatan", res.nama_kecamatan.nunique())
m[2].metric(":material/hub: Cluster terpilih", k_best)
m[3].metric(":material/insights: Silhouette Score", fmt(best.silhouette, 3),
            help="Rata-rata seberapa cocok tiap kelurahan dengan clusternya. Nilai 0,26–0,50 = struktur lemah.")

left, mid, right = st.columns([1.05, 1.25, 1])
with left:
    with st.container(key="sorotan"):
        st.caption("TEMUAN UTAMA")
        st.markdown(f"### {size[older]} kelurahan berprofil lebih tua")
        st.markdown(
            f"Rata-rata <b>{fmt(lansia[older], 2)}%</b> penduduknya berusia 55–74 tahun, "
            f"dibandingkan <b>{fmt(lansia[younger], 2)}%</b> pada {size[younger]} kelurahan lainnya.",
            unsafe_allow_html=True)
        st.caption("Pemisahan antarcluster masih lemah, jadi hasil dibaca sebagai pemetaan awal.")
        st.page_link("views/hasil.py", label="Lihat hasil clustering", icon=":material/arrow_forward:")

with mid:
    with st.container(border=True):
        card_title("Profil usia rata-rata", "Proporsi penduduk menurut kelompok usia (%)")
        g = grouped(res).groupby(res.cluster).mean()
        fig = go.Figure()
        for c, col in [(older, C_TUA), (younger, C_MUDA)]:
            fig.add_bar(x=list(g.columns), y=g.loc[c], name=NAMA[c], marker_color=col,
                        text=[fmt(v) for v in g.loc[c]], textposition="outside",
                        hovertemplate="%{x} tahun: %{y:.2f}%<extra>" + NAMA[c] + "</extra>")
        fig.update_layout(barmode="group", yaxis=dict(range=[0, 44], ticksuffix="%"), xaxis_title="Kelompok usia (tahun)")
        chart(fig, height=270, margin=dict(l=0, r=0, t=34, b=0))

with right:
    with st.container(border=True):
        card_title("Komposisi cluster", f"Dari {n} kelurahan tahun 2016")
        for c, col in [(older, C_TUA), (younger, C_MUDA)]:
            progress(f"Cluster {c} · {NAMA[c].lower()}", size[c], n, col,
                     note=f"{size[c]} kelurahan · {fmt(size[c] / n * 100)}%")
        st.divider()
        card_title("Kualitas pemisahan")
        progress("Silhouette Score", best.silhouette, 1, C_TUA, note=f"{fmt(best.silhouette, 3)} dari 1")
        st.caption("0,26–0,50 tergolong struktur lemah (Kaufman & Rousseeuw, 1990).")

st.write("")
st.markdown("### Alur analisis (CRISP-DM)")
steps = [("Business Understanding", "Tujuan dan 6 kriteria keberhasilan"),
         ("Data Understanding", "Duplikat, label, kelengkapan data"),
         ("Data Preparation", "14 proporsi usia + rasio jenis kelamin"),
         ("Modeling", f"K-Means k = 2–6, terpilih k = {k_best}"),
         ("Evaluation", "Elbow, Silhouette, DBI, cek silang 2013"),
         ("Deployment", "Aplikasi Streamlit ini")]
cols = st.columns(6)
for i, (col, (t, d)) in enumerate(zip(cols, steps), start=1):
    col.markdown(f'<div class="step"><div class="num">{i}</div><br><b>{t}</b><p>{d}</p></div>', unsafe_allow_html=True)

st.write("")
with st.expander("Tim penyusun"):
    st.markdown(f"**{P['kelompok']}** · {P['mata_kuliah']}")
    for person in P["anggota"]:
        st.markdown("- " + person)
    st.caption("Dosen pengampu: " + P["dosen"])
