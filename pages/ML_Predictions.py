"""
pages/3_🤖_ML_Predictions.py — ML-Based Prediction System
Random Forest classifier (up/down) + LSTM price forecast.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="ML Predictions · QuantEdge", layout="wide", page_icon="🤖")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.data_fetcher import fetch_stock_data
from modules.indicators   import add_indicators
from modules.ml_predictor import (build_features, train_rf,
                                   train_lstm, prepare_lstm_data, LSTMModel,
                                   FEATURES)
import torch

apply_theme()

page_header(
    "ML Predictions",
    "Random Forest direction classifier · LSTM price forecast",
    tag="MACHINE LEARNING"
)

# ── Controls ───────────────────────────────────────────────────────
c1, c2 = st.columns([2, 2])
with c1:
    ticker = st.text_input("Ticker", "AAPL").upper().strip()
with c2:
    period = st.selectbox("Training period", ["1y","2y","3y","5y"], index=1)

run_btn = st.button("⚡  Train & Predict", use_container_width=False)

# ── Load + feature engineering ─────────────────────────────────────
@st.cache_data(ttl=600)
def load_features(t, p):
    df = fetch_stock_data(t, p)
    df = add_indicators(df)
    df = build_features(df)
    return df

with st.spinner("Loading and engineering features …"):
    try:
        df = load_features(ticker, period)
    except Exception as e:
        st.error(str(e)); st.stop()

# ── Feature importance ─────────────────────────────────────────────
section_title("Feature Overview")
cols_show = [f for f in FEATURES if f in df.columns]
st.markdown(f"""
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:1rem;">
  {"".join(status_badge(f, "blue") for f in cols_show)}
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div style="background:var(--bg-card);border:1px solid var(--border);border-radius:10px;
            padding:0.9rem 1.2rem;margin-bottom:1rem;">
  <span style="font-family:var(--font-mono);font-size:0.75rem;color:var(--text-secondary);">
    Dataset:
  </span>
  <span style="font-family:var(--font-display);font-size:1rem;color:var(--text-primary);
               margin-left:8px;">{len(df):,} rows</span>
  <span style="margin:0 12px;color:var(--text-muted);">·</span>
  <span style="font-family:var(--font-mono);font-size:0.75rem;color:var(--text-secondary);">
    Target balance (up/down):
  </span>
  <span style="font-family:var(--font-mono);font-size:0.85rem;color:var(--accent-green);
               margin-left:8px;">
    {df['Target'].mean()*100:.1f}% up
  </span>
</div>
""", unsafe_allow_html=True)

# ── RF training ────────────────────────────────────────────────────
section_title("Random Forest — Direction Classifier")

@st.cache_resource
def cached_train_rf(t, p):
    df_ = load_features(t, p)
    return train_rf(df_)

with st.spinner("Training Random Forest …"):
    rf_model, rf_report, feature_importances, y_test, y_pred_rf = cached_train_rf(ticker, period)

# Classification report
c1, c2 = st.columns([1.2, 1])

with c1:
    st.markdown("""
    <div style="background:var(--bg-card);border:1px solid var(--border);
                border-radius:10px;padding:1rem 1.2rem;">
      <div style="font-family:var(--font-mono);font-size:0.7rem;color:var(--text-muted);
                  letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.6rem;">
        Classification Report</div>
    """, unsafe_allow_html=True)
    st.code(rf_report, language=None)
    st.markdown("</div>", unsafe_allow_html=True)

with c2:
    # Feature importance bar chart
    fi_df = pd.DataFrame({
        "Feature":    feature_importances.index,
        "Importance": feature_importances.values
    }).sort_values("Importance", ascending=True)

    fig_fi = go.Figure(go.Bar(
        x=fi_df["Importance"], y=fi_df["Feature"],
        orientation="h",
        marker=dict(
            color=fi_df["Importance"],
            colorscale=[[0,"#1e2235"],[0.5,"#3d9bff"],[1,"#00e5a0"]],
            showscale=False
        )
    ))
    fig_fi.update_layout(**{**PLOTLY_LAYOUT, "height": 320,
                             "title": "Feature Importance",
                             "margin": dict(l=0, r=0, t=36, b=0)})
    st.plotly_chart(fig_fi, use_container_width=True)

# Prediction vs actual comparison
section_title("Prediction vs Actual (Test Set)")
pred_df = pd.DataFrame({
    "Actual":    y_test.values,
    "Predicted": y_pred_rf
}, index=y_test.index if hasattr(y_test, "index") else range(len(y_test)))

correct = (pred_df["Actual"] == pred_df["Predicted"])
acc = correct.mean()

fig_pred = go.Figure()
fig_pred.add_trace(go.Scatter(
    y=pred_df["Actual"].astype(int),
    name="Actual", mode="lines",
    line=dict(color="#7a809e", width=1.2)
))
fig_pred.add_trace(go.Scatter(
    y=pred_df["Predicted"].astype(int),
    name="Predicted", mode="lines",
    line=dict(color="#00e5a0", width=1.5, dash="dot")
))
fig_pred.update_layout(**{**PLOTLY_LAYOUT, "height": 260,
                           "title": f"Direction: 0 = Down, 1 = Up  |  Test Accuracy: {acc:.1%}",
                           "yaxis_tickvals": [0, 1],
                           "yaxis_ticktext": ["Down ▼", "Up ▲"]})
st.plotly_chart(fig_pred, use_container_width=True)

# ── LSTM ───────────────────────────────────────────────────────────
st.markdown("<hr>", unsafe_allow_html=True)
section_title("LSTM — Price Forecast")

lstm_epochs = st.slider("Training epochs", 5, 50, 20, 5)

@st.cache_resource
def cached_train_lstm(t, p, epochs):
    df_ = fetch_stock_data(t, p)
    return train_lstm(df_["Close"], epochs=epochs)

with st.spinner(f"Training LSTM ({lstm_epochs} epochs) … this takes ~30s"):
    lstm_model, scaler = cached_train_lstm(ticker, period, lstm_epochs)

# Generate predictions on training data for visualization
df_raw = fetch_stock_data(ticker, period)
prices = df_raw["Close"]
X_all, y_all, _ = prepare_lstm_data(prices, seq_len=60)

lstm_model.eval()
with torch.no_grad():
    preds_scaled = lstm_model(X_all).numpy()

preds = scaler.inverse_transform(preds_scaled)
actuals = scaler.inverse_transform(y_all.numpy())

index_slice = prices.index[60:]

# 30-day future forecast
last_seq = X_all[-1].unsqueeze(0)
future_preds = []
seq = last_seq.clone()
lstm_model.eval()
with torch.no_grad():
    for _ in range(30):
        p_ = lstm_model(seq).item()
        future_preds.append(p_)
        new_step = torch.tensor([[[p_]]])
        seq = torch.cat([seq[:, 1:, :], new_step], dim=1)

future_prices = scaler.inverse_transform(
    np.array(future_preds).reshape(-1, 1)
).flatten()

import pandas as pd 
from pandas.tseries.offsets import BDay
future_index = pd.date_range(prices.index[-1], periods=31, freq=BDay())[1:]

fig_lstm = go.Figure()
fig_lstm.add_trace(go.Scatter(
    x=index_slice[-120:], y=actuals.flatten()[-120:],
    name="Actual Price", line=dict(color="#7a809e", width=1.5)
))
fig_lstm.add_trace(go.Scatter(
    x=index_slice[-120:], y=preds.flatten()[-120:],
    name="LSTM Fit", line=dict(color="#3d9bff", width=1.5, dash="dot")
))
fig_lstm.add_trace(go.Scatter(
    x=future_index, y=future_prices,
    name="30-Day Forecast",
    line=dict(color="#00e5a0", width=2, dash="dash"),
    mode="lines+markers",
    marker=dict(size=4, color="#00e5a0")
))
fig_lstm.add_vline(
    x=str(prices.index[-1].date()),
    line_dash="dot", line_color="#f5a623",
    annotation_text="Today", annotation_font_color="#f5a623"
)
fig_lstm.update_layout(**{**PLOTLY_LAYOUT, "height": 420,
                           "title": f"{ticker} — LSTM Forecast (30 trading days)"})
st.plotly_chart(fig_lstm, use_container_width=True)

# Forecast table
fdf = pd.DataFrame({"Date": future_index.date, "Forecast Price": future_prices.round(2)})
st.markdown("""
<div style="font-family:var(--font-mono);font-size:0.7rem;color:var(--text-muted);
            letter-spacing:0.1em;text-transform:uppercase;margin-bottom:6px;">
  30-Day Forecast Table</div>
""", unsafe_allow_html=True)
st.dataframe(fdf.style.format({"Forecast Price": "${:.2f}"}),
             use_container_width=True, height=220)

st.info("⚠️  LSTM forecasts are based on historical patterns and do not constitute financial advice.", icon="ℹ️")
