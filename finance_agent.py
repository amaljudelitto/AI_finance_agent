from langchain.agents import AgentType, Tool, initialize_agent
from langchain_openai import ChatOpenAI
import yfinance as yf

from config import load_openai_api_key


def normalize_nse_symbol(raw_symbol: str) -> tuple[str, str]:
    cleaned = raw_symbol.strip().upper()
    if cleaned.endswith(".NS"):
        return cleaned[:-3], cleaned
    return cleaned, f"{cleaned}.NS"


def get_stock_price(symbol: str) -> str:
    base_symbol, nse_symbol = normalize_nse_symbol(symbol)
    try:
        hist = yf.Ticker(nse_symbol).history(period="1mo", interval="1d")
        if hist.empty:
            return f"No market data found for {base_symbol} ({nse_symbol})."

        latest_close = float(hist["Close"].iloc[-1])
        result = f"{base_symbol} ({nse_symbol}) latest price: ₹{latest_close:.2f}"

        if len(hist) >= 2:
            prev_close = float(hist["Close"].iloc[-2])
            pct_change = ((latest_close - prev_close) / prev_close) * 100.0
            result += f" | 1D change: {pct_change:+.2f}%"

        avg_20d = float(hist["Close"].tail(20).mean())
        high_1m = float(hist["High"].max())
        low_1m = float(hist["Low"].min())
        result += (
            f" | 20D SMA: ₹{avg_20d:.2f}"
            f" | 1M range: ₹{low_1m:.2f}–₹{high_1m:.2f}"
        )
        return result
    except Exception as exc:
        return f"Error retrieving stock data for {base_symbol}: {exc}"


def evaluate_portfolio(holdings_spec: str) -> str:
    try:
        entries = [item.strip() for item in holdings_spec.split(",") if item.strip()]
        if not entries:
            return "Provide holdings as 'SYMBOL:SHARES' separated by commas (e.g., 'TCS:5,INFY:10')."

        total_value = 0.0
        lines = []
        for entry in entries:
            if ":" not in entry:
                return f"Invalid holding format '{entry}'. Use 'SYMBOL:SHARES'."
            sym_raw, shares_raw = entry.split(":", 1)
            base_symbol, nse_symbol = normalize_nse_symbol(sym_raw)
            shares = float(shares_raw.strip())
            if shares <= 0:
                return f"Shares for {base_symbol} must be positive."

            hist = yf.Ticker(nse_symbol).history(period="5d", interval="1d")
            if hist.empty:
                return f"Could not fetch price for {base_symbol}."

            price = float(hist["Close"].iloc[-1])
            position_value = price * shares
            total_value += position_value
            lines.append(f"{base_symbol}: {shares:g} shares @ ₹{price:.2f} = ₹{position_value:.2f}")

        lines.append(f"Total Portfolio Value: ₹{total_value:.2f}")
        return " | ".join(lines)
    except ValueError:
        return "Share counts must be valid numbers (e.g., 'RELIANCE:10,TCS:5')."
    except Exception as exc:
        return f"Error evaluating portfolio: {exc}"


def check_price_alert(alert_spec: str) -> str:
    try:
        parts = [p.strip() for p in alert_spec.split(",")]
        if len(parts) != 2:
            return "Provide input as 'SYMBOL,TARGET_PRICE' (e.g., 'TCS,3800')."

        base_symbol, nse_symbol = normalize_nse_symbol(parts[0])
        target_price = float(parts[1])
        if target_price <= 0:
            return "Target price must be positive."

        hist = yf.Ticker(nse_symbol).history(period="1d", interval="1d")
        if hist.empty:
            return f"Could not fetch current price for {base_symbol}."

        current_price = float(hist["Close"].iloc[-1])
        diff_pct = ((current_price - target_price) / target_price) * 100.0
        status = (
            "TRIGGERED (at or above target)"
            if current_price >= target_price
            else "NOT TRIGGERED (below target)"
        )
        return (
            f"Alert {status} for {base_symbol}: current ₹{current_price:.2f} vs "
            f"target ₹{target_price:.2f} ({diff_pct:+.2f}%)."
        )
    except ValueError:
        return "Target price must be a valid number."
    except Exception as exc:
        return f"Error checking alert: {exc}"


def build_agent(model_name: str = "gpt-4o"):
    load_openai_api_key()
    llm = ChatOpenAI(model=model_name, temperature=0)

    tools = [
        Tool(
            name="StockPriceAnalytics",
            func=get_stock_price,
            description=(
                "Retrieves latest NSE stock price, 1-day percentage change, 20-day simple moving average, "
                "and 1-month high/low range. Input should be an NSE symbol like 'RELIANCE', 'TCS', or 'INFY'."
            ),
        ),
        Tool(
            name="PortfolioAnalytics",
            func=evaluate_portfolio,
            description=(
                "Calculates position values and total portfolio value in INR for holdings. "
                "Input must be comma-separated 'SYMBOL:SHARES' pairs (e.g., 'RELIANCE:10,TCS:5')."
            ),
        ),
        Tool(
            name="PriceAlert",
            func=check_price_alert,
            description=(
                "Checks whether a stock's latest price has reached or crossed a target price threshold. "
                "Input must be comma-separated as 'SYMBOL,TARGET_PRICE' (e.g., 'TCS,3800')."
            ),
        ),
    ]

    return initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        handle_parsing_errors=True,
    )


if __name__ == "__main__":
    agent = build_agent()
    print(agent.invoke("What is the current stock price of RELIANCE?")["output"])
