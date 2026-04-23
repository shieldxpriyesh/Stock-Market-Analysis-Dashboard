import streamlit as st
import pandas as pd
import datetime
import plotly.graph_objects as go
import plotly.express as px

# Import local modules
from data_fetch import fetch_stock_data
from analysis import (
    process_data, 
    calculate_volatility, 
    calculate_average_return, 
    calculate_max_drawdown,
    determine_risk_level, 
    generate_insights
)

# Page configuration
st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide"
)

# Title and description
st.title("📈 Stock Market Data Analysis & Insight Dashboard")
st.markdown("Analyze historical stock data, visualize trends, and generate actionable business insights.")

# --- Sidebar ---
st.sidebar.header("User Input Parameters")

# Sidebar: Ticker Selection
DEFAULT_TICKERS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "AAPL", "MSFT"]
selected_tickers = st.sidebar.multiselect(
    "Select Stock Tickers",
    options=DEFAULT_TICKERS,
    default=["RELIANCE.NS"]
)

# You can also allow manual entry
manual_ticker = st.sidebar.text_input("Or Enter Custom Ticker (e.g., TSLA)")
if manual_ticker:
    if manual_ticker.upper() not in selected_tickers:
        selected_tickers.append(manual_ticker.upper())

# Sidebar: Date Range Picker
end_date = datetime.date.today()
start_date = end_date - datetime.timedelta(days=365) # Default to 1 year
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(start_date, end_date),
    max_value=end_date
)

# Validate date range
if len(date_range) != 2:
    st.warning("Please select a valid start and end date.")
    st.stop()
    
start, end = date_range

if not selected_tickers:
    st.info("👈 Please select at least one stock ticker from the sidebar to begin.")
    st.stop()

# --- Data Fetching ---
with st.spinner('Fetching stock data...'):
    data_dict = fetch_stock_data(selected_tickers, start, end)

if not data_dict:
    st.error("No data fetched. Please check the tickers and date range.")
    st.stop()

# --- Process Data & Create Tabs ---
tabs = st.tabs(list(data_dict.keys()) + ["Comparison"])

# Individual Stock Analysis
for i, ticker in enumerate(data_dict.keys()):
    with tabs[i]:
        df = process_data(data_dict[ticker])
        
        # --- KPI Cards ---
        st.subheader(f"{ticker} Performance Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        current_price = df['Close'].iloc[-1]
        if isinstance(current_price, pd.Series): current_price = current_price.iloc[0]
            
        avg_return = calculate_average_return(df)
        if isinstance(avg_return, pd.Series): avg_return = avg_return.iloc[0]
            
        volatility = calculate_volatility(df)
        if isinstance(volatility, pd.Series): volatility = volatility.iloc[0]
            
        max_dd = calculate_max_drawdown(df)
        if isinstance(max_dd, pd.Series): max_dd = max_dd.iloc[0]
            
        risk_level = determine_risk_level(volatility)
        
        # Metric visualization
        col1.metric("Current Price", f"{current_price:.2f}")
        col2.metric("Avg Annual Return", f"{avg_return * 100:.2f}%")
        col3.metric("Annual Volatility", f"{volatility * 100:.2f}%", risk_level)
        col4.metric("Max Drawdown", f"{max_dd * 100:.2f}%")
        
        st.divider()
        
        # --- Interactive Charts ---
        st.subheader("Data Visualization")
        
        chart_col1, chart_col2 = st.columns(2)
        
        # 1. Line Chart with Moving Averages
        with chart_col1:
            fig_price = go.Figure()
            fig_price.add_trace(go.Scatter(x=df.index, y=df['Close'], name='Close Price', line=dict(color='blue')))
            fig_price.add_trace(go.Scatter(x=df.index, y=df['MA20'], name='20-Day MA', line=dict(color='orange')))
            fig_price.add_trace(go.Scatter(x=df.index, y=df['MA50'], name='50-Day MA', line=dict(color='green')))
            fig_price.update_layout(title=f"{ticker} Price & Moving Averages", xaxis_title="Date", yaxis_title="Price")
            st.plotly_chart(fig_price, use_container_width=True)
            
        # 2. Histogram of Returns Distribution
        with chart_col2:
            fig_hist = px.histogram(
                df, x="Daily Return", nbins=50, 
                title=f"{ticker} Daily Return Distribution",
                color_discrete_sequence=['indianred']
            )
            fig_hist.update_layout(xaxis_title="Daily Return", yaxis_title="Frequency")
            st.plotly_chart(fig_hist, use_container_width=True)
            
        st.divider()
        
        # --- Insights Section ---
        st.subheader("🤖 Generated Insights")
        insights = generate_insights(df, ticker)
        for insight in insights:
            st.markdown(insight)
            
# --- Comparison Tab ---
with tabs[-1]:
    if len(data_dict) < 2:
        st.info("Select at least 2 tickers to see the comparison.")
    else:
        st.subheader("Stock Comparison")
        
        # Create a single dataframe for comparison
        comparison_data = pd.DataFrame()
        best_return = -100
        best_stock = None
        
        for ticker in data_dict.keys():
            df = process_data(data_dict[ticker])
            comparison_data[ticker] = df['Close'] / df['Close'].iloc[0] * 100  # Normalize to 100
            
            # Find best performing stock
            ret = calculate_average_return(df)
            if isinstance(ret, pd.Series): ret = ret.iloc[0]
            if ret > best_return:
                best_return = ret
                best_stock = ticker
                
        # Line chart for comparison
        fig_comp = px.line(
            comparison_data, 
            labels={"value": "Normalized Price (Base 100)", "variable": "Ticker"},
            title="Relative Price Performance"
        )
        st.plotly_chart(fig_comp, use_container_width=True)
        
        # Highlight best performing
        if best_stock:
            st.success(f"🏆 **Best Performing Stock in Period:** {best_stock} (Avg Return: {best_return*100:.2f}%)")
