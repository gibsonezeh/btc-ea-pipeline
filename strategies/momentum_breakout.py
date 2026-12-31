"""Momentum breakout on M1, gated by M15 trend bias and M5 context."""
import backtrader as bt

NAME = "momentum_breakout"
PARAMS = {
    "lookback": 20,
    "ema_fast": 9,
    "ema_slow": 21,
    "adx_period": 14,
    "atr_period": 14,
    "sl_atr_mult": 1.5,
    "tp_atr_mult": 2.0,
}


class Strategy(bt.Strategy):
    params = (
        ("lookback", 20),
        ("ema_fast", 9),
        ("ema_slow", 21),
        ("adx_period", 14),
        ("atr_period", 14),
        ("sl_atr_mult", 1.5),
        ("tp_atr_mult", 2.0),
    )

    def __init__(self):
        self.d_m1, self.d_m5, self.d_m15 = self.datas[0], self.datas[1], self.datas[2]

        # M15 directional bias
        self.ema_fast_m15 = bt.indicators.EMA(self.d_m15.close, period=self.p.ema_fast)
        self.ema_slow_m15 = bt.indicators.EMA(self.d_m15.close, period=self.p.ema_slow)
        self.adx_m15      = bt.indicators.ADX(self.d_m15, period=self.p.adx_period)

        # M5 context
        self.ema_m5 = bt.indicators.EMA(self.d_m5.close, period=self.p.ema_slow)

        # M1 entry trigger
        self.high_n = bt.indicators.Highest(self.d_m1.high, period=self.p.lookback)
        self.low_n  = bt.indicators.Lowest(self.d_m1.low,   period=self.p.lookback)
        self.atr    = bt.indicators.ATR(self.d_m1, period=self.p.atr_period)

    def next(self):
        # Ensure all feeds are warmed up
        if len(self.d_m15) < 40 or len(self.d_m5) < 40 or len(self.d_m1) < 40:
            return

        bullish_bias = self.ema_fast_m15[0] > self.ema_slow_m15[0] and self.adx_m15[0] > 25
        bearish_bias = self.ema_fast_m15[0] < self.ema_slow_m15[0] and self.adx_m15[0] > 25

        m5_bull = self.d_m5.close[0] > self.ema_m5[0]
        m5_bear = self.d_m5.close[0] < self.ema_m5[0]

        pos = self.position.size

        # --- Entry ---
        if pos == 0:
            if bullish_bias and m5_bull and self.d_m1.close[0] > self.high_n[-1]:
                self.buy()
            elif bearish_bias and m5_bear and self.d_m1.close[0] < self.low_n[-1]:
                self.sell()

        # --- Exit on bias flip ---
        elif pos > 0 and bearish_bias:
            self.close()
        elif pos < 0 and bullish_bias:
            self.close()
