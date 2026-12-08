# Almanac

A RAG service and a tool-calling agent for finance. It answers questions from a curated finance knowledge base (Wikipedia articles plus my own study notes) and analyses price data (returns, volatility, drawdown).

Built with FastAPI, Pydantic, sentence-transformers, NumPy and the Claude API. Evals are included.

> **Personal, non-commercial practice project.** Besides the openly licensed documents in `kb/`, I use my own course and study material (ActEd CT2/CT4 packs, university lecture notes, WorldQuant University modules, handwritten notes) for local practice. That material is copyrighted. It is listed in [SOURCES.md](SOURCES.md) but **not included in this repository**. See [Private study material](#private-study-material).

```
question ──► embed (bge-small) ──► cosine top-3 over NumPy matrix ──► Claude, "answer only from context" ──► answer + sources
                                         ▲
kb/*.md ──► 300-word chunks, 50 overlap ─┘

task ──► Claude + 4 tool schemas ──► tool_use? ──► validate args (Pydantic) ──► run tool ──► tool_result ──┐
              ▲                                                                                           │
              └──────────────────────────── repeat, at most 5 model calls ◄───────────────────────────────┘
```

## Quick start

```bash
pip install -r requirements-dev.txt
```

```bash
export ANTHROPIC_API_KEY=...     # read from the environment, never stored in the repo
```

```bash
uvicorn almanac.api:app --reload
```

The first start downloads the embedding model (about 130 MB) and builds the index in `.index/`. After that, the index is reloaded and only rebuilt when a file in the knowledge base changes.

```bash
curl -s -X POST localhost:8000/ask -H 'content-type: application/json' \
  -d '{"question": "What does the Sharpe ratio measure?"}'
```

```json
{
  "answer": "It measures an investment's excess return over the risk-free rate per unit of risk (standard deviation) [1].",
  "sources": [
    {"rank": 1, "doc_id": "wikipedia-sharpe-ratio", "chunk_id": "wikipedia-sharpe-ratio#0",
     "title": "Sharpe ratio", "source": "https://en.wikipedia.org/wiki/Sharpe_ratio",
     "score": 0.83, "cited": true, "private": false, "text": "..."}
  ]
}
```

(The response above shows the shape only; run it to see real output.) Interactive docs are at http://localhost:8000/docs.

The agent works from the command line or through `POST /agent`:

```bash
python -m almanac.agent "What is the annualised volatility of SYN_HIGH, and how far is it from 35%?"
```

```bash
python -m almanac.agent --tasks evals/agent_tasks.json --out evals/agent_results.md
```

Tests run with no API key and no model download:

```bash
pytest -q
```

## Project layout

| Path | What it does |
|---|---|
| `almanac/kb.py` | Load `.md`/`.txt`/`.pdf` documents, split them into overlapping chunks |
| `almanac/index.py` | sentence-transformers embedder, NumPy vector index (save/load), retriever |
| `almanac/rag.py` | Prompt that answers only from the context or says "I don't know" |
| `almanac/llm.py` | Claude API wrapper (key from `ANTHROPIC_API_KEY`) |
| `almanac/tools.py` | Tool JSON schemas, Pydantic argument checks, tool execution |
| `almanac/agent.py` | The agent loop with a step limit, printing every step |
| `almanac/prices.py` | Returns, volatility, Sharpe ratio, maximum drawdown |
| `almanac/calculator.py` | Safe arithmetic evaluator (parses the syntax tree, never `eval`) |
| `almanac/api.py` | FastAPI app: `POST /ask`, `POST /agent`, `GET /health` |
| `kb/` | Public knowledge base: 8 Wikipedia extracts and 3 own notes |
| `data/sample_prices.csv` | Synthetic GBM prices with known volatility |
| `scripts/` | `build_kb.py` (fetch Wikipedia), `build_index.py`, `generate_prices.py`, `fetch_prices.py` (Stooq), `ocr_pdf.py` |
| `evals/` | Question set and eval script, agent tasks, recorded results |

## Evaluation

`evals/questions.json` has 10 questions with known answers. Eight are answerable from `kb/` and two have no answer there (a historical share price and the current Bank of England base rate). For each answerable question it records the document that holds the answer and a phrase from it. A retrieval **hit** means one of the top 3 chunks is from that document and contains that phrase, so it is the chunk that holds the answer, not just a related one.

```bash
python evals/run_eval.py --retrieval-only      # hit rate only, no API key needed
```

```bash
python evals/run_eval.py                       # also generates and grades answers
```

Recorded results are in [evals/results.md](evals/results.md):

| Metric | Result |
|---|---|
| Hit rate @ 3 (8 answerable questions, public KB, 43 chunks) | **8 / 8** |
| Hit rate @ 3 with the private material also indexed (2,232 chunks) | **8 / 8** (q08 only just: rank 3, score 0.728 vs 0.735) |
| Answers correct (10 questions, including the 2 "I don't know" cases) | not yet recorded: run `python evals/run_eval.py` with an API key |

Answers are graded automatically: an answer is correct if it contains the expected keywords, and an unanswerable question is correct only if the answer is "I don't know". Read the answers in the report and correct any grade that is wrong. The committed eval uses only the public knowledge base, so anyone who clones the repo can reproduce it. `--with-private` repeats it with your private material indexed, which shows whether a much larger and noisier index pushes the right chunk out of the top 3. With the private material indexed, the two unanswerable questions retrieve ActEd CT2 chunks; for q10, 2007-era passages about the Bank of England. That is a trap worth watching in the answer eval: the model must not report an outdated rate as the current one.

## Design decisions

### Why 300-word chunks with 50 words of overlap

- **The chunk is the unit of retrieval.** A chunk should hold one idea: a definition plus its formula, or one worked example. At about 300 words (a few paragraphs), a chunk usually holds one whole idea and little else. With much smaller chunks, a definition gets split from its formula. With much larger chunks, one embedding averages several topics and matches nothing well.
- **It has to fit the embedding model.** `bge-small-en-v1.5` reads at most 512 tokens and silently truncates the rest. English prose is about 1.3 tokens per word, so 300 words is about 400 tokens. But formulas written in LaTeX are token-heavy: on this knowledge base, 10 of the first 43 chunks were 600 to 800 tokens. So the chunker aims for 300 words but shrinks any window that would not fit. `scripts/build_index.py` prints the token statistics: median 404, maximum 511, none over the limit.
- **Three chunks have to fit the prompt.** Three chunks of 300 words is about 1,200 tokens of context: cheap, and short enough that the model reads all of it.
- **Overlap.** Each chunk starts 50 words before the previous one ended, so a sentence cut at a boundary appears whole in one of the two neighbouring chunks. It costs about 20% more chunks.
- I prepend the document title to each chunk before embedding it, so a chunk from the middle of an article still says what it is about.

### When I'd switch from a NumPy array to a vector database

The index is a float32 matrix with one unit-length row per chunk. Cosine similarity is then a single matrix-vector product, and `argpartition` picks the top 3. With 43 chunks (66 KB) a query takes about 0.02 ms, and with a few thousand chunks from the private material, a few milliseconds. Brute force stays workable up to roughly a million chunks: 1M × 384 × 4 bytes ≈ 1.5 GB, at about 100 ms per query on this machine's CPU.

I'd move to a vector database (or an ANN library such as FAISS or HNSW) when:
- the corpus reaches millions of chunks, so the matrix no longer fits comfortably in memory or brute-force latency is too high. Approximate nearest-neighbour indexes trade a little recall for sub-linear search.
- documents change often. Here, any change means re-embedding and rewriting the whole file, whereas a database supports upserts and deletes.
- I need filtering on metadata at query time (by source, date, licence, user), hybrid keyword-plus-vector search, or access control.
- several processes or services must share one index, with persistence, replication and backups.

### The agent: tool schemas, the loop, the stop condition

**Tools.** `search_docs` (the RAG retriever), `calculator`, `get_current_date`, and `price_stats` (for the price data). Each tool has a JSON schema with a description that says when to use it, typed properties, `required` and `additionalProperties: false`. Tools are sent with `strict: true`, so the API constrains the model's arguments to the schema.

**The loop** (`almanac/agent.py`):
1. Send the conversation and the tool schemas to the model.
2. If `stop_reason` is `tool_use`, append the assistant turn unchanged, validate and run every requested tool, and append all the results in one user message. Then repeat.
3. If `stop_reason` is `end_turn`, the text is the final answer: stop.
4. On anything else (`refusal`, `max_tokens`) stop and report it instead of looping.
5. After 5 model calls without a final answer, stop and say so.

Every step prints the stop reason, the tool calls with their arguments, and a preview of each result, so you can see the model's tool choices.

**Why the step limit matters.** Each step is a paid API call that adds latency, and the whole conversation is re-sent each time, so cost grows faster than linearly. A model can get stuck: retrying a failing call, or searching again and again for something the knowledge base doesn't have. The limit bounds the worst-case cost and time and guarantees the request ends. Five steps is enough for these tasks: the most complex one needs a search, a calculation and an answer.

**Why the argument checks matter.** The tool arguments are text written by a model, and that model also reads retrieved documents that could contain injected instructions. So they get the same treatment as user input. Pydantic models (`extra="forbid"`, ranges, patterns, real calendar dates) validate every call before it runs. This catches what a schema can't express (`2024-02-30`, an unknown ticker, `__import__('os')` in the calculator) and keeps working if the schema and the code drift apart. A failed check doesn't crash the loop. It goes back to the model as a `tool_result` with `is_error: true` and a message saying what was wrong, so the model can fix its call on the next step. The calculator never calls `eval`: it walks the parsed syntax tree and allows only numbers, arithmetic operators and a short list of math functions.

### Generation

`POST /ask` sends the question and the top 3 chunks to Claude (`claude-opus-5-5`, effort `low`). The system prompt says to use only the numbered context passages, cite them as [1], [2], [3], and reply exactly "I don't know" if the context doesn't contain the answer. The response returns all three retrieved chunks with their similarity scores and a `cited` flag. The request opts in to the API's server-side refusal fallback (a beta), so a request the model declines is retried on a fallback model. The API key comes only from `ANTHROPIC_API_KEY`. Without it, `/ask` returns 503 with a clear message instead of crashing at start-up.

## Price data

`data/sample_prices.csv` is generated by `scripts/generate_prices.py` with geometric Brownian motion, seed 42, business days in 2023–2024:

| Ticker | Drift μ | True volatility σ | Estimated from the data |
|---|---|---|---|
| SYN_LOW | 7% | 15% | 14.55% |
| SYN_HIGH | 12% | 35% | 34.90% |

Because the true σ is known, the data tests the price tool: `tests/test_tools.py` checks the estimates are within 2 points of the truth. (The standard error is about σ/√(2n): 0.5 points for SYN_LOW and 1.1 points for SYN_HIGH.)

For real prices, `python scripts/fetch_prices.py aapl.us spy.us` downloads daily closes from Stooq into `data/downloaded/`, which is git-ignored: data providers usually restrict redistribution. Then set `ALMANAC_PRICES=data/downloaded/prices.csv`.

## Knowledge base

- **Wikipedia (CC BY-SA 4.0):** volatility, Sharpe ratio, drawdown, CAPM, diversification, beta, value at risk, efficient frontier. Fetched and trimmed by `scripts/build_kb.py`, which records the revision used.
- **Own notes (CC BY 4.0):** returns vs log returns, what drawdown tells you, annualising volatility and the GBM sample data.

Every document, link and licence is listed in [SOURCES.md](SOURCES.md). OpenStax *Principles of Finance* was considered, but it is CC BY-NC-SA and its terms forbid feeding it to LLMs, so it is linked as further reading instead. Investopedia is linked, not copied.

## Private study material

For my own non-commercial practice I also index study material I have access to: ActEd CT2 (2007) and CT4 (2009) combined materials packs, CT2 study notes (chapters 4, 5, 15), ACS 410 Actuarial Statistics and Mortality lecture notes (Dr. L. A. Ajijola), WorldQuant University Financial Markets modules 1 and 2, a Lecture 16 handout on arbitrage and forward contracts, and handwritten notes on duration, convexity and immunisation. All rights remain with their authors and publishers. **None of these files are in this repository**, and this project does not grant any right to use them.

To use your own material, put PDFs, Markdown or text files in `kb_private/` (git-ignored). The app indexes that folder automatically, and the API marks chunks from it with `"private": true`. Scanned PDFs have no text layer: run `python scripts/ocr_pdf.py scan.pdf kb_private/scan.txt` first (needs `tesseract`). OCR does not read handwriting well, so transcribe handwritten notes by hand. Set `ALMANAC_USE_PRIVATE_KB=0` to leave the folder out.

## Configuration

All settings are environment variables. See [.env.example](.env.example) for the list and defaults.

## Licence

The code is MIT-licensed. The documents in `kb/` keep their own licences (see [SOURCES.md](SOURCES.md)).
