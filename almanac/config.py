"""Settings, read from environment variables with sensible defaults."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _env_path(name: str, default: Path) -> Path:
    value = os.environ.get(name)
    return Path(value) if value else default


@dataclass(frozen=True)
class Settings:
    # Knowledge base: public docs (committed) and an optional private folder
    # (git-ignored) for material you may use but not redistribute.
    kb_dirs: tuple[Path, ...] = field(default_factory=lambda: (
        _env_path("ALMANAC_KB_DIR", ROOT / "kb"),
        *((_env_path("ALMANAC_PRIVATE_KB_DIR", ROOT / "kb_private"),)
          if os.environ.get("ALMANAC_USE_PRIVATE_KB", "1") != "0" else ()),
    ))
    index_dir: Path = field(default_factory=lambda: _env_path("ALMANAC_INDEX_DIR", ROOT / ".index"))
    prices_path: Path = field(default_factory=lambda: _env_path(
        "ALMANAC_PRICES", ROOT / "data" / "sample_prices.csv"))

    # Retrieval
    embed_model: str = os.environ.get("ALMANAC_EMBED_MODEL", "BAAI/bge-small-en-v1.5")
    chunk_words: int = int(os.environ.get("ALMANAC_CHUNK_WORDS", "300"))
    overlap_words: int = int(os.environ.get("ALMANAC_OVERLAP_WORDS", "50"))
    top_k: int = int(os.environ.get("ALMANAC_TOP_K", "3"))

    # Generation (Claude). The API key is read from ANTHROPIC_API_KEY.
    llm_model: str = os.environ.get("ALMANAC_LLM_MODEL", "claude-opus-5-5")
    rag_effort: str = os.environ.get("ALMANAC_RAG_EFFORT", "low")
    agent_effort: str = os.environ.get("ALMANAC_AGENT_EFFORT", "medium")
    agent_max_steps: int = int(os.environ.get("ALMANAC_AGENT_MAX_STEPS", "5"))


def get_settings() -> Settings:
    return Settings()
