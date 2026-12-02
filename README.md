# AI Finance Agent

A conversational financial assistant powered by OpenAI (`gpt-4o`), LangChain, Yahoo Finance (`yfinance`), and Streamlit. It retrieves live Indian (NSE) stock data via natural language queries and supports portfolio valuation and target-price alert checks.

## Features
- **Real-Time Stock Lookup & Analytics:** Fetches latest NSE prices, 1-day percentage change, 20-day simple moving average (SMA), and 1-month high/low range.
- **Portfolio Valuation:** Computes individual holding values and total portfolio value in INR (`SYMBOL:SHARES`).
- **Target Price Alerts:** Checks whether a stock has reached or crossed a specified price threshold (`SYMBOL,TARGET_PRICE`).
- **Conversational Interface:** Interactive Streamlit chat app with session history.

## Project Structure
```text
ai-finance-agent/
├── .gitignore
├── requirements.txt
├── config.py
├── finance_agent.py
├── chat_app.py
└── README.md
