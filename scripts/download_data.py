import argparse
import os
from datetime import date, timedelta

import pandas as pd
from binance_vision import fetch_data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--out", default="data/btc_1m.csv")
    args = parser.parse_args()

    # Vision archive is published T+1, so end at yesterday.
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=args.days)

    result = fetch_data(
        ticker=args.symbol,
        start_date=start.isoformat(),
        end_date=end.isoformat(),
        market="usdm",          # USD-M futures
        data_type="klines",
        interval="1m",
        output_format="csv",
        output_path="data/btc_1m_raw",  # package adds .csv automatically
    )

    if result.missing:
        print(f"Periods not published upstream: {result.missing}")
    if result.failed:
        raise RuntimeError(f"Downloads failed: {result.failed}")

    df = result.data.copy()

    # Normalise column names. The package sniffs headers per file,
    # but the canonical klines names are stable.
    df = df.rename(columns={
        "open_time": "datetime",
        "open": "open",
        "high": "high",
        "low": "low",
        "close": "close",
        "volume": "volume",
    })

    # Timestamps are already UTC datetimes after the package's unit inference.
    if "datetime" not in df.columns:
        # Fallback: first column is the time column
        df = df.rename(columns={df.columns[0]: "datetime"})

    df["datetime"] = pd.to_datetime(df["datetime"], utc=True)
    df = df.set_index("datetime")[["open", "high", "low", "close", "volume"]]
    df = df.drop_duplicates().sort_index()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    df.to_csv(args.out)
    print(f"Saved {len(df)} candles for {args.symbol} to {args.out}")


if __name__ == "__main__":
    main()
