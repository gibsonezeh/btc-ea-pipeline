"""Triple-EMA confluence with RSI momentum and ADX strength filter."""
import backtrader as bt

NAME = "ema_rsi_adx"
PARAMS = {
    "ema_fast": 9,
    "ema_slow": 21,
    "rsi_period": 14,
    "adx_period": 14,
    "atr_period": 14,
    "sl_atr_mult": 1.5,
    "tp_atr_mult": 2.0,
}


class Strategy(bt.Strategy):
    params = (
        ("ema_fast", 9),
        ("ema_slow", 21),
        ("rsi_period", 14),
        ("adx_period", 14),
        ("atr_period", 14),
        ("sl_atr_mult", 1.5),
        ("tp_atr_mult", 2.0),
    )

    def __init__(self):
        self.d_m1, self.d_m5, self.d_m15 = self.datas[0], self.datas[1], self.datas[2]

        # M15 bias stack
        self.ema_fast_m15 = bt.indicators.EMA(self.d_m15.close, period=self.p.ema_fast)
        self.ema_slow_m15 = bt.indicators.EMA(self.d_m15.close, period=self.p.ema_slow)
        self.rsi_m15      = bt.indicators.RSI(self.d_m15.close, period=self.p.rsi_period)
        self.adx_m15      = bt.indicators.ADX(self.d_m15, period=self.p.adx_period)

        # M5 confirmation
        self.ema_fast_m5 = bt.indicators.EMA(self.d_m5.close, period=self.p.ema_fast)
        self.ema_slow_m5 = bt.indicators.EMA(self.d_m5.close, period=self.p.ema_slow)

        # M1 entry
        self.ema_fast_m1 = bt.indicators.EMA(self.d_m1.close, period=self.p.ema_fast)
        self.ema_slow_m1 = bt.indicators.EMA(self.d_m1.close, period=self.p.ema_slow)
        self.rsi_m1      = bt.indicators.RSI(self.d_m1.close, period=self.p.rsi_period)
        self.atr         = bt.indicators.ATR(self.d_m1, period=self.p.atr_period)

        # Cross detectors for the M1 entry
        self.cross_up   = bt.indicators.CrossOver(self.ema_fast_m1, self.ema_slow_m1)
        self.cross_down = bt.indicators.CrossOver(self.ema_slow_m1, self.ema_fast_m1)

    def next(self):
        if len(self.d_m15) < 40 or len(self.d_m5) < 40 or len(self.d_m1) < 40:
            return

        bullish_bias = (
            self.ema_fast_m15[0] > self.ema_slow_m15[0]
            and self.rsi_m15[0] > 50
            and self.adx_m15[0] > 25
        )
        bearish_bias = (
            self.ema_fast_m15[0] < self.ema_slow_m15[0]
            and self.rsi_m15[0] < 50
            and self.adx_m15[0] > 25
        )

        m5_bull = self.ema_fast_m5[0] > self.ema_slow_m5[0]
        m5_bear = self.ema_fast_m5[0] < self.ema_slow_m5[0]

        pos = self.position.size

        # --- Entry ---
        if pos == 0:
            if bullish_bias and m5_bull and self.cross_up[0] > 0 and self.rsi_m1[0] > 50:
                self.buy()
            elif bearish_bias and m5_bear and self.cross_down[0] > 0 and self.rsi_m1[0] < 50:
                self.sell()

        # --- Exit on M15 bias flip ---
        elif pos > 0 and bearish_bias:
            self.close()
        elif pos < 0 and bullish_bias:
            self.close()
