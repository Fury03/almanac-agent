"""Embeddings, a NumPy vector index and the retriever.

The index is just two things on disk:
  embeddings.npy  float32 matrix, one L2-normalised row per chunk
  chunks.json     the chunk texts and metadata, in the same order
Because the rows are unit vectors, cosine similarity is a dot product, and
retrieval is one matrix-vector product followed by a partial sort.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np

from .config import Settings
from .kb import Chunk, chunk_documents, load_documents

# BGE models were trained with this instruction in front of queries (not passages).
QUERY_PREFIXES = {
    "BAAI/bge-small-en-v1.5": "Represent this sentence for searching relevant passages: ",
    "BAAI/bge-base-en-v1.5": "Represent this sentence for searching relevant passages: ",
}


class Embedder(Protocol):
    name: str

    def embed_documents(self, texts: list[str]) -> np.ndarray: ...
    def embed_query(self, text: str) -> np.ndarray: ...


class SentenceTransformerEmbedder:
    """Wraps a sentence-transformers model; returns L2-normalised float32 vectors."""

    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer  # slow import, keep lazy

        self.name = model_name
        self.model = SentenceTransformer(model_name)
        self.query_prefix = QUERY_PREFIXES.get(model_name, "")

    @property
    def max_tokens(self) -> int:
        return int(self.model.max_seq_length)

    def count_tokens(self, text: str) -> int:
        return len(self.model.tokenizer(text, add_special_tokens=True, verbose=False)["input_ids"])

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        vecs = self.model.encode(texts, batch_size=32, normalize_embeddings=True,
                                 show_progress_bar=len(texts) > 200)
        return np.asarray(vecs, dtype=np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        vec = self.model.encode([self.query_prefix + text], normalize_embeddings=True)
        return np.asarray(vec[0], dtype=np.float32)


def chunk_embedding_text(chunk: Chunk) -> str:
    """What we actually embed: the title gives short chunks their topic."""
    return f"{chunk.title}\n{chunk.text}"


@dataclass
class SearchHit:
    chunk: Chunk
    score: float  # cosine similarity in [-1, 1]

    def to_dict(self) -> dict:
        return {**self.chunk.to_dict(), "score": round(self.score, 4)}


class VectorIndex:
    def __init__(self, embeddings: np.ndarray, chunks: list[Chunk], meta: dict | None = None):
        if len(embeddings) != len(chunks):
            raise ValueError("one embedding per chunk")
        self.embeddings = embeddings.astype(np.float32)
        self.chunks = chunks
        self.meta = meta or {}

    def __len__(self) -> int:
        return len(self.chunks)

    @classmethod
    def build(cls, chunks: list[Chunk], embedder: Embedder, meta: dict | None = None) -> "VectorIndex":
        embeddings = embedder.embed_documents([chunk_embedding_text(c) for c in chunks])
        return cls(embeddings, chunks, meta)

    def search(self, query_vec: np.ndarray, k: int = 3) -> list[SearchHit]:
        if not self.chunks:
            return []
        q = query_vec / (np.linalg.norm(query_vec) or 1.0)
        scores = self.embeddings @ q              # cosine similarity for every chunk
        k = min(k, len(scores))
        top = np.argpartition(-scores, k - 1)[:k]  # the k best, unordered: O(n)
        top = top[np.argsort(-scores[top])]       # order just those k
        return [SearchHit(self.chunks[i], float(scores[i])) for i in top]

    def save(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "embeddings.npy", self.embeddings)
        (folder / "chunks.json").write_text(
            json.dumps([c.to_dict() for c in self.chunks], ensure_ascii=False), encoding="utf-8")
        (folder / "meta.json").write_text(json.dumps(self.meta, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, folder: Path) -> "VectorIndex":
        embeddings = np.load(folder / "embeddings.npy")
        chunks = [Chunk(**c) for c in json.loads((folder / "chunks.json").read_text(encoding="utf-8"))]
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        return cls(embeddings, chunks, meta)


def kb_fingerprint(settings: Settings) -> str:
    """Hash of the KB files and the settings that shape the index.
    If any of them change, the saved index is stale and gets rebuilt."""
    h = hashlib.sha256()
    h.update(f"v2|{settings.embed_model}|{settings.chunk_words}|{settings.overlap_words}".encode())
    for folder in settings.kb_dirs:
        if folder.is_dir():
            for path in sorted(folder.iterdir()):
                if path.is_file():
                    h.update(path.name.encode())
                    h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


class Retriever:
    def __init__(self, index: VectorIndex, embedder: Embedder):
        self.index = index
        self.embedder = embedder

    def retrieve(self, question: str, k: int = 3) -> list[SearchHit]:
        return self.index.search(self.embedder.embed_query(question), k)


def load_or_build_index(settings: Settings, embedder: Embedder | None = None,
                        verbose: bool = True) -> Retriever:
    embedder = embedder or SentenceTransformerEmbedder(settings.embed_model)
    fingerprint = kb_fingerprint(settings)
    meta_path = settings.index_dir / "meta.json"
    if meta_path.exists() and json.loads(meta_path.read_text()).get("fingerprint") == fingerprint:
        index = VectorIndex.load(settings.index_dir)
        if verbose:
            print(f"[index] loaded {len(index)} chunks from {settings.index_dir}")
        return Retriever(index, embedder)

    docs = load_documents(settings.kb_dirs)
    # Cap chunks at the model's input window so nothing is silently truncated.
    max_tokens = getattr(embedder, "max_tokens", None)
    count_tokens = getattr(embedder, "count_tokens", None)
    chunks = chunk_documents(docs, settings.chunk_words, settings.overlap_words,
                             max_tokens, count_tokens)
    if verbose:
        print(f"[index] embedding {len(chunks)} chunks from {len(docs)} documents "
              f"with {settings.embed_model} ...")
    meta = {
        "fingerprint": fingerprint,
        "embed_model": settings.embed_model,
        "chunk_words": settings.chunk_words,
        "overlap_words": settings.overlap_words,
        "documents": [d.doc_id for d in docs],
    }
    index = VectorIndex.build(chunks, embedder, meta)
    index.save(settings.index_dir)
    return Retriever(index, embedder)
