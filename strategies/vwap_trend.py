"""VWAP-anchored trend following with ATR expansion confirmation."""
import backtrader as bt

NAME = "vwap_trend"
PARAMS = {
    "vwap_period": 20,
    "atr_period": 14,
    "adx_period": 14,
    "ema_fast": 9,
    "ema_slow": 21,
    "sl_atr_mult": 1.5,
    "tp_atr_mult": 2.0,
}


class Strategy(bt.Strategy):
    params = (
        ("vwap_period", 20),
        ("atr_period", 14),
        ("adx_period", 14),
        ("ema_fast", 9),
        ("ema_slow", 21),
        ("sl_atr_mult", 1.5),
        ("tp_atr_mult", 2.0),
    )

    def __init__(self):
        self.d_m1, self.d_m5, self.d_m15 = self.datas[0], self.datas[1], self.datas[2]

        # M15 bias: VWAP direction + ADX strength
        self.vwap_m15 = bt.indicators.VWAP(self.d_m15, period=self.p.vwap_period)
        self.adx_m15  = bt.indicators.ADX(self.d_m15, period=self.p.adx_period)

        # M5 context
        self.vwap_m5 = bt.indicators.VWAP(self.d_m5, period=self.p.vwap_period)

        # M1 entry
        self.vwap_m1 = bt.indicators.VWAP(self.d_m1, period=self.p.vwap_period)
        self.atr     = bt.indicators.ATR(self.d_m1, period=self.p.atr_period)
        self.atr_sma = bt.indicators.SMA(self.atr, period=10)

    def next(self):
        if len(self.d_m15) < 40 or len(self.d_m5) < 40 or len(self.d_m1) < 40:
            return

        bullish_bias = (
            self.d_m15.close[0] > self.vwap_m15[0]
            and self.adx_m15[0] > 20
        )
        bearish_bias = (
            self.d_m15.close[0] < self.vwap_m15[0]
            and self.adx_m15[0] > 20
        )

        m5_bull = self.d_m5.close[0] > self.vwap_m5[0]
        m5_bear = self.d_m5.close[0] < self.vwap_m5[0]

        # ATR expansion confirms a live move
        atr_expanding = self.atr[0] > self.atr_sma[0]

        pos = self.position.size

        # --- Entry ---
        if pos == 0:
            if (
                bullish_bias
                and m5_bull
                and self.d_m1.close[0] > self.vwap_m1[0]
                and atr_expanding
            ):
                self.buy()
            elif (
                bearish_bias
                and m5_bear
                and self.d_m1.close[0] < self.vwap_m1[0]
                and atr_expanding
            ):
                self.sell()

        # --- Exit on VWAP cross against position ---
        elif pos > 0 and self.d_m1.close[0] < self.vwap_m1[0]:
            self.close()
        elif pos < 0 and self.d_m1.close[0] > self.vwap_m1[0]:
            self.close()
