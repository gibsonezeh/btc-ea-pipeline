import argparse, json, backtrader as bt, pandas as pd

class MomentumBreakout(bt.Strategy):
    params = (("lookback", 20),)
    def __init__(self):
        self.high_n = bt.indicators.Highest(self.data.close, period=self.p.lookback)
        self.low_n  = bt.indicators.Lowest(self.data.close,  period=self.p.lookback)

    def next(self):
        if not self.position:
            if self.data.close[0] > self.high_n[-1]:
                self.buy()
            elif self.data.close[0] < self.low_n[-1]:
                self.sell()

class EmaRsiAdx(bt.Strategy):
    params = (("ema_fast", 9), ("ema_slow", 21), ("rsi_period", 14), ("adx_period", 14))
    def __init__(self):
        self.ema_fast = bt.indicators.EMA(self.data.close, period=self.p.ema_fast)
        self.ema_slow = bt.indicators.EMA(self.data.close, period=self.p.ema_slow)
        self.rsi      = bt.indicators.RSI(self.data.close, period=self.p.rsi_period)
        self.adx      = bt.indicators.ADX(self.data, period=self.p.adx_period)

    def next(self):
        if not self.position:
            if (self.ema_fast[0] > self.ema_slow[0] and
                self.rsi[0] > 50 and self.adx[0] > 25):
                self.buy()
            elif (self.ema_fast[0] < self.ema_slow[0] and
                  self.rsi[0] < 50 and self.adx[0] > 25):
                self.sell()
        else:
            if self.position.size > 0 and self.ema_fast[0] < self.ema_slow[0]:
                self.close()
            elif self.position.size < 0 and self.ema_fast[0] > self.ema_slow[0]:
                self.close()

class VwapTrend(bt.Strategy):
    params = (("vwap_period", 20), ("atr_period", 14))
    def __init__(self):
        self.vwap = bt.indicators.VWAP(self.data, period=self.p.vwap_period)
        self.atr  = bt.indicators.ATR(self.data, period=self.p.atr_period)

    def next(self):
        if not self.position:
            if self.data.close[0] > self.vwap[0] and self.atr[0] > self.atr[-1]:
                self.buy()
            elif self.data.close[0] < self.vwap[0] and self.atr[0] > self.atr[-1]:
                self.sell()
        else:
            if self.position.size > 0 and self.data.close[0] < self.vwap[0]:
                self.close()
            elif self.position.size < 0 and self.data.close[0] > self.vwap[0]:
                self.close()

STRATEGIES = {
    "momentum_breakout": MomentumBreakout,
    "ema_rsi_adx": EmaRsiAdx,
    "vwap_trend": VwapTrend,
}

def run_backtest(df, strategy_cls):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(strategy_cls)
    data = bt.feeds.PandasData(dataname=df)
    cerebro.adddata(data)
    cerebro.broker.setcash(10000.0)
    cerebro.broker.setcommission(commission=0.001)  # 0.1%
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe")
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="dd")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")

    results = cerebro.run()
    strat = results[0]
    sharpe = strat.analyzers.sharpe.get_analysis().get("sharperatio", 0)
    dd = strat.analyzers.dd.get_analysis().get("max", {}).get("drawdown", 0)
    trades = strat.analyzers.trades.get_analysis()
    total_trades = trades.get("total", {}).get("closed", 0)

    return {
        "sharpe": sharpe,
        "max_drawdown": dd,
        "total_trades": total_trades,
        "final_value": cerebro.broker.getvalue(),
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data, parse_dates=True, index_col="datetime")
    results = {}
    for name, cls in STRATEGIES.items():
        print(f"Running {name}...")
        results[name] = run_backtest(df, cls)

    with open(args.out, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Backtest results saved to {args.out}")

if __name__ == "__main__":
    main()
  
