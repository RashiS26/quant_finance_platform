"""
Shared styles and UI helpers for the Quant Finance Platform.
Import this in every page: from utils.styles import apply_theme, metric_card
"""

import streamlit as st


def apply_theme():
    """Inject global CSS — call at the top of every page."""
    st.markdown("""
    <style>
    /* ── Google Fonts ─────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

    /* ── Root palette ────────────────────────────────────── */
    :root {
        --bg-base:       #07080d;
        --bg-surface:    #0e1018;
        --bg-card:       #13161f;
        --bg-card-hover: #181c28;
        --border:        #1e2235;
        --border-bright: #2a304a;
        --accent-green:  #00e5a0;
        --accent-blue:   #3d9bff;
        --accent-red:    #ff4f6e;
        --accent-amber:  #f5a623;
        --accent-purple: #a78bfa;
        --text-primary:  #e8eaf2;
        --text-secondary:#7a809e;
        --text-muted:    #3e4460;
        --font-display:  'Space Mono', monospace;
        --font-body:     'DM Sans', sans-serif;
        --font-mono:     'DM Mono', monospace;
    }

    /* ── Full app reset ──────────────────────────────────── */
    html, body, [data-testid="stAppViewContainer"],
    [data-testid="stMain"], .main { 
        background-color: var(--bg-base) !important; 
        font-family: var(--font-body);
        color: var(--text-primary);
    }

    /* ── Sidebar ─────────────────────────────────────────── */
    [data-testid="stSidebar"] {
        background-color: var(--bg-surface) !important;
        border-right: 1px solid var(--border) !important;
    }
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] label { 
        color: var(--text-secondary) !important; 
        font-family: var(--font-body);
    }
    [data-testid="stSidebarNav"] a {
        color: var(--text-secondary) !important;
        font-family: var(--font-mono);
        font-size: 0.82rem;
        letter-spacing: 0.04em;
        padding: 6px 12px !important;
        border-radius: 6px;
        transition: all 0.2s;
    }
    [data-testid="stSidebarNav"] a:hover {
        color: var(--accent-green) !important;
        background: rgba(0,229,160,0.06) !important;
    }

    /* ── Hide Streamlit chrome ───────────────────────────── */
    #MainMenu, footer, header { visibility: hidden; }
    [data-testid="stToolbar"] { display: none; }

    /* ── Typography ──────────────────────────────────────── */
    h1, h2, h3, h4 { font-family: var(--font-display) !important; }
    h1 { font-size: 1.8rem !important; color: var(--text-primary) !important; }
    h2 { font-size: 1.25rem !important; color: var(--text-secondary) !important; 
         letter-spacing: 0.06em; text-transform: uppercase; }
    p, span, div { font-family: var(--font-body); }
    code { font-family: var(--font-mono) !important; color: var(--accent-green) !important; }

    /* ── Streamlit widgets ───────────────────────────────── */
    [data-testid="stSelectbox"] > div,
    [data-testid="stTextInput"] > div > div {
        background: var(--bg-card) !important;
        border: 1px solid var(--border-bright) !important;
        border-radius: 8px !important;
        color: var(--text-primary) !important;
    }
    [data-testid="stSlider"] .stSlider { color: var(--accent-green) !important; }

    /* ── Plotly charts: transparent background ───────────── */
    .js-plotly-plot .plotly, .plot-container { background: transparent !important; }

    /* ── Dataframes ──────────────────────────────────────── */
    [data-testid="stDataFrame"] { 
        border: 1px solid var(--border) !important; 
        border-radius: 10px !important; 
    }

    /* ── Tabs ────────────────────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-surface) !important;
        border-bottom: 1px solid var(--border) !important;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--text-secondary) !important;
        font-family: var(--font-mono);
        font-size: 0.8rem;
        letter-spacing: 0.05em;
        border-radius: 6px 6px 0 0;
    }
    .stTabs [aria-selected="true"] {
        color: var(--accent-green) !important;
        border-bottom: 2px solid var(--accent-green) !important;
    }

    /* ── Buttons ─────────────────────────────────────────── */
    .stButton > button {
        background: transparent !important;
        border: 1px solid var(--accent-green) !important;
        color: var(--accent-green) !important;
        font-family: var(--font-mono) !important;
        font-size: 0.8rem;
        letter-spacing: 0.06em;
        border-radius: 6px;
        padding: 6px 16px;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: rgba(0,229,160,0.08) !important;
        box-shadow: 0 0 16px rgba(0,229,160,0.15);
    }

    /* ── Section divider ─────────────────────────────────── */
    hr { border-color: var(--border) !important; margin: 1.5rem 0; }
    </style>
    """, unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "", tag: str = ""):
    """Renders a styled page header with optional tag badge."""
    tag_html = f'<span style="font-family:var(--font-mono);font-size:0.7rem;color:var(--accent-green);background:rgba(0,229,160,0.08);border:1px solid rgba(0,229,160,0.2);padding:2px 10px;border-radius:20px;letter-spacing:0.08em;">{tag}</span>' if tag else ""
    st.markdown(f"""
    <div style="padding: 1.5rem 0 1rem; border-bottom: 1px solid var(--border); margin-bottom: 1.5rem;">
        {tag_html}
        <h1 style="margin: 6px 0 4px; font-family: var(--font-display); 
                   font-size: 2rem; letter-spacing: -0.02em; color: var(--text-primary);">
            {title}
        </h1>
        <p style="margin:0; color: var(--text-secondary); font-size: 0.9rem;">
            {subtitle}
        </p>
    </div>
    """, unsafe_allow_html=True)


def metric_card(label: str, value: str, delta: str = "", delta_positive: bool = True,
                accent: str = "#00e5a0"):
    """Renders a single dark metric card."""
    delta_color = "#00e5a0" if delta_positive else "#ff4f6e"
    delta_icon  = "▲" if delta_positive else "▼"
    delta_html  = f'<div style="font-family:var(--font-mono);font-size:0.75rem;color:{delta_color};margin-top:4px;">{delta_icon} {delta}</div>' if delta else ""
    st.markdown(f"""
    <div style="
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-top: 2px solid {accent};
        border-radius: 10px;
        padding: 1rem 1.2rem;
        transition: border-color 0.2s;
    ">
        <div style="font-family:var(--font-mono);font-size:0.7rem;
                    color:var(--text-muted);letter-spacing:0.1em;
                    text-transform:uppercase;margin-bottom:6px;">{label}</div>
        <div style="font-family:var(--font-display);font-size:1.6rem;
                    color:var(--text-primary);letter-spacing:-0.02em;">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def section_title(text: str):
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin:1.5rem 0 0.8rem;">
        <span style="width:3px;height:18px;background:var(--accent-green);
                     border-radius:2px;display:inline-block;"></span>
        <span style="font-family:var(--font-mono);font-size:0.75rem;
                     letter-spacing:0.1em;text-transform:uppercase;
                     color:var(--text-secondary);">{text}</span>
    </div>
    """, unsafe_allow_html=True)


def status_badge(text: str, color: str = "green"):
    colors = {
        "green":  ("#00e5a0", "rgba(0,229,160,0.08)", "rgba(0,229,160,0.2)"),
        "red":    ("#ff4f6e", "rgba(255,79,110,0.08)", "rgba(255,79,110,0.2)"),
        "amber":  ("#f5a623", "rgba(245,166,35,0.08)", "rgba(245,166,35,0.2)"),
        "blue":   ("#3d9bff", "rgba(61,155,255,0.08)", "rgba(61,155,255,0.2)"),
        "purple": ("#a78bfa", "rgba(167,139,250,0.08)", "rgba(167,139,250,0.2)"),
    }
    fg, bg, border = colors.get(color, colors["green"])
    return f'<span style="font-family:var(--font-mono);font-size:0.7rem;color:{fg};background:{bg};border:1px solid {border};padding:2px 8px;border-radius:12px;">{text}</span>'


PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(13,16,24,0.6)",
    font=dict(family="DM Sans", color="#7a809e", size=12),
    title_font=dict(family="Space Mono", color="#e8eaf2", size=14),
    xaxis=dict(gridcolor="#1e2235", linecolor="#1e2235", tickfont=dict(color="#7a809e")),
    yaxis=dict(gridcolor="#1e2235", linecolor="#1e2235", tickfont=dict(color="#7a809e")),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#7a809e")),
    margin=dict(l=0, r=0, t=36, b=0),
    hoverlabel=dict(bgcolor="#0e1018", font_color="#e8eaf2", bordercolor="#2a304a"),
)
