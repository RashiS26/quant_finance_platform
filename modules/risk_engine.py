import numpy as np
import pandas as pd
from scipy.stats import norm

def daily_returns(df: pd.DataFrame) -> pd.Series:
    return df["Close"].pct_change().dropna()

def annualized_volatility(returns: pd.Series) -> float:
    return float(returns.std() * np.sqrt(252))

def sharpe_ratio(returns: pd.Series, risk_free: float = 0.05) -> float:
    excess = returns.mean() * 252 - risk_free
    return float(excess / (returns.std() * np.sqrt(252)))

def var_historical(returns: pd.Series, confidence: float = 0.95) -> float:
    """Historical simulation VaR."""
    return float(np.percentile(returns, (1 - confidence) * 100))

def var_parametric(returns: pd.Series, confidence: float = 0.95) -> float:
    """Parametric (Gaussian) VaR."""
    mu, sigma = returns.mean(), returns.std()
    return float(norm.ppf(1 - confidence, mu, sigma))

def var_monte_carlo(returns: pd.Series, confidence: float = 0.95,
                    simulations: int = 10_000) -> float:
    """Monte Carlo VaR via random draws."""
    mu, sigma = returns.mean(), returns.std()
    sim = np.random.normal(mu, sigma, simulations)
    return float(np.percentile(sim, (1 - confidence) * 100))

def max_drawdown(prices: pd.Series) -> float:
    roll_max = prices.cummax()
    drawdown = (prices - roll_max) / roll_max
    return float(drawdown.min())

def portfolio_risk(weights: np.ndarray, cov_matrix: pd.DataFrame) -> float:
    return float(np.sqrt(weights @ cov_matrix @ weights) * np.sqrt(252))