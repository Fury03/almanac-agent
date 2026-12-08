"""Download real daily prices from Stooq into data/downloaded/ (git-ignored).

Data providers usually restrict redistribution, so downloaded prices are
never committed: anyone who clones the repo runs this script instead.
The output has the same columns as data/sample_prices.csv
(date, ticker, close), so the price tool can read it with --prices.

Usage:
    python scripts/fetch_prices.py aapl.us msft.us spy.us
    python scripts/fetch_prices.py aapl.us --start 2020-01-01

Stooq symbols: US stocks and ETFs end in ".us" (aapl.us), indices start
with "^" (^spx). Stooq may ask for a free API key: if it does, put it in
the STOOQ_API_KEY environment variable.
"""

from __future__ import annotations

import argparse
import io
import os
from pathlib import Path

import pandas as pd
import requests

OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "downloaded"
URL = "https://stooq.com/q/d/l/"


def fetch(symbol: str, start: str | None = None) -> pd.DataFrame:
    params = {"s": symbol.lower(), "i": "d"}
    if start:
        params["d1"] = start.replace("-", "")
    if key := os.environ.get("STOOQ_API_KEY"):
        params["apikey"] = key
    resp = requests.get(URL, params=params, timeout=30)
    resp.raise_for_status()
    if not resp.text.lower().startswith("date"):
        raise RuntimeError(f"{symbol}: unexpected response from Stooq: {resp.text[:200]!r}")
    raw = pd.read_csv(io.StringIO(resp.text))
    return pd.DataFrame({
        "date": pd.to_datetime(raw["Date"]).dt.date,
        "ticker": symbol.upper(),
        "close": raw["Close"],
    })


def main() -> None:
    parser = argparse.ArgumentParser(description="Download daily closes from Stooq.")
    parser.add_argument("symbols", nargs="+")
    parser.add_argument("--start", help="first date, YYYY-MM-DD")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = [fetch(s, args.start) for s in args.symbols]
    out = OUT_DIR / "prices.csv"
    pd.concat(frames, ignore_index=True).to_csv(out, index=False)
    print(f"wrote {sum(len(f) for f in frames)} rows to {out}")


if __name__ == "__main__":
    main()
