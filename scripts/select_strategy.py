import argparse
import json

from strategies import REGISTRY


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--out",     required=True)
    args = parser.parse_args()

    with open(args.results) as f:
        results = json.load(f)

    best = None
    for name, m in results.items():
        if m["total_trades"] < 30:          # avoid curve-fits
            continue
        # Composite score: reward Sharpe and profit factor, penalise drawdown
        score = (
            m["sharpe"] * 2.0
            + m["profit_factor"] * 1.0
            - (m["max_drawdown"] / 100.0) * 3.0
        )
        if best is None or score > best["score"]:
            best = {"name": name, "score": round(score, 4), **m}

    if best is None:
        raise RuntimeError("No strategy met the minimum trade threshold (≥30 closed trades).")

    # Attach default params so generate_ea.py can inject them into the EA
    _, default_params = REGISTRY[best["name"]]
    best["params"] = default_params

    with open(args.out, "w") as f:
        json.dump(best, f, indent=2)
    print(f"Selected strategy: {best['name']}  (score={best['score']:.2f})")


if __name__ == "__main__":
    main()
