import pandas as pd, plotly.express as px, streamlit as st
from utils import AGE_COLS, KEY, LBL, load, old_share, pca_2d

_, res, ev, cen = load()
res=res.assign(cluster=res.cluster.astype(int), lansia=old_share(res)*100)
older=int(res.groupby("cluster").lansia.mean().idxmax())
name={c:(f"Cluster {c} · profil lebih tua" if c==older else f"Cluster {c} · profil lebih muda") for c in (0,1)}

st.caption("HASIL  /  K-MEANS")
st.title("Hasil pengelompokan")
st.caption("Model k = 2 · Data tahun 2016 · 267 kelurahan")
a,b=st.columns(2)
for col,c in zip((a,b),(0,1)):
    n=int((res.cluster==c).sum())
    with col:
        col.metric(name[c],f"{n} kelurahan",f"{n/len(res)*100:.1f}% dari total")
st.plotly_chart(px.bar(res.cluster.map(name).value_counts().rename_axis("Profil").reset_index(name="Kelurahan"),
    x="Profil",y="Kelurahan",text="Kelurahan"),width="stretch")

st.subheader("Rata-rata proporsi menurut kelompok usia")
long=cen.melt(id_vars="cluster",value_vars=AGE_COLS,var_name="usia",value_name="Proporsi")
long["usia"]=long.usia.map(LBL)
long["Profil"]=long.cluster.map(name)
st.plotly_chart(px.bar(long,x="usia",y="Proporsi",color="Profil",barmode="group",
    labels={"usia":"Kelompok usia"}),width="stretch")

st.subheader("Peta sebaran cluster (PCA)")
pc,var=pca_2d()
pc["Profil"]=pc.cluster.astype(int).map(name)
f=px.scatter(pc,x="PC1",y="PC2",color="Profil",hover_name="nama_kelurahan",
    hover_data=["nama_kecamatan","nama_kabupaten_kota"],
    labels={"PC1":f"PC1 ({var[0]*100:.1f}%)","PC2":f"PC2 ({var[1]*100:.1f}%)"})
st.plotly_chart(f,width="stretch")
st.caption(f"Dua komponen PCA menjelaskan {sum(var)*100:.1f}% variasi fitur.")

st.subheader("Gambaran tiap profil")
diff=cen.set_index("cluster")[AGE_COLS].loc[older]-cen.set_index("cluster")[AGE_COLS].loc[1-older]
higher=[LBL[c] for c in AGE_COLS if diff[c]>0]
lower=[LBL[c] for c in AGE_COLS if diff[c]<0]
cs=cen.set_index("cluster")
a,b=st.columns(2)
with a:
    with st.container(border=True):
        st.markdown(f"**{name[older]}**")
        st.metric("Rata-rata proporsi usia 55–74",f"{res[res.cluster==older].lansia.mean():.2f}%")
        st.caption("Proporsi lebih tinggi pada kelompok usia: "+", ".join(higher)+".")
with b:
    with st.container(border=True):
        st.markdown(f"**{name[1-older]}**")
        st.metric("Rata-rata proporsi usia 55–74",f"{res[res.cluster==1-older].lansia.mean():.2f}%")
        st.caption("Proporsi lebih tinggi pada kelompok usia: "+", ".join(lower)+".")

st.caption(f"Rasio laki-laki/perempuan rata-rata: Cluster 0 = {cs.loc[0,'sex_ratio']:.3f}; Cluster 1 = {cs.loc[1,'sex_ratio']:.3f}.")
st.caption("Label profil ditentukan dari rata-rata proporsi usia 55–74. Interpretasi hanya mendeskripsikan data, bukan sebab-akibat.")

with st.expander("Distribusi per kota/kabupaten"):
    dist=res.groupby(["nama_kabupaten_kota","cluster"]).size().reset_index(name="Kelurahan")
    dist["Profil"]=dist.cluster.map(name)
    st.plotly_chart(px.bar(dist,x="nama_kabupaten_kota",y="Kelurahan",color="Profil",text="Kelurahan"),width="stretch")

st.subheader("Cari kelurahan")
q=st.text_input("Nama kelurahan, kecamatan, atau kota/kabupaten")
opt=st.multiselect("Profil", [0,1], default=[0,1], format_func=lambda c:name[c])
t=res[res.cluster.isin(opt)][KEY+["cluster","total_5_74","lansia"]].rename(columns={"lansia":"Proporsi usia 55–74 (%)"})
if q:
    t=t[t[KEY].apply(lambda s:s.str.contains(q,case=False,na=False)).any(axis=1)]
t["Proporsi usia 55–74 (%)"]=t["Proporsi usia 55–74 (%)"].round(2)
st.dataframe(t.reset_index(drop=True),hide_index=True,width="stretch",height=360)
st.download_button("Unduh hasil CSV",t.to_csv(index=False).encode(),"kelurahan_cluster_2016.csv","text/csv")
