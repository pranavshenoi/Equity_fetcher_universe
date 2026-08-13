# Equity Universe Fetcher

A small, robust Python tool that fetches the **latest closing price** for a
list of stock tickers from Yahoo Finance, handles dead or failed tickers
gracefully, cleans the data, and saves the result to a CSV file.

This is Project 1 of a quant-finance Python roadmap: a data-fetching pipeline
built to be fault-tolerant rather than just functional.

## What it does

- Fetches the most recent closing price for each ticker in a universe.
- Skips dead / delisted tickers automatically (they return an empty table).
- Retries genuine failures (network / rate-limit) up to 3 times with a pause.
- Logs every ticker it could not fetch.
- Rounds prices and saves a clean two-column table (`Ticker`, `LatestClose`) to CSV.

## Requirements

```bash
pip install -r requirements.txt
```

Dependencies: `pandas`, `yfinance`.

## Usage

Run the script directly to fetch the built-in 20-ticker universe and save
`equity_universe.csv`:

```bash
python equity_universe_fetcher.py
```

Or import the function and pass your own list of tickers:

```python
from equity_universe_fetcher import fetch_latest_closes, build_table, save_table

closes, failed = fetch_latest_closes(["AAPL", "MSFT", "GOOGL"])
print(closes)   # {'AAPL': 302.25, 'MSFT': 492.43, 'GOOGL': 343.54}
print(failed)   # []

df = build_table(closes)
save_table(df, "my_prices.csv")
```

### Handling of bad tickers

A ticker that does not exist is caught and logged, not crashed on:

```python
closes, failed = fetch_latest_closes(["AAPL", "FAKE123", "TSLA"])
# closes -> {'AAPL': 302.25, 'TSLA': 327.51}
# failed -> ['FAKE123']
```

## Output

`fetch_latest_closes` returns:

- `closes` — a dictionary mapping each successful ticker to its latest close.
- `failed` — a list of tickers that returned no data or failed after retries.

The saved CSV looks like:

```
Ticker,LatestClose
AAPL,302.25
MSFT,492.43
GOOGL,343.54
```

## Notes & limitations

- Prices come from Yahoo Finance via `yfinance` and are not point-in-time or
  guaranteed accurate; this tool is for learning, not production trading.
- Only the latest closing price is fetched. Historical ranges and other fields
  (open, high, low, volume) are out of scope for this project by design.

## Roadmap

- [ ] Fetch a full historical date range, not just the latest close
- [ ] Optional export of additional fields (open, high, low, volume)
- [ ] Pull the ticker universe from an index constituent list automatically
