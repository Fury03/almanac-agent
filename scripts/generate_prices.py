"""Generate synthetic daily prices with geometric Brownian motion (GBM).

The output is licence-free and the true parameters are known, so it doubles
as a test fixture: the volatility the price tool estimates should be close
to the sigma used here.

    S_{t+dt} = S_t * exp((mu - sigma^2 / 2) * dt + sigma * sqrt(dt) * Z),  Z ~ N(0, 1)

Usage:
    python scripts/generate_prices.py                # writes data/sample_prices.csv
    python scripts/generate_prices.py --seed 7 --out /tmp/prices.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TRADING_DAYS = 252

# ticker: (drift mu, volatility sigma, starting price)
TICKERS = {
    "SYN_LOW": (0.07, 0.15, 100.0),
    "SYN_HIGH": (0.12, 0.35, 50.0),
}


def simulate_gbm(
    s0: float, mu: float, sigma: float, n_steps: int, rng: np.random.Generator,
    dt: float = 1 / TRADING_DAYS,
) -> np.ndarray:
    """Return n_steps + 1 prices starting at s0 (exact GBM discretisation)."""
    z = rng.standard_normal(n_steps)
    log_steps = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    return s0 * np.exp(np.concatenate([[0.0], np.cumsum(log_steps)]))


def make_prices(seed: int = 42, start: str = "2023-01-02", end: str = "2024-12-31") -> pd.DataFrame:
    dates = pd.bdate_range(start, end)
    rng = np.random.default_rng(seed)
    frames = []
    for ticker, (mu, sigma, s0) in TICKERS.items():
        prices = simulate_gbm(s0, mu, sigma, len(dates) - 1, rng)
        frames.append(pd.DataFrame({"date": dates.date, "ticker": ticker, "close": prices.round(4)}))
    return pd.concat(frames, ignore_index=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate GBM sample prices.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path,
                        default=Path(__file__).resolve().parent.parent / "data" / "sample_prices.csv")
    args = parser.parse_args()

    df = make_prices(args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.out, index=False)
    print(f"wrote {len(df)} rows to {args.out}")
    for ticker, (mu, sigma, _) in TICKERS.items():
        closes = df.loc[df.ticker == ticker, "close"].to_numpy()
        vol = np.diff(np.log(closes)).std(ddof=1) * np.sqrt(TRADING_DAYS)
        print(f"  {ticker}: true sigma {sigma:.0%}, sample annualised vol {vol:.2%}")


if __name__ == "__main__":
    main()
