"""
pages/2_⚠️_Risk_Analytics.py — Risk Analytics Engine
VaR (3 methods), Sharpe ratio, volatility cone, drawdown, portfolio risk.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="Risk · QuantEdge", layout="wide", page_icon="⚠️")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.data_fetcher import fetch_stock_data, fetch_multiple
from modules.risk_engine  import (daily_returns, annualized_volatility,
                                   sharpe_ratio, var_historical,
                                   var_parametric, var_monte_carlo,
                                   max_drawdown, portfolio_risk)

apply_theme()

page_header(
    "Risk Analytics",
    "Volatility · Sharpe Ratio · Value at Risk · Drawdown · Portfolio Risk",
    tag="RISK ENGINE"
)

# ── Controls ───────────────────────────────────────────────────────
c1, c2, c3 = st.columns([2, 1.5, 1.5])
with c1:
    raw_tickers = st.text_input("Tickers (comma-separated)", "AAPL, MSFT, GOOGL, TSLA")
    tickers = [t.strip().upper() for t in raw_tickers.split(",") if t.strip()]
with c2:
    period = st.selectbox("Period", ["6mo","1y","2y","3y","5y"], index=1)
with c3:
    confidence = st.selectbox("VaR Confidence Level", [0.90, 0.95, 0.99], index=1,
                               format_func=lambda x: f"{int(x*100)}%")

# ── Load data ──────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def load_all(tickers, period):
    return fetch_multiple(tickers, period)

with st.spinner("Computing risk metrics …"):
    try:
        data = load_all(tickers, period)
    except Exception as e:
        st.error(str(e)); st.stop()

# ── Per-ticker metrics ─────────────────────────────────────────────
section_title("Risk Metrics Per Asset")

metric_rows = []
for t, df in data.items():
    if len(df) < 10:
        continue
    ret = daily_returns(df)
    metric_rows.append({
        "Ticker":         t,
        "Ann. Vol (%)":   round(annualized_volatility(ret) * 100, 2),
        "Sharpe Ratio":   round(sharpe_ratio(ret), 3),
        "VaR 95% (hist)": round(var_historical(ret, confidence) * 100, 3),
        "VaR 95% (para)": round(var_parametric(ret, confidence) * 100, 3),
        "Max Drawdown %": round(max_drawdown(df["Close"]) * 100, 2),
    })

if metric_rows:
    metrics_df = pd.DataFrame(metric_rows).set_index("Ticker")
    st.markdown("""
    <style>
    [data-testid="stDataFrame"] { border-radius: 10px !important; }
    </style>
    """, unsafe_allow_html=True)
    st.dataframe(
        metrics_df.style
            .background_gradient(subset=["Ann. Vol (%)"], cmap="Reds")
            .background_gradient(subset=["Sharpe Ratio"],  cmap="Greens")
            .format("{:.2f}"),
        use_container_width=True,
        height=240
    )

st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

# Focus on single ticker for deep-dive
section_title("Deep Dive — Single Asset")
focus = st.selectbox("Select asset for deep-dive", tickers)
df_f  = data.get(focus, pd.DataFrame())

if len(df_f) < 10:
    st.warning("Not enough data."); st.stop()

ret_f = daily_returns(df_f)

# Metric cards
m1, m2, m3, m4 = st.columns(4)
var_h = var_historical(ret_f, confidence)
var_p = var_parametric(ret_f, confidence)
var_m = var_monte_carlo(ret_f, confidence)
sr    = sharpe_ratio(ret_f)

with m1: metric_card("VaR Historical",  f"{var_h*100:.3f}%", accent="#ff4f6e")
with m2: metric_card("VaR Parametric",  f"{var_p*100:.3f}%", accent="#f5a623")
with m3: metric_card("VaR Monte Carlo", f"{var_m*100:.3f}%", accent="#a78bfa")
with m4: metric_card("Sharpe Ratio", f"{sr:.3f}",
                     delta="Good" if sr > 1 else "Needs improvement",
                     delta_positive=sr > 1, accent="#3d9bff")

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

# ── Two charts side by side ────────────────────────────────────────
left, right = st.columns(2)

with left:
    section_title("Returns Distribution + VaR")
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(
        x=ret_f * 100, nbinsx=60,
        marker_color="#3d9bff", opacity=0.7, name="Daily Returns"
    ))
    for val, label, color in [
        (var_h*100, f"VaR Hist {confidence*100:.0f}%", "#ff4f6e"),
        (var_p*100, f"VaR Para {confidence*100:.0f}%", "#f5a623"),
        (var_m*100, f"VaR MC {confidence*100:.0f}%",   "#a78bfa"),
    ]:
        fig_hist.add_vline(x=val, line_color=color, line_width=1.5,
                           line_dash="dash",
                           annotation_text=label,
                           annotation_font_color=color,
                           annotation_font_size=10)
    fig_hist.update_layout(**{**PLOTLY_LAYOUT, "height": 360,
                               "title": f"{focus} Return Distribution"})
    st.plotly_chart(fig_hist, use_container_width=True)

with right:
    section_title("Drawdown Over Time")
    prices   = df_f["Close"]
    roll_max = prices.cummax()
    drawdown = (prices - roll_max) / roll_max * 100

    fig_dd = go.Figure()
    fig_dd.add_trace(go.Scatter(
        x=df_f.index, y=drawdown,
        fill="tozeroy", fillcolor="rgba(255,79,110,0.15)",
        line=dict(color="#ff4f6e", width=1.5),
        name="Drawdown %"
    ))
    fig_dd.update_layout(**{**PLOTLY_LAYOUT, "height": 360,
                             "title": f"{focus} Drawdown %",
                             "yaxis_ticksuffix": "%"})
    st.plotly_chart(fig_dd, use_container_width=True)

# ── Monte Carlo simulation ─────────────────────────────────────────
section_title("Monte Carlo Price Simulation (252 trading days)")

n_sims = st.slider("Number of simulations", 100, 2000, 500, step=100)

mu    = ret_f.mean()
sigma = ret_f.std()
S0    = df_f["Close"].iloc[-1]
T     = 252
sims  = np.zeros((T, n_sims))

np.random.seed(42)
for i in range(n_sims):
    shocks = np.random.normal(mu, sigma, T)
    sims[:, i] = S0 * np.cumprod(1 + shocks)

fig_mc = go.Figure()

# Plot subset of paths
for i in range(min(n_sims, 80)):
    fig_mc.add_trace(go.Scatter(
        y=sims[:, i],
        line=dict(color="rgba(61,155,255,0.07)", width=0.8),
        showlegend=False, hoverinfo="skip"
    ))

# Percentile bands
p5  = np.percentile(sims, 5,  axis=1)
p50 = np.percentile(sims, 50, axis=1)
p95 = np.percentile(sims, 95, axis=1)

fig_mc.add_trace(go.Scatter(y=p95, line=dict(color="#00e5a0", width=2, dash="dot"), name="95th pct"))
fig_mc.add_trace(go.Scatter(y=p50, line=dict(color="#f5a623", width=2.5),           name="Median"))
fig_mc.add_trace(go.Scatter(y=p5,  line=dict(color="#ff4f6e", width=2, dash="dot"), name="5th pct"))

fig_mc.update_layout(**{**PLOTLY_LAYOUT, "height": 380,
                         "title": f"{focus} — {n_sims} Monte Carlo Paths (1Y horizon)",
                         "xaxis_title": "Trading Days",
                         "yaxis_title": "Simulated Price (USD)"})
st.plotly_chart(fig_mc, use_container_width=True)

# Summary stats
st.markdown(f"""
<div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:0.5rem;">
  <div style="background:var(--bg-card);border:1px solid var(--border);
              border-radius:8px;padding:0.7rem 1rem;flex:1;min-width:120px;">
    <div style="font-family:var(--font-mono);font-size:0.65rem;
                color:var(--text-muted);letter-spacing:0.1em;text-transform:uppercase;">
      Expected (median)</div>
    <div style="font-family:var(--font-display);font-size:1.2rem;
                color:var(--accent-amber);margin-top:2px;">
      ${p50[-1]:,.2f}</div>
  </div>
  <div style="background:var(--bg-card);border:1px solid var(--border);
              border-radius:8px;padding:0.7rem 1rem;flex:1;min-width:120px;">
    <div style="font-family:var(--font-mono);font-size:0.65rem;
                color:var(--text-muted);letter-spacing:0.1em;text-transform:uppercase;">
      Upside (95th)</div>
    <div style="font-family:var(--font-display);font-size:1.2rem;
                color:var(--accent-green);margin-top:2px;">
      ${p95[-1]:,.2f}</div>
  </div>
  <div style="background:var(--bg-card);border:1px solid var(--border);
              border-radius:8px;padding:0.7rem 1rem;flex:1;min-width:120px;">
    <div style="font-family:var(--font-mono);font-size:0.65rem;
                color:var(--text-muted);letter-spacing:0.1em;text-transform:uppercase;">
      Downside (5th)</div>
    <div style="font-family:var(--font-display);font-size:1.2rem;
                color:var(--accent-red);margin-top:2px;">
      ${p5[-1]:,.2f}</div>
  </div>
  <div style="background:var(--bg-card);border:1px solid var(--border);
              border-radius:8px;padding:0.7rem 1rem;flex:1;min-width:120px;">
    <div style="font-family:var(--font-mono);font-size:0.65rem;
                color:var(--text-muted);letter-spacing:0.1em;text-transform:uppercase;">
      Current Price</div>
    <div style="font-family:var(--font-display);font-size:1.2rem;
                color:var(--text-primary);margin-top:2px;">
      ${S0:,.2f}</div>
  </div>
</div>
""", unsafe_allow_html=True)
