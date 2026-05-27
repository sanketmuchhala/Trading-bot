import pandas as pd
import ta

def calculate_rsi_signals(df: pd.DataFrame, period: int = 14, overbought: int = 70, oversold: int = 30) -> str:
    """
    RSI Strategy
    Returns 'BUY', 'SELL', or 'HOLD'
    """
    if df.empty or len(df) < period:
        return 'HOLD'

    rsi_indicator = ta.momentum.RSIIndicator(close=df['Close'], window=period)
    df['RSI'] = rsi_indicator.rsi()

    current_rsi = df['RSI'].iloc[-1]

    if pd.isna(current_rsi):
         return 'HOLD'

    if current_rsi < oversold:
        return 'BUY'
    elif current_rsi > overbought:
        return 'SELL'

    return 'HOLD'

def calculate_sma_crossover_signals(df: pd.DataFrame, fast_period: int = 50, slow_period: int = 200) -> str:
    """
    Moving Average Crossover Strategy
    Returns 'BUY', 'SELL', or 'HOLD'
    """
    if df.empty or len(df) < slow_period:
        return 'HOLD'

    df['SMA_Fast'] = ta.trend.sma_indicator(df['Close'], window=fast_period)
    df['SMA_Slow'] = ta.trend.sma_indicator(df['Close'], window=slow_period)

    current_fast = df['SMA_Fast'].iloc[-1]
    current_slow = df['SMA_Slow'].iloc[-1]
    prev_fast = df['SMA_Fast'].iloc[-2]
    prev_slow = df['SMA_Slow'].iloc[-2]

    if pd.isna(current_fast) or pd.isna(current_slow):
        return 'HOLD'

    # Crossover: Fast crosses above Slow (Bullish)
    if prev_fast <= prev_slow and current_fast > current_slow:
        return 'BUY'

    # Crossunder: Fast crosses below Slow (Bearish)
    elif prev_fast >= prev_slow and current_fast < current_slow:
        return 'SELL'

    return 'HOLD'

def calculate_mean_reversion_signals(df: pd.DataFrame, period: int = 20, std_dev: float = 2.0) -> str:
    """
    Mean Reversion Strategy using Bollinger Bands
    Returns 'BUY', 'SELL', or 'HOLD'
    """
    if df.empty or len(df) < period:
        return 'HOLD'

    indicator_bb = ta.volatility.BollingerBands(close=df['Close'], window=period, window_dev=std_dev)
    df['BB_High'] = indicator_bb.bollinger_hband()
    df['BB_Low'] = indicator_bb.bollinger_lband()

    current_price = df['Close'].iloc[-1]
    bb_high = df['BB_High'].iloc[-1]
    bb_low = df['BB_Low'].iloc[-1]

    if pd.isna(bb_high) or pd.isna(bb_low):
        return 'HOLD'

    # Price drops below lower band -> Oversold -> Buy
    if current_price < bb_low:
        return 'BUY'

    # Price rises above upper band -> Overbought -> Sell
    elif current_price > bb_high:
        return 'SELL'

    return 'HOLD'

def evaluate_strategy(strategy: str, df: pd.DataFrame, params: dict) -> str:
    if strategy == "rsi":
        return calculate_rsi_signals(
            df,
            period=params.get('rsi_period', 14),
            overbought=params.get('rsi_overbought', 70),
            oversold=params.get('rsi_oversold', 30)
        )
    elif strategy == "macd" or strategy == "sma_crossover": # mapped macd to sma for simplicity here, or you can implement macd
        return calculate_sma_crossover_signals(
            df,
            fast_period=params.get('sma_fast', 50),
            slow_period=params.get('sma_slow', 200)
        )
    elif strategy == "mean_reversion":
        return calculate_mean_reversion_signals(
            df,
            period=params.get('bollinger_period', 20),
            std_dev=params.get('bollinger_std', 2.0)
        )
    return 'HOLD'
