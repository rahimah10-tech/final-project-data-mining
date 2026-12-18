"""Pemuat data, konstanta, dan perhitungan turunan untuk seluruh halaman."""
from pathlib import Path
import numpy as np, pandas as pd, streamlit as st
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# === Identitas proyek untuk halaman Ringkasan ===
PROJECT = {
    "judul": "Pengelompokan Kelurahan di DKI Jakarta Berdasarkan Profil Usia Penduduk 5–74 Tahun pada 2016 Menggunakan K-Means",
    "mata_kuliah": "Data Mining",
    "kelompok": "Kelompok 6",
    "anggota": [
        "MOCHAMAD RICO ANDREANO (24082010005)",
        "ARGA DWI PRASTYO (24082010035)",
        "RAHIMAH (24082010036)",
    ],
    "dosen": "Anindo Saka Fitri, S.Kom., M.Kom. dan Abdul Rezha Efrat Najaf, S.Kom., M.Kom.",
}

DATA = Path(__file__).parent / "data"
AGES = ["5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39",
        "40-44", "45-49", "50-54", "55-59", "60-64", "65-69", "70-74"]
AGE_COLS = [f"share_{a}" for a in AGES]
FEATURES = AGE_COLS + ["sex_ratio"]
OLD_COLS = AGE_COLS[-4:]  # 55-74
KEY = ["nama_kabupaten_kota", "nama_kecamatan", "nama_kelurahan"]
LBL = {c: c.replace("share_", "").replace("-", "–") for c in AGE_COLS}

# Kelompok usia besar yang dipakai di laporan (Tabel 3.3 dan 3.9)
GROUPS = {"5–14": ["5-9", "10-14"],
          "15–34": ["15-19", "20-24", "25-29", "30-34"],
          "35–54": ["35-39", "40-44", "45-49", "50-54"],
          "55–74": ["55-59", "60-64", "65-69", "70-74"]}

# Kriteria Business Understanding: tidak boleh ada cluster di bawah 5% dari jumlah kelurahan
BATAS_MIN = 0.05

# Jumlah baris per tahap pengolahan (output notebook Langkah 1 dan 2; Tabel 3.5 laporan).
# File mentah tidak ikut disimpan di repo, jadi angkanya dicatat di sini.
PIPELINE = [
    ("Data mentah", 34176),
    ("Hapus duplikat", 20753),
    ("Hapus tahun 2014–2015", 16649),
    ("Batasi usia 5–74", 14952),
    ("Tabel fitur (kelurahan × tahun)", 534),
]
RAW_INFO = {"baris": 34176, "kolom": 9, "duplikat": 13423,
            "per_tahun": {2013: 8369, 2014: 3103, 2015: 1001, 2016: 8280}, "harapan": 8544}


@st.cache_data
def load():
    d = DATA
    return (pd.read_csv(d / "02_fitur_kelurahan_2013_2016.csv"), pd.read_csv(d / "03_hasil_cluster_2016.csv"),
            pd.read_csv(d / "03_evaluasi_k.csv"), pd.read_csv(d / "centroids.csv").sort_values("cluster"))


def grouped(df):
    """Proporsi (%) untuk 4 kelompok usia besar."""
    return pd.DataFrame({g: df[[f"share_{a}" for a in ages]].sum(axis=1) * 100 for g, ages in GROUPS.items()},
                        index=df.index)


def old_share(df):
    return df[OLD_COLS].sum(axis=1)


@st.cache_data
def profiles():
    """Nama profil per cluster (ditentukan dari data, bukan ditulis manual)."""
    _, res, _, _ = load()
    lansia = old_share(res).groupby(res.cluster).mean()
    older = int(lansia.idxmax())
    return older, {older: "Profil lebih tua", 1 - older: "Profil lebih muda"}


@st.cache_data
def crosscheck():
    """Tetapkan data 2013 ke centroid 2016 memakai scaler 2016 (tanpa melatih ulang)."""
    feat, res, _, cen = load()
    sc = StandardScaler().fit(res[FEATURES])
    C = sc.transform(cen[FEATURES])
    f13 = feat[feat.tahun == 2013].copy()
    X = sc.transform(f13[FEATURES])
    f13["cluster_2013"] = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(2), axis=1)
    out = res[KEY + ["cluster"]].rename(columns={"cluster": "cluster_2016"})
    return out.merge(f13[KEY + ["cluster_2013"]], on=KEY), f13


@st.cache_data
def pca_2d():
    _, res, _, _ = load()
    p = PCA(2, random_state=42)
    Z = p.fit_transform(StandardScaler().fit_transform(res[FEATURES]))
    d = res[KEY + ["cluster", "total_5_74"]].copy()
    d["PC1"], d["PC2"] = Z[:, 0], Z[:, 1]
    d["lansia"] = old_share(res).values * 100
    return d, p.explained_variance_ratio_


@st.cache_data
def k_decision():
    """Tabel 3.10: ukuran cluster terkecil per k dan keputusan berdasarkan aturan 5%."""
    _, res, ev, _ = load()
    n = len(res)
    t = ev.copy()
    t["terkecil"] = t.ukuran_cluster.astype(str).str.split("-").map(lambda s: min(int(v) for v in s))
    t["persen_terkecil"] = t.terkecil / n * 100
    t["lolos"] = t.terkecil >= BATAS_MIN * n
    k_best = int(t[t.lolos].sort_values("silhouette", ascending=False).iloc[0].k)
    best = t.set_index("k").loc[k_best]

    def why(r):
        if r.k == k_best:
            return "Dipilih: Silhouette tertinggi dan tidak ada cluster di bawah 5%"
        if not r.lolos:
            return "Tidak dipilih: ada cluster di bawah 5%"
        if r.davies_bouldin > best.davies_bouldin:
            return f"Tidak dipilih: Silhouette dan DBI lebih buruk daripada k = {k_best}"
        return f"Tidak dipilih: DBI hanya sedikit lebih baik, Silhouette jauh lebih rendah"
    t["keputusan"] = t.apply(why, axis=1)
    return t, k_best, BATAS_MIN * n
