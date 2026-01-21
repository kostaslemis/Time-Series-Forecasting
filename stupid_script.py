import ccxt
import pandas as pd
import time

def fetch_data(symbol, timeframe):
    """
    Connects to Binance and fetches the last 100 candlesticks (OHLCV).
    No API keys are needed for this public data.
    """
    print(f"Fetching new data for {symbol}...")
    exchange = ccxt.binance()

    # Fetch OHLCV: Open, High, Low, Close, Volume
    bars = exchange.fetch_ohlcv(symbol, timeframe, limit=100)

    # Convert list of lists to a Pandas DataFrame for easier calculation
    df = pd.DataFrame(bars, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

    return df

def calculate_indicators(df):
    """
    Calculates the Simple Moving Average (SMA).
    Strategy: We look at the average price over the last 20 periods.
    """
    df['sma_20'] = df['close'].rolling(window=20).mean()
    return df

def check_buy_sell_signals(df):
    """
    Decides whether to buy or sell based on the latest price vs. the SMA.
    """
    last_row = df.iloc[-1]
    current_price = last_row['close']
    current_sma = last_row['sma_20']

    print(f"Current Price: ${current_price:.2f}")
    print(f"SMA (20):      ${current_sma:.2f}")

    # --- STRATEGY LOGIC ---
    # If price is ABOVE the average, it's an uptrend (Bullish) -> BUY/HOLD
    # If price is BELOW the average, it's a downtrend (Bearish) -> SELL

    if current_price > current_sma:
        print(">>> SIGNAL: BUY (Uptrend detected)")
    elif current_price < current_sma:
        print(">>> SIGNAL: SELL (Downtrend detected)")
    else:
        print(">>> SIGNAL: WAIT")
    print("-" * 30)

def run_bot():
    """
    Main loop that runs the bot every 10 seconds.
    """
    symbol = 'BTC/USDT'   # Trading Bitcoin against US Dollar Tether
    timeframe = '1m'      # 1-minute candles

    print(f"Starting bot for {symbol} on {timeframe} timeframe...\n")

    while True:
        try:
            # 1. Get Data
            data = fetch_data(symbol, timeframe)

            # 2. Analyze Data
            data = calculate_indicators(data)

            # 3. Check for Signals
            check_buy_sell_signals(data)

            # 4. Wait before next check (to avoid spamming the exchange)
            time.sleep(10)

        except Exception as e:
            print(f"Error occurred: {e}")
            time.sleep(10)

if __name__ == "__main__":
    run_bot()
