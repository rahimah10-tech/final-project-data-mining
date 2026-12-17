import streamlit as st

st.set_page_config(
    page_title="Profil Usia Kelurahan | DKI Jakarta",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --bg:#101014; --panel:#1a191f; --panel2:#211e27; --line:#37313d; --muted:#aaa3b1; --accent:#c58bd5; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(ellipse at 82% 0%, #302235 0%, #17151b 35%, #101014 75%); color:#f5f1f7; }
[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1440px; padding-top:2rem; padding-bottom:2rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; letter-spacing:-.035em; color:#faf7fc; }
h1 { font-size:2rem !important; font-weight:800 !important; }
h2 { font-size:1.22rem !important; font-weight:700 !important; margin-top:1.2rem !important; }
h3 { font-size:1rem !important; font-weight:700 !important; }
p,li { color:#d6d0db; }
[data-testid="stCaptionContainer"] p { color:var(--muted); font-size:.82rem; }
[data-testid="stSidebar"] { background:#111015; border-right:1px solid #302b35; }
[data-testid="stSidebar"] * { color:#e8e1eb; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#a9a1ae; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#24212a,#19171e); border:1px solid #39323f; border-radius:15px; padding:16px 18px; }
[data-testid="stMetricLabel"] { color:#aaa2b0 !important; font-size:.8rem !important; }
[data-testid="stMetricValue"] { color:#fff !important; font-family:'Manrope',sans-serif; font-size:1.65rem !important; }
[data-testid="stMetricDelta"] { font-size:.78rem !important; }
[data-testid="stVerticalBlockBorderWrapper"] > div { background:rgba(29,26,34,.82); border:1px solid #39323f; border-radius:16px; }
.stButton button, .stDownloadButton button { background:#bd83cc; color:#17121b; border:0; border-radius:999px; font-weight:700; }
.stButton button:hover, .stDownloadButton button:hover { background:#d6a4e1; color:#17121b; }
.stTextInput input, .stSelectbox [data-baseweb="select"], .stMultiSelect [data-baseweb="select"] { background:#201d25; border-color:#403847; color:#f5f1f7; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #39323f; border-radius:12px; overflow:hidden; }
hr { border-color:#39323f; }
div[data-testid="stAlert"] { background:#26202b; border:1px solid #57425f; border-radius:12px; }
</style>
""", unsafe_allow_html=True)

pages = [
    st.Page("views/beranda.py", title="Ringkasan", icon=":material/home:", default=True),
    st.Page("views/dataset.py", title="Dataset", icon=":material/table_view:"),
    st.Page("views/eda.py", title="Eksplorasi", icon=":material/query_stats:"),
    st.Page("views/evaluasi.py", title="Evaluasi", icon=":material/assessment:"),
    st.Page("views/hasil.py", title="Hasil Clustering", icon=":material/map:"),
]
st.navigation(pages).run()
