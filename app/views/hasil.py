import pandas as pd, plotly.express as px, streamlit as st
from utils import AGE_COLS, COLOR, KEY, LBL, OLD_COLS, load, old_share, pca_2d

_, res, ev, cen = load()
res = res.assign(cluster=res.cluster.astype(int), lansia=old_share(res) * 100)
older = int(res.groupby("cluster").lansia.mean().idxmax())
name = {c: f"Cluster {c}" + (" (profil lebih tua)" if c == older else " (profil lebih muda)") for c in (0, 1)}

st.title("Hasil Clustering (k = 2)")
a, b = st.columns(2)
for col, c in zip((a, b), (0, 1)):
    n = (res.cluster == c).sum()
    col.metric(name[c], f"{n} kelurahan", f"{n / len(res) * 100:.1f}% dari total", delta_color="off")
st.plotly_chart(px.bar(res.cluster.map(name).value_counts().rename_axis("cluster").reset_index(name="n"),
                       x="cluster", y="n", text="n", labels={"n": "Jumlah kelurahan", "cluster": ""}), width="stretch")

st.header("Profil khas tiap cluster")
long = cen.melt(id_vars="cluster", value_vars=AGE_COLS, var_name="usia", value_name="rata-rata proporsi")
long["usia"] = long.usia.map(LBL)
long["cluster"] = long.cluster.map(name)
st.plotly_chart(px.bar(long, x="usia", y="rata-rata proporsi", color="cluster", barmode="group"), width="stretch")

st.subheader("Scatter PCA 2D")
pc, var = pca_2d()
pc["cluster"] = pc.cluster.astype(int).map(name)
f = px.scatter(pc, x="PC1", y="PC2", color="cluster", hover_name="nama_kelurahan",
               hover_data=["nama_kecamatan", "nama_kabupaten_kota"],
               labels={"PC1": f"PC1 ({var[0] * 100:.1f}%)", "PC2": f"PC2 ({var[1] * 100:.1f}%)"})
st.plotly_chart(f, width="stretch")
st.caption(f"Dua komponen utama menjelaskan {sum(var) * 100:.1f}% varians fitur terstandardisasi.")

st.header("Interpretasi karakteristik cluster")
diff = (cen.set_index("cluster")[AGE_COLS].loc[older] - cen.set_index("cluster")[AGE_COLS].loc[1 - older])
hi = [LBL[c] for c in AGE_COLS if diff[c] > 0]
lo = [LBL[c] for c in AGE_COLS if diff[c] < 0]
cs = cen.set_index("cluster")
st.markdown(
    f"- **{name[older]}**: proporsi lebih tinggi pada usia {hi[0]} sampai {hi[-1]} tahun. "
    f"Rata-rata proporsi usia 55–74 sebesar {res[res.cluster == older].lansia.mean():.2f}%.\n"
    f"- **{name[1 - older]}**: proporsi lebih tinggi pada usia {lo[0]} sampai {lo[-1]} tahun. "
    f"Rata-rata proporsi usia 55–74 sebesar {res[res.cluster == 1 - older].lansia.mean():.2f}%.\n"
    f"- Rasio jenis kelamin rata-rata: cluster 0 = {cs.loc[0, 'sex_ratio']:.3f}, cluster 1 = {cs.loc[1, 'sex_ratio']:.3f}."
)
st.caption("Ini deskripsi profil usia, bukan penjelasan sebab akibat dan bukan rekomendasi kebijakan.")

st.header("Distribusi cluster per kota/kabupaten")
dist = res.groupby(["nama_kabupaten_kota", "cluster"]).size().reset_index(name="n")
dist["cluster"] = dist.cluster.map(name)
st.plotly_chart(px.bar(dist, x="nama_kabupaten_kota", y="n", color="cluster", text="n",
                       labels={"nama_kabupaten_kota": "", "n": "Jumlah kelurahan"}), width="stretch")

st.header("Tabel kelurahan")
q = st.text_input("Cari kelurahan, kecamatan, atau kota/kabupaten")
opt = st.multiselect("Filter cluster", [0, 1], default=[0, 1], format_func=lambda c: name[c])
t = res[res.cluster.isin(opt)][KEY + ["cluster", "total_5_74", "lansia"]].rename(columns={"lansia": "proporsi_55_74_%"})
if q:
    t = t[t[KEY].apply(lambda s: s.str.contains(q, case=False)).any(axis=1)]
t["proporsi_55_74_%"] = t["proporsi_55_74_%"].round(2)
st.dataframe(t.reset_index(drop=True), width="stretch", height=380)
st.download_button("Unduh CSV", t.to_csv(index=False).encode(), "kelurahan_cluster_2016.csv", "text/csv")
