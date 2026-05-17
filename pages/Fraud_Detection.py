"""
pages/5_🔍_Fraud_Detection.py — Fraud / Anomaly Detection
Isolation Forest on OHLCV features, anomaly timeline, scatter plot, CSV upload.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="Fraud Detection · QuantEdge", layout="wide", page_icon="🔍")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.data_fetcher  import fetch_stock_data, load_csv
from modules.fraud_detector import detect_anomalies

apply_theme()

page_header(
    "Anomaly Detection",
    "Isolation Forest · Transaction risk · Unusual price-volume patterns",
    tag="FRAUD DETECTION"
)

# ── Data source ────────────────────────────────────────────────────
section_title("Data Source")

src = st.radio("", ["Live market data", "Upload CSV"],
               horizontal=True, label_visibility="collapsed")

if src == "Upload CSV":
    uploaded = st.file_uploader(
        "Upload OHLCV CSV (columns: Date, Open, High, Low, Close, Volume)",
        type=["csv"]
    )
    if uploaded:
        df_raw = load_csv(uploaded)
    else:
        st.info("Upload a CSV file to continue.")
        st.stop()
else:
    c1, c2 = st.columns([2, 2])
    with c1:
        ticker = st.text_input("Ticker", "AAPL").upper().strip()
    with c2:
        period = st.selectbox("Period", ["6mo","1y","2y","3y"], index=1)

    @st.cache_data(ttl=300)
    def load_live(t, p):
        return fetch_stock_data(t, p)

    with st.spinner("Fetching data …"):
        df_raw = load_live(ticker, period)

# ── Anomaly detection settings ─────────────────────────────────────
section_title("Detection Settings")

sc1, sc2, sc3 = st.columns(3)
with sc1:
    contamination = st.slider("Contamination ratio", 0.01, 0.15, 0.05, 0.01,
                               help="Expected fraction of anomalies in the dataset")
with sc2:
    feature_opts = [c for c in ["Close","Volume","Return_1d","High","Low"] if c in df_raw.columns or c == "Return_1d"]
    selected_features = st.multiselect("Features", feature_opts, default=["Close","Volume"])
with sc3:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    detect_btn = st.button("⚡  Run Detection", use_container_width=True)

# ── Compute returns if needed ──────────────────────────────────────
df_raw["Return_1d"] = df_raw["Close"].pct_change()

valid_features = [f for f in (selected_features or ["Close","Volume"]) if f in df_raw.columns]
if not valid_features:
    st.error("No valid features selected."); st.stop()

# ── Run Isolation Forest ───────────────────────────────────────────
with st.spinner("Running Isolation Forest …"):
    df_anom = detect_anomalies(df_raw, features=valid_features, contamination=contamination)

n_anomalies = df_anom["Is_Anomaly"].sum()
n_normal    = (~df_anom["Is_Anomaly"]).sum()
anom_pct    = n_anomalies / len(df_anom) * 100

# ── Metrics ────────────────────────────────────────────────────────
section_title("Summary")
m1, m2, m3, m4 = st.columns(4)
with m1: metric_card("Total Records",    f"{len(df_anom):,}",       accent="#3d9bff")
with m2: metric_card("Anomalies Found",  f"{n_anomalies:,}",        accent="#ff4f6e")
with m3: metric_card("Normal Records",   f"{n_normal:,}",           accent="#00e5a0")
with m4: metric_card("Anomaly Rate",     f"{anom_pct:.1f}%",
                     delta="High" if anom_pct > 8 else "Normal",
                     delta_positive=anom_pct <= 8,
                     accent="#f5a623" if anom_pct > 8 else "#00e5a0")

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ── Timeline chart ─────────────────────────────────────────────────
section_title("Anomaly Timeline")

normal_df = df_anom[~df_anom["Is_Anomaly"]]
anom_df   = df_anom[ df_anom["Is_Anomaly"]]

fig_timeline = go.Figure()

fig_timeline.add_trace(go.Scatter(
    x=normal_df.index, y=normal_df["Close"],
    mode="lines", name="Normal",
    line=dict(color="#3d9bff", width=1.5)
))

fig_timeline.add_trace(go.Scatter(
    x=anom_df.index, y=anom_df["Close"],
    mode="markers", name="Anomaly",
    marker=dict(
        color="#ff4f6e", size=9,
        symbol="x",
        line=dict(color="#ff4f6e", width=2)
    )
))

fig_timeline.update_layout(**{**PLOTLY_LAYOUT,
                               "height": 380,
                               "title": "Price Timeline — Anomalies Highlighted"})
st.plotly_chart(fig_timeline, use_container_width=True)

# ── Scatter: Close vs Volume ───────────────────────────────────────
section_title("Feature Scatter — Close vs Volume")

fig_scatter = go.Figure()

fig_scatter.add_trace(go.Scatter(
    x=normal_df["Volume"], y=normal_df["Close"],
    mode="markers", name="Normal",
    marker=dict(color="#3d9bff", size=5, opacity=0.5)
))
fig_scatter.add_trace(go.Scatter(
    x=anom_df["Volume"], y=anom_df["Close"],
    mode="markers", name="Anomaly",
    marker=dict(color="#ff4f6e", size=9, symbol="x",
                line=dict(color="#ff4f6e", width=2))
))

fig_scatter.update_layout(**{**PLOTLY_LAYOUT,
                              "height": 360,
                              "title": "Volume vs Close Price",
                              "xaxis_title": "Volume",
                              "yaxis_title": "Close Price"})
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Anomaly score distribution ─────────────────────────────────────
section_title("Anomaly Score Distribution")

fig_score = go.Figure()
fig_score.add_trace(go.Histogram(
    x=df_anom["Anomaly_Score"],
    marker_color="#a78bfa", opacity=0.75,
    xbins=dict(start=-1.5, end=1.5, size=0.1),
    name="Anomaly Score"
))
fig_score.add_vline(x=0, line_color="#ff4f6e", line_dash="dash",
                    line_width=1.5,
                    annotation_text="Decision boundary",
                    annotation_font_color="#ff4f6e",
                    annotation_font_size=11)
fig_score.update_layout(**{**PLOTLY_LAYOUT,
                            "height": 280,
                            "title": "Isolation Forest Score (-1 = anomaly, 1 = normal)"})
st.plotly_chart(fig_score, use_container_width=True)

# ── Anomaly table ──────────────────────────────────────────────────
section_title("Flagged Records")

if len(anom_df) > 0:
    display_cols = [c for c in ["Open","High","Low","Close","Volume","Return_1d","Anomaly_Score"]
                    if c in anom_df.columns]
    st.dataframe(
        anom_df[display_cols].style
            .format({c: "{:.4f}" for c in display_cols if c not in ["Volume","Anomaly_Score"]})
            .format({"Volume": "{:,.0f}", "Anomaly_Score": "{:.0f}"}),
        use_container_width=True,
        height=300
    )
    csv_export = anom_df[display_cols].to_csv().encode("utf-8")
    st.download_button(
        label="⬇  Download Flagged Records",
        data=csv_export,
        file_name="anomalies_detected.csv",
        mime="text/csv"
    )
else:
    st.success("No anomalies detected with current settings.")