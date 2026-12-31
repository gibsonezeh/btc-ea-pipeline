"""
Strategy registry.
Each module exports:
  - NAME   : str   (identifier used in results JSON)
  - PARAMS : dict  (default parameter values, injected into the EA)
  - Strategy : backtrader.Strategy subclass (multi-timeframe: M1, M5, M15)
"""
from . import momentum_breakout, ema_rsi_adx, vwap_trend

REGISTRY = {
    momentum_breakout.NAME: (momentum_breakout.Strategy, momentum_breakout.PARAMS),
    ema_rsi_adx.NAME:       (ema_rsi_adx.Strategy,       ema_rsi_adx.PARAMS),
    vwap_trend.NAME:        (vwap_trend.Strategy,        vwap_trend.PARAMS),
}

__all__ = ["REGISTRY"]
