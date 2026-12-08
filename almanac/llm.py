"""Thin wrapper around the Anthropic Messages API.

The API key is read from the ANTHROPIC_API_KEY environment variable and is
never stored in the code or the repo.

Refusal fallback: Claude Opus 5.5 can decline a request with
stop_reason == "refusal". We opt in to the API's server-side fallback, which
re-runs a declined request on a fallback model inside the same call. It is a
beta feature, hence `client.beta.messages` and the `betas` list.
"""

from __future__ import annotations

import os
from typing import Any, Protocol

import anthropic

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class MissingAPIKey(RuntimeError):
    pass


class LLM(Protocol):
    def complete(self, system: str, user: str) -> str: ...


def text_of(response: Any) -> str:
    """Concatenate the text blocks of a response (skips thinking/tool_use blocks)."""
    return "".join(b.text for b in response.content if b.type == "text").strip()


class ClaudeLLM:
    def __init__(self, model: str = "claude-opus-5-5", effort: str = "low",
                 max_tokens: int = 4096, api_key: str | None = None):
        api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise MissingAPIKey("Set the ANTHROPIC_API_KEY environment variable.")
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.effort = effort
        self.max_tokens = max_tokens

    def create(self, **kwargs: Any) -> Any:
        """One Messages API call with this project's defaults filled in."""
        params = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "output_config": {"effort": self.effort},
            "betas": [FALLBACK_BETA],
            "fallbacks": "default",
            **kwargs,
        }
        return self.client.beta.messages.create(**params)

    def complete(self, system: str, user: str) -> str:
        response = self.create(system=system, messages=[{"role": "user", "content": user}])
        if response.stop_reason == "refusal":
            return "I can't help with that request."
        return text_of(response)
