import pandas as pd, plotly.express as px, streamlit as st
from utils import COLOR, crosscheck, load

_, res, ev, cen = load()
st.title("Evaluasi Model")

st.header("Elbow, Silhouette, dan Davies-Bouldin")
a, b, c = st.columns(3)
for col, y, t, note in [(a, "inertia", "Elbow (inertia)", "makin rendah makin kompak"),
                        (b, "silhouette", "Silhouette", "makin tinggi makin baik"),
                        (c, "davies_bouldin", "Davies-Bouldin", "makin rendah makin baik")]:
    f = px.line(ev, x="k", y=y, markers=True, title=t)
    f.add_vline(x=2, line_dash="dot", line_color="gray")
    f.update_xaxes(dtick=1)
    col.plotly_chart(f, width="stretch")
    col.caption(note)

st.header("Tabel perbandingan k = 2 sampai 6")
st.dataframe(ev.rename(columns={"ukuran_cluster": "ukuran cluster (urut naik)"}), hide_index=True, width="stretch")

st.header("Distribusi anggota cluster")
rows = [{"k": r.k, "cluster": f"Cluster ke-{i + 1} terkecil", "anggota": int(n)}
        for r in ev.itertuples() for i, n in enumerate(str(r.ukuran_cluster).split("-"))]
st.plotly_chart(px.bar(pd.DataFrame(rows), x="k", y="anggota", color="cluster", text="anggota",
                       labels={"anggota": "Jumlah kelurahan"}), width="stretch")

st.header("Alasan memilih k = 2")
best_s = ev.loc[ev.silhouette.idxmax()]
best_d = ev.loc[ev.davies_bouldin.idxmin()]
k2 = ev[ev.k == 2].iloc[0]
st.markdown(
    f"- **Silhouette tertinggi** ada pada k = {int(best_s.k)} ({best_s.silhouette:.3f}).\n"
    f"- **Ukuran cluster seimbang**: {k2.ukuran_cluster} kelurahan. Mulai k = 3 muncul cluster kecil (24 dan 26 kelurahan pada k = 3 dan 4), "
    f"dan pada k = 5 dan 6 ada cluster beranggota 8.\n"
    f"- **Davies-Bouldin** k = 2 ({k2.davies_bouldin:.3f}) bukan yang terendah. Nilai terendah ada pada "
    f"k = {int(best_d.k)} ({best_d.davies_bouldin:.3f}), tetapi dengan cluster yang sangat kecil."
)
st.info("Kelemahan: k = 2 hanya membagi kelurahan menjadi dua kelompok besar, sehingga kurang detail. "
        "Silhouette 0,269 juga menunjukkan pemisahan cluster yang masih lemah.")

st.header("Pemeriksaan silang tahun 2013")
st.caption("Data 2013 distandardisasi dengan scaler 2016 dan ditetapkan ke centroid 2016 tanpa melatih ulang model.")
x = crosscheck()
same = (x.cluster_2016 == x.cluster_2013).mean() * 100
a, b = st.columns(2)
a.metric("Kelurahan di cluster yang sama (2013 vs 2016)", f"{same:.1f}%")
b.metric("Jumlah kelurahan berpindah", int((x.cluster_2016 != x.cluster_2013).sum()))
size = pd.DataFrame({"Cluster": [0, 1], "Anggota 2016": x.cluster_2016.value_counts().sort_index().values,
                     "Anggota 2013 (ditetapkan ke centroid 2016)": x.cluster_2013.value_counts().sort_index().reindex([0, 1], fill_value=0).values})
st.dataframe(size, hide_index=True, width="stretch")
mat = pd.crosstab(x.cluster_2013.rename("Cluster 2013"), x.cluster_2016.rename("Cluster 2016"))
st.write("Matriks perpindahan kelurahan")
st.dataframe(mat, width="stretch")
if same < 100:
    st.caption("Pola tahun 2013 tidak sepenuhnya sama dengan 2016, jadi hasil dilaporkan apa adanya.")
