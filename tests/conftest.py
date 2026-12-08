import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from almanac.index import Retriever, VectorIndex  # noqa: E402
from almanac.kb import Chunk  # noqa: E402


class HashEmbedder:
    """Deterministic bag-of-words embedder: no model download in unit tests."""

    name = "hash"
    dim = 256

    def _vec(self, text: str) -> np.ndarray:
        v = np.zeros(self.dim, dtype=np.float32)
        for word in text.lower().split():
            v[hash(word.strip(".,?!:;()")) % self.dim] += 1.0
        n = np.linalg.norm(v)
        return v / n if n else v

    def embed_documents(self, texts):
        return np.stack([self._vec(t) for t in texts])

    def embed_query(self, text):
        return self._vec(text)


def make_chunk(doc_id: str, text: str, n: int = 0) -> Chunk:
    return Chunk(chunk_id=f"{doc_id}#{n}", doc_id=doc_id, title=doc_id, source="test",
                 text=text, start_word=0)


@pytest.fixture
def retriever() -> Retriever:
    chunks = [
        make_chunk("sharpe", "the sharpe ratio is excess return divided by volatility"),
        make_chunk("beta", "beta measures systematic market risk of a stock"),
        make_chunk("drawdown", "maximum drawdown is the largest peak to trough loss"),
        make_chunk("var", "value at risk estimates a loss at a given probability"),
    ]
    embedder = HashEmbedder()
    return Retriever(VectorIndex.build(chunks, embedder), embedder)


class FakeLLM:
    """Returns canned answers and records what it was sent."""

    def __init__(self, answer: str = "It is excess return over volatility [1]."):
        self.answer = answer
        self.calls = []

    def complete(self, system: str, user: str) -> str:
        self.calls.append((system, user))
        return self.answer
