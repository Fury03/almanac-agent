"""Build (or rebuild) the vector index and print chunk statistics.

Also checks the chunk-size choice: every chunk must fit in the embedding
model's input window, or its tail is silently cut off before embedding.

Usage:
    python scripts/build_index.py            # public + private knowledge base
    ALMANAC_USE_PRIVATE_KB=0 python scripts/build_index.py
"""

from __future__ import annotations

import shutil
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from almanac.config import get_settings  # noqa: E402
from almanac.index import SentenceTransformerEmbedder, chunk_embedding_text, load_or_build_index  # noqa: E402


def main() -> None:
    settings = get_settings()
    if "--force" in sys.argv and settings.index_dir.exists():
        shutil.rmtree(settings.index_dir)
    embedder = SentenceTransformerEmbedder(settings.embed_model)
    retriever = load_or_build_index(settings, embedder)
    chunks = retriever.index.chunks

    per_doc = Counter(c.doc_id for c in chunks)
    print(f"\n{len(chunks)} chunks from {len(per_doc)} documents "
          f"(chunk {settings.chunk_words} words, overlap {settings.overlap_words})")
    for doc_id, n in sorted(per_doc.items()):
        print(f"  {n:5d}  {doc_id}")

    sample = chunks if len(chunks) <= 400 else [chunks[i] for i in np.linspace(0, len(chunks) - 1, 400, dtype=int)]
    tokens = np.array([embedder.count_tokens(chunk_embedding_text(c)) for c in sample])
    over = int((tokens > embedder.max_tokens).sum())
    print(f"\ntokens per chunk (title + text, {len(sample)} sampled): "
          f"median {int(np.median(tokens))}, p95 {int(np.percentile(tokens, 95))}, max {tokens.max()}; "
          f"model limit {embedder.max_tokens}; {over} over the limit")
    size_mb = retriever.index.embeddings.nbytes / 1e6
    print(f"embedding matrix: {retriever.index.embeddings.shape}, {size_mb:.1f} MB")


if __name__ == "__main__":
    main()
