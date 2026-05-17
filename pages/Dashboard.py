
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="Dashboard · QuantEdge", layout="wide", page_icon="📈")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.data_fetcher import fetch_stock_data, fetch_multiple
from modules.indicators  import add_indicators

apply_theme()

# ── Header ─────────────────────────────────────────────────────────
page_header(
    "Stock Dashboard",
    "Live prices, candlestick charts & technical indicators",
    tag="LIVE MARKET"
)

# ── Controls ───────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns([2, 1.2, 1.2, 1])
with c1:
    ticker = st.text_input("Ticker symbol", value="AAPL",
                           placeholder="AAPL, TSLA, MSFT …").upper().strip()
with c2:
    period = st.selectbox("Period", ["1mo","3mo","6mo","1y","2y","5y"], index=3)
with c3:
    interval = st.selectbox("Interval", ["1d","1wk","1mo"], index=0)
with c4:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    fetch_btn = st.button("↻  Fetch", use_container_width=True)

st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────
@st.cache_data(ttl=180)
def load(t, p, i):
    return fetch_stock_data(t, p, i)

with st.spinner("Fetching market data …"):
    try:
        df = load(ticker, period, interval)
        df = add_indicators(df)
        ok = len(df) > 0
    except Exception as e:
        st.error(f"Could not fetch **{ticker}**: {e}")
        st.stop()

if not ok:
    st.warning(f"No data returned for **{ticker}**. Check the ticker symbol.")
    st.stop()

# ── Metrics row ────────────────────────────────────────────────────
latest  = df["Close"].iloc[-1]
prev    = df["Close"].iloc[-2]
chg     = latest - prev
chg_pct = chg / prev * 100
vol_ann = df["Close"].pct_change().std() * (252 ** 0.5) * 100
high52  = df["High"].max()
low52   = df["Low"].min()

section_title("Overview")
m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    metric_card("Last Price", f"${latest:,.2f}",
                delta=f"{chg_pct:+.2f}%", delta_positive=chg >= 0,
                accent="#00e5a0" if chg >= 0 else "#ff4f6e")
with m2:
    metric_card("Period High", f"${high52:,.2f}", accent="#3d9bff")
with m3:
    metric_card("Period Low",  f"${low52:,.2f}",  accent="#a78bfa")
with m4:
    metric_card("Ann. Volatility", f"{vol_ann:.1f}%",
                accent="#f5a623" if vol_ann > 30 else "#00e5a0")
with m5:
    rsi_val = df["RSI"].iloc[-1] if "RSI" in df.columns else None
    rsi_str = f"{rsi_val:.1f}" if rsi_val is not None else "—"
    rsi_accent = "#ff4f6e" if (rsi_val or 50) > 70 else ("#f5a623" if (rsi_val or 50) < 30 else "#00e5a0")
    metric_card("RSI (14)", rsi_str, accent=rsi_accent)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

# ── Main chart ─────────────────────────────────────────────────────
section_title("Price Chart")

tab1, tab2, tab3 = st.tabs(["  Candlestick  ", "  Line + MAs  ", "  MACD / RSI  "])

with tab1:
    # Candlestick + Bollinger + Volume
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        row_heights=[0.75, 0.25], vertical_spacing=0.04)

    # Bollinger bands
    if "BB_High" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_High"],
                                 line=dict(width=0), showlegend=False,
                                 hoverinfo="skip"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_Low"],
                                 fill="tonexty", fillcolor="rgba(61,155,255,0.06)",
                                 line=dict(width=0), name="BB Band",
                                 hoverinfo="skip"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_Mid"],
                                 line=dict(color="rgba(61,155,255,0.4)", width=1, dash="dot"),
                                 name="BB Mid", hoverinfo="skip"), row=1, col=1)

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"],   close=df["Close"],
        name=ticker,
        increasing_fillcolor="#00e5a0", increasing_line_color="#00e5a0",
        decreasing_fillcolor="#ff4f6e", decreasing_line_color="#ff4f6e",
        increasing_line_width=1, decreasing_line_width=1,
    ), row=1, col=1)

    # Volume bars
    colors = ["#00e5a0" if c >= o else "#ff4f6e"
              for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"],
                         name="Volume", marker_color=colors,
                         opacity=0.5, showlegend=False), row=2, col=1)

    layout = {**PLOTLY_LAYOUT,
              "height": 520,
              "title": f"{ticker} — Candlestick",
              "xaxis_rangeslider_visible": False,
              "yaxis2": dict(gridcolor="#1e2235", linecolor="#1e2235",
                             tickfont=dict(color="#7a809e"))}
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=df.index, y=df["Close"],
                              name="Close", line=dict(color="#00e5a0", width=2)))
    if "SMA_20" in df.columns:
        fig2.add_trace(go.Scatter(x=df.index, y=df["SMA_20"],
                                  name="SMA 20", line=dict(color="#3d9bff", width=1.2, dash="dot")))
    if "SMA_50" in df.columns:
        fig2.add_trace(go.Scatter(x=df.index, y=df["SMA_50"],
                                  name="SMA 50", line=dict(color="#a78bfa", width=1.2, dash="dot")))
    if "EMA_12" in df.columns:
        fig2.add_trace(go.Scatter(x=df.index, y=df["EMA_12"],
                                  name="EMA 12", line=dict(color="#f5a623", width=1, dash="dash")))

    fig2.update_layout(**{**PLOTLY_LAYOUT, "height": 420,
                          "title": f"{ticker} — Close + Moving Averages"})
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    fig3 = make_subplots(rows=2, cols=1, shared_xaxes=True,
                         row_heights=[0.55, 0.45], vertical_spacing=0.06,
                         subplot_titles=["MACD", "RSI (14)"])

    if "MACD" in df.columns:
        macd_colors = ["#00e5a0" if v >= 0 else "#ff4f6e"
                       for v in (df["MACD"] - df["MACD_Signal"])]
        fig3.add_trace(go.Bar(x=df.index,
                              y=df["MACD"] - df["MACD_Signal"],
                              name="Histogram", marker_color=macd_colors,
                              opacity=0.6), row=1, col=1)
        fig3.add_trace(go.Scatter(x=df.index, y=df["MACD"],
                                  name="MACD", line=dict(color="#3d9bff", width=1.5)),
                       row=1, col=1)
        fig3.add_trace(go.Scatter(x=df.index, y=df["MACD_Signal"],
                                  name="Signal", line=dict(color="#f5a623", width=1.5, dash="dot")),
                       row=1, col=1)

    if "RSI" in df.columns:
        fig3.add_trace(go.Scatter(x=df.index, y=df["RSI"],
                                  name="RSI", line=dict(color="#a78bfa", width=1.5)),
                       row=2, col=1)
        fig3.add_hline(y=70, line_dash="dash", line_color="#ff4f6e",
                       line_width=0.8, row=2, col=1)
        fig3.add_hline(y=30, line_dash="dash", line_color="#00e5a0",
                       line_width=0.8, row=2, col=1)
        fig3.add_hrect(y0=70, y1=100, fillcolor="rgba(255,79,110,0.04)",
                       line_width=0, row=2, col=1)
        fig3.add_hrect(y0=0,  y1=30,  fillcolor="rgba(0,229,160,0.04)",
                       line_width=0, row=2, col=1)

    layout3 = {**PLOTLY_LAYOUT, "height": 480,
               "yaxis2": dict(gridcolor="#1e2235", linecolor="#1e2235",
                              tickfont=dict(color="#7a809e"), range=[0,100])}
    fig3.update_layout(**layout3)
    st.plotly_chart(fig3, use_container_width=True)

# ── Watchlist ──────────────────────────────────────────────────────
st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
section_title("Watchlist Snapshot")

@st.cache_data(ttl=300)
def load_watchlist():
    tickers = ["AAPL","MSFT","GOOGL","AMZN","TSLA","NVDA","META","JPM"]
    return fetch_multiple(tickers, period="5d")

with st.spinner("Loading watchlist …"):
    wl = load_watchlist()

cols = st.columns(4)
for i, (t, d) in enumerate(wl.items()):
    if len(d) < 2:
        continue
    last  = d["Close"].iloc[-1]
    prev_ = d["Close"].iloc[-2]
    pct   = (last - prev_) / prev_ * 100
    with cols[i % 4]:
        st.markdown(f"""
        <div style="background:var(--bg-card);border:1px solid var(--border);
                    border-radius:10px;padding:0.8rem 1rem;margin-bottom:0.6rem;">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span style="font-family:var(--font-display);font-size:0.95rem;
                         color:var(--text-primary);">{t}</span>
            {status_badge(f"{pct:+.2f}%", "green" if pct >= 0 else "red")}
          </div>
          <div style="font-family:var(--font-mono);font-size:1.3rem;
                      color:var(--text-primary);margin-top:4px;">${last:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)

# ── Raw data table ─────────────────────────────────────────────────
with st.expander("📋  Raw data table"):
    cols_show = [c for c in ["Open","High","Low","Close","Volume","RSI","MACD","SMA_20","SMA_50"]
                 if c in df.columns]
    st.dataframe(
        df[cols_show].tail(30).style.format("{:.2f}"),
        use_container_width=True
    )
