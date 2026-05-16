import yfinance as yf
import pandas as pd

def fetch_stock_data(ticker: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    stock = yf.Ticker(ticker)
    df = stock.history(period=period, interval=interval)
    df.dropna(inplace=True)
    return df

def fetch_multiple(tickers: list, period: str = "1y") -> dict:
    return {t: fetch_stock_data(t, period) for t in tickers}

def load_csv(file) -> pd.DataFrame:
    """Accept a Streamlit UploadedFile or a path string."""
    df = pd.read_csv(file, parse_dates=True, index_col=0)
    df.columns = [c.capitalize() for c in df.columns]
    return df