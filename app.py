import streamlit as st

st.set_page_config(
    page_title="Quant Finance Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.title("Quant Finance Platform")
st.sidebar.markdown("Navigate using the pages above.")

st.title("Welcome to the AI-Powered Quant Finance Platform")
st.markdown("""
Use the sidebar to access:
- **Stock Dashboard** — live prices & indicators
- **Risk Analytics** — VaR, Sharpe, drawdown
- **ML Predictions** — LSTM & Random Forest forecasts
- **Portfolio Optimizer** — efficient frontier
- **Fraud Detection** — anomaly signals
- **Sentiment Analysis** — news NLP
""")