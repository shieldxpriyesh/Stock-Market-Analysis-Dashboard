# Stock Market Data Analysis & Insight Dashboard

This project is an interactive web dashboard designed to analyze historical stock market data and generate actionable insights. Built with Python and Streamlit, it fetches data using `yfinance`, performs key financial calculations, and visualizes the results with `plotly`.

## Features
- **Data Collection:** Fetch historical data for multiple stocks over custom date ranges.
- **Financial Analysis:** Calculates moving averages (20/50 day), daily returns, annualized volatility, average returns, and maximum drawdown.
- **Visualization:** Interactive Line charts (with moving average overlays), Histograms for returns distribution, and comparative relative performance charts.
- **Automated Insights:** Generates human-readable summaries describing trends, risk-reward ratios, and price action indicators.
- **Comparison Mode:** Normalize and compare multiple tickers dynamically.

## Tech Stack
- **Python 3**
- **Streamlit** (UI framework)
- **Pandas & NumPy** (Data processing)
- **YFinance** (Financial data)
- **Plotly** (Interactive data visualization)

## Setup Instructions

1. Clone or download this project.
2. Make sure you have Python installed.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run

1. Open your terminal and navigate to the project directory.
2. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
3. A local server will start.
4. Select stock tickers and a date range from the sidebar to begin generating insights!
# Stock-Market-Analysis-Dashboard
