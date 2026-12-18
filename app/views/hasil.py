import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from ui import C_MUDA, C_TUA, MUTED, NAVY, card_title, chart, fmt, hero, progress
from utils import AGE_COLS, GROUPS, KEY, LBL, grouped, load, old_share, pca_2d, profiles

_, res, ev, cen = load()
older, NAMA = profiles()
younger = 1 - older
WARNA = {older: C_TUA, younger: C_MUDA}
res = res.assign(cluster=res.cluster.astype(int), lansia=old_share(res) * 100)
res["Profil"] = res.cluster.map(lambda c: f"Cluster {c} · {NAMA[c]}")
n = len(res)

hero("Hasil · K-Means", "Hasil", "Pengelompokan",
     f"Model k = 2 pada data 2016. Label profil ditentukan dari rata-rata proporsi usia 55–74 tahun. "
     "Interpretasi hanya mendeskripsikan data, bukan hubungan sebab-akibat.",
     chips=[f"{n} kelurahan", "Data 2016", "k = 2"])
st.write("")

# ---------- Kartu dua cluster ----------
cols = st.columns(2)
for col, c in zip(cols, [older, younger]):
    sub = res[res.cluster == c]
    g = grouped(sub).mean()
    with col:
        with st.container(border=True):
            card_title(f"Cluster {c} · {NAMA[c]}", f"{len(sub)} kelurahan · {fmt(len(sub) / n * 100)}% dari total")
            progress("Porsi kelurahan", len(sub), n, WARNA[c])
            mm = st.columns(3)
            mm[0].metric("Usia 55–74", f"{fmt(g['55–74'], 2)}%")
            mm[1].metric("Usia 5–14", f"{fmt(g['5–14'], 2)}%")
            mm[2].metric("Rasio L/P", fmt(sub.sex_ratio.mean(), 3))

# ---------- Profil usia ----------
with st.container(border=True):
    head = st.columns([2, 1.4])
    with head[0]:
        card_title("Profil usia rata-rata tiap cluster", "Ganti tampilan untuk melihat detail atau selisihnya.")
    mode = head[1].segmented_control("Tampilan", ["4 kelompok besar", "14 kelompok 5 tahunan", "Selisih"],
                                     default="4 kelompok besar", key="hs_mode", label_visibility="collapsed") or "4 kelompok besar"
    if mode == "4 kelompok besar":
        g = grouped(res).groupby(res.cluster).mean()
        fig = go.Figure()
        for c in [older, younger]:
            fig.add_bar(x=list(g.columns), y=g.loc[c], name=f"Cluster {c} · {NAMA[c]}", marker_color=WARNA[c],
                        text=[f"{fmt(v)}%" for v in g.loc[c]], textposition="outside",
                        hovertemplate="Usia %{x}: %{y:.2f}%<extra></extra>")
        fig.update_layout(barmode="group", xaxis_title="Kelompok usia (tahun)", yaxis=dict(range=[0, 44], ticksuffix="%"))
    elif mode == "14 kelompok 5 tahunan":
        cs = cen.set_index("cluster")[AGE_COLS] * 100
        fig = go.Figure()
        for c in [older, younger]:
            fig.add_scatter(x=[LBL[a] for a in AGE_COLS], y=cs.loc[c], name=f"Cluster {c} · {NAMA[c]}", mode="lines+markers",
                            line=dict(color=WARNA[c], width=3), marker=dict(size=8, line=dict(color="white", width=2)),
                            hovertemplate="Usia %{x}: %{y:.2f}%<extra></extra>")
        fig.update_layout(hovermode="x unified", xaxis_title="Kelompok usia (tahun)", yaxis=dict(title="Proporsi (%)", ticksuffix="%"))
    else:
        cs = cen.set_index("cluster")[AGE_COLS] * 100
        diff = cs.loc[older] - cs.loc[younger]
        fig = go.Figure(go.Bar(
            x=[LBL[a] for a in AGE_COLS], y=diff, marker_color=[C_TUA if v > 0 else C_MUDA for v in diff],
            text=[f"{'+' if v > 0 else ''}{fmt(v, 2)}" for v in diff], textposition="outside",
            hovertemplate="Usia %{x}: selisih %{y:.2f} poin persen<extra></extra>"))
        fig.add_hline(y=0, line_color=NAVY, line_width=1)
        fig.update_layout(xaxis_title="Kelompok usia (tahun)",
                          yaxis=dict(title=f"Cluster {older} dikurangi Cluster {younger} (poin %)"), showlegend=False)
        st.caption(f"Batang biru tua: proporsi lebih tinggi di Cluster {older} ({NAMA[older].lower()}). "
                   f"Batang biru muda: lebih tinggi di Cluster {younger} ({NAMA[younger].lower()}).")
    chart(fig, height=360)

left, right = st.columns([1.25, 1])
with left:
    with st.container(border=True):
        pc, var = pca_2d()
        pc["Profil"] = pc.cluster.astype(int).map(lambda c: f"Cluster {c} · {NAMA[c]}")
        pc["Kelurahan"] = pc.nama_kelurahan.str.title()
        card_title("Peta sebaran cluster (PCA)",
                   f"Setiap titik = satu kelurahan. Dua komponen menjelaskan {fmt(sum(var) * 100)}% variasi fitur.")
        fig = px.scatter(pc, x="PC1", y="PC2", color="Profil", hover_name="Kelurahan",
                         color_discrete_map={f"Cluster {c} · {NAMA[c]}": WARNA[c] for c in (0, 1)},
                         hover_data={"nama_kecamatan": True, "lansia": ":.2f", "PC1": False, "PC2": False, "Profil": False},
                         labels={"PC1": f"PC1 ({fmt(var[0] * 100)}%)", "PC2": f"PC2 ({fmt(var[1] * 100)}%)",
                                 "nama_kecamatan": "Kecamatan", "lansia": "Usia 55–74 (%)"})
        fig.update_traces(marker=dict(size=9, opacity=.85, line=dict(color="white", width=1)))
        chart(fig, height=380)

with right:
    with st.container(border=True):
        card_title("Komposisi cluster per kota/kabupaten", "Persentase kelurahan di setiap wilayah")
        dist = pd.crosstab(res.nama_kabupaten_kota.str.title(), res.cluster)
        pct = dist.div(dist.sum(axis=1), axis=0) * 100
        pct = pct.sort_values(older)
        fig = go.Figure()
        for c in [older, younger]:
            fig.add_bar(y=pct.index, x=pct[c], orientation="h", name=f"Cluster {c} · {NAMA[c]}", marker_color=WARNA[c],
                        text=[f"{fmt(v, 0)}%" for v in pct[c]], textposition="inside",
                        insidetextfont=dict(color="white" if c == older else NAVY),
                        customdata=dist[c].reindex(pct.index),
                        hovertemplate="%{y}<br>%{x:.1f}% (%{customdata} kelurahan)<extra></extra>")
        fig.update_layout(barmode="stack", xaxis=dict(range=[0, 100], ticksuffix="%", title=""), yaxis_title="", bargap=.35)
        chart(fig, height=380)

# ---------- Profil satu kelurahan ----------
with st.container(border=True):
    card_title("Bandingkan satu kelurahan dengan rata-rata clusternya",
               "Pilih kelurahan untuk melihat posisinya terhadap kedua profil.")
    opsi = res.sort_values("nama_kelurahan")
    label = opsi.nama_kelurahan.str.title() + " · " + opsi.nama_kecamatan.str.title()
    pilih = st.selectbox("Kelurahan", label.tolist(), index=label.tolist().index(label[opsi.nama_kelurahan == "GLODOK"].iloc[0])
                         if (opsi.nama_kelurahan == "GLODOK").any() else 0, key="hs_kel")
    row = opsi[label == pilih].iloc[0]
    cs = cen.set_index("cluster")[AGE_COLS] * 100
    a, b = st.columns([1, 2.6])
    with a:
        st.metric("Masuk ke", f"Cluster {row.cluster}", NAMA[int(row.cluster)], delta_color="off", delta_arrow="off")
        st.metric("Usia 55–74", f"{fmt(row.lansia, 2)}%",
                  f"{fmt(row.lansia - res[res.cluster == row.cluster].lansia.mean(), 2)} poin dari rata-rata cluster",
                  delta_color="off", delta_arrow="off")
        st.metric("Penduduk 5–74 tahun", fmt(row.total_5_74, 0))
    with b:
        fig = go.Figure()
        for c in [older, younger]:
            fig.add_scatter(x=[LBL[x] for x in AGE_COLS], y=cs.loc[c], name=f"Rata-rata Cluster {c}", mode="lines",
                            line=dict(color=WARNA[c], width=2, dash="dot"))
        fig.add_scatter(x=[LBL[x] for x in AGE_COLS], y=row[AGE_COLS].astype(float) * 100, name=row.nama_kelurahan.title(),
                        mode="lines+markers", line=dict(color="#F59E0B", width=3),
                        marker=dict(size=8, line=dict(color="white", width=2)))
        fig.update_layout(hovermode="x unified", xaxis_title="Kelompok usia (tahun)", yaxis=dict(title="Proporsi (%)", ticksuffix="%"))
        fig.update_traces(hovertemplate="%{y:.2f}%")
        chart(fig, height=320)

# ---------- Tabel dan unduh ----------
with st.container(border=True):
    top = st.columns([2, 1.3, 1.3])
    with top[0]:
        card_title("Daftar kelurahan", "Cari, saring, lalu unduh hasilnya.")
    q = top[1].text_input("Cari", placeholder="kelurahan, kecamatan, atau kota", key="hs_q")
    opt = top[2].pills("Cluster", [older, younger], selection_mode="multi", default=[older, younger],
                       format_func=lambda c: f"Cluster {c} · {NAMA[c].split()[-1]}", key="hs_c") or []
    t = res[res.cluster.isin(opt)][KEY + ["cluster", "total_5_74", "lansia"]]
    if q:
        t = t[t[KEY].apply(lambda s: s.str.contains(q, case=False, na=False)).any(axis=1)]
    t = t.rename(columns={"nama_kabupaten_kota": "Kota/kab.", "nama_kecamatan": "Kecamatan", "nama_kelurahan": "Kelurahan",
                          "cluster": "Cluster", "total_5_74": "Penduduk 5–74", "lansia": "Usia 55–74 (%)"})
    st.dataframe(t.reset_index(drop=True), hide_index=True, width="stretch", height=340,
                 column_config={"Usia 55–74 (%)": st.column_config.ProgressColumn(format="%.2f%%", min_value=0, max_value=26),
                                "Penduduk 5–74": st.column_config.NumberColumn(format="localized")})
    st.caption(f"{len(t)} kelurahan ditampilkan.")
    st.download_button("Unduh hasil (CSV)", t.to_csv(index=False).encode(), "kelurahan_cluster_2016.csv", "text/csv",
                       icon=":material/download:")
