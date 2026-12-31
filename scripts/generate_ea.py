"""Render the winning strategy into an MQL5 Expert Advisor via Jinja2."""
import argparse
import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--strategy", required=True)
    parser.add_argument("--template", required=True)
    parser.add_argument("--out",      required=True)
    args = parser.parse_args()

    with open(args.strategy) as f:
        strat = json.load(f)

    p = strat.get("params", {})

    # Sensible defaults for parameters a strategy might not define
    ctx = {
        "strategy": {
            "name":        strat["name"],
            "sharpe":      strat["sharpe"],
            "max_drawdown": strat["max_drawdown"],
            "total_trades": strat["total_trades"],
            "win_rate":    strat.get("win_rate", 0.0),
            "profit_factor": strat.get("profit_factor", 0.0),
            "final_value": strat.get("final_value", 0.0),
            # EA inputs
            "magic":      202501,
            "lot_size":   0.01,
            "lookback":   p.get("lookback", 20),
            "ema_fast":   p.get("ema_fast", 9),
            "ema_slow":   p.get("ema_slow", 21),
            "rsi_period": p.get("rsi_period", 14),
            "adx_period": p.get("adx_period", 14),
            "atr_period": p.get("atr_period", 14),
            "vwap_period": p.get("vwap_period", 20),
            "sl_atr_mult": p.get("sl_atr_mult", 1.5),
            "tp_atr_mult": p.get("tp_atr_mult", 2.0),
        }
    }

    template_dir = str(Path(args.template).parent)
    template_name = Path(args.template).name
    env = Environment(
        loader=FileSystemLoader(template_dir),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    rendered = env.get_template(template_name).render(**ctx)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w") as f:
        f.write(rendered)
    print(f"EA written to {args.out}")


if __name__ == "__main__":
    main()
