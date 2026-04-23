import yfinance as yf
import pandas as pd
import streamlit as st

@st.cache_data(ttl=3600)
def fetch_stock_data(tickers, start_date, end_date):
    """
    Fetch historical stock data for single or multiple tickers.
    Uses st.cache_data for faster reloading up to 1 hour (3600 seconds).
    
    Args:
        tickers (list): List of stock ticker symbols.
        start_date (str/datetime): Start date for data fetching.
        end_date (str/datetime): End date for data fetching.
        
    Returns:
        dict: A dictionary mapping tickers to their respective DataFrames.
    """
    data_dict = {}
    if not tickers:
        return data_dict
        
    try:
        # yf.download can fetch multiple tickers at once, but returning a dict 
        # keeps things modular and easier to process per stock.
        for ticker in tickers:
            df = yf.download(ticker, start=start_date, end=end_date)
            # Flatten multi-index columns if present (common when downloading multiple tickers or sometimes single)
            if isinstance(df.columns, pd.MultiIndex):
                # if single ticker but multi-index happened
                df.columns = df.columns.droplevel(1)
                
            if not df.empty:
                data_dict[ticker] = df
    except Exception as e:
        st.error(f"Error fetching data: {str(e)}")
        
    return data_dict
