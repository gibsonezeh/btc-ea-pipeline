import argparse, os, ccxt, pandas as pd

BINANCE_MIRROR = "https://data-api.binance.vision/api/v3"
MAX_ITERATIONS = 10_000
TIMEFRAME_MS = 60_000  # 1m


def to_unified(symbol: str) -> str:
    """BTCUSDT -> BTC/USDT. If already contains '/', return as-is."""
    if "/" in symbol:
        return symbol
    for quote in ("USDT", "USDC", "BUSD", "USD", "BTC", "ETH"):
        if symbol.endswith(quote) and len(symbol) > len(quote):
            return f"{symbol[:-len(quote)]}/{quote}"
    return symbol


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--out", default="data/btc_1m.csv")
    args = parser.parse_args()

    symbol = to_unified(args.symbol)

    exchange = ccxt.binance({
        "urls": {"api": {"public": BINANCE_MIRROR}},
        "enableRateLimit": True,
    })
    exchange.load_markets()

    since = exchange.milliseconds() - args.days * 24 * 60 * 60 * 1000
    all_candles = []
    iterations = 0

    while iterations < MAX_ITERATIONS:
        iterations += 1
        batch = exchange.fetch_ohlcv(symbol, timeframe="1m", since=since, limit=1000)
        if not batch:
            break
        all_candles.extend(batch)
        last_ts = batch[-1][0]
        if last_ts < since:
            break  # safety: no forward progress
        since = last_ts + TIMEFRAME_MS
        if len(batch) < 1000:
            break  # last page

    df = pd.DataFrame(
        all_candles,
        columns=["timestamp", "open", "high", "low", "close", "volume"],
    ).drop_duplicates(subset="timestamp").sort_values("timestamp")

    df["datetime"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.set_index("datetime").drop(columns=["timestamp"])

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    df.to_csv(args.out)
    print(f"Saved {len(df)} candles for {symbol} to {args.out}")


if __name__ == "__main__":
    main()
