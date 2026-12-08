"""The agent's tools: JSON schemas for the model, Pydantic checks before running.

Two layers of argument checking:
1. The JSON schema sent to the API (with `strict: true`) tells the model what
   arguments are allowed, and the API constrains its output to that schema.
2. Before running a tool we validate the arguments again with Pydantic. This
   catches what a schema can't express (a date that doesn't exist, an
   expression with forbidden characters, a ticker we don't have) and protects
   us if the schema and the code drift apart. Never trust model output just
   because it looks like valid JSON.
If validation fails, the error goes back to the model as a tool_result with
is_error=True so it can correct itself on the next step.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any, Callable

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from .calculator import CalculatorError, calculate
from .index import Retriever
from .prices import available_tickers, price_stats

# ---------------------------------------------------------------- schemas

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "search_docs",
        "description": (
            "Search the finance knowledge base (Wikipedia articles on risk and return, "
            "personal study notes on returns, volatility, drawdown, duration, immunisation, "
            "forwards and actuarial topics). Returns the most relevant passages with their "
            "source. Use it for definitions, formulas and concepts. Do not use it for "
            "arithmetic or for statistics of the price data."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string",
                          "description": "A focused search query, e.g. 'definition of beta'."},
                "top_k": {"type": "integer",
                          "description": "Number of passages to return, 1 to 5. Use 3 unless you need more."},
            },
            "required": ["query", "top_k"],
            "additionalProperties": False,
        },
    },
    {
        "name": "calculator",
        "description": (
            "Evaluate an arithmetic expression exactly. Supports + - * / ** % ( ), "
            "sqrt, log (natural), log10, exp, abs, min, max, round, pi and e. "
            "Write percentages as decimals (12% -> 0.12). Use it for every calculation "
            "instead of doing arithmetic in your head."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string",
                               "description": "e.g. '(0.12 - 0.03) / 0.18' or 'sqrt(252) * 0.01'"},
            },
            "required": ["expression"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_current_date",
        "description": "Return today's date (ISO format) and weekday. Use it whenever the "
                       "answer depends on what day it is today.",
        "strict": True,
        "input_schema": {"type": "object", "properties": {}, "required": [],
                         "additionalProperties": False},
    },
    {
        "name": "price_stats",
        "description": (
            "Compute statistics from the daily close price data set for one ticker: total "
            "return, annualised return and volatility (from daily log returns), Sharpe ratio, "
            "and maximum drawdown with its peak and trough dates. Use an empty string for a "
            "date to use the full history."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "properties": {
                "ticker": {"type": "string", "description": "e.g. 'SYN_LOW'"},
                "start_date": {"type": "string", "description": "YYYY-MM-DD, or '' for the first date"},
                "end_date": {"type": "string", "description": "YYYY-MM-DD, or '' for the last date"},
                "risk_free_rate": {"type": "number",
                                   "description": "Annual risk-free rate as a decimal for the Sharpe ratio, e.g. 0.03. Use 0 if not given."},
            },
            "required": ["ticker", "start_date", "end_date", "risk_free_rate"],
            "additionalProperties": False,
        },
    },
]

# ------------------------------------------------------ argument models

_STRICT = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SearchDocsArgs(BaseModel):
    model_config = _STRICT
    query: str = Field(min_length=2, max_length=500)
    top_k: int = Field(default=3, ge=1, le=5)


class CalculatorArgs(BaseModel):
    model_config = _STRICT
    expression: str = Field(min_length=1, max_length=300)

    @field_validator("expression")
    @classmethod
    def only_math_characters(cls, v: str) -> str:
        if not re.fullmatch(r"[0-9a-z_.,+\-*/%^() \t]+", v):
            raise ValueError("only numbers, operators, parentheses and function names are allowed")
        return v


class GetCurrentDateArgs(BaseModel):
    model_config = _STRICT


def _parse_optional_date(v: str | None) -> str | None:
    if not v:
        return None
    datetime.strptime(v, "%Y-%m-%d")  # raises ValueError for bad or impossible dates
    return v


class PriceStatsArgs(BaseModel):
    model_config = _STRICT
    ticker: str = Field(min_length=1, max_length=20, pattern=r"^[A-Za-z0-9_.^\-]+$")
    start_date: str | None = None
    end_date: str | None = None
    risk_free_rate: float = Field(default=0.0, ge=-0.05, le=0.5)

    @field_validator("start_date", "end_date")
    @classmethod
    def valid_date(cls, v: str | None) -> str | None:
        return _parse_optional_date(v)


# ------------------------------------------------------------- runtime


class ToolError(Exception):
    """An error we report back to the model instead of crashing the loop."""


@dataclass
class ToolResult:
    content: str
    is_error: bool = False


class Toolbox:
    def __init__(self, retriever: Retriever | None, prices_path: Path,
                 today: Callable[[], date] = date.today):
        self.retriever = retriever
        self.prices_path = prices_path
        self.today = today
        self._handlers: dict[str, tuple[type[BaseModel], Callable[[Any], Any]]] = {
            "search_docs": (SearchDocsArgs, self._search_docs),
            "calculator": (CalculatorArgs, self._calculator),
            "get_current_date": (GetCurrentDateArgs, self._get_current_date),
            "price_stats": (PriceStatsArgs, self._price_stats),
        }

    @property
    def schemas(self) -> list[dict[str, Any]]:
        return TOOL_SCHEMAS

    def validate(self, name: str, raw_args: Any) -> BaseModel:
        if name not in self._handlers:
            raise ToolError(f"unknown tool {name!r}; available: {sorted(self._handlers)}")
        if not isinstance(raw_args, dict):
            raise ToolError("arguments must be a JSON object")
        model, _ = self._handlers[name]
        try:
            return model.model_validate(raw_args)
        except ValidationError as exc:
            problems = "; ".join(
                f"{'.'.join(str(p) for p in e['loc']) or 'arguments'}: {e['msg']}" for e in exc.errors()
            )
            raise ToolError(f"invalid arguments for {name}: {problems}") from exc

    def run(self, name: str, raw_args: Any) -> ToolResult:
        """Validate, then execute. Never raises: errors become is_error results."""
        try:
            args = self.validate(name, raw_args)
            _, handler = self._handlers[name]
            output = handler(args)
            return ToolResult(json.dumps(output, ensure_ascii=False, default=str))
        except ToolError as exc:
            return ToolResult(f"Error: {exc}", is_error=True)
        except Exception as exc:  # a bug or bad data in a tool should not kill the agent
            return ToolResult(f"Error: {name} failed: {type(exc).__name__}: {exc}", is_error=True)

    # --- handlers -------------------------------------------------------

    def _search_docs(self, args: SearchDocsArgs) -> dict:
        if self.retriever is None:
            raise ToolError("the knowledge base is not loaded")
        hits = self.retriever.retrieve(args.query, args.top_k)
        return {"results": [
            {"source_id": h.chunk.chunk_id, "title": h.chunk.title,
             "score": round(h.score, 3), "text": h.chunk.text}
            for h in hits
        ]}

    def _calculator(self, args: CalculatorArgs) -> dict:
        try:
            value = calculate(args.expression)
        except CalculatorError as exc:
            raise ToolError(str(exc)) from exc
        return {"expression": args.expression, "result": value}

    def _get_current_date(self, args: GetCurrentDateArgs) -> dict:
        today = self.today()
        return {"date": today.isoformat(), "weekday": today.strftime("%A")}

    def _price_stats(self, args: PriceStatsArgs) -> dict:
        tickers = available_tickers(self.prices_path)
        if args.ticker.upper() not in tickers:
            raise ToolError(f"unknown ticker {args.ticker!r}; available: {tickers}")
        try:
            stats = price_stats(self.prices_path, args.ticker, args.start_date,
                                args.end_date, args.risk_free_rate)
        except ValueError as exc:
            raise ToolError(str(exc)) from exc
        return stats.to_dict()
