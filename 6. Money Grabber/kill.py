import MetaTrader5 as mt5
import time

# Initialize MT5
if not mt5.initialize():
    print("MT5 init failed:", mt5.last_error())
    quit()

account_info = mt5.account_info()
print(f"Account: {account_info.login}, Balance: {account_info.balance}")

positions = mt5.positions_get()
print(f"Found {len(positions)} positions")

closed_count = 0

for position in positions:
    symbol_info = mt5.symbol_info(position.symbol)
    if symbol_info is None:
        print(f"Symbol info missing for {position.symbol}")
        continue
    
    # Get current tick with retry
    tick = None
    for _ in range(5):
        tick = mt5.symbol_info_tick(position.symbol)
        if tick:
            break
        time.sleep(0.1)
    
    if not tick:
        print(f"No tick data for {position.symbol}")
        continue
    
    # Determine close price and type
    if position.type == 0:  # BUY
        close_type = mt5.ORDER_TYPE_SELL
        close_price = tick.bid
    else:  # SELL
        close_type = mt5.ORDER_TYPE_BUY
        close_price = tick.ask
    
    # Get symbol trade settings
    filling_modes = symbol_info.filling_mode
    
    # Try different filling modes
    filling_mode = None
    for mode in [mt5.ORDER_FILLING_FOK, mt5.ORDER_FILLING_IOC, mt5.ORDER_FILLING_RETURN]:
        if filling_modes & mode:
            filling_mode = mode
            break
    
    if filling_mode is None:
        print(f"No valid filling mode for {position.symbol}")
        continue
    
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": position.symbol,
        "volume": position.volume,
        "type": close_type,
        "position": position.ticket,
        "price": close_price,
        "deviation": 50,  # Increased deviation
        "magic": 234000,
        "comment": "Close all script v2",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": filling_mode,
    }
    
    # Send request
    result = mt5.order_send(request)
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"Failed {position.ticket}: {result.retcode} - {result.comment}")
    else:
        print(f"✓ Closed {position.ticket} ({position.symbol})")
        closed_count += 1
    
    time.sleep(1)  # 1s delay

print(f"Completed: {closed_count}/{len(positions)} closed")
mt5.shutdown()
