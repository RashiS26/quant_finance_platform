"""
pages/6_💬_Sentiment.py — Financial Sentiment Analysis
News headline NLP (VADER) + sentiment timeline + polarity distribution.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.abspath(".."))

st.set_page_config(page_title="Sentiment · QuantEdge", layout="wide", page_icon="💬")

from utils.styles import apply_theme, page_header, metric_card, section_title, status_badge, PLOTLY_LAYOUT
from modules.sentiment import get_news_sentiment
from modules.data_fetcher import fetch_stock_data

apply_theme()

page_header(
    "Sentiment Analysis",
    "Financial news NLP · Polarity scoring · Market mood tracker",
    tag="NLP ENGINE"
)

# ── Controls ───────────────────────────────────────────────────────
c1, c2, c3 = st.columns([2, 1.5, 1.5])
with c1:
    query = st.text_input("Search query / company name", "Apple stock market")
with c2:
    num_articles = st.slider("Number of articles", 5, 30, 15)
with c3:
    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    fetch_btn = st.button("⚡  Analyse Sentiment", use_container_width=True)

st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)

# ── Fetch & analyze ────────────────────────────────────────────────
@st.cache_data(ttl=600, show_spinner=False)
def load_sentiment(q, n):
    return get_news_sentiment(q, num_articles=n)

with st.spinner("Fetching news and running NLP …"):
    try:
        results = load_sentiment(query, num_articles)
    except Exception as e:
        st.error(f"Could not fetch news: {e}")
        st.info("Make sure your NEWS_API_KEY is set in the .env file.")
        st.stop()

if not results:
    st.warning("No articles found. Try a different query.")
    st.stop()

df_sent = pd.DataFrame(results)
df_sent["published"] = pd.to_datetime(df_sent["published"])
df_sent = df_sent.sort_values("published", ascending=False).reset_index(drop=True)

# ── Metrics ────────────────────────────────────────────────────────
section_title("Sentiment Summary")

positive = (df_sent["sentiment"] == "positive").sum()
negative = (df_sent["sentiment"] == "negative").sum()
neutral  = (df_sent["sentiment"] == "neutral").sum()
avg_comp = df_sent["compound"].mean()
mood     = "Bullish 🟢" if avg_comp > 0.05 else "Bearish 🔴" if avg_comp < -0.05 else "Neutral ⚪"

m1, m2, m3, m4, m5 = st.columns(5)
with m1: metric_card("Articles Analysed", str(len(df_sent)),         accent="#3d9bff")
with m2: metric_card("Positive",          str(positive),             accent="#00e5a0")
with m3: metric_card("Negative",          str(negative),             accent="#ff4f6e")
with m4: metric_card("Neutral",           str(neutral),              accent="#7a809e")
with m5: metric_card("Market Mood",       mood, delta=f"Score: {avg_comp:.3f}",
                     delta_positive=avg_comp >= 0,
                     accent="#00e5a0" if avg_comp > 0.05 else "#ff4f6e" if avg_comp < -0.05 else "#7a809e")

st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

# ── Sentiment gauge ────────────────────────────────────────────────
section_title("Overall Sentiment Gauge")

fig_gauge = go.Figure(go.Indicator(
    mode="gauge+number+delta",
    value=avg_comp,
    delta={"reference": 0, "valueformat": ".3f"},
    number={"font": {"family": "Space Mono", "color": "#e8eaf2", "size": 32},
            "valueformat": ".3f"},
    gauge={
        "axis": {"range": [-1, 1], "tickwidth": 0.5, "tickcolor": "#3e4460",
                 "tickfont": {"color": "#7a809e", "family": "DM Mono", "size": 11}},
        "bar":  {"color": "#00e5a0" if avg_comp > 0 else "#ff4f6e", "thickness": 0.25},
        "bgcolor": "rgba(0,0,0,0)",
        "borderwidth": 0,
        "steps": [
            {"range": [-1, -0.05], "color": "rgba(255,79,110,0.12)"},
            {"range": [-0.05, 0.05], "color": "rgba(122,128,158,0.08)"},
            {"range": [0.05, 1],  "color": "rgba(0,229,160,0.10)"},
        ],
        "threshold": {
            "line": {"color": "#f5a623", "width": 2},
            "thickness": 0.8,
            "value": avg_comp
        }
    },
    title={"text": "Compound Sentiment Score",
           "font": {"family": "Space Mono", "color": "#7a809e", "size": 13}}
))
fig_gauge.update_layout(**{**PLOTLY_LAYOUT, "height": 320})
st.plotly_chart(fig_gauge, use_container_width=True)

# ── Charts row ─────────────────────────────────────────────────────
left, right = st.columns(2)

with left:
    section_title("Sentiment Distribution")
    fig_dist = go.Figure(go.Histogram(
        x=df_sent["compound"], nbinsx=25,
        marker=dict(
            color=df_sent["compound"],
            colorscale=[[0,"#ff4f6e"],[0.5,"#3e4460"],[1,"#00e5a0"]],
            cmid=0
        ),
        name="Compound Score"
    ))
    fig_dist.add_vline(x=0, line_color="#7a809e", line_dash="dot", line_width=1)
    fig_dist.add_vline(x=avg_comp, line_color="#f5a623", line_width=1.5,
                       annotation_text="Mean", annotation_font_color="#f5a623",
                       annotation_font_size=10)
    fig_dist.update_layout(**{**PLOTLY_LAYOUT, "height": 300,
                               "title": "Compound Score Distribution"})
    st.plotly_chart(fig_dist, use_container_width=True)

with right:
    section_title("Positive vs Negative vs Neutral")
    fig_pie = go.Figure(go.Pie(
        labels=["Positive","Negative","Neutral"],
        values=[positive, negative, neutral],
        hole=0.55,
        marker=dict(colors=["#00e5a0","#ff4f6e","#3e4460"],
                    line=dict(color="#07080d", width=2)),
        textfont=dict(family="DM Mono", size=12, color="#e8eaf2"),
        hovertemplate="%{label}: %{value} articles<extra></extra>"
    ))
    fig_pie.add_annotation(
        text=f"<b>{len(df_sent)}</b><br>articles",
        x=0.5, y=0.5,
        font=dict(size=14, color="#e8eaf2", family="Space Mono"),
        showarrow=False
    )
    fig_pie.update_layout(**{**PLOTLY_LAYOUT, "height": 300, "title": "Sentiment Breakdown"})
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Timeline ───────────────────────────────────────────────────────
section_title("Sentiment Timeline")

timeline_df = df_sent.sort_values("published")
bar_colors = ["#00e5a0" if c > 0.05 else "#ff4f6e" if c < -0.05 else "#3e4460"
              for c in timeline_df["compound"]]

fig_timeline = go.Figure()
fig_timeline.add_bar(
    x=timeline_df["published"],
    y=timeline_df["compound"],
    marker_color=bar_colors,
    name="Compound Score",
    hovertemplate="<b>%{customdata}</b><br>Score: %{y:.3f}<extra></extra>",
    customdata=timeline_df["title"].str[:60] + "…"
)
fig_timeline.add_hline(y=0, line_color="#3e4460", line_width=0.8)
fig_timeline.add_hline(y=0.05,  line_color="#00e5a0", line_dash="dot",
                        line_width=0.6, annotation_text="Positive threshold",
                        annotation_font_color="#00e5a0", annotation_font_size=9)
fig_timeline.add_hline(y=-0.05, line_color="#ff4f6e", line_dash="dot",
                        line_width=0.6, annotation_text="Negative threshold",
                        annotation_font_color="#ff4f6e", annotation_font_size=9)

fig_timeline.update_layout(**{**PLOTLY_LAYOUT, "height": 320,
                               "title": "Sentiment Score Over Time"})
st.plotly_chart(fig_timeline, use_container_width=True)

# ── Article cards ──────────────────────────────────────────────────
section_title("News Headlines")

filter_sent = st.radio("Filter by sentiment", ["All","Positive","Negative","Neutral"],
                       horizontal=True)

filtered = df_sent if filter_sent == "All" else df_sent[df_sent["sentiment"] == filter_sent.lower()]

for _, row in filtered.head(15).iterrows():
    s = row["sentiment"]
    color  = "#00e5a0" if s == "positive" else "#ff4f6e" if s == "negative" else "#7a809e"
    border = f"rgba({','.join(str(int(color.lstrip('#')[i:i+2],16)) for i in (0,2,4))},0.3)"
    score_bar_w = int(abs(row["compound"]) * 100)
    score_color = "#00e5a0" if row["compound"] > 0 else "#ff4f6e" if row["compound"] < 0 else "#7a809e"

    st.markdown(f"""
    <div style="background:var(--bg-card);border:1px solid var(--border);
                border-left:3px solid {color};border-radius:10px;
                padding:0.9rem 1.1rem;margin-bottom:0.6rem;">
      <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;">
        <div style="flex:1;">
          <a href="{row['url']}" target="_blank"
             style="font-family:var(--font-body);font-size:0.9rem;
                    color:var(--text-primary);text-decoration:none;line-height:1.4;">
            {row['title']}</a>
          <div style="font-family:var(--font-mono);font-size:0.7rem;
                      color:var(--text-muted);margin-top:4px;">
            {str(row['published'])[:16]}</div>
        </div>
        <div style="text-align:right;min-width:80px;">
          <div style="font-family:var(--font-mono);font-size:0.75rem;
                      color:{score_color};font-weight:500;">
            {row['compound']:+.3f}</div>
          <div style="height:4px;width:80px;background:var(--border);
                      border-radius:2px;margin-top:4px;overflow:hidden;">
            <div style="width:{score_bar_w}%;height:100%;
                        background:{score_color};border-radius:2px;"></div>
          </div>
          <div style="margin-top:4px;">{status_badge(s, 'green' if s=='positive' else 'red' if s=='negative' else 'gray' if False else 'blue')}</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
