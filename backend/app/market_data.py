import yfinance as yf
import pandas as pd

def get_live_price(symbol: str) -> float:
    """Fetch the latest live price of a symbol using yfinance."""
    try:
        ticker = yf.Ticker(symbol)
        # Fast way to get current price
        todays_data = ticker.history(period='1d')
        if not todays_data.empty:
            return float(todays_data['Close'].iloc[-1])

        # Fallback
        info = ticker.info
        if 'regularMarketPrice' in info and info['regularMarketPrice']:
             return info['regularMarketPrice']
        elif 'currentPrice' in info and info['currentPrice']:
             return info['currentPrice']

        return 0.0
    except Exception as e:
        print(f"Error fetching live price for {symbol}: {e}")
        return 0.0

def get_historical_data(symbol: str, period: str = '1mo', interval: str = '1h') -> pd.DataFrame:
    """Fetch historical data for a symbol."""
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        return df
    except Exception as e:
        print(f"Error fetching historical data for {symbol}: {e}")
        return pd.DataFrame()
