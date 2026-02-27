# Daily Stock Scanner

A modular stock-trading recommendation system that scans **premarket** and **real-time** data every hour, computes indicators (including **ADR**), and produces buy/sell recommendations with take-profit controls.

> ⚠️ This project is educational and infrastructure-focused. It does **not** guarantee profit, including any target such as `$1.50 per stock per day`.

## Features

- Premarket + real-time 1-minute aggregation (`prepost=True`)
- Hourly analysis cycle for a configurable watchlist
- Indicator engine:
  - ADR (Average Daily Range)
  - Relative Volume (RVOL)
  - VWAP distance
  - Momentum score
- Signal engine:
  - Buy signals (entry)
  - Sell signals (take-profit / stop / momentum breakdown)
- Position lifecycle tracking:
  - Stores open positions in memory
  - Exits when target or stop is reached
- Messaging network:
  - Console publisher
  - Webhook publisher (Slack/Discord/custom)
- Extensible architecture for replacing data providers and models

## Architecture

1. **Data layer** (`data_provider.py`)
   - Pulls intraday + premarket bars per symbol.
2. **Analytics engine** (`analytics.py`)
   - Computes indicators and expected move profile.
3. **Modeling/strategy engine** (`strategy.py`)
   - Applies rule-based model to produce buy/sell recommendations.
4. **Execution state engine** (`engine.py`)
   - Tracks open positions and applies exits from strategy decisions.
5. **Communication layer** (`messaging.py`)
   - Broadcasts recommendations and metadata.
6. **Scheduler** (`scheduler.py`)
   - Runs each hour during market session.

## How to implement this in production

1. **Start with this scanner for decision support**
   - Run hourly and inspect recommendations for a watchlist.
2. **Wire a broker adapter**
   - Add an `OrderExecutor` abstraction for paper/live orders (IBKR, Alpaca, Tradier).
3. **Persist state**
   - Move in-memory positions to Redis/Postgres to survive restarts.
4. **Add risk controls**
   - Max positions, sector exposure caps, and daily loss limits.
5. **Add telemetry**
   - Log every signal and fill, then build win-rate / expectancy / slippage reports.
6. **Paper trade first**
   - Validate PnL distribution before using real capital.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m daily_stock_scanner.main --watchlist AAPL MSFT NVDA TSLA --run-once
```

Run as hourly daemon:

```bash
python -m daily_stock_scanner.main --watchlist AAPL MSFT NVDA TSLA
```

## Configuration

Environment variables:

- `DSS_TARGET_PROFIT_PER_SHARE` (default `1.50`)
- `DSS_STOP_LOSS_PER_SHARE` (default `0.75`)
- `DSS_MIN_RVOL` (default `1.30`)
- `DSS_MIN_ADR_PCT` (default `2.0`)
- `DSS_WEBHOOK_URL` (optional)


## Email updates (Option 1: webhook → email automation)

You can get email alerts **without changing code** by routing the built-in webhook publisher through an automation tool.

1. Create a workflow in Zapier / Make / Pipedream (or your own endpoint).
2. Trigger: **Catch Hook / Webhook URL**.
3. Action: **Send Email** (Gmail/SMTP/SES/etc.).
4. Set `DSS_WEBHOOK_URL` to that webhook endpoint.
5. Run the scanner; each recommendation posts JSON that your workflow emails.

Example:

```bash
export DSS_WEBHOOK_URL="https://hooks.zapier.com/hooks/catch/xxxx/yyyy"
python -m daily_stock_scanner.main --watchlist AAPL MSFT NVDA TSLA
```

Payload shape posted by the scanner:

```json
{
  "text": "[BUY] NVDA | entry=123.45 tp=124.95 stop=122.70 conf=0.80 | RVOL confirms unusual participation; Trading above VWAP"
}
```

## Notes on the "$1.50/day" objective

The system supports a **take-profit-per-share target** and will emit sell signals when target is reached, but real-world fills, slippage, spread, volatility, and execution quality affect outcomes.

For live deployment you should:

- Add broker integration (IBKR/Alpaca/etc.)
- Add risk limits and max position sizing
- Add market-regime filters
- Add paper-trading and PnL telemetry
