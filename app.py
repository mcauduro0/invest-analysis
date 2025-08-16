import streamlit as st
import pandas as pd
import yfinance as yf
import datetime
import numpy as np

"""
Simple Streamlit application to evaluate one or more stocks using a Netflix‑style card layout.

Features:
 - Accepts a comma‑separated list of tickers from the user.
 - For each ticker, downloads the last year of price data using yfinance.
 - Calculates a simple "target price" as the last closing price multiplied by 1.1 (this is only for demonstration; replace with your own valuation model).
 - Displays a card with basic metrics and a line chart of historical prices.

Run with: `streamlit run app.py`.

Note: This app requires an internet connection to download market data from Yahoo Finance.
"""


def fetch_data(ticker: str, period: str = "1y") -> pd.DataFrame:
    """Fetch historical price data for a ticker using yfinance.

    Args:
        ticker (str): Stock ticker symbol.
        period (str): Time period to download (e.g., "1y" for one year).

    Returns:
        pd.DataFrame: DataFrame with historical prices indexed by date.
    """
    try:
        ticker_obj = yf.Ticker(ticker)
        history = ticker_obj.history(period=period)
        if history.empty:
            return pd.DataFrame()
        return history
    except Exception:
        return pd.DataFrame()


def compute_target_price(last_price: float, decision: str) -> float:
    """Compute a placeholder target price based on last price and decision.

    Args:
        last_price (float): Most recent closing price.
        decision (str): Buy/Hold/Sell decision.

    Returns:
        float: Estimated target price (for demo purposes only).
    """
    factor = 1.0
    if decision == "BUY":
        factor = 1.1  # +10% upside
    elif decision == "SELL":
        factor = 0.9  # -10% downside
    return round(last_price * factor, 2)


def fetch_info(ticker: str) -> dict:
    """Fetch company info (fundamental metrics) via yfinance.

    Returns a dictionary with various financial metrics such as PE ratio, revenue growth,
    earnings growth and beta. If the call fails, returns an empty dict.
    """
    try:
        ticker_obj = yf.Ticker(ticker)
        info = ticker_obj.info
        return info if isinstance(info, dict) else {}
    except Exception:
        return {}


def compute_risk_metrics(data: pd.DataFrame, price: float) -> dict:
    """Compute simple risk metrics: annualised volatility and 95% VaR.

    Args:
        data (pd.DataFrame): Historical closing price data.
        price (float): Current closing price used to scale VaR.

    Returns:
        dict: Keys 'volatility' and 'var_95' with float values or None.
    """
    metrics = {"volatility": None, "var_95": None}
    if data.empty or len(data) < 2:
        return metrics
    returns = data["Close"].pct_change().dropna()
    daily_vol = returns.std()
    annual_vol = daily_vol * (252 ** 0.5)
    metrics["volatility"] = annual_vol
    var_95 = np.percentile(returns, 5)
    metrics["var_95"] = abs(var_95) * price
    return metrics


def display_card(ticker: str):
    """Display a card with metrics and chart for a single ticker.

    This function pulls price data, computes a target price and shows a small summary.
    """
    data = fetch_data(ticker)
    st.markdown(f"### {ticker.upper()}")
    if data.empty:
        st.warning("Não foi possível recuperar dados para este ticker.")
        return

    last_price = data["Close"].iloc[-1]

    # Placeholder decision/conviction/sizing; replace with committee results
    decision = "HOLD"
    conviction = 50
    sizing = 0.0
    target_price = compute_target_price(last_price, decision)

    # Fetch fundamental and risk metrics
    info = fetch_info(ticker)
    pe_ratio = info.get("trailingPE")
    revenue_growth = info.get("revenueGrowth")
    earnings_growth = info.get("earningsGrowth")
    beta = info.get("beta")
    risk_metrics = compute_risk_metrics(data, last_price)
    vol = risk_metrics["volatility"]
    var_95 = risk_metrics["var_95"]

    # Create columns to mimic cards
    col1, col2 = st.columns([1.2, 2.3])
    with col1:
        st.metric("Preço atual", f"US$ {last_price:.2f}")
        st.metric("Target price", f"US$ {target_price:.2f}")
        st.metric("Decisão", decision)
        st.metric("Convicção", f"{conviction}/100")
        st.metric("Sizing", f"{sizing:.1f}%")
        st.metric("P/L (trailing)", f"{pe_ratio:.2f}" if pe_ratio else "N/A")
        st.metric("Cresc. receita", f"{revenue_growth * 100:.1f}%" if revenue_growth else "N/A")
        st.metric("Cresc. lucro", f"{earnings_growth * 100:.1f}%" if earnings_growth else "N/A")
        st.metric("Beta", f"{beta:.2f}" if beta else "N/A")
        st.metric("Volatilidade anual", f"{vol * 100:.1f}%" if vol else "N/A")
        st.metric("VaR 95%", f"US$ {var_95:.2f}" if var_95 else "N/A")
    with col2:
        st.markdown("**Histórico de preços (1 ano)**")
        chart_data = data[["Close"]]
        st.line_chart(chart_data)


def main():
    st.set_page_config(page_title="Comitê de Investimento", layout="wide")

    # Inject custom CSS for a Netflix‑like dark theme
    st.markdown(
        """
        <style>
            body {
                background-color: #141414;
                color: #f5f5f1;
                font-family: 'Helvetica', sans-serif;
            }
            .stApp {
                background-color: #141414;
            }
            .metric-container {
                background-color: #1f1f1f;
                padding: 1rem;
                border-radius: 8px;
            }
            .stButton>button {
                background-color: #e50914;
                color: white;
                border-radius: 4px;
                padding: 0.5rem 1rem;
                border: none;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("Comitê de Investimento – Análise de Ações")
    st.markdown("Digite um ou mais tickers de ações (separados por vírgula) para comparar.")

    tickers_input = st.text_input("Ex.: MSFT, AAPL, GOOG", "MSFT")
    if tickers_input:
        tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
        # Limit the number of tickers to three
        if len(tickers) > 3:
            st.warning("Por favor, limite a entrada a no máximo 3 tickers.")
            tickers = tickers[:3]
        for ticker in tickers:
            display_card(ticker)


if __name__ == "__main__":
    main()
