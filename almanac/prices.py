"""Return, volatility and drawdown statistics for daily close prices."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

TRADING_DAYS = 252


@lru_cache(maxsize=4)
def load_prices(path: Path) -> pd.DataFrame:
    """CSV with columns date, ticker, close (one row per ticker per day)."""
    df = pd.read_csv(path, parse_dates=["date"])
    missing = {"date", "ticker", "close"} - set(df.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    df["ticker"] = df["ticker"].str.upper()
    return df.sort_values(["ticker", "date"]).reset_index(drop=True)


def available_tickers(path: Path) -> list[str]:
    return sorted(load_prices(path)["ticker"].unique())


@dataclass
class PriceStats:
    ticker: str
    start_date: str
    end_date: str
    n_days: int
    start_price: float
    end_price: float
    total_return: float          # simple return over the period
    annualised_return: float     # mean daily log return x 252
    annualised_volatility: float # std of daily log returns x sqrt(252)
    sharpe_ratio: float          # (annualised_return - risk_free) / annualised_volatility
    max_drawdown: float          # most negative peak-to-trough fall, e.g. -0.23
    drawdown_peak_date: str
    drawdown_trough_date: str
    risk_free_rate: float

    def to_dict(self) -> dict:
        d = asdict(self)
        return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in d.items()}


def max_drawdown(prices: np.ndarray) -> tuple[float, int, int]:
    """Return (max drawdown, peak index, trough index). Drawdown is <= 0."""
    running_peak = np.maximum.accumulate(prices)
    drawdowns = prices / running_peak - 1.0
    trough = int(np.argmin(drawdowns))
    peak = int(np.argmax(prices[: trough + 1]))
    return float(drawdowns[trough]), peak, trough


def compute_stats(dates: pd.Series, prices: np.ndarray, ticker: str,
                  risk_free_rate: float = 0.0) -> PriceStats:
    if len(prices) < 3:
        raise ValueError("need at least 3 prices")
    if np.any(prices <= 0):
        raise ValueError("prices must be positive")
    log_returns = np.diff(np.log(prices))
    ann_return = float(log_returns.mean() * TRADING_DAYS)
    ann_vol = float(log_returns.std(ddof=1) * np.sqrt(TRADING_DAYS))
    mdd, peak, trough = max_drawdown(prices)
    dates = pd.to_datetime(pd.Series(dates)).dt.strftime("%Y-%m-%d").to_list()
    return PriceStats(
        ticker=ticker,
        start_date=dates[0],
        end_date=dates[-1],
        n_days=len(prices),
        start_price=float(prices[0]),
        end_price=float(prices[-1]),
        total_return=float(prices[-1] / prices[0] - 1),
        annualised_return=ann_return,
        annualised_volatility=ann_vol,
        sharpe_ratio=(ann_return - risk_free_rate) / ann_vol if ann_vol > 0 else float("nan"),
        max_drawdown=mdd,
        drawdown_peak_date=dates[peak],
        drawdown_trough_date=dates[trough],
        risk_free_rate=risk_free_rate,
    )


def price_stats(path: Path, ticker: str, start_date: str | None = None,
                end_date: str | None = None, risk_free_rate: float = 0.0) -> PriceStats:
    df = load_prices(path)
    ticker = ticker.upper()
    rows = df[df["ticker"] == ticker]
    if rows.empty:
        raise ValueError(f"unknown ticker {ticker!r}; available: {available_tickers(path)}")
    if start_date:
        rows = rows[rows["date"] >= pd.Timestamp(start_date)]
    if end_date:
        rows = rows[rows["date"] <= pd.Timestamp(end_date)]
    if len(rows) < 3:
        raise ValueError("fewer than 3 prices in that date range")
    return compute_stats(rows["date"], rows["close"].to_numpy(dtype=float), ticker, risk_free_rate)
