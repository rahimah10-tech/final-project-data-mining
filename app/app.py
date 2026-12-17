import streamlit as st

st.set_page_config(page_title="Klaster Kelurahan DKI Jakarta", page_icon="📍", layout="wide")
pages = [
    st.Page("views/beranda.py", title="Beranda", icon="🏠", default=True),
    st.Page("views/dataset.py", title="Dataset dan Kualitas Data", icon="🗂️"),
    st.Page("views/eda.py", title="Eksplorasi Data (EDA)", icon="🔎"),
    st.Page("views/evaluasi.py", title="Evaluasi Model", icon="📈"),
    st.Page("views/hasil.py", title="Hasil Clustering", icon="🧩"),
]
st.navigation(pages).run()
