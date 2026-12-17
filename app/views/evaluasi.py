import pandas as pd, plotly.express as px, streamlit as st
from utils import crosscheck, load

_, res, ev, cen = load()
st.caption("MODEL  /  EVALUASI")
st.title("Evaluasi model")
st.write("Perbandingan K-Means untuk jumlah cluster k = 2 sampai 6.")

cols=st.columns(3)
for col,y,title,note in [
    (cols[0],"inertia","Elbow","Lebih rendah menunjukkan cluster lebih kompak."),
    (cols[1],"silhouette","Silhouette","Lebih tinggi menunjukkan pemisahan lebih baik."),
    (cols[2],"davies_bouldin","Davies-Bouldin","Lebih rendah menunjukkan cluster lebih baik.")
]:
    f=px.line(ev,x="k",y=y,markers=True,title=title)
    f.add_vline(x=2,line_dash="dot",line_color="#c58bd5")
    f.update_xaxes(dtick=1)
    col.plotly_chart(f,width="stretch")
    col.caption(note)

st.subheader("Perbandingan hasil")
st.dataframe(ev.rename(columns={"ukuran_cluster":"Ukuran cluster (urut naik)"}),hide_index=True,width="stretch")
rows=[{"k":r.k,"Kelompok":f"Cluster {i+1} terkecil","Kelurahan":int(n)}
      for r in ev.itertuples() for i,n in enumerate(str(r.ukuran_cluster).split("-"))]
st.plotly_chart(px.bar(pd.DataFrame(rows),x="k",y="Kelurahan",color="Kelompok",text="Kelurahan"),width="stretch")

k2=ev[ev.k==2].iloc[0]
best_s=ev.loc[ev.silhouette.idxmax()]
best_d=ev.loc[ev.davies_bouldin.idxmin()]
st.subheader("Mengapa k = 2?")
a,b,c=st.columns(3)
a.metric("Silhouette k=2",f"{k2.silhouette:.3f}")
b.metric("Anggota cluster",str(k2.ukuran_cluster))
c.metric("DBI k=2",f"{k2.davies_bouldin:.3f}")
st.markdown(
    f"k = 2 dipilih karena memiliki Silhouette tertinggi ({best_s.silhouette:.3f}) dan ukuran cluster yang relatif seimbang (110 dan 157 kelurahan). "
    f"DBI k = 2 sebesar {k2.davies_bouldin:.3f}, bukan yang terendah; nilai terendah terdapat pada k = {int(best_d.k)} ({best_d.davies_bouldin:.3f})."
)
st.info("Keterbatasan: dua cluster memberi pembagian yang masih kasar. Silhouette 0,269 menunjukkan pemisahan cluster belum kuat.")

st.subheader("Pemeriksaan silang tahun 2013")
st.caption("Data 2013 dipetakan ke centroid model 2016 tanpa melatih ulang model.")
x=crosscheck()
same=(x.cluster_2016==x.cluster_2013).sum()
a,b=st.columns(2)
a.metric("Tetap di cluster yang sama",f"{same} / {len(x)} ({same/len(x)*100:.1f}%)")
b.metric("Berpindah cluster",int((x.cluster_2016!=x.cluster_2013).sum()))
size=pd.DataFrame({"Cluster":[0,1],
    "Anggota 2016":x.cluster_2016.value_counts().sort_index().values,
    "Anggota 2013":x.cluster_2013.value_counts().sort_index().reindex([0,1],fill_value=0).values})
st.dataframe(size,hide_index=True,width="stretch")
mat=pd.crosstab(x.cluster_2013.rename("Cluster 2013"),x.cluster_2016.rename("Cluster 2016"))
st.caption("Matriks perpindahan")
st.dataframe(mat,width="stretch")
st.caption("Hasil ini menunjukkan pola pengelompokan 2013 tidak sepenuhnya bertahan pada 2016.")
