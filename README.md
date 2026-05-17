#  AI-Powered Quantitative Finance & Risk Analytics Platform

## Project Roadmap


## Project Structure

```
quant_finance_platform/
│
├── app.py                          # Landing page + Streamlit entry point
├── requirements.txt
├── .env                            # API keys (never commit this)
│
├── utils/
│   ├── __init__.py
│   └── styles.py                   # Global dark theme, CSS, helper components
│
├── modules/
│   ├── data_fetcher.py
│   ├── indicators.py
│   ├── risk_engine.py
│   ├── ml_predictor.py
│   ├── fraud_detector.py
│   ├── portfolio.py
│   └── sentiment.py
│
└── pages/
    ├── 1 Dashboard.py           # Live prices, candlestick, RSI/MACD
    ├── 2 Risk_Analytics.py     # VaR, Sharpe, Monte Carlo, drawdown
    ├── 3 ML_Predictions.py     # Random Forest + LSTM forecast
    ├── 4 Portfolio.py           # Efficient frontier, max-Sharpe, correlation
    ├── 5 Fraud_Detection.py    # Isolation Forest, anomaly timeline
    └── 6 Sentiment.py          # News NLP, VADER scoring, headline cards
```

## How to Run

```bash
# 1. Activate virtual environment
source venv/bin/activate       # Mac/Linux
venv\Scripts\activate          # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env and add your API keys

# 4. Launch
streamlit run app.py
```