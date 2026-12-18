from pathlib import Path
import streamlit as st
from ui import apply_theme

HERE = Path(__file__).parent

st.set_page_config(
    page_title="Profil Usia Kelurahan | DKI Jakarta",
    page_icon=str(HERE / "assets" / "icon.png"),
    layout="wide",
    initial_sidebar_state="collapsed",
)
apply_theme()
st.logo(str(HERE / "assets" / "logo.png"), size="large")

pages = [
    st.Page(str(HERE / "views/beranda.py"), title="Ringkasan", icon=":material/space_dashboard:", default=True),
    st.Page(str(HERE / "views/dataset.py"), title="Dataset", icon=":material/table_view:"),
    st.Page(str(HERE / "views/eda.py"), title="Eksplorasi", icon=":material/query_stats:"),
    st.Page(str(HERE / "views/evaluasi.py"), title="Evaluasi", icon=":material/fact_check:"),
    st.Page(str(HERE / "views/hasil.py"), title="Hasil Clustering", icon=":material/hub:"),
]
st.navigation(pages, position="top").run()
