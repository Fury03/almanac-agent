"""Load knowledge-base documents and split them into overlapping chunks.

Supported files: .md and .txt (with an optional `---` front-matter header
holding title, source and license) and .pdf (text layer via pypdf; run
scripts/ocr_pdf.py first for scanned PDFs).
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

SUPPORTED = {".md", ".txt", ".pdf"}


@dataclass(frozen=True)
class Document:
    doc_id: str      # file stem, e.g. "wikipedia-sharpe-ratio"
    title: str
    source: str      # URL or description of where the text came from
    license: str
    text: str
    private: bool = False


@dataclass(frozen=True)
class Chunk:
    chunk_id: str    # "<doc_id>#<n>"
    doc_id: str
    title: str
    source: str
    text: str
    start_word: int
    private: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


def parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    """Split a `---`-delimited header of `key: value` lines from the body."""
    match = re.match(r"^---\n(.*?)\n---\n", raw, flags=re.DOTALL)
    if not match:
        return {}, raw
    meta = {}
    for line in match.group(1).splitlines():
        key, sep, value = line.partition(":")
        if sep:
            meta[key.strip()] = value.strip()
    return meta, raw[match.end():]


def _read_pdf(path: Path) -> str:
    from pypdf import PdfReader  # imported lazily: only needed for PDFs

    reader = PdfReader(str(path))
    return "\n\n".join(page.extract_text() or "" for page in reader.pages)


def load_document(path: Path, private: bool = False) -> Document | None:
    if path.suffix.lower() == ".pdf":
        meta, body = {}, _read_pdf(path)
    else:
        meta, body = parse_front_matter(path.read_text(encoding="utf-8"))
    if not body.split():
        return None  # e.g. a scanned PDF with no text layer
    return Document(
        doc_id=path.stem,
        title=meta.get("title", path.stem.replace("-", " ").replace("_", " ")),
        source=meta.get("source", path.name),
        license=meta.get("license", "unknown"),
        text=body.strip(),
        private=private,
    )


def load_documents(dirs: tuple[Path, ...] | list[Path]) -> list[Document]:
    """Load every supported file in the given folders (missing folders are skipped).

    Any folder whose name contains "private" is marked private: its chunks are
    used for retrieval, but the API flags them so you know not to republish them.
    """
    docs = []
    for folder in dirs:
        if not folder.is_dir():
            continue
        private = "private" in folder.name
        for path in sorted(folder.iterdir()):
            if path.suffix.lower() in SUPPORTED and not path.name.startswith("."):
                doc = load_document(path, private=private)
                if doc:
                    docs.append(doc)
    return docs


def chunk_words(words: list[str], size: int, overlap: int,
                fits: Callable[[list[str]], bool] | None = None) -> list[tuple[int, list[str]]]:
    """Sliding window over words. Returns (start index, words) pairs.

    Each window has up to `size` words and starts `overlap` words before the
    previous one ended, so a sentence cut at a boundary appears whole in one
    of the two neighbouring chunks.

    `fits` is an optional check on a window (we use "fits in the embedding
    model's token limit"). If a window fails it, it is shrunk by 10% at a time
    until it fits: text with many formulas has far more tokens per word.
    A short last window is merged into the previous one when it would be
    mostly overlap, so we don't create near-duplicate tail chunks.
    """
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("need size > 0 and 0 <= overlap < size")
    windows: list[tuple[int, list[str]]] = []
    start = 0
    while start < len(words):
        n = min(size, len(words) - start)
        while fits is not None and n > overlap + 10 and not fits(words[start:start + n]):
            n = int(n * 0.9)
        windows.append((start, words[start:start + n]))
        if start + n >= len(words):
            break
        start += n - overlap
    # Merge a tiny tail (less than half a window of new text) into the previous window,
    # unless the merged window would no longer fit.
    if len(windows) > 1 and len(windows[-1][1]) - overlap < (size - overlap) // 2:
        prev_start, _ = windows[-2]
        merged = words[prev_start:]
        if len(merged) <= size + size // 2 and (fits is None or fits(merged)):
            windows[-2] = (prev_start, merged)
            windows.pop()
    return windows


def chunk_document(doc: Document, size: int = 300, overlap: int = 50,
                   max_tokens: int | None = None,
                   count_tokens: Callable[[str], int] | None = None) -> list[Chunk]:
    """Split one document. With `count_tokens` and `max_tokens`, every chunk
    (title + text, which is what we embed) is guaranteed to fit the model."""
    fits = None
    if count_tokens is not None and max_tokens is not None:
        def fits(window: list[str]) -> bool:
            return count_tokens(f"{doc.title}\n{' '.join(window)}") <= max_tokens

    words = doc.text.split()
    return [
        Chunk(
            chunk_id=f"{doc.doc_id}#{i}",
            doc_id=doc.doc_id,
            title=doc.title,
            source=doc.source,
            text=" ".join(window),
            start_word=start,
            private=doc.private,
        )
        for i, (start, window) in enumerate(chunk_words(words, size, overlap, fits))
    ]


def chunk_documents(docs: list[Document], size: int = 300, overlap: int = 50,
                    max_tokens: int | None = None,
                    count_tokens: Callable[[str], int] | None = None) -> list[Chunk]:
    return [chunk for doc in docs
            for chunk in chunk_document(doc, size, overlap, max_tokens, count_tokens)]
