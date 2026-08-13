"""
equity_universe_fetcher.py
--------------------------
Fetches the latest closing price for a universe of stock tickers from
Yahoo Finance, handles dead/failed tickers gracefully, cleans the data,
and saves the result to a CSV file.

Project 1 of a quant-finance Python roadmap.

Usage:
    python equity_universe_fetcher.py
"""

import time
import pandas as pd
import yfinance as yf


def fetch_latest_closes(tickers, period="5d", max_attempts=3, wait_seconds=2):
    """
    Pull the latest closing price for each ticker.

    For each ticker we try up to `max_attempts` times:
      - if Yahoo returns an empty table, the ticker is dead -> log it, skip, no retry
      - if a real error is raised (network / rate-limit), wait and retry
      - on success, record the latest close and move on

    Returns:
        latest_closes (dict): {ticker: latest_close_price} for the ones that worked
        failed (list):        tickers that returned no data or failed every attempt
    """
    latest_closes = {}
    failed = []

    for ticker in tickers:
        for attempt in range(1, max_attempts + 1):
            try:
                history = yf.Ticker(ticker).history(period=period)

                # A dead / delisted ticker comes back as an EMPTY table.
                # Catch it here, before .iloc[-1] can throw a confusing error.
                if history.empty:
                    print(f"DEAD  {ticker}: no data returned, skipping")
                    failed.append(ticker)
                    break  # pointless to retry something that doesn't exist

                latest_closes[ticker] = history["Close"].iloc[-1]
                print(f"OK    {ticker}: {round(latest_closes[ticker], 2)}")
                break  # success -> stop retrying, go to next ticker

            except Exception as e:
                # A genuine error (network drop, rate-limit). Worth retrying.
                print(f"WARN  {ticker}: attempt {attempt} failed ({str(e).lower()})")
                if attempt == max_attempts:
                    failed.append(ticker)
                    print(f"FAIL  {ticker}: gave up after {max_attempts} attempts")
                else:
                    time.sleep(wait_seconds)  # back off, then the loop retries

    return latest_closes, failed


def build_table(latest_closes):
    """Turn the {ticker: price} dict into a clean, rounded DataFrame."""
    df = pd.DataFrame({
        "Ticker": list(latest_closes.keys()),
        "LatestClose": list(latest_closes.values()),
    })
    # Round the STORED data, not just the display.
    df["LatestClose"] = df["LatestClose"].round(2)
    return df


def save_table(df, filename="equity_universe.csv"):
    """Write the table to CSV. index=False drops the junk row-number column."""
    df.to_csv(filename, index=False)
    return filename


# This block only runs when the file is executed directly
# (python equity_universe_fetcher.py), not when it's imported elsewhere.
if __name__ == "__main__":
    universe = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "TSLA",
                "META", "JPM", "V", "WMT", "JNJ", "PG", "XOM",
                "HD", "BAC", "KO", "PFE", "CSCO", "DIS", "INTC"]

    closes, failed = fetch_latest_closes(universe)
    df = build_table(closes)
    filename = save_table(df)

    print("\n" + "=" * 45)
    print(f"Fetched {len(closes)} / {len(universe)} tickers successfully")
    print(f"Failed : {failed if failed else 'none'}")
    print(f"Saved  : {filename}")
    print("=" * 45)
    print(df.to_string(index=False))
