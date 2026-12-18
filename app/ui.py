"""Tema tampilan (warna, CSS, gaya grafik) dan komponen kecil yang dipakai semua halaman."""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ---------- Palet: biru seperti dashboard referensi ----------
PRIMARY = "#2F6BFF"      # biru utama (tombol, aksen)
NAVY = "#1B2559"         # teks judul
MUTED = "#7A86A8"        # teks keterangan
BG = "#EEF2F8"           # latar halaman
LINE = "#E3E8F2"         # garis/border tipis
GRID = "#EEF1F6"
SOFT = "#E8EFFF"         # isi biru sangat muda

# Warna cluster mengikuti entitasnya (tidak berubah walau filter berubah).
# Biru tua = profil lebih tua, biru muda = profil lebih muda. Pasangan ini lolos uji buta warna;
# karena biru muda kontrasnya rendah di latar putih, setiap grafik memakai legenda/label langsung.
C_TUA = "#1D4ED8"
C_MUDA = "#8AB0FF"
C_2016 = "#1D4ED8"
C_2013 = "#94A3B8"       # abu-abu: tahun pembanding
ACCENT = "#F59E0B"       # penanda batas/aturan (garis 5%, k terpilih)

FONT = "Plus Jakarta Sans, Inter, Segoe UI, sans-serif"


def fmt(v, d=1):
    """Angka gaya Indonesia: 1234.5 -> '1.234,5'."""
    s = f"{v:,.{d}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------- Template Plotly ----------
pio.templates["jakarta"] = go.layout.Template(
    layout=go.Layout(
        font=dict(family=FONT, color=NAVY, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=[C_TUA, C_MUDA, C_2013, ACCENT],
        xaxis=dict(showgrid=False, linecolor=LINE, tickcolor=LINE, zeroline=False,
                   title=dict(font=dict(color=MUTED, size=12)), tickfont=dict(color=MUTED)),
        yaxis=dict(gridcolor=GRID, linecolor="rgba(0,0,0,0)", zeroline=False,
                   title=dict(font=dict(color=MUTED, size=12)), tickfont=dict(color=MUTED)),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                    font=dict(color=NAVY, size=12), bgcolor="rgba(0,0,0,0)", title=dict(text="")),
        hoverlabel=dict(bgcolor=NAVY, bordercolor=NAVY, font=dict(color="white", family=FONT, size=12)),
        margin=dict(l=10, r=10, t=30, b=10),
        bargap=0.28,
        separators=",.",
    )
)
pio.templates.default = "jakarta"


def chart(fig, height=340, **kw):
    """Tampilkan grafik Plotly dengan tinggi seragam dan toolbar yang ringkas."""
    fig.update_layout(height=height, **kw)
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False,
                    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]})


# ---------- CSS ----------
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp {{ font-family: {FONT}; }}
.stApp {{ background: {BG}; color: {NAVY}; }}
.block-container {{ max-width: 1320px; padding-top: 4.6rem; padding-bottom: 3rem; }}
h1, h2, h3, h4 {{ font-family: {FONT} !important; color: {NAVY}; letter-spacing: -.02em; }}
h1 {{ font-size: 2rem !important; font-weight: 800 !important; }}
h3 {{ font-size: 1.05rem !important; font-weight: 700 !important; }}
p, li, label {{ color: #3B4668; }}
[data-testid="stCaptionContainer"] p {{ color: {MUTED}; font-size: .82rem; }}

/* Header + navigasi atas berbentuk pill seperti referensi */
[data-testid="stHeader"] {{ background: rgba(255,255,255,.92); backdrop-filter: blur(8px);
    border-bottom: 1px solid {LINE}; height: 3.6rem; }}
[data-testid="stTopNavLink"] {{ border-radius: 999px !important; padding: 7px 16px !important; margin: 0 3px;
    background: #F4F6FB; }}
[data-testid="stTopNavLink"] p {{ color: {NAVY} !important; font-weight: 600; font-size: .9rem; }}
[data-testid="stTopNavLink"]:hover {{ background: {SOFT} !important; }}
[data-testid="stTopNavLink"][aria-current="page"] {{ background: {PRIMARY} !important;
    box-shadow: 0 6px 16px rgba(47,107,255,.28); }}
[data-testid="stTopNavLink"][aria-current="page"] p,
[data-testid="stTopNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{ color: #FFFFFF !important; }}
[data-testid="stHeaderLogo"] {{ height: 34px !important; max-height: 34px; }}

/* Kartu putih untuk semua container ber-border */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]),
div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF; border: 1px solid {LINE} !important; border-radius: 20px !important;
    box-shadow: 0 6px 24px rgba(27,37,89,.05); }}
[data-testid="stMetric"] {{ background: #FFFFFF; border: 1px solid {LINE}; border-radius: 20px;
    padding: 16px 20px; box-shadow: 0 6px 24px rgba(27,37,89,.05); }}
[data-testid="stMetricLabel"] p {{ color: {MUTED} !important; font-size: .82rem !important; font-weight: 600; }}
[data-testid="stMetricValue"] {{ color: {NAVY} !important; font-weight: 800; font-size: 1.7rem !important; }}

/* Kartu biru (sorotan), seperti kartu "News From The Doctor" */
.st-key-sorotan, .st-key-sorotan2 {{ background: linear-gradient(150deg, #3E7BFF 0%, #2459E8 100%) !important;
    border: 0 !important; border-radius: 22px !important; box-shadow: 0 14px 30px rgba(47,107,255,.28); padding: 22px 22px 10px; }}
.st-key-sorotan *, .st-key-sorotan2 * {{ color: #FFFFFF !important; }}
.st-key-sorotan [data-testid="stCaptionContainer"] p, .st-key-sorotan2 [data-testid="stCaptionContainer"] p {{ color: rgba(255,255,255,.78) !important; }}

/* Tombol, input, tab, pills */
.stButton button, .stDownloadButton button {{ background: {PRIMARY}; color: white; border: 0; border-radius: 999px;
    font-weight: 700; padding: .45rem 1.2rem; }}
.stButton button:hover, .stDownloadButton button:hover {{ background: #1F56E6; color: white; }}
.stButton button p, .stDownloadButton button p {{ color: white !important; }}
.stTextInput input, .stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {{
    background: #FFFFFF; border-radius: 999px !important; border-color: {LINE}; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; background: #FFFFFF; padding: 6px; border-radius: 999px;
    border: 1px solid {LINE}; width: fit-content; }}
.stTabs [data-baseweb="tab"] {{ border-radius: 999px; padding: 6px 16px; height: auto; }}
.stTabs [aria-selected="true"] {{ background: {PRIMARY}; }}
.stTabs [aria-selected="true"] p {{ color: white !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display: none; }}
[data-testid="stDataFrame"] {{ border: 1px solid {LINE}; border-radius: 14px; overflow: hidden; }}
[data-testid="stExpander"] details {{ background: #FFFFFF; border: 1px solid {LINE}; border-radius: 16px; }}
div[data-testid="stAlert"] {{ border-radius: 14px; }}

/* Komponen HTML kecil */
.hero-kicker {{ color: {MUTED}; font-size: .78rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }}
.hero-title {{ font-size: 2.05rem; font-weight: 800; color: {NAVY}; line-height: 1.15; margin: .15rem 0 .35rem; }}
.hero-title span {{ color: {PRIMARY}; }}
.hero-sub {{ color: #56628A; font-size: .98rem; max-width: 820px; }}
.chip {{ display: inline-block; background: #FFFFFF; border: 1px solid {LINE}; color: {NAVY}; border-radius: 999px;
    padding: 6px 14px; font-size: .8rem; font-weight: 600; margin: 0 6px 6px 0; }}
.chip.blue {{ background: {SOFT}; border-color: {SOFT}; color: {PRIMARY}; }}
.card-title {{ font-weight: 700; color: {NAVY}; font-size: 1rem; margin-bottom: .2rem; }}
.bar-row {{ margin: 10px 0 14px; }}
.bar-head {{ display: flex; justify-content: space-between; font-size: .85rem; color: {NAVY}; font-weight: 600; }}
.bar-head small {{ color: {MUTED}; font-weight: 500; }}
.bar-track {{ background: {SOFT}; height: 8px; border-radius: 999px; margin-top: 6px; overflow: hidden; }}
.bar-fill {{ height: 8px; border-radius: 999px; }}
.step {{ background: #FFFFFF; border: 1px solid {LINE}; border-radius: 18px; padding: 14px 14px 12px; height: 100%; }}
.step b {{ color: {NAVY}; font-size: .9rem; }}
.step .num {{ display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px;
    border-radius: 999px; background: {SOFT}; color: {PRIMARY}; font-weight: 800; font-size: .8rem; margin-bottom: 8px; }}
.step p {{ color: {MUTED}; font-size: .78rem; margin: 4px 0 0; }}
.note {{ background: #FFFFFF; border: 1px solid {LINE}; border-left: 4px solid {PRIMARY}; border-radius: 14px;
    padding: 12px 16px; color: #3B4668; font-size: .9rem; }}
.issue {{ display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px solid {GRID}; }}
.issue:last-child {{ border-bottom: 0; }}
.issue .dot {{ flex: none; width: 34px; height: 34px; border-radius: 12px; background: {SOFT}; color: {PRIMARY};
    display: flex; align-items: center; justify-content: center; font-weight: 800; }}
.issue b {{ color: {NAVY}; font-size: .9rem; }}
.issue p {{ margin: 2px 0 0; color: {MUTED}; font-size: .83rem; }}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(kicker, title, accent, subtitle, chips=()):
    """Judul halaman: kata 'accent' berwarna biru, seperti 'Good Morning, Selena!'."""
    chips_html = "".join(f'<span class="chip {"blue" if i == 0 else ""}">{c}</span>' for i, c in enumerate(chips))
    st.markdown(
        f'<div class="hero-kicker">{kicker}</div>'
        f'<div class="hero-title">{title} <span>{accent}</span></div>'
        f'<div class="hero-sub">{subtitle}</div>'
        f'<div style="margin-top:.7rem">{chips_html}</div>',
        unsafe_allow_html=True)


def card_title(text, sub=None):
    st.markdown(f'<div class="card-title">{text}</div>', unsafe_allow_html=True)
    if sub:
        st.caption(sub)


def progress(label, value, total, color=PRIMARY, note=""):
    pct = value / total * 100 if total else 0
    st.markdown(
        f'<div class="bar-row"><div class="bar-head"><span>{label}</span><small>{note or fmt(pct) + "%"}</small></div>'
        f'<div class="bar-track"><div class="bar-fill" style="width:{pct:.1f}%;background:{color}"></div></div></div>',
        unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)
