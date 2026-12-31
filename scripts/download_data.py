import argparse, ccxt, pandas as pd
from datetime import datetime, timedelta

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--out", default="data/btc_1m.csv")
    args = parser.parse_args()

    exchange = ccxt.binance()
    since = exchange.parse8601((datetime.utcnow() - timedelta(days=args.days)).isoformat())
    ohlcv = exchange.fetch_ohlcv(args.symbol, timeframe="1m", since=since, limit=1000)

    # Paginate to fetch the full year (Binance returns max 1000 candles per call)
    all_candles = ohlcv
    while True:
        last_ts = all_candles[-1][0]
        new = exchange.fetch_ohlcv(args.symbol, timeframe="1m", since=last_ts + 60000, limit=1000)
        if not new:
            break
        all_candles.extend(new)

    df = pd.DataFrame(all_candles, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms")
    df = df.set_index("datetime").drop(columns=["timestamp"])
    df.to_csv(args.out)
    print(f"Saved {len(df)} candles to {args.out}")

if __name__ == "__main__":
    main()
