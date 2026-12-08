"""Retrieve-then-generate: answer a question only from the top-k chunks."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .index import Retriever, SearchHit
from .llm import LLM

IDK = "I don't know"

SYSTEM_PROMPT = f"""You answer questions about finance using only the numbered context passages you are given.

Rules:
- Use only facts stated in the context. Do not use outside knowledge, even if you are sure of the answer.
- If the context does not contain the answer, reply with exactly: {IDK}.
- If the context answers only part of the question, answer that part and say what is missing.
- Cite the passages you used with their numbers in square brackets, e.g. [1] or [2][3].
- Be concise: a few sentences, plus a formula if the context gives one."""


def format_context(hits: list[SearchHit]) -> str:
    return "\n\n".join(
        f"[{i}] {hit.chunk.title}\n{hit.chunk.text}" for i, hit in enumerate(hits, start=1)
    )


def build_user_prompt(question: str, hits: list[SearchHit]) -> str:
    return f"<context>\n{format_context(hits)}\n</context>\n\nQuestion: {question}"


def cited_numbers(answer: str) -> set[int]:
    return {int(n) for n in re.findall(r"\[(\d+)\]", answer)}


def is_idk(answer: str) -> bool:
    return answer.strip().lower().rstrip(".").startswith(IDK.lower())


@dataclass
class RagAnswer:
    question: str
    answer: str
    hits: list[SearchHit] = field(default_factory=list)

    @property
    def sources(self) -> list[dict]:
        cited = cited_numbers(self.answer)
        return [
            {
                "rank": i,
                "doc_id": h.chunk.doc_id,
                "chunk_id": h.chunk.chunk_id,
                "title": h.chunk.title,
                "source": h.chunk.source,
                "score": round(h.score, 4),
                "cited": i in cited,
                "private": h.chunk.private,
                "text": h.chunk.text,
            }
            for i, h in enumerate(self.hits, start=1)
        ]


def answer_question(question: str, retriever: Retriever, llm: LLM, k: int = 3) -> RagAnswer:
    hits = retriever.retrieve(question, k)
    answer = llm.complete(SYSTEM_PROMPT, build_user_prompt(question, hits))
    return RagAnswer(question, answer, hits)
