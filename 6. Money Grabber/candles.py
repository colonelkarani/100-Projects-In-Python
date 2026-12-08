import MetaTrader5 as mt5
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# # --- Configurations ---
# MT5_LOGIN = YOUR_LOGIN          # Your MT5 account number
# MT5_PASSWORD = "YOUR_PASSWORD" # Your password
# MT5_SERVER = "YOUR_SERVER"     # Your broker's MT5 server

SYMBOL = "XAUUSD"              # Symbol to fetch and test
TIMEFRAME = mt5.TIMEFRAME_H1   # Daily candles; adjust per need
BARS_TO_FETCH = 1000            # Number of historical bars to fetch
HOLD_BARS = 5                  # Number of bars to hold position after entry

# ---------------------------------------------------------------------------

def initialize_mt5():
    if not mt5.initialize():
        print("MT5 init failed")
        return False
    # if not mt5.login(MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER):
    #     print(f"MT5 login failed for account {MT5_LOGIN}")
    #     return False
    print(f"Logged in to MT5 account")
    return True

def shutdown_mt5():
    mt5.shutdown()

def get_ohlc(symbol, timeframe, bars):
    """Fetch OHLC data from MT5 terminal and return as pandas DataFrame."""
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)
    if rates is None:
        raise RuntimeError("Failed to get rates from MT5")
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df[['time', 'open', 'high', 'low', 'close', 'tick_volume']]

# Candlestick pattern detection functions:
# Note: All functions return arrays of 1 (pattern bullish), -1 (pattern bearish), or 0 (no pattern)

def detect_bullish_engulfing(df):
    result = np.zeros(len(df), dtype=int)
    for i in range(1, len(df)):
        prev_open, prev_close = df.open.iloc[i-1], df.close.iloc[i-1]
        curr_open, curr_close = df.open.iloc[i], df.close.iloc[i]
        if prev_close < prev_open and curr_close > curr_open:
            if curr_open < prev_close and curr_close > prev_open:
                result[i] = 1
    return result

def detect_bearish_engulfing(df):
    result = np.zeros(len(df), dtype=int)
    for i in range(1, len(df)):
        prev_open, prev_close = df.open.iloc[i-1], df.close.iloc[i-1]
        curr_open, curr_close = df.open.iloc[i], df.close.iloc[i]
        if prev_close > prev_open and curr_close < curr_open:
            if curr_open > prev_close and curr_close < prev_open:
                result[i] = -1
    return result

def detect_hammer(df):
    result = np.zeros(len(df), dtype=int)
    for i, row in df.iterrows():
        body = abs(row.close - row.open)
        candle_range = row.high - row.low
        lower_shadow = min(row.open, row.close) - row.low
        upper_shadow = row.high - max(row.open, row.close)
        if body / candle_range < 0.3 and lower_shadow >= 2 * body and upper_shadow < body:
            if row.close > row.open:
                result[i] = 1  # bullish hammer
            else:
                result[i] = -1 # hanging man (bearish)
    return result

def detect_shooting_star(df):
    result = np.zeros(len(df), dtype=int)
    for i, row in df.iterrows():
        body = abs(row.close - row.open)
        candle_range = row.high - row.low
        upper_shadow = row.high - max(row.close, row.open)
        lower_shadow = min(row.close, row.open) - row.low
        if body / candle_range < 0.3 and upper_shadow >= 2 * body and lower_shadow < body:
            if row.close < row.open:
                result[i] = -1  # bearish shooting star
            else:
                result[i] = 1   # inverted hammer (bullish)
    return result

def detect_doji(df, threshold=0.1):
    result = np.zeros(len(df), dtype=int)
    for i, row in df.iterrows():
        body = abs(row.close - row.open)
        candle_range = row.high - row.low
        if candle_range > 0 and (body / candle_range) <= threshold:
            result[i] = 1  # we consider doji bullish for simplicity
    return result

def detect_morning_star(df):
    # 3 candle bullish reversal pattern
    result = np.zeros(len(df), dtype=int)
    for i in range(2, len(df)):
        c1, c2, c3 = df.iloc[i-2], df.iloc[i-1], df.iloc[i]
        c1_bear = c1.close < c1.open
        c2_small_body = abs(c2.close - c2.open) < 0.3 * (c2.high - c2.low)
        c3_bull = c3.close > c3.open
        midpoint_c1 = (c1.open + c1.close) / 2
        if c1_bear and c2_small_body and c3_bull and c3.close > midpoint_c1:
            result[i] = 1
    return result

def detect_evening_star(df):
    # 3 candle bearish reversal pattern
    result = np.zeros(len(df), dtype=int)
    for i in range(2, len(df)):
        c1, c2, c3 = df.iloc[i-2], df.iloc[i-1], df.iloc[i]
        c1_bull = c1.close > c1.open
        c2_small_body = abs(c2.close - c2.open) < 0.3 * (c2.high - c2.low)
        c3_bear = c3.close < c3.open
        midpoint_c1 = (c1.open + c1.close) / 2
        if c1_bull and c2_small_body and c3_bear and c3.close < midpoint_c1:
            result[i] = -1
    return result


# Combine all pattern detections for backtesting

def combine_patterns(df):
    patterns = {
        'bullish_engulfing': detect_bullish_engulfing(df),
        'bearish_engulfing': detect_bearish_engulfing(df),
        'hammer': detect_hammer(df),
        'shooting_star': detect_shooting_star(df),
        'doji': detect_doji(df),
        'morning_star': detect_morning_star(df),
        'evening_star': detect_evening_star(df),
    }
    return patterns


def backtest(df, patterns, hold=HOLD_BARS):
    """
    Simple backtest:
    - For bullish patterns, simulate buying at next candle open and selling after hold bars.
    - For bearish patterns, simulate short selling similarly.
    Returns average returns and win rate per pattern.
    """
    results = {}
    for name, pattern_array in patterns.items():
        trades = []
        for i in range(len(df) - hold - 1):
            signal = pattern_array[i]
            if signal == 1:
                entry_price = df['open'].iloc[i+1]
                exit_price = df['close'].iloc[i+1+hold]
                ret = (exit_price - entry_price) / entry_price
                trades.append(ret)
            elif signal == -1:
                entry_price = df['open'].iloc[i+1]
                exit_price = df['close'].iloc[i+1+hold]
                ret = (entry_price - exit_price) / entry_price
                trades.append(ret)
        if trades:
            avg_return = np.mean(trades)
            win_rate = np.sum(np.array(trades) > 0) / len(trades)
            results[name] = (avg_return, win_rate, len(trades))
        else:
            results[name] = (None, None, 0)
    return results


def main():
    if not initialize_mt5():
        return

    df = get_ohlc(SYMBOL, TIMEFRAME, BARS_TO_FETCH)

    print(f"Backtesting {SYMBOL} on {TIMEFRAME} timeframe, {len(df)} bars")

    patterns = combine_patterns(df)

    results = backtest(df, patterns)

    for pattern_name, (avg_ret, win_rate, n_trades) in results.items():
        if avg_ret is not None:
            print(f"{pattern_name.title():20s} | Trades: {n_trades:4d} | "
                  f"Avg Return per trade: {avg_ret * 100:7.3f}% | Win Rate: {win_rate * 100:6.2f}%")
        else:
            print(f"{pattern_name.title():20s} | No valid trades detected")

    shutdown_mt5()


if __name__ == "__main__":
    main()
