# btc-ea-pipeline
EA strategy backtest 
btc-ea-pipeline/
├── .github/workflows/
│   └── backtest-and-generate-ea.yml
├── scripts/
│   ├── download_data.py          # Fetches 1-year BTC 1m data
│   ├── backtest.py               # Runs backtrader strategies
│   ├── select_strategy.py        # Picks the best strategy
│   └── generate_ea.py            # Renders MQL5 template
├── strategies/
│   ├── momentum_breakout.py
│   ├── ema_rsi_adx.py
│   └── vwap_trend.py
├── templates/
│   └── BTC_MultiTF_EA.mq5.j2     # Jinja2 template for MQL5
├── requirements.txt
└── output/                       # Generated artifacts (EA, report)
