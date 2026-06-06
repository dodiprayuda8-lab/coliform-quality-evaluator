import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from PIL import Image
import requests
from io import BytesIO
import math

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Coliform Quality Evaluator (CQE)",
    page_icon="assets/logo_cqe.jpg",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ══════════════════════════════════════════
   CSS VARIABLES — Light Mode (default)
══════════════════════════════════════════ */
:root {
    --bg-page:        linear-gradient(135deg, #f0f7f4 0%, #e8f5e9 50%, #f1f8e9 100%);
    --bg-card:        #ffffff;
    --bg-card-alt:    #f8fdf9;
    --bg-rec:         linear-gradient(90deg, #e8f5e9 0%, #f1f8e9 100%);
    --text-primary:   #1a1a1a;
    --text-secondary: #444444;
    --text-muted:     #666666;
    --text-heading:   #0d3b2e;
    --text-rec:       #0d3b2e;
    --border-card:    #c8e6c9;
    --border-footer:  #c8e6c9;
    --shadow-card:    rgba(13, 59, 46, 0.10);
    --shadow-metric:  rgba(13, 59, 46, 0.08);
    --footer-color:   #555555;
    --section-title:  #0d3b2e;
}

/* ══════════════════════════════════════════
   CSS VARIABLES — Dark Mode
══════════════════════════════════════════ */
@media (prefers-color-scheme: dark) {
    :root {
        --bg-page:        linear-gradient(135deg, #0a1f17 0%, #0d2b1e 50%, #0f2d1a 100%);
        --bg-card:        #1a2e24;
        --bg-card-alt:    #162619;
        --bg-rec:         linear-gradient(90deg, #1a3325 0%, #1e3a28 100%);
        --text-primary:   #e8f5e9;
        --text-secondary: #c8e6c9;
        --text-muted:     #a5c9b0;
        --text-heading:   #4caf80;
        --text-rec:       #a5d6b5;
        --border-card:    #2d5a3d;
        --border-footer:  #2d5a3d;
        --shadow-card:    rgba(0, 0, 0, 0.35);
        --shadow-metric:  rgba(0, 0, 0, 0.30);
        --footer-color:   #a5c9b0;
        --section-title:  #4caf80;
    }
}

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* ── Sidebar (selalu dark green, tidak berubah) ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d3b2e 0%, #145a3c 40%, #1a6b47 100%);
    border-right: 2px solid #2d9e6b;
}
[data-testid="stSidebar"] * {
    color: #e8f5e9 !important;
}
[data-testid="stSidebar"] .stRadio label {
    font-size: 0.95rem;
    padding: 8px 12px;
    border-radius: 8px;
    transition: background 0.2s;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: rgba(255,255,255,0.1);
}

/* ── Main background ── */
.stApp {
    background: var(--bg-page);
}

/* ── Header card (selalu dark green) ── */
.header-card {
    background: linear-gradient(135deg, #0d3b2e 0%, #145a3c 60%, #1b7a50 100%);
    border-radius: 20px;
    padding: 36px 40px;
    color: white;
    margin-bottom: 28px;
    box-shadow: 0 8px 32px rgba(13,59,46,0.25);
    position: relative;
    overflow: hidden;
}
.header-card::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
}
.header-card h1 {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 900;
    margin: 0 0 8px 0;
    letter-spacing: -0.5px;
}
.header-card p {
    font-size: 1rem;
    opacity: 0.85;
    margin: 0;
}

/* ── Metric cards ── */
.metric-card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 4px 16px var(--shadow-card);
    border-left: 5px solid #2d9e6b;
    margin-bottom: 16px;
    color: var(--text-primary);
}
.metric-card h3 {
    font-family: 'Playfair Display', serif;
    color: var(--text-heading);
    margin: 0 0 6px 0;
    font-size: 1.1rem;
}
.metric-card .value {
    font-size: 2rem;
    font-weight: 700;
    color: #2d9e6b;
}
.metric-card .unit {
    font-size: 0.85rem;
    color: var(--text-muted);
}

/* ── Status badges ── */
.badge-aman {
    background: #d4edda; color: #155724;
    border: 2px solid #28a745;
    border-radius: 50px; padding: 6px 20px;
    font-weight: 700; font-size: 1rem;
    display: inline-block;
}
.badge-waspada {
    background: #fff3cd; color: #856404;
    border: 2px solid #ffc107;
    border-radius: 50px; padding: 6px 20px;
    font-weight: 700; font-size: 1rem;
    display: inline-block;
}
.badge-bahaya {
    background: #f8d7da; color: #721c24;
    border: 2px solid #dc3545;
    border-radius: 50px; padding: 6px 20px;
    font-weight: 700; font-size: 1rem;
    display: inline-block;
}

/* ── Section title ── */
.section-title {
    font-family: 'Playfair Display', serif;
    color: var(--section-title);
    font-size: 1.5rem;
    font-weight: 700;
    border-bottom: 3px solid #2d9e6b;
    padding-bottom: 8px;
    margin: 28px 0 18px 0;
}

/* ── Info box ── */
.info-box {
    background: var(--bg-card);
    border-radius: 14px;
    padding: 20px 24px;
    box-shadow: 0 3px 12px var(--shadow-card);
    margin-bottom: 16px;
    border-top: 4px solid #2d9e6b;
    color: var(--text-primary);
}
.info-box b { color: var(--text-primary); }

/* ── Welcome card ── */
.welcome-card {
    background: var(--bg-card);
    border-radius: 20px;
    padding: 30px;
    box-shadow: 0 6px 24px var(--shadow-card);
    text-align: center;
    border: 1px solid var(--border-card);
    color: var(--text-primary);
}

/* ── Rekomendasi ── */
.rec-item {
    background: var(--bg-rec);
    border-left: 4px solid #2d9e6b;
    border-radius: 0 10px 10px 0;
    padding: 12px 18px;
    margin: 8px 0;
    color: var(--text-rec);
    font-size: 0.95rem;
}

/* ── B3 symbol card ── */
.b3-card {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 4px 14px var(--shadow-card);
    border-top: 5px solid #dc3545;
    transition: transform 0.2s;
    color: var(--text-primary);
}
.b3-card:hover { transform: translateY(-4px); }

/* ── About card ── */
.about-section {
    background: var(--bg-card);
    border-radius: 16px;
    padding: 28px;
    box-shadow: 0 4px 16px var(--shadow-card);
    margin-bottom: 20px;
    color: var(--text-primary);
}
.about-section b, .about-section strong { color: var(--text-primary); }
.about-section p { color: var(--text-secondary); }

/* ── Team card (selalu dark green) ── */
.team-card {
    background: linear-gradient(135deg, #0d3b2e, #1a6b47);
    border-radius: 14px;
    padding: 22px;
    color: white;
    text-align: center;
    box-shadow: 0 6px 18px rgba(13,59,46,0.2);
}
.team-card h4 {
    font-family: 'Playfair Display', serif;
    font-size: 1.05rem;
    margin: 10px 0 4px 0;
    color: white;
}
.team-card p {
    font-size: 0.85rem;
    opacity: 0.8;
    margin: 0;
    color: white;
}

/* ── Footer ── */
.footer {
    text-align: center;
    color: var(--footer-color);
    font-size: 0.82rem;
    padding: 24px 0 8px 0;
    border-top: 1px solid var(--border-footer);
    margin-top: 40px;
}

/* ── Streamlit widget overrides ── */
div[data-testid="stMetric"] {
    background: var(--bg-card);
    border-radius: 12px;
    padding: 14px 18px;
    box-shadow: 0 2px 10px var(--shadow-metric);
    color: var(--text-primary);
}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: var(--text-primary) !important;
}

/* ── Dataframe dark mode text fix ── */
@media (prefers-color-scheme: dark) {
    [data-testid="stDataFrame"] * {
        color: var(--text-primary) !important;
    }
    button[data-baseweb="tab"] {
        color: var(--text-secondary) !important;
    }
    label[data-testid="stWidgetLabel"] {
        color: var(--text-primary) !important;
    }
}

/* ── Utility classes untuk inline HTML ── */
/* Menggantikan semua hardcoded color di inline style="" */
.txt-primary   { color: var(--text-primary)   !important; }
.txt-secondary { color: var(--text-secondary) !important; }
.txt-muted     { color: var(--text-muted)     !important; }
.txt-heading   { color: var(--text-heading)   !important; }
.txt-accent    { color: #2d9e6b               !important; }
.txt-danger    { color: #e05a5a               !important; }

.bg-inner-card {
    background: var(--bg-card-alt) !important;
    color: var(--text-secondary)   !important;
    border-radius: 8px;
    padding: 8px 10px;
}
.bg-inner-card b { color: var(--text-primary) !important; }

/* Welcome card paragraphs */
.welcome-card p  { color: var(--text-secondary); }
.welcome-card h2 { color: var(--text-heading);   }

/* About section children */
.about-section h3  { color: var(--text-heading); font-family: 'Playfair Display', serif; }
.about-section td  { color: var(--text-secondary); }
.about-section td b{ color: var(--text-primary); }

/* Regulasi cards */
.reg-title { color: var(--text-heading) !important; font-size: 0.97rem; }
.reg-desc  { color: var(--text-secondary) !important; font-size: 0.88rem;
             margin: 6px 0 0 0; line-height: 1.6; }

/* Hasil evaluasi */
.eval-meta { font-size: 0.88rem; color: var(--text-muted); }

/* B3 card children */
.b3-nama  { font-weight: 700; font-size: 1.05rem; color: var(--text-primary); }
.b3-kode  { font-size: 0.75rem; color: var(--text-muted); margin: 2px 0 10px 0;
            font-weight: 600; letter-spacing: 0.5px; }
.b3-desc  { font-size: 0.83rem; color: var(--text-secondary); line-height: 1.5;
            text-align: left; margin-bottom: 10px; }

/* Tim pengembang footer */
.about-footer-text { color: var(--text-secondary); font-size: 0.9rem; line-height: 1.7; }
.about-footer-copy { font-size: 0.85rem; color: var(--text-muted); margin-top: 12px; }

/* MPN result inline */
.mpn-tc-val { font-size: 1.2rem; font-weight: 700; color: #2d9e6b; }
.mpn-ec-val { font-size: 1.2rem; font-weight: 700; color: #e05a5a; }
</style>
""", unsafe_allow_html=True)

# ─── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.image("assets/logo_cqe.jpg", width=100)

    st.markdown("""
    <div style='text-align:center; padding: 4px 0 8px 0;'>
        <div style='font-family: Playfair Display, serif; font-size:1.15rem; font-weight:900; letter-spacing:-0.3px;'>CQE</div>
        <div style='font-size:0.75rem; opacity:0.75; margin-top:2px;'>Coliform Quality Evaluator</div>
    </div>
    <hr style='border-color:rgba(255,255,255,0.15); margin:12px 0;'>
    """, unsafe_allow_html=True)
    menu = st.radio(
        "Navigasi",
        options=["🏠  Beranda", "⚗️  Evaluasi Coliform", "☣️  Simbol B3", "ℹ️  Tentang Aplikasi"],
        label_visibility="collapsed"
    )

    st.markdown("""
    <hr style='border-color:rgba(255,255,255,0.15); margin:16px 0 10px 0;'>
    <div style='font-size:0.75rem; opacity:0.65; text-align:center; line-height:1.6;'>
        Versi 1.0.0<br>© 2026 Tim CQE<br>Berbasis PP No. 22/2021
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — BERANDA
# ═══════════════════════════════════════════════════════════════════════════════
if menu == "🏠  Beranda":
    st.markdown("""
    <div class='header-card'>
        <h1>🌿 Coliform Quality Evaluator</h1>
        <p>Sistem Evaluasi Kualitas Bakteriologis Air Sungai Berdasarkan Baku Mutu Lingkungan</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown("""
        <div class='welcome-card'>
            <h2 class='txt-heading' style='font-family: Playfair Display, serif; font-size:1.6rem;'>
                Selamat Datang di CQE 👋
            </h2>
            <p class='txt-secondary' style='font-size:0.97rem; line-height:1.7; margin-top:12px;'>
                <strong>Coliform Quality Evaluator (CQE)</strong> adalah aplikasi berbasis web
                yang dirancang untuk membantu para profesional lingkungan, peneliti, dan
                pengelola sumber daya air dalam mengevaluasi kualitas bakteriologis air sungai
                secara cepat, akurat, dan sesuai regulasi yang berlaku di Indonesia.
            </p>
            <p class='txt-secondary' style='font-size:0.97rem; line-height:1.7;'>
                Aplikasi ini menggunakan metode <strong>Most Probable Number (MPN)</strong> dan
                analisis statistik untuk menentukan jumlah bakteri coliform total dan
                <em>Escherichia coli</em> dalam sampel air, kemudian membandingkannya dengan
                baku mutu sesuai <strong>PP No. 22 Tahun 2021</strong>.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='section-title'>✨ Fitur Unggulan</div>", unsafe_allow_html=True)
        fitur = [
            ("🔬", "Kalkulasi MPN Coliform", "Hitung jumlah coliform berdasarkan tabel MPN 3-tabung atau 5-tabung."),
            ("📊", "Visualisasi Interaktif", "Grafik perbandingan hasil terhadap baku mutu secara real-time."),
            ("📋", "Rekomendasi Tindakan", "Saran pengelolaan berbasis hasil evaluasi kualitas air."),
            ("⚖️", "Kesesuaian Regulasi", "Otomatis membandingkan dengan PP 22/2021 dan Permenkes."),
        ]
        for icon, title, desc in fitur:
            st.markdown(f"""
            <div class='rec-item'>
                <strong>{icon} {title}</strong><br>
                <span style='font-size:0.88rem; opacity:0.85;'>{desc}</span>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        # Load gambar dari URL
        st.image("assets/logo_cqe.jpg", caption="Coliform Quality Evaluator")
        st.markdown("""
        <div style='background:linear-gradient(135deg,#0d3b2e,#1a6b47); border-radius:14px;
                    padding:18px 22px; color:white; margin-top:16px;'>
            <div style='font-size:0.8rem; opacity:0.75; margin-bottom:10px; text-transform:uppercase; letter-spacing:1px;'>
                Statistik Cepat
            </div>
            <div style='display:flex; justify-content:space-between; text-align:center;'>
                <div>
                    <div style='font-size:1.6rem; font-weight:800;'>3</div>
                    <div style='font-size:0.75rem; opacity:0.8;'>Kelas Air</div>
                </div>
                <div>
                    <div style='font-size:1.6rem; font-weight:800;'>MPN</div>
                    <div style='font-size:0.75rem; opacity:0.8;'>Metode Analisis</div>
                </div>
                <div>
                    <div style='font-size:1.6rem; font-weight:800;'>PP 22</div>
                    <div style='font-size:0.75rem; opacity:0.8;'>Regulasi 2021</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='footer'>
        🌿 Coliform Quality Evaluator (CQE) — Mendukung Pengelolaan Sumber Daya Air Berkelanjutan di Indonesia
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — EVALUASI COLIFORM
# ═══════════════════════════════════════════════════════════════════════════════
elif menu == "⚗️  Evaluasi Coliform":
    st.markdown("""
    <div class='header-card'>
        <h1>⚗️ Evaluasi Bakteri Coliform</h1>
        <p>Input data hasil uji laboratorium untuk mendapatkan evaluasi kualitas bakteriologis air sungai</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabel MPN ──────────────────────────────────────────────────────────────
    # MPN table (10mL, 1mL, 0.1mL) — 3 tube series (simplified)
    MPN_TABLE = {
        (0,0,0): 0,    (0,0,1): 3,    (0,1,0): 3,    (0,2,0): 6,
        (1,0,0): 4,    (1,0,1): 7,    (1,1,0): 7,    (1,1,1): 11,
        (1,2,0): 11,   (2,0,0): 9,    (2,0,1): 14,   (2,1,0): 15,
        (2,1,1): 20,   (2,2,0): 21,   (2,2,1): 28,   (2,3,0): 29,
        (3,0,0): 23,   (3,0,1): 39,   (3,1,0): 43,   (3,1,1): 75,
        (3,2,0): 93,   (3,2,1): 150,  (3,3,0): 240,  (3,3,1): 460,
        (3,3,2): 1100, (3,3,3): 1100,
    }

    # Baku mutu PP 22/2021 — Coliform (MPN/100mL)
    BAKU_MUTU = {
        "Kelas I (Air Minum)":      {"total_coliform": 1000,  "e_coli": 0},
        "Kelas II (Rekreasi/Perikanan)": {"total_coliform": 5000,  "e_coli": 100},
        "Kelas III (Pertanian/Peternakan)": {"total_coliform": 10000, "e_coli": 1000},
    }

    tab1, tab2, tab3 = st.tabs(["📥 Input Data", "📊 Hasil Evaluasi", "📈 Visualisasi"])

    # ── TAB 1: INPUT ────────────────────────────────────────────────────────────
    with tab1:
        st.markdown("<div class='section-title'>📋 Identitas Sampel</div>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            nama_lokasi = st.text_input("Nama Lokasi / Titik Sampel", placeholder="Contoh: Sungai Ciliwung, Sta. 1")
        with c2:
            tanggal = st.date_input("Tanggal Pengambilan Sampel")
        with c3:
            kelas_air = st.selectbox("Peruntukan / Kelas Air", list(BAKU_MUTU.keys()))

        c4, c5 = st.columns(2)
        with c4:
            petugas = st.text_input("Nama Analis / Petugas", placeholder="Nama petugas laboratorium")
        with c5:
            metode = st.selectbox("Metode Analisis", ["MPN 3-Tabung (Seri 10-1-0.1 mL)", "MPN 5-Tabung", "Input Langsung MPN"])

        st.markdown("<div class='section-title'>🧪 Data Uji MPN Total Coliform</div>", unsafe_allow_html=True)

        if metode == "Input Langsung MPN":
            c_a, c_b = st.columns(2)
            with c_a:
                mpn_tc = st.number_input("Nilai MPN Total Coliform (MPN/100 mL)", min_value=0.0, value=0.0, step=1.0)
            with c_b:
                mpn_ec = st.number_input("Nilai MPN E. coli (MPN/100 mL)", min_value=0.0, value=0.0, step=1.0)
            faktor_pengenceran = st.number_input("Faktor Pengenceran", min_value=1, value=1, step=1)
        else:
            st.markdown("""
            <div class='info-box'>
            <b>📌 Petunjuk:</b> Masukkan jumlah tabung <em>positif</em> pada setiap seri pengenceran
            untuk Total Coliform dan E. coli. Seri: <b>10 mL | 1 mL | 0.1 mL</b>
            </div>
            """, unsafe_allow_html=True)

            col_hdr1, col_hdr2, col_hdr3, col_hdr4 = st.columns([2,1,1,1])
            with col_hdr1: st.markdown("**Parameter**")
            with col_hdr2: st.markdown("**10 mL (+)**")
            with col_hdr3: st.markdown("**1 mL (+)**")
            with col_hdr4: st.markdown("**0.1 mL (+)**")

            col1, col2, col3, col4 = st.columns([2,1,1,1])
            with col1: st.markdown("🔵 Total Coliform")
            with col2: tc_10 = st.number_input("TC_10", 0, 3, 0, label_visibility="collapsed")
            with col3: tc_1  = st.number_input("TC_1",  0, 3, 0, label_visibility="collapsed")
            with col4: tc_01 = st.number_input("TC_01", 0, 3, 0, label_visibility="collapsed")

            col1b, col2b, col3b, col4b = st.columns([2,1,1,1])
            with col1b: st.markdown("🔴 E. coli")
            with col2b: ec_10 = st.number_input("EC_10", 0, 3, 0, label_visibility="collapsed")
            with col3b: ec_1  = st.number_input("EC_1",  0, 3, 0, label_visibility="collapsed")
            with col4b: ec_01 = st.number_input("EC_01", 0, 3, 0, label_visibility="collapsed")

            faktor_pengenceran = st.number_input("Faktor Pengenceran", min_value=1, value=1, step=1)

            key_tc = (tc_10, tc_1, tc_01)
            key_ec = (ec_10, ec_1, ec_01)
            mpn_tc_raw = MPN_TABLE.get(key_tc, None)
            mpn_ec_raw = MPN_TABLE.get(key_ec, None)

            if mpn_tc_raw is None:
                st.warning("⚠️ Kombinasi tabung positif Total Coliform tidak valid. Gunakan tabel MPN standar.")
                mpn_tc = 0.0
            else:
                mpn_tc = float(mpn_tc_raw * faktor_pengenceran)

            if mpn_ec_raw is None:
                st.warning("⚠️ Kombinasi tabung positif E. coli tidak valid.")
                mpn_ec = 0.0
            else:
                mpn_ec = float(mpn_ec_raw * faktor_pengenceran)

            st.markdown(f"""
            <div class='info-box' style='display:flex; gap:30px;'>
                <div><b>MPN Total Coliform:</b>
                    <span class='mpn-tc-val'> {mpn_tc:.0f}</span>
                    MPN/100 mL
                </div>
                <div><b>MPN E. coli:</b>
                    <span class='mpn-ec-val'> {mpn_ec:.0f}</span>
                    MPN/100 mL
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='section-title'>🌊 Parameter Pendukung (Opsional)</div>", unsafe_allow_html=True)
        cp1, cp2, cp3, cp4 = st.columns(4)
        with cp1: suhu = st.number_input("Suhu Air (°C)", 0.0, 50.0, 28.0, 0.1)
        with cp2: ph   = st.number_input("pH Air", 0.0, 14.0, 7.0, 0.1)
        with cp3: do   = st.number_input("DO (mg/L)", 0.0, 20.0, 6.0, 0.1)
        with cp4: tss  = st.number_input("TSS (mg/L)", 0.0, 1000.0, 25.0, 1.0)

        st.session_state['eval_data'] = {
            'nama_lokasi': nama_lokasi, 'tanggal': str(tanggal),
            'kelas_air': kelas_air, 'petugas': petugas,
            'mpn_tc': mpn_tc, 'mpn_ec': mpn_ec,
            'suhu': suhu, 'ph': ph, 'do': do, 'tss': tss,
            'baku_mutu': BAKU_MUTU[kelas_air]
        }

        if st.button("🔍 Evaluasi Kualitas Air", type="primary", use_container_width=True):
            st.session_state['run_eval'] = True
            st.success("✅ Data berhasil diproses! Buka tab **Hasil Evaluasi** untuk melihat hasil.")

    # ── TAB 2: HASIL ────────────────────────────────────────────────────────────
    with tab2:
        if 'eval_data' not in st.session_state:
            st.info("💡 Silakan isi data pada tab **Input Data** terlebih dahulu.")
        else:
            d = st.session_state['eval_data']
            bm = d['baku_mutu']
            mpn_tc = d['mpn_tc']
            mpn_ec = d['mpn_ec']

            # Status evaluasi
            status_tc = "AMAN" if mpn_tc <= bm['total_coliform'] else ("WASPADA" if mpn_tc <= bm['total_coliform']*2 else "BAHAYA")
            status_ec = "AMAN" if mpn_ec <= bm['e_coli'] else ("WASPADA" if mpn_ec <= bm['e_coli']*2 else "BAHAYA")
            status_overall = "BAHAYA" if "BAHAYA" in [status_tc, status_ec] else ("WASPADA" if "WASPADA" in [status_tc, status_ec] else "AMAN")

            badge_map = {"AMAN": "badge-aman", "WASPADA": "badge-waspada", "BAHAYA": "badge-bahaya"}
            emoji_map = {"AMAN": "✅", "WASPADA": "⚠️", "BAHAYA": "🚫"}

            st.markdown(f"""
            <div class='info-box' style='border-top-color: {"#28a745" if status_overall=="AMAN" else "#ffc107" if status_overall=="WASPADA" else "#dc3545"};'>
                <h3 class='txt-heading' style='font-family: Playfair Display, serif; margin:0 0 8px 0;'>
                    {emoji_map[status_overall]} Hasil Evaluasi — {d['nama_lokasi'] or 'Sampel Air Sungai'}
                </h3>
                <span class='eval-meta'>
                    Tanggal: {d['tanggal']} &nbsp;|&nbsp; Analis: {d['petugas'] or '-'} &nbsp;|&nbsp;
                    Peruntukan: {d['kelas_air']}
                </span>
            </div>
            """, unsafe_allow_html=True)

            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric("MPN Total Coliform", f"{mpn_tc:.0f}", "MPN/100 mL")
            with m2:
                st.metric("MPN E. coli", f"{mpn_ec:.0f}", "MPN/100 mL")
            with m3:
                st.metric("Status Keseluruhan", status_overall, emoji_map[status_overall])

            st.markdown("<div class='section-title'>📊 Perbandingan Baku Mutu</div>", unsafe_allow_html=True)

            data_tabel = {
                "Parameter": ["Total Coliform", "E. coli"],
                "Hasil Uji (MPN/100 mL)": [f"{mpn_tc:.0f}", f"{mpn_ec:.0f}"],
                "Baku Mutu (MPN/100 mL)": [f"{bm['total_coliform']}", f"{bm['e_coli']}"],
                "Status": [
                    f"{emoji_map[status_tc]} {status_tc}",
                    f"{emoji_map[status_ec]} {status_ec}"
                ],
                "Persentase (%)": [
                    f"{(mpn_tc/bm['total_coliform']*100) if bm['total_coliform']>0 else 0:.1f}%",
                    f"{(mpn_ec/bm['e_coli']*100) if bm['e_coli']>0 else 0:.1f}%" if bm['e_coli']>0 else "N/A"
                ]
            }
            st.dataframe(pd.DataFrame(data_tabel), use_container_width=True, hide_index=True)

            # Parameter pendukung
            st.markdown("<div class='section-title'>🌊 Parameter Pendukung</div>", unsafe_allow_html=True)
            pp1, pp2, pp3, pp4 = st.columns(4)
            # PP standar
            suhu_status = "✅" if 25 <= d['suhu'] <= 35 else "⚠️"
            ph_status   = "✅" if 6 <= d['ph'] <= 9 else "⚠️"
            do_status   = "✅" if d['do'] >= 4 else "⚠️"
            tss_status  = "✅" if d['tss'] <= 50 else "⚠️"
            with pp1: st.metric(f"{suhu_status} Suhu", f"{d['suhu']} °C", "25–35°C normal")
            with pp2: st.metric(f"{ph_status} pH", f"{d['ph']}", "6–9 normal")
            with pp3: st.metric(f"{do_status} DO", f"{d['do']} mg/L", "≥4 mg/L")
            with pp4: st.metric(f"{tss_status} TSS", f"{d['tss']} mg/L", "≤50 mg/L")

            # Rekomendasi
            st.markdown("<div class='section-title'>💡 Rekomendasi Tindakan</div>", unsafe_allow_html=True)
            recs = []
            if status_overall == "AMAN":
                recs = [
                    "✅ Kualitas bakteriologis air sungai masih memenuhi baku mutu yang ditetapkan.",
                    "🔄 Lanjutkan pemantauan berkala sesuai jadwal monitoring lingkungan.",
                    "📋 Dokumentasikan hasil sebagai baseline data kualitas air.",
                    "🌱 Pertahankan upaya konservasi dan perlindungan DAS yang sudah berjalan.",
                ]
            elif status_overall == "WASPADA":
                recs = [
                    "⚠️ Konsentrasi bakteri coliform mendekati atau sedikit melampaui baku mutu — tindakan pencegahan diperlukan.",
                    "🔍 Identifikasi sumber pencemaran potensial di sekitar titik pengambilan sampel.",
                    "📅 Tingkatkan frekuensi pemantauan menjadi mingguan untuk memantau tren.",
                    "🚧 Koordinasi dengan pihak terkait (DLHK, PDAM) untuk investigasi lapangan.",
                    "📢 Sosialisasikan kepada masyarakat sekitar mengenai larangan buang limbah ke sungai.",
                ]
            else:
                recs = [
                    "🚫 PERINGATAN: Kualitas air sungai tidak memenuhi baku mutu — tidak aman untuk digunakan!",
                    "🏥 Hentikan sementara penggunaan air sungai untuk konsumsi, pertanian, atau perikanan.",
                    "🔎 Lakukan investigasi mendalam terhadap sumber pencemaran (domestik, industri, pertanian).",
                    "⚠️ Laporkan segera kepada Dinas Lingkungan Hidup setempat dan BSIP.",
                    "🧪 Ambil sampel ulang dari titik hulu dan hilir untuk menentukan lokasi sumber pencemar.",
                    "💊 Jika air digunakan oleh masyarakat, rekomendasikan klorinasi atau pengolahan tambahan.",
                    "📑 Siapkan dokumen pelaporan insiden pencemaran sesuai ketentuan peraturan perundangan.",
                ]
            for r in recs:
                st.markdown(f"<div class='rec-item'>{r}</div>", unsafe_allow_html=True)

    # ── TAB 3: VISUALISASI ──────────────────────────────────────────────────────
    with tab3:
        if 'eval_data' not in st.session_state:
            st.info("💡 Silakan isi data pada tab **Input Data** terlebih dahulu.")
        else:
            d = st.session_state['eval_data']
            bm = d['baku_mutu']

            # Bar chart perbandingan
            fig1 = go.Figure()
            params = ["Total Coliform", "E. coli"]
            hasil  = [d['mpn_tc'], d['mpn_ec']]
            batas  = [bm['total_coliform'], bm['e_coli'] if bm['e_coli'] > 0 else 1]
            colors_bar = ["#dc3545" if h > b else "#28a745" for h, b in zip(hasil, batas)]

            fig1.add_trace(go.Bar(name="Hasil Uji", x=params, y=hasil,
                                  marker_color=colors_bar, opacity=0.85,
                                  text=[f"{v:.0f}" for v in hasil], textposition='outside'))
            fig1.add_trace(go.Scatter(name="Baku Mutu", x=params, y=batas,
                                      mode='markers+lines',
                                      marker=dict(symbol='diamond', size=14, color='#ffa000'),
                                      line=dict(color='#ffa000', dash='dash', width=2)))
            fig1.update_layout(
                title="Perbandingan Hasil Uji vs Baku Mutu",
                yaxis_title="MPN/100 mL",
                plot_bgcolor='rgba(255,255,255,0.9)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family='DM Sans'),
                legend=dict(orientation='h', yanchor='bottom', y=1.02),
                height=380
            )
            st.plotly_chart(fig1, use_container_width=True)

            # Gauge chart TC
            bm_tc = bm['total_coliform']
            persen_tc = min((d['mpn_tc'] / bm_tc * 100) if bm_tc > 0 else 0, 200)

            fig2 = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=persen_tc,
                title={'text': "Total Coliform (% terhadap Baku Mutu)", 'font': {'family': 'DM Sans'}},
                delta={'reference': 100, 'increasing': {'color': '#dc3545'}, 'decreasing': {'color': '#28a745'}},
                gauge={
                    'axis': {'range': [0, 200], 'ticksuffix': '%'},
                    'bar': {'color': '#145a3c'},
                    'steps': [
                        {'range': [0, 80],   'color': '#d4edda'},
                        {'range': [80, 100], 'color': '#fff3cd'},
                        {'range': [100, 200],'color': '#f8d7da'},
                    ],
                    'threshold': {'line': {'color': 'red', 'width': 3}, 'thickness': 0.75, 'value': 100}
                },
                number={'suffix': '%', 'font': {'size': 36}},
            ))
            fig2.update_layout(height=300, paper_bgcolor='rgba(0,0,0,0)',
                               font=dict(family='DM Sans'))

            col_g1, col_g2 = st.columns(2)
            with col_g1:
                st.plotly_chart(fig2, use_container_width=True)
            with col_g2:
                # Parameter pendukung radar/bar
                params_supp = ['Suhu', 'pH', 'DO', 'TSS']
                vals_norm   = [
                    min(d['suhu']/35*100, 100),
                    min(d['ph']/14*100, 100),
                    min(d['do']/10*100, 100),
                    max(0, 100 - d['tss']/100*100)
                ]
                fig3 = go.Figure(go.Bar(
                    x=params_supp, y=vals_norm,
                    marker_color=['#2d9e6b','#145a3c','#1b7a50','#0d3b2e'],
                    text=[f"{v:.0f}%" for v in vals_norm], textposition='outside'
                ))
                fig3.update_layout(
                    title="Indeks Kualitas Parameter Pendukung (%)",
                    yaxis=dict(range=[0, 120]),
                    plot_bgcolor='rgba(255,255,255,0.9)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(family='DM Sans'),
                    height=300
                )
                st.plotly_chart(fig3, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — SIMBOL B3
# ═══════════════════════════════════════════════════════════════════════════════
elif menu == "☣️  Simbol B3":
    st.markdown("""
    <div class='header-card'>
        <h1>☣️ Identifikasi Simbol B3</h1>
        <p>Bahan Berbahaya dan Beracun (B3) — PP No. 22 Tahun 2021 & GHS/CLP Internasional</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class='info-box'>
        <b>📌 Tentang Simbol B3:</b> Simbol B3 (Bahan Berbahaya dan Beracun) adalah piktogram yang
        digunakan untuk mengkomunikasikan bahaya suatu bahan kimia. Di Indonesia, penggunaan simbol
        B3 mengacu pada <b>PP No. 22 Tahun 2021</b> dan sistem <b>GHS (Globally Harmonized System)</b>.
        Pengenalan simbol ini sangat penting dalam penanganan limbah laboratorium pengujian kualitas air.
    </div>
    """, unsafe_allow_html=True)

    b3_data = [
        {"simbol": "☠️", "nama": "Toksik Akut", "kode": "GHS06",
         "warna": "#c62828", "deskripsi": "Bahan yang dapat menyebabkan kematian atau kerusakan serius pada organ dalam dosis tunggal atau berulang kecil.",
         "contoh": "Merkuri (Hg), Sianida (CN⁻), Arsen (As)", "penanganan": "Gunakan APD lengkap. Simpan terpisah. Buang sesuai prosedur limbah B3."},
        {"simbol": "🧪", "nama": "Korosif", "kode": "GHS05",
         "warna": "#e65100", "deskripsi": "Menyebabkan kerusakan pada kulit, mata, atau bahan lain melalui reaksi kimia.",
         "contoh": "HCl, H₂SO₄, NaOH pekat", "penanganan": "Simpan di lemari asam. Gunakan sarung tangan nitril dan pelindung mata."},
        {"simbol": "🔥", "nama": "Mudah Terbakar", "kode": "GHS02",
         "warna": "#f57f17", "deskripsi": "Bahan yang dapat menyala secara spontan atau dalam kondisi tertentu.",
         "contoh": "Etanol, Aseton, Metanol", "penanganan": "Jauhkan dari sumber nyala. Simpan di tempat berventilasi. Tanda DILARANG MEROKOK."},
        {"simbol": "💥", "nama": "Eksplosif", "kode": "GHS01",
         "warna": "#d84315", "deskripsi": "Dapat meledak akibat panas, gesekan, benturan, atau reaksi kimia.",
         "contoh": "Kalium perklorat, Asam pikrat", "penanganan": "Penanganan oleh personel terlatih. Simpan di area khusus jauh dari panas."},
        {"simbol": "☢️", "nama": "Radioaktif", "kode": "GHS-RAD",
         "warna": "#6a1b9a", "deskripsi": "Memancarkan radiasi ion yang berbahaya bagi organisme hidup.",
         "contoh": "Uranium, Radium, Tritium", "penanganan": "Penanganan sesuai BAPETEN. Gunakan dosimeter. Area terbatas."},
        {"simbol": "⚠️", "nama": "Iritan / Berbahaya", "kode": "GHS07",
         "warna": "#f9a825", "deskripsi": "Menyebabkan iritasi pada kulit, mata, atau saluran pernapasan.",
         "contoh": "Asam asetat encer, Kloroform, Formaldehid encer", "penanganan": "Gunakan masker, sarung tangan, dan bekerja di lemari asam."},
        {"simbol": "🌿", "nama": "Berbahaya bagi Lingkungan", "kode": "GHS09",
         "warna": "#1b5e20", "deskripsi": "Menyebabkan kerusakan pada ekosistem akuatik baik jangka pendek maupun panjang.",
         "contoh": "Pestisida, Logam berat (Pb, Cd), Surfaktan", "penanganan": "Jangan dibuang ke saluran air. Neutralisasi sebelum disposal."},
        {"simbol": "🫁", "nama": "Toksik Organ Spesifik", "kode": "GHS08",
         "warna": "#4a148c", "deskripsi": "Menyebabkan kerusakan serius pada organ spesifik manusia (hati, ginjal, sistem saraf).",
         "contoh": "Benzena (sumsum tulang), Karbon tetraklorida (hati)", "penanganan": "Pemantauan kesehatan berkala. Batas paparan ketat."},
        {"simbol": "💨", "nama": "Gas Bertekanan", "kode": "GHS04",
         "warna": "#0277bd", "deskripsi": "Gas atau campuran gas yang disimpan dalam wadah bertekanan tinggi.",
         "contoh": "Oksigen (O₂), Nitrogen (N₂), CO₂", "penanganan": "Amankan silinder. Jauhkan dari panas. Ventilasi memadai."},
    ]

    # Search filter
    cari = st.text_input("🔍 Cari simbol B3...", placeholder="Contoh: korosif, toksik, mudah terbakar")
    if cari:
        b3_data = [b for b in b3_data if cari.lower() in b['nama'].lower() or
                   cari.lower() in b['deskripsi'].lower() or cari.lower() in b['contoh'].lower()]

    cols = st.columns(3)
    for i, b3 in enumerate(b3_data):
        with cols[i % 3]:
            st.markdown(f"""
            <div class='b3-card' style='border-top-color:{b3["warna"]};'>
                <div style='font-size:3.2rem; margin-bottom:8px;'>{b3["simbol"]}</div>
                <div class='b3-nama'>{b3["nama"]}</div>
                <div class='b3-kode'>{b3["kode"]}</div>
                <div class='b3-desc'>{b3["deskripsi"]}</div>
                <div class='bg-inner-card'>
                    <b>Contoh:</b> {b3["contoh"]}<br>
                    <b>Penanganan:</b> {b3["penanganan"]}
                </div>
            </div>
            <br>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class='info-box' style='margin-top:20px;'>
        <b>📚 Referensi:</b><br>
        • PP No. 22 Tahun 2021 tentang Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup<br>
        • PermenLHK No. P.12/MENLHK/SETJEN/PLB.3/5/2020 tentang Penyimpanan Limbah B3<br>
        • GHS — Globally Harmonized System of Classification and Labelling of Chemicals (UN, Rev. 9, 2021)<br>
        • SNI ISO 17025:2017 — Persyaratan Umum Kompetensi Laboratorium Pengujian
    </div>
    """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — TENTANG APLIKASI
# ═══════════════════════════════════════════════════════════════════════════════
elif menu == "ℹ️  Tentang Aplikasi":
    st.markdown("""
    <div class='header-card'>
        <h1>ℹ️ Tentang Aplikasi CQE</h1>
        <p>Informasi aplikasi, regulasi yang digunakan, dan tim pengembang</p>
    </div>
    """, unsafe_allow_html=True)

    tab_a, tab_b, tab_c = st.tabs(["📱 Tentang Aplikasi", "⚖️ Regulasi & Referensi", "👥 Tim Pengembang"])

    with tab_a:
        col_a, col_b = st.columns([1, 1])
        with col_a:
            st.markdown("""
            <div class='about-section'>
                <h3 class='txt-heading' style='font-family: Playfair Display, serif;'>
                    🌿 Coliform Quality Evaluator (CQE)
                </h3>
                <p class='txt-secondary' style='line-height:1.7; font-size:0.95rem;'>
                    CQE adalah perangkat lunak evaluasi kualitas bakteriologis air sungai yang dikembangkan
                    untuk mendukung pemantauan dan pengelolaan kualitas air di Indonesia secara
                    berbasis data dan ilmiah.
                </p>
                <p class='txt-secondary' style='line-height:1.7; font-size:0.95rem;'>
                    Aplikasi ini mengintegrasikan metode analisis laboratorium standar dengan sistem
                    evaluasi otomatis berdasarkan regulasi lingkungan yang berlaku, sehingga memudahkan
                    pengambilan keputusan dalam pengelolaan sumber daya air.
                </p>
                <hr style='border-color: var(--border-card);'>
                <table style='width:100%; font-size:0.88rem;'>
                    <tr><td class='txt-muted' style='padding:4px 0;'>Versi</td><td class='txt-primary'><b>1.0.0 (2026)</b></td></tr>
                    <tr><td class='txt-muted' style='padding:4px 0;'>Platform</td><td class='txt-primary'><b>Streamlit (Python)</b></td></tr>
                    <tr><td class='txt-muted' style='padding:4px 0;'>Metode Analisis</td><td class='txt-primary'><b>MPN 3 & 5 Tabung</b></td></tr>
                    <tr><td class='txt-muted' style='padding:4px 0;'>Lisensi</td><td class='txt-primary'><b>MIT License</b></td></tr>
                </table>
            </div>
            """, unsafe_allow_html=True)

        with col_b:
            st.markdown("""
            <div class='about-section'>
                <h3 class='txt-heading' style='font-family: Playfair Display, serif;'>🔬 Metodologi</h3>
                <div class='rec-item'><b>Most Probable Number (MPN)</b><br>
                    <span style='font-size:0.85rem;'>Metode statistik berdasarkan jumlah tabung positif
                    untuk memperkirakan kepadatan bakteri coliform.</span></div>
                <div class='rec-item'><b>Uji Presumptif & Konfirmasi</b><br>
                    <span style='font-size:0.85rem;'>Sesuai SNI 01-2332.1-2006 dan APHA Standard Methods
                    for Examination of Water and Wastewater.</span></div>
                <div class='rec-item'><b>Evaluasi Baku Mutu</b><br>
                    <span style='font-size:0.85rem;'>Perbandingan otomatis terhadap PP No. 22/2021
                    Lampiran VI (Baku Mutu Air Sungai).</span></div>
                <div class='rec-item'><b>Sistem Rekomendasi</b><br>
                    <span style='font-size:0.85rem;'>Berbasis rule-based system dengan threshold
                    3-level: Aman, Waspada, dan Bahaya.</span></div>
            </div>
            """, unsafe_allow_html=True)

    with tab_b:
        regs = [
            ("PP No. 22 Tahun 2021", "Penyelenggaraan Perlindungan dan Pengelolaan Lingkungan Hidup — Lampiran VI Baku Mutu Air Sungai. Menetapkan baku mutu coliform untuk kelas I, II, dan III."),
            ("Permenkes No. 32 Tahun 2017", "Standar Baku Mutu Kesehatan Lingkungan untuk Air Keperluan Higiene Sanitasi, Kolam Renang, Solus Per Aqua, dan Pemandian Umum."),
            ("SNI 01-2332.1-2006", "Metode Pengujian Mikrobiologi — Penentuan Angka Lempeng Total (ALT) dan Coliform pada Produk Perikanan (adaptasi untuk air sungai)."),
            ("APHA Standard Methods 9221", "Standard Methods for the Examination of Water and Wastewater, 23rd Ed. — Multiple-Tube Fermentation Technique for Members of the Coliform Group."),
            ("Peraturan Menteri LHK No. P.68/2016", "Baku Mutu Air Limbah Domestik yang diacu untuk penentuan sumber pencemar coliform dari limbah rumah tangga."),
            ("WHO Guidelines for Drinking-water Quality, 4th Ed.", "Panduan WHO untuk batas E. coli dalam air minum (0 MPN/100 mL) sebagai referensi komparasi internasional."),
        ]
        for reg, ket in regs:
            st.markdown(f"""
            <div class='about-section' style='padding:18px 22px; margin-bottom:12px;'>
                <b class='reg-title'>📜 {reg}</b>
                <p class='reg-desc'>{ket}</p>
            </div>
            """, unsafe_allow_html=True)

    with tab_c:
        st.markdown("<div class='section-title'>👥 Tim Pengembang CQE</div>", unsafe_allow_html=True)
        st.markdown("<p class='txt-secondary' style='font-size:0.92rem;'>Aplikasi CQE dikembangkan oleh tim multidisiplin yang terdiri dari pakar teknik lingkungan, mikrobiologi, dan rekayasa perangkat lunak. Isi nama dan peran tim Anda di sini.</p>", unsafe_allow_html=True)

        team = [
            {"nama": "Barkach Yoni Wibowo", "NIM": "2530601", "icon": "👨‍🔬"},
            {"nama": "Dodi Prayuda", "NIM": "2530509", "icon": "🧬"},
            {"nama": "Guru Cantika Alami", "NIM": "2530619", "icon": "💻"},
            {"nama": "Ibnu Alfarizhi Putra Satria", "NIM": "2530620", "icon": "⚖️"},
            {"nama": "Kanaka Abista", "NIM": "2530623", "icon": "📊"},
        ]
        cols_t = st.columns(3)
        for i, m in enumerate(team):
            with cols_t[i % 3]:
                st.markdown(f"""
                <div class='team-card' style='margin-bottom:16px;'>
                    <div style='font-size:2.5rem;'>{m["icon"]}</div>
                    <h4>{m["nama"]}</h4>
                    <p>NIM: {m["NIM"]}</p>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("""
        <div class='about-section' style='margin-top:24px; text-align:center;'>
            <p class='about-footer-text'>
                🌿 <b>Coliform Quality Evaluator (CQE)</b> dikembangkan sebagai kontribusi nyata
                dalam mendukung tata kelola kualitas air sungai yang berkelanjutan di Indonesia.<br>
                Untuk pertanyaan, kolaborasi, atau pelaporan bug, silakan hubungi tim pengembang.
            </p>
            <div class='about-footer-copy'>
                © 2026 Tim CQE — Seluruh hak cipta dilindungi undang-undang
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='footer'>
        🌿 Coliform Quality Evaluator (CQE) v1.0.0 — Berbasis PP No. 22 Tahun 2021
    </div>
    """, unsafe_allow_html=True)
