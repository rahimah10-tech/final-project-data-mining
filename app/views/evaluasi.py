import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from ui import ACCENT, C_2013, C_2016, C_MUDA, C_TUA, MUTED, NAVY, card_title, chart, fmt, hero, note
from utils import GROUPS, crosscheck, grouped, k_decision, load, profiles

_, res, ev, cen = load()
older, NAMA = profiles()
dec, k_best, batas = k_decision()
n = len(res)

hero("Model · Evaluasi", "Evaluasi Model", "dan Pemilihan k",
     f"K-Means diuji untuk k = 2 sampai 6 pada data 2016. Jumlah cluster dipilih dengan aturan: "
     f"tidak boleh ada cluster di bawah 5% dari {n} kelurahan, lalu Silhouette tertinggi.",
     chips=[f"k terpilih = {k_best}", "random_state = 42", "n_init = 10"])
st.write("")

# ---------- Tiga ukuran evaluasi ----------
METRIK = {
    "Elbow (inertia)": ("inertia", "Lebih rendah = cluster lebih kompak. Dicari titik siku.", None, 1),
    "Silhouette Score": ("silhouette", "Lebih tinggi = pemisahan lebih baik.", "max", 3),
    "Davies-Bouldin Index": ("davies_bouldin", "Lebih rendah = cluster lebih kompak dan terpisah.", "min", 3),
}
with st.container(border=True):
    head = st.columns([2, 2])
    with head[0]:
        card_title("Ukuran evaluasi untuk setiap k", "Pilih ukuran yang ingin dilihat. Titik oranye = k terpilih.")
    pilih = head[1].segmented_control("Ukuran", list(METRIK), default="Silhouette Score", key="ev_metric",
                                      label_visibility="collapsed") or "Silhouette Score"
    kol, ket, terbaik, des = METRIK[pilih]
    fig = go.Figure(go.Scatter(
        x=ev.k, y=ev[kol], mode="lines+markers+text", line=dict(color=C_TUA, width=3),
        marker=dict(size=11, color=C_TUA, line=dict(color="white", width=2)),
        text=[fmt(v, des) for v in ev[kol]], textposition="top center", textfont=dict(color=NAVY),
        hovertemplate="k = %{x}<br>" + pilih + ": %{y}<extra></extra>"))
    row = ev[ev.k == k_best].iloc[0]
    fig.add_scatter(x=[k_best], y=[row[kol]], mode="markers", marker=dict(size=20, color="rgba(0,0,0,0)",
                    line=dict(color=ACCENT, width=3)), hoverinfo="skip", showlegend=False)
    if terbaik:
        kb = int(ev.loc[ev[kol].idxmax() if terbaik == "max" else ev[kol].idxmin(), "k"])
        fig.add_annotation(x=kb, y=ev.loc[ev.k == kb, kol].iloc[0], text="nilai terbaik", showarrow=True,
                           arrowcolor=MUTED, ax=0, ay=48, font=dict(color=MUTED, size=11),
                           bgcolor="white", borderpad=3)
    pad = (ev[kol].max() - ev[kol].min()) * .25
    fig.update_layout(showlegend=False, xaxis=dict(title="Jumlah cluster (k)", dtick=1),
                      yaxis=dict(title=pilih, range=[ev[kol].min() - pad, ev[kol].max() + pad]))
    chart(fig, height=330)
    st.caption(ket)

left, right = st.columns([1.1, 1])
with left:
    with st.container(border=True):
        card_title("Ukuran cluster terkecil untuk setiap k",
                   f"Garis oranye = batas 5% ({fmt(batas, 1)} kelurahan). Batang di bawah garis gagal kriteria.")
        fig = go.Figure(go.Bar(
            x=dec.k.astype(str), y=dec.terkecil,
            marker_color=[C_TUA if ok else C_2013 for ok in dec.lolos],
            customdata=dec.ukuran_cluster,
            hovertemplate="k = %{x}<br>Cluster terkecil: %{y} kelurahan<br>Semua ukuran: %{customdata}<extra></extra>"))
        fig.add_hline(y=batas, line_dash="dash", line_color=ACCENT, line_width=2)
        for kk, t_, p_ in zip(dec.k.astype(str), dec.terkecil, dec.persen_terkecil):
            # label diletakkan di atas garis batas agar tidak tertimpa garis
            fig.add_annotation(x=kk, y=max(t_, batas), text=f"{t_} ({fmt(p_)}%)", showarrow=False, yshift=12,
                               font=dict(color=NAVY, size=12))
        fig.update_layout(xaxis_title="Jumlah cluster (k)", yaxis=dict(title="Kelurahan", range=[0, dec.terkecil.max() * 1.2]))
        chart(fig, height=330)

with right:
    with st.container(key="sorotan2"):
        st.caption("MENGAPA k = 2?")
        st.markdown(f"### Silhouette tertinggi: {fmt(row.silhouette, 3)}")
        st.markdown(
            f"- k = 5 dan 6 punya DBI terbaik, tetapi ada cluster berisi hanya 8 kelurahan (3,0%).\n"
            f"- k = 4 tidak punya cluster kecil dan DBI-nya sedikit lebih baik (1,386 vs 1,407), "
            f"tetapi Silhouette turun ke 0,215, nilai terendah.\n"
            f"- k = 3 lebih buruk pada Silhouette maupun DBI.")
        st.caption("Silhouette 0,269 tergolong struktur lemah, jadi hasil dibaca sebagai pemetaan awal.")

with st.container(border=True):
    card_title("Ringkasan pertimbangan pemilihan k", "Tabel 3.10 pada laporan")
    t = dec[["k", "silhouette", "davies_bouldin", "inertia", "ukuran_cluster", "persen_terkecil", "keputusan"]].rename(columns={
        "silhouette": "Silhouette", "davies_bouldin": "DBI", "inertia": "Inertia",
        "ukuran_cluster": "Ukuran cluster", "persen_terkecil": "Cluster terkecil (%)", "keputusan": "Keputusan"})
    st.dataframe(t, hide_index=True, width="stretch",
                 column_config={"Silhouette": st.column_config.ProgressColumn(format="%.3f", min_value=0, max_value=.3),
                                "DBI": st.column_config.NumberColumn(format="%.3f"),
                                "Inertia": st.column_config.NumberColumn(format="%.1f"),
                                "Cluster terkecil (%)": st.column_config.NumberColumn(format="%.1f%%"),
                                "Keputusan": st.column_config.TextColumn(width="large")})

# ---------- Cek silang 2013 ----------
st.write("")
st.markdown("### Pemeriksaan silang dengan data 2013")
st.caption("Data 2013 dinilai memakai scaler dan centroid model 2016, tanpa melatih ulang model.")
x, f13 = crosscheck()
same = int((x.cluster_2016 == x.cluster_2013).sum())
n13 = x.cluster_2013.value_counts()
m = st.columns(4)
m[0].metric(":material/check_circle: Tetap di cluster sama", f"{same} kelurahan", f"{fmt(same / len(x) * 100)}%", delta_color="off", delta_arrow="off")
m[1].metric(":material/swap_horiz: Pindah cluster", f"{len(x) - same} kelurahan", f"{fmt((len(x) - same) / len(x) * 100)}%", delta_color="off", delta_arrow="off")
m[2].metric(f":material/elderly: {NAMA[older]} 2013", f"{n13.get(older, 0)} kelurahan",
            f"2016: {int((res.cluster == older).sum())}", delta_color="off", delta_arrow="off")
m[3].metric(f":material/group: {NAMA[1 - older]} 2013", f"{n13.get(1 - older, 0)} kelurahan",
            f"2016: {int((res.cluster == 1 - older).sum())}", delta_color="off", delta_arrow="off")

a, b = st.columns([1, 1.25])
with a:
    with st.container(border=True):
        card_title("Perpindahan cluster 2016 → 2013", "Angka = jumlah kelurahan. Diagonal = tetap di cluster yang sama.")
        mat = pd.crosstab(x.cluster_2016, x.cluster_2013).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
        lab = [f"C{c} · {NAMA[c].split()[-1]}" for c in [0, 1]]
        fig = go.Figure(go.Heatmap(
            z=mat.values, x=lab, y=lab, text=mat.values, texttemplate="%{text}", textfont=dict(size=18),
            colorscale=[[0, "#EEF3FF"], [1, C_TUA]], showscale=False, xgap=4, ygap=4,
            hovertemplate="2016: %{y}<br>2013: %{x}<br>%{z} kelurahan<extra></extra>"))
        fig.update_layout(xaxis=dict(title="Cluster tahun 2013", side="bottom"),
                          yaxis=dict(title="Cluster tahun 2016", autorange="reversed"))
        chart(fig, height=320)

with b:
    with st.container(border=True):
        card_title("Profil rata-rata cluster: 2016 vs 2013", "Pilih cluster untuk membandingkan komposisi usianya.")
        c = st.segmented_control("Cluster", [0, 1], default=older, format_func=lambda c: f"Cluster {c} · {NAMA[c]}",
                                 key="ev_cluster", label_visibility="collapsed")
        c = older if c is None else c
        p16 = grouped(res[res.cluster == c]).mean()
        p13 = grouped(f13[f13.cluster_2013 == c]).mean()
        fig = go.Figure()
        for y, p, col in [("2016", p16, C_2016), ("2013", p13, C_2013)]:
            fig.add_bar(x=list(GROUPS), y=p.values, name=y, marker_color=col,
                        text=[fmt(v) for v in p.values], textposition="outside",
                        hovertemplate="Usia %{x}: %{y:.2f}%<extra>" + y + "</extra>")
        fig.update_layout(barmode="group", xaxis_title="Kelompok usia (tahun)", yaxis=dict(range=[0, 44], ticksuffix="%"))
        chart(fig, height=270, margin=dict(l=0, r=0, t=30, b=0))

note("Cluster yang sama pada 2013 berisi kelurahan dengan porsi usia lanjut yang jauh lebih besar daripada 2016. "
     "Perubahan sebesar itu dalam tiga tahun lebih mungkin berasal dari pencatatan data 2013 daripada perubahan "
     "demografis, sehingga cek silang ini <b>belum membuktikan</b> bahwa pola cluster stabil antartahun.")
