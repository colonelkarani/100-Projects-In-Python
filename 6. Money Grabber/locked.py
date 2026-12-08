import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pandas as pd

# --- Configuration ---
ACCOUNT_RISK_PCT = 0.01   # Maximum risk per trade
STOP_LOSS_PIPS = 4
TAKE_PROFIT_PIPS = 30
MAX_TRADES_PER_WEEK = 4
SYMBOL = "EURUSD"
LOT_SIZE = 0.01           # Adjust based on account and pip value
TIMEFRAME_MAIN = mt5.TIMEFRAME_H4
TIMEFRAME_CONFIRM = mt5.TIMEFRAME_M1

def connect_mt5():
    if not mt5.initialize():
        print("MT5 init failed")
        quit()
    print("Connected to MT5")

def get_recent_data(symbol, timeframe, count):
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
    if rates is None:
        print(f"No data for {symbol}")
        return None
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return df

def find_major_levels(df):
    highs = df['high'].rolling(window=10).max()
    lows = df['low'].rolling(window=10).min()
    major_high = highs.iloc[-2]
    major_low = lows.iloc[-2]
    return major_high, major_low

def check_breakout(df, level, direction='above'):
    # Checks if the last candle closes above/below the major level
    last_close = df['close'].iloc[-1]
    if direction == 'above':
        return last_close > level
    else:
        return last_close < level

def confirm_reversal(symbol, level, direction='above'):
    df_minute = get_recent_data(symbol, TIMEFRAME_CONFIRM, 10)
    # Watch for price to re-enter previous range
    last_close = df_minute['close'].iloc[-1]
    prev_closes = df_minute['close'].iloc[-4:-1]
    if direction == 'above':
        return last_close < level and any(prev < level for prev in prev_closes)
    else:
        return last_close > level and any(prev > level for prev in prev_closes)

def calculate_lot_size(account_balance, stop_loss_pips, risk_pct):
    # Very simplified; adapt for actual pip value, leverage, etc.
    risk_amount = account_balance * risk_pct
    pip_value = 10  # For EURUSD, change as per broker
    lot_size = risk_amount / (stop_loss_pips * pip_value)
    return round(lot_size, 2)

def place_trade(symbol, direction, lot, stop_loss, take_profit):
    price = mt5.symbol_info_tick(symbol).ask if direction == "BUY" else mt5.symbol_info_tick(symbol).bid
    sl = price - stop_loss if direction == "BUY" else price + stop_loss
    tp = price + take_profit if direction == "BUY" else price - take_profit
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY if direction == "BUY" else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": 10,
        "magic": 234000,
        "comment": "Auto script",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    result = mt5.order_send(request)
    print("Trade result:", result)

def main():
    connect_mt5()
    account_info = mt5.account_info()
    account_balance = account_info.balance

    trades_this_week = 0
    now = datetime.now()
    week_start = now - timedelta(days=now.weekday())

    # --- Analysis & Execution ---
    while trades_this_week < MAX_TRADES_PER_WEEK:
        df_h4 = get_recent_data(SYMBOL, TIMEFRAME_MAIN, 200)
        major_high, major_low = find_major_levels(df_h4)

        # STOP HUNTING SETUP
        if check_breakout(df_h4, major_high, 'above'):
            if confirm_reversal(SYMBOL, major_high, 'above'):
                lot = calculate_lot_size(account_balance, STOP_LOSS_PIPS, ACCOUNT_RISK_PCT)
                place_trade(SYMBOL, 'SELL', lot, STOP_LOSS_PIPS, TAKE_PROFIT_PIPS)
                trades_this_week += 1
        elif check_breakout(df_h4, major_low, 'below'):
            if confirm_reversal(SYMBOL, major_low, 'below'):
                lot = calculate_lot_size(account_balance, STOP_LOSS_PIPS, ACCOUNT_RISK_PCT)
                place_trade(SYMBOL, 'BUY', lot, STOP_LOSS_PIPS, TAKE_PROFIT_PIPS)
                trades_this_week += 1

        # --- Add channel, breakout, and candlestick pattern strategies as functions ---
        # Channel Trading, Breakout Trading, Candlestick Strategy logic can be implemented similarly
        # Use TA-Lib or pandas to recognize candlestick patterns

        # Respect discipline: only high probability setups, max trades/week
        break

    mt5.shutdown()

if __name__ == "__main__":
    main()
