import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import MACD
from ta.volatility import BollingerBands

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    close = df["Close"]

    df["RSI"] = RSIIndicator(close, window=14).rsi()

    macd = MACD(close)
    df["MACD"]        = macd.macd()
    df["MACD_Signal"] = macd.macd_signal()

    bb = BollingerBands(close)
    df["BB_High"] = bb.bollinger_hband()
    df["BB_Low"]  = bb.bollinger_lband()
    df["BB_Mid"]  = bb.bollinger_mavg()

    df["SMA_20"]  = close.rolling(20).mean()
    df["SMA_50"]  = close.rolling(50).mean()
    df["EMA_12"]  = close.ewm(span=12).mean()

    return df