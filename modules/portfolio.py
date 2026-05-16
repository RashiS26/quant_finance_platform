import numpy as np
import pandas as pd
import cvxpy as cp

def efficient_frontier(returns_df: pd.DataFrame,
                       n_portfolios: int = 5000) -> pd.DataFrame:
    mean_returns = returns_df.mean() * 252
    cov_matrix   = returns_df.cov()   * 252
    n            = len(mean_returns)
    results      = np.zeros((3, n_portfolios))
    weights_list = []

    for i in range(n_portfolios):
        w = np.random.dirichlet(np.ones(n))
        port_return = w @ mean_returns
        port_vol    = np.sqrt(w @ cov_matrix @ w)
        sharpe      = port_return / port_vol
        results[0, i] = port_vol
        results[1, i] = port_return
        results[2, i] = sharpe
        weights_list.append(w)

    df = pd.DataFrame(results.T, columns=["Volatility","Return","Sharpe"])
    df["Weights"] = weights_list
    return df

def max_sharpe_portfolio(returns_df: pd.DataFrame) -> dict:
    df = efficient_frontier(returns_df)
    best = df.loc[df["Sharpe"].idxmax()]
    return {
        "weights":    dict(zip(returns_df.columns, best["Weights"])),
        "return":     best["Return"],
        "volatility": best["Volatility"],
        "sharpe":     best["Sharpe"]
    }