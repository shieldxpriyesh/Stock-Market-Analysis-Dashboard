import pandas as pd
import numpy as np

def calculate_daily_returns(df):
    """Calculate daily percentage returns."""
    df['Daily Return'] = df['Close'].pct_change()
    return df

def calculate_moving_averages(df):
    """Calculate 20-day and 50-day moving averages."""
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA50'] = df['Close'].rolling(window=50).mean()
    return df

def calculate_volatility(df):
    """Calculate annualized volatility (standard deviation of returns)."""
    # Assuming ~252 trading days in a year
    daily_vol = df['Daily Return'].std()
    annualized_vol = daily_vol * np.sqrt(252)
    return annualized_vol

def calculate_average_return(df):
    """Calculate annualized average return."""
    daily_mean = df['Daily Return'].mean()
    annualized_mean = daily_mean * 252
    return annualized_mean

def calculate_max_drawdown(df):
    """Calculate maximum drawdown."""
    cumulative_return = (1 + df['Daily Return']).cumprod()
    peak = cumulative_return.cummax()
    drawdown = (cumulative_return - peak) / peak
    max_drawdown = drawdown.min()
    return max_drawdown

def determine_risk_level(volatility):
    """Categorize risk level based on annualized volatility."""
    if volatility < 0.15:
        return "Low Risk"
    elif volatility < 0.30:
        return "Medium Risk"
    else:
        return "High Risk"

def generate_insights(df, ticker):
    """Generate human-readable insights based on calculated metrics."""
    if df.empty or len(df) < 50:
        return ["Not enough data to generate comprehensive insights."]
    
    insights = []
    
    # 1. Trend Insight
    current_price = df['Close'].iloc[-1]
    # Check if we got scalar value from MultiIndex yfinance response
    if isinstance(current_price, pd.Series):
        current_price = current_price.iloc[0]
        
    ma20 = df['MA20'].iloc[-1]
    ma50 = df['MA50'].iloc[-1]
    # Convert series to scalar if needed
    if isinstance(ma20, pd.Series): ma20 = ma20.iloc[0]
    if isinstance(ma50, pd.Series): ma50 = ma50.iloc[0]
    
    if pd.notna(ma20) and pd.notna(ma50):
        if ma20 > ma50:
            if current_price > ma20:
                insights.append(f"📈 **Strong Upward Trend**: {ticker} is trading above its short and medium-term moving averages.")
            else:
                insights.append(f"📉 **Possible Reversal/Pullback**: The short-term average is above the medium-term, but recent price dipped below MA20.")
        else:
            if current_price < ma20:
                insights.append(f"📉 **Downward Trend**: {ticker} is trading below its short and medium-term moving averages.")
            else:
                insights.append(f"📈 **Possible Recovery**: {ticker} shows short-term average below medium-term, but recent price crossed above MA20.")

    # 2. Volatility & Risk Insight
    volatility = calculate_volatility(df)
    if isinstance(volatility, pd.Series): volatility = volatility.iloc[0]
    risk_level = determine_risk_level(volatility)
    avg_return = calculate_average_return(df)
    if isinstance(avg_return, pd.Series): avg_return = avg_return.iloc[0]
    
    if avg_return > 0 and risk_level == "High Risk":
        insights.append(f"⚠️ **High Risk – High Return**: Exhibits volatile movements ({volatility*100:.1f}%) with positive average gains.")
    elif avg_return > 0 and risk_level in ["Low Risk", "Medium Risk"]:
        insights.append(f"✅ **Steady Growth**: Shows upward trend with moderate/low volatility ({volatility*100:.1f}%).")
    elif avg_return < 0 and risk_level == "High Risk":
        insights.append(f"🛑 **High Risk – Poor Performance**: High volatility with negative average returns. Caution advised.")
    
    # 3. Drawdown Insight
    max_dd = calculate_max_drawdown(df)
    if isinstance(max_dd, pd.Series): max_dd = max_dd.iloc[0]
    if max_dd < -0.20:
        insights.append(f"📉 **Significant Drawdown History**: Experienced a maximum drop of {abs(max_dd)*100:.1f}% from its peak in the selected period.")

    return insights

def process_data(df):
    """Run all calculations and add required columns to DataFrame."""
    df_processed = df.copy()
    df_processed = calculate_daily_returns(df_processed)
    df_processed = calculate_moving_averages(df_processed)
    return df_processed
