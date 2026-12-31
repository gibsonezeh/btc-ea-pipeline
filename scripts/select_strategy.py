import argparse, json

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    with open(args.results) as f:
        results = json.load(f)

    # Composite score: higher Sharpe, lower drawdown, more trades (min 30)
    best = None
    for name, metrics in results.items():
        if metrics["total_trades"] < 30:
            continue
        score = (metrics["sharpe"] * 2) - (metrics["max_drawdown"] / 100)
        if best is None or score > best["score"]:
            best = {"name": name, "score": score, **metrics}

    if best is None:
        raise RuntimeError("No strategy met the minimum trade threshold.")

    with open(args.out, "w") as f:
        json.dump(best, f, indent=2)
    print(f"Selected strategy: {best['name']} (score={best['score']:.2f})")

if __name__ == "__main__":
    main()
