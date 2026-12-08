"""Evaluate retrieval (hit rate at k) and answers on evals/questions.json.

Retrieval: a question is a hit if one of the top-k chunks comes from the
expected document and contains every `must_contain` phrase, i.e. the chunk
that actually holds the answer was retrieved, not just a related one.

Answers: an answerable question is correct if the answer is not "I don't
know" and contains a keyword from every `answer_keywords` group; an
unanswerable question (expected_doc null) is correct if the answer is
"I don't know". Keyword grading is a cheap first pass: read the answers in
the report and override a grade by hand if it is wrong.

Usage:
    python evals/run_eval.py --retrieval-only     # no API key needed
    python evals/run_eval.py                      # needs ANTHROPIC_API_KEY
    python evals/run_eval.py --with-private       # also index kb_private/
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from almanac.config import ROOT, get_settings  # noqa: E402
from almanac.index import load_or_build_index  # noqa: E402
from almanac.rag import answer_question, is_idk  # noqa: E402


def _norm(s: str) -> str:
    return " ".join(s.lower().split())


def retrieval_hit(q: dict, hits) -> bool | None:
    if q["expected_doc"] is None:
        return None
    return any(
        h.chunk.doc_id == q["expected_doc"]
        and all(_norm(p) in _norm(h.chunk.text) for p in q["must_contain"])
        for h in hits
    )


def answer_correct(q: dict, answer: str) -> bool:
    if q["expected_doc"] is None:
        return is_idk(answer)
    if is_idk(answer):
        return False
    text = _norm(answer)
    return all(any(_norm(k) in text for k in group) for group in q["answer_keywords"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--retrieval-only", action="store_true")
    parser.add_argument("--with-private", action="store_true")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--out", type=Path, default=HERE / "results.md")
    args = parser.parse_args()

    settings = get_settings()
    if not args.with_private:
        # The committed eval uses only the public knowledge base, so anyone can reproduce it.
        settings = replace(settings, kb_dirs=(ROOT / "kb",), index_dir=ROOT / ".index-public")
    retriever = load_or_build_index(settings)
    questions = json.loads((HERE / "questions.json").read_text())

    llm = None
    if not args.retrieval_only:
        from almanac.llm import ClaudeLLM

        llm = ClaudeLLM(settings.llm_model, effort=settings.rag_effort)

    rows = []
    for q in questions:
        if llm:
            result = answer_question(q["question"], retriever, llm, args.k)
            hits, answer = result.hits, result.answer
        else:
            hits, answer = retriever.retrieve(q["question"], args.k), None
        row = {
            "id": q["id"],
            "question": q["question"],
            "answerable": q["expected_doc"] is not None,
            "expected_doc": q["expected_doc"],
            "retrieved": [f"{h.chunk.chunk_id} ({h.score:.3f})" for h in hits],
            "hit": retrieval_hit(q, hits),
            "answer": answer,
            "correct": answer_correct(q, answer) if answer is not None else None,
        }
        rows.append(row)
        print(f"{q['id']}: hit={row['hit']} correct={row['correct']}  {q['question']}")

    answerable = [r for r in rows if r["answerable"]]
    hit_rate = sum(r["hit"] for r in answerable) / len(answerable)
    summary = {
        "date": date.today().isoformat(),
        "kb": "public + private" if args.with_private else "public (kb/)",
        "chunks": len(retriever.index),
        "embed_model": settings.embed_model,
        "llm_model": settings.llm_model if llm else None,
        "k": args.k,
        "hit_rate_at_k": hit_rate,
        "answer_accuracy": (sum(r["correct"] for r in rows) / len(rows)) if llm else None,
    }
    print(json.dumps(summary, indent=2))

    out_json = args.out.with_suffix(".json")
    out_json.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False))
    lines = [
        f"# Evaluation results ({summary['date']})", "",
        f"- Knowledge base: {summary['kb']}, {summary['chunks']} chunks",
        f"- Embedding model: `{summary['embed_model']}`",
        f"- Generation model: `{summary['llm_model'] or 'not run (--retrieval-only)'}`",
        f"- **Hit rate @ {args.k}: {sum(r['hit'] for r in answerable)}/{len(answerable)} "
        f"= {hit_rate:.0%}** (answerable questions only)",
    ]
    if llm:
        n_ok = sum(r["correct"] for r in rows)
        lines.append(f"- **Answers correct: {n_ok}/{len(rows)} = {n_ok / len(rows):.0%}** "
                     "(keyword-graded; check the answers below)")
    lines += ["", f"| id | question | hit@{args.k} | correct | top {args.k} retrieved |", "|---|---|---|---|---|"]
    for r in rows:
        hit = "n/a (no answer in KB)" if r["hit"] is None else ("yes" if r["hit"] else "**no**")
        ok = "-" if r["correct"] is None else ("yes" if r["correct"] else "**no**")
        lines.append(f"| {r['id']} | {r['question']} | {hit} | {ok} | {'<br>'.join(r['retrieved'])} |")
    if llm:
        lines += ["", "## Answers", ""]
        for r in rows:
            lines += [f"**{r['id']}. {r['question']}**", "", r["answer"], ""]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out} and {out_json}")


if __name__ == "__main__":
    main()
