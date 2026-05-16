import streamlit as st
import plotly.graph_objects as go
from modules.data_fetcher import fetch_stock_data
from modules.indicators import add_indicators

st.title("Stock Market Dashboard")

ticker = st.text_input("Enter ticker", "AAPL")
period = st.selectbox("Period", ["1mo","3mo","6mo","1y","2y","5y"])

if ticker:
    df = fetch_stock_data(ticker, period)
    df = add_indicators(df)

    # Candlestick chart
    fig = go.Figure(data=[go.Candlestick(
        x=df.index, open=df["Open"],
        high=df["High"], low=df["Low"], close=df["Close"]
    )])
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_20"], name="SMA 20", line=dict(color="orange")))
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_50"], name="SMA 50", line=dict(color="blue")))
    fig.update_layout(title=f"{ticker} Price", xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True)

    # RSI sub-chart
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI"))
    fig2.add_hline(y=70, line_dash="dash", line_color="red")
    fig2.add_hline(y=30, line_dash="dash", line_color="green")
    fig2.update_layout(title="RSI (14)")
    st.plotly_chart(fig2, use_container_width=True)

    # Volume bar chart
    st.bar_chart(df["Volume"])

    st.dataframe(df.tail(20))