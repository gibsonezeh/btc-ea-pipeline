import argparse
import json
import backtrader as bt
import pandas as pd

from strategies import REGISTRY


def run_backtest(df, name, params=None):
    strategy_cls, default_params = REGISTRY[name]
    merged = {**default_params, **(params or {})}

    cerebro = bt.Cerebro()
    cerebro.addstrategy(strategy_cls, **merged)

    # --- Multi-timeframe feeds (M1 primary + resampled M5 / M15) ---
    data_m1 = bt.feeds.PandasData(dataname=df)
    cerebro.adddata(data_m1, name="m1")
    cerebro.resampledata(data_m1, timeframe=bt.TimeFrame.Minutes, compression=5,  name="m5")
    cerebro.resampledata(data_m1, timeframe=bt.TimeFrame.Minutes, compression=15, name="m15")

    cerebro.broker.setcash(10_000.0)
    cerebro.broker.setcommission(commission=0.001)  # 0.1 % taker fee
    cerebro.broker.set_slippage_perc(0.0005)        # 5 bps slippage

    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe")
    cerebro.addanalyzer(bt.analyzers.DrawDown,    _name="dd")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")
    cerebro.addanalyzer(bt.analyzers.Returns,     _name="returns")

    results = cerebro.run()
    strat = results[0]

    sharpe = strat.analyzers.sharpe.get_analysis().get("sharperatio") or 0.0
    dd_an  = strat.analyzers.dd.get_analysis().get("max", {})
    max_dd = dd_an.get("drawdown", 0.0)
    trades = strat.analyzers.trades.get_analysis()
    n_closed = trades.get("total", {}).get("closed", 0)
    won      = trades.get("won", {}).get("total", 0)
    lost     = trades.get("lost", {}).get("total", 0)
    win_rate = (won / n_closed * 100.0) if n_closed else 0.0

    gross_profit = trades.get("won", {}).get("pnl", {}).get("total", 0.0)
    gross_loss   = abs(trades.get("lost", {}).get("pnl", {}).get("total", 0.0))
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else 0.0

    return {
        "sharpe": round(float(sharpe), 4),
        "max_drawdown": round(float(max_dd), 4),
        "total_trades": int(n_closed),
        "win_rate": round(float(win_rate), 2),
        "profit_factor": round(float(profit_factor), 4),
        "final_value": round(float(cerebro.broker.getvalue()), 2),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out",  required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data, parse_dates=True, index_col="datetime")
    df = df[["open", "high", "low", "close", "volume"]].dropna()

    results = {}
    for name in REGISTRY:
        print(f"Running {name}...")
        results[name] = run_backtest(df, name)

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Backtest results saved to {args.out}")


if __name__ == "__main__":
    main()
