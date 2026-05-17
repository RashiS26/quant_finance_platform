"""
pages/4_💼_Portfolio.py — Portfolio Optimization
Efficient frontier, max-Sharpe allocation, correlation heatmap, weights pie.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="Portfolio · QuantEdge", layout="wide", page_icon="💼")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.data_fetcher import fetch_multiple
from modules.portfolio    import efficient_frontier, max_sharpe_portfolio

apply_theme()

page_header(
    "Portfolio Optimizer",
    "Efficient Frontier · Max-Sharpe Allocation · Correlation Matrix",
    tag="MARKOWITZ"
)

# ── Controls ───────────────────────────────────────────────────────
c1, c2, c3 = st.columns([3, 1.5, 1.5])
with c1:
    raw = st.text_input("Portfolio tickers (comma-separated)",
                        "AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, JPM")
    tickers = [t.strip().upper() for t in raw.split(",") if t.strip()]
with c2:
    period = st.selectbox("Period", ["1y","2y","3y","5y"], index=1)
with c3:
    n_sims = st.selectbox("Simulations", [1000, 3000, 5000, 10000], index=1)

run = st.button("⚡  Optimize Portfolio", use_container_width=False)

# ── Load ───────────────────────────────────────────────────────────
@st.cache_data(ttl=600)
def load_prices(tickers, period):
    data = fetch_multiple(tickers, period)
    price_df = pd.DataFrame({t: d["Close"] for t, d in data.items() if len(d) > 50})
    return price_df.dropna()

with st.spinner("Fetching price data …"):
    try:
        price_df = load_prices(tickers, period)
    except Exception as e:
        st.error(str(e)); st.stop()

returns_df = price_df.pct_change().dropna()
valid_tickers = list(price_df.columns)

# ── Efficient frontier ─────────────────────────────────────────────
section_title("Efficient Frontier")

@st.cache_data(ttl=600)
def compute_frontier(returns, n):
    return efficient_frontier(returns, n_portfolios=n)

with st.spinner(f"Running {n_sims:,} portfolio simulations …"):
    ef_df = compute_frontier(returns_df, n_sims)
    best  = max_sharpe_portfolio(returns_df)

fig_ef = go.Figure()

# All simulated portfolios — colour by Sharpe
fig_ef.add_trace(go.Scatter(
    x=ef_df["Volatility"] * 100,
    y=ef_df["Return"]     * 100,
    mode="markers",
    marker=dict(
        size=4,
        color=ef_df["Sharpe"],
        colorscale=[[0,"#1e2235"],[0.4,"#3d9bff"],[0.7,"#a78bfa"],[1,"#00e5a0"]],
        colorbar=dict(title="Sharpe", tickfont=dict(color="#7a809e")),
        opacity=0.7
    ),
    name="Portfolios",
    hovertemplate="Vol: %{x:.2f}%<br>Return: %{y:.2f}%<extra></extra>"
))

# Max-Sharpe star
fig_ef.add_trace(go.Scatter(
    x=[best["volatility"] * 100],
    y=[best["return"]     * 100],
    mode="markers",
    marker=dict(symbol="star", size=18, color="#f5a623",
                line=dict(color="#07080d", width=1.5)),
    name=f"Max Sharpe ({best['sharpe']:.2f})"
))

fig_ef.update_layout(**{**PLOTLY_LAYOUT,
                         "height": 460,
                         "title": "Efficient Frontier — Risk vs Return",
                         "xaxis_title": "Annualised Volatility (%)",
                         "yaxis_title": "Annualised Return (%)"})
st.plotly_chart(fig_ef, use_container_width=True)

# ── Optimal allocation ─────────────────────────────────────────────
section_title("Optimal Allocation — Max Sharpe Portfolio")

col_left, col_right = st.columns([1, 1])

with col_left:
    # Metric cards
    m1, m2, m3 = st.columns(3)
    with m1: metric_card("Expected Return",  f"{best['return']*100:.2f}%",    accent="#00e5a0")
    with m2: metric_card("Expected Vol",     f"{best['volatility']*100:.2f}%", accent="#f5a623")
    with m3: metric_card("Sharpe Ratio",     f"{best['sharpe']:.3f}",          accent="#3d9bff")

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    # Weights table
    weights_data = [(t, round(w * 100, 2)) for t, w in best["weights"].items() if w > 0.001]
    weights_data.sort(key=lambda x: x[1], reverse=True)

    for t, w in weights_data:
        bar_pct = int(w)
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;
                    margin-bottom:6px;padding:6px 10px;
                    background:var(--bg-card);border:1px solid var(--border);border-radius:8px;">
          <span style="font-family:var(--font-display);font-size:0.9rem;
                       color:var(--text-primary);width:60px;">{t}</span>
          <div style="flex:1;height:6px;background:var(--border);border-radius:3px;overflow:hidden;">
            <div style="width:{bar_pct}%;height:100%;
                        background:linear-gradient(90deg,#3d9bff,#00e5a0);
                        border-radius:3px;"></div>
          </div>
          <span style="font-family:var(--font-mono);font-size:0.85rem;
                       color:var(--accent-green);min-width:48px;text-align:right;">
            {w:.1f}%</span>
        </div>
        """, unsafe_allow_html=True)

with col_right:
    # Pie chart
    labels = [t for t, _ in weights_data]
    values = [w for _, w in weights_data]

    COLORS = ["#00e5a0","#3d9bff","#a78bfa","#f5a623","#ff4f6e","#5ee7df","#ffd180"]

    fig_pie = go.Figure(go.Pie(
        labels=labels, values=values,
        hole=0.55,
        marker=dict(colors=COLORS[:len(labels)],
                    line=dict(color="#07080d", width=2)),
        textfont=dict(family="DM Mono", size=12, color="#e8eaf2"),
        hovertemplate="%{label}: %{value:.1f}%<extra></extra>"
    ))
    fig_pie.add_annotation(
        text=f"<b>{best['sharpe']:.2f}</b><br>Sharpe",
        x=0.5, y=0.5, font=dict(size=16, color="#e8eaf2", family="Space Mono"),
        showarrow=False
    )
    fig_pie.update_layout(**{**PLOTLY_LAYOUT, "height": 380,
                              "title": "Weight Allocation",
                              "showlegend": True,
                              "legend": dict(font=dict(color="#7a809e", family="DM Mono", size=11))})
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Correlation heatmap ────────────────────────────────────────────
section_title("Correlation Matrix")

corr = returns_df.corr()

fig_corr = go.Figure(go.Heatmap(
    z=corr.values,
    x=corr.columns,
    y=corr.index,
    colorscale=[[0.0,"#ff4f6e"],[0.5,"#0e1018"],[1.0,"#00e5a0"]],
    zmid=0, zmin=-1, zmax=1,
    text=corr.values.round(2),
    texttemplate="%{text}",
    textfont=dict(size=11, family="DM Mono"),
    hovertemplate="%{x} vs %{y}: %{z:.3f}<extra></extra>",
    colorbar=dict(tickfont=dict(color="#7a809e"))
))

fig_corr.update_layout(**{**PLOTLY_LAYOUT,
                           "height": 400,
                           "title": "Return Correlation (Pairwise)"})
st.plotly_chart(fig_corr, use_container_width=True)

# ── Rolling performance ────────────────────────────────────────────
section_title("Cumulative Returns Comparison")

cumulative = (1 + returns_df).cumprod()

fig_cum = go.Figure()
palette = ["#00e5a0","#3d9bff","#a78bfa","#f5a623","#ff4f6e","#5ee7df","#ffd180"]

for i, col in enumerate(cumulative.columns):
    fig_cum.add_trace(go.Scatter(
        x=cumulative.index,
        y=cumulative[col],
        name=col,
        line=dict(color=palette[i % len(palette)], width=1.8)
    ))

fig_cum.update_layout(**{**PLOTLY_LAYOUT, "height": 360,
                          "title": "Cumulative Return (rebased to 1.0)",
                          "yaxis_tickformat": ".2f"})
st.plotly_chart(fig_cum, use_container_width=True)
