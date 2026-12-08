from datetime import date

import numpy as np
import pandas as pd
import pytest

from almanac.calculator import CalculatorError, calculate
from almanac.prices import compute_stats, max_drawdown, price_stats
from almanac.tools import TOOL_SCHEMAS, Toolbox

ROOT_PRICES = __import__("pathlib").Path(__file__).resolve().parent.parent / "data" / "sample_prices.csv"


@pytest.fixture
def toolbox(retriever):
    return Toolbox(retriever, ROOT_PRICES, today=lambda: date(2026, 12, 8))


# --- calculator ---------------------------------------------------------

def test_calculator_basics():
    assert calculate("(0.12 - 0.03) / 0.18") == pytest.approx(0.5)
    assert calculate("sqrt(252) * 0.01") == pytest.approx(0.158745, rel=1e-5)
    assert calculate("2^10") == 1024
    assert calculate("log(e)") == pytest.approx(1.0)


@pytest.mark.parametrize("expr", ["__import__('os')", "open('x')", "1/0", "10**10**10", "a.b", "[1,2]"])
def test_calculator_rejects_unsafe_or_invalid(expr):
    with pytest.raises(CalculatorError):
        calculate(expr)


# --- argument checks ----------------------------------------------------

def test_schemas_are_strict_objects():
    for schema in TOOL_SCHEMAS:
        s = schema["input_schema"]
        assert s["type"] == "object" and s["additionalProperties"] is False
        assert set(s["required"]) == set(s["properties"])


@pytest.mark.parametrize("name,args,fragment", [
    ("calculator", {"expression": "__import__('os').system('ls')"}, "only numbers"),
    ("calculator", {}, "expression"),
    ("calculator", {"expression": "1+1", "extra": 1}, "extra"),
    ("search_docs", {"query": "beta", "top_k": 50}, "top_k"),
    ("price_stats", {"ticker": "SYN_LOW", "start_date": "2024-02-30", "end_date": "",
                     "risk_free_rate": 0}, "start_date"),
    ("price_stats", {"ticker": "NOPE", "start_date": "", "end_date": "", "risk_free_rate": 0},
     "unknown ticker"),
    ("delete_files", {}, "unknown tool"),
])
def test_bad_arguments_become_error_results(toolbox, name, args, fragment):
    result = toolbox.run(name, args)
    assert result.is_error
    assert fragment in result.content


def test_tools_run(toolbox):
    assert '"result": 2' in toolbox.run("calculator", {"expression": "1+1"}).content
    assert '"2026-12-08"' in toolbox.run("get_current_date", {}).content
    assert "beta" in toolbox.run("search_docs", {"query": "systematic risk", "top_k": 1}).content
    out = toolbox.run("price_stats", {"ticker": "syn_low", "start_date": "", "end_date": "",
                                      "risk_free_rate": 0.0})
    assert not out.is_error and "annualised_volatility" in out.content


# --- price statistics -----------------------------------------------------

def test_max_drawdown_known_path():
    mdd, peak, trough = max_drawdown(np.array([100, 120, 90, 110, 60, 130.0]))
    assert mdd == pytest.approx(60 / 120 - 1)
    assert (peak, trough) == (1, 4)


def test_volatility_recovers_gbm_sigma():
    """The sample data was simulated with sigma 15% and 35%; estimates should be close."""
    for ticker, sigma in [("SYN_LOW", 0.15), ("SYN_HIGH", 0.35)]:
        stats = price_stats(ROOT_PRICES, ticker)
        assert stats.annualised_volatility == pytest.approx(sigma, abs=0.02)
        assert stats.max_drawdown < 0


def test_constant_growth_has_no_drawdown():
    prices = 100 * np.exp(np.arange(100) * 0.001)
    stats = compute_stats(pd.Series(pd.bdate_range("2024-01-01", periods=100)), prices, "X")
    assert stats.max_drawdown == pytest.approx(0.0)
    assert stats.annualised_return == pytest.approx(0.252)
