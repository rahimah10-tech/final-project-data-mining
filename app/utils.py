"""Pemuat data, konstanta, dan perhitungan turunan untuk seluruh halaman."""
from pathlib import Path
import numpy as np, pandas as pd, streamlit as st
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# === ISI DI SINI: identitas proyek untuk halaman Beranda ===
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
AGE_COLS = [f"share_{a}" for a in ["5-9","10-14","15-19","20-24","25-29","30-34","35-39",
            "40-44","45-49","50-54","55-59","60-64","65-69","70-74"]]
FEATURES = AGE_COLS + ["sex_ratio"]
OLD_COLS = AGE_COLS[-4:]  # 55-74
KEY = ["nama_kabupaten_kota", "nama_kecamatan", "nama_kelurahan"]
LBL = {c: c.replace("share_", "").replace("-", "–") for c in AGE_COLS}
COLOR = {"0": "#1f5f9e", "1": "#e07b39"}


@st.cache_data
def load():
    d = DATA
    return (pd.read_csv(d / "02_fitur_kelurahan_2013_2016.csv"), pd.read_csv(d / "03_hasil_cluster_2016.csv"),
            pd.read_csv(d / "03_evaluasi_k.csv"), pd.read_csv(d / "centroids.csv").sort_values("cluster"))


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
    return out.merge(f13[KEY + ["cluster_2013"]], on=KEY)


@st.cache_data
def pca_2d():
    _, res, _, _ = load()
    p = PCA(2, random_state=42)
    Z = p.fit_transform(StandardScaler().fit_transform(res[FEATURES]))
    d = res[KEY + ["cluster"]].copy()
    d["PC1"], d["PC2"] = Z[:, 0], Z[:, 1]
    return d, p.explained_variance_ratio_


def old_share(df):
    return df[OLD_COLS].sum(axis=1)
