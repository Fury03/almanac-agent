"""Fetch the Wikipedia part of the knowledge base and save it as Markdown.

Each article is fetched from the Wikimedia REST API (Parsoid HTML), turned
into plain Markdown (headings, paragraphs, lists, LaTeX for formulas) and
trimmed to the lead plus the first sections, up to MAX_WORDS. Reference
lists, "See also", tables and images are dropped.

The output files carry a small header with the source URL, the revision id
and the licence (CC BY-SA 4.0), which is what attribution requires. The
trimming and reformatting are the "changes made" that the licence asks us
to indicate; SOURCES.md says so.

Usage:
    pip install beautifulsoup4 requests
    python scripts/build_kb.py            # fetch all articles
    python scripts/build_kb.py --only Beta_(finance)
"""

from __future__ import annotations

import argparse
import json
import re
import time
from datetime import date
from pathlib import Path
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

KB_DIR = Path(__file__).resolve().parent.parent / "kb"
MAX_WORDS = 1200
USER_AGENT = "almanac-kb-builder/0.1 (educational, non-commercial)"

# (file slug, Wikipedia title)
ARTICLES = [
    ("volatility", "Volatility_(finance)"),
    ("sharpe-ratio", "Sharpe_ratio"),
    ("drawdown", "Drawdown_(economics)"),
    ("capm", "Capital_asset_pricing_model"),
    ("diversification", "Diversification_(finance)"),
    ("beta", "Beta_(finance)"),
    ("value-at-risk", "Value_at_risk"),
    ("efficient-frontier", "Efficient_frontier"),
]

SKIP_SECTIONS = {
    "see also", "references", "notes", "further reading", "external links",
    "bibliography", "sources", "literature", "footnotes", "citations",
}


def fetch_html(title: str) -> tuple[str, str]:
    """Return (html, revision id). Retries politely on HTTP 429."""
    url = f"https://en.wikipedia.org/api/rest_v1/page/html/{quote(title)}"
    for attempt in range(6):
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
        if resp.status_code == 429:
            time.sleep(5 * (attempt + 1))
            continue
        resp.raise_for_status()
        # The ETag looks like W/"1234567890/uuid": the first part is the revision id.
        etag = resp.headers.get("ETag", "")
        match = re.search(r'"(\d+)/', etag)
        return resp.text, (match.group(1) if match else "unknown")
    raise RuntimeError(f"Still rate limited after retries: {title}")


def _math_text(node: Tag) -> str:
    try:
        tex = json.loads(node.get("data-mw", "{}"))["body"]["extsrc"].strip()
    except (KeyError, ValueError):
        tex = node.get_text(" ", strip=True)
    if "mwe-math-element-block" in (node.get("class") or []):
        return f" $${tex}$$ "  # display formula: keep it apart from the prose
    return f"${tex}$"


def _inline_text(node: Tag) -> str:
    """Flatten a paragraph or list item to text, keeping formulas as LaTeX."""
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, NavigableString):
            parts.append(str(child))
        elif isinstance(child, Tag):
            classes = child.get("class") or []
            if child.name == "math" or "mwe-math-element" in classes:
                parts.append(_math_text(child))
            elif child.name in {"sup", "style", "link"} or "mw-ref" in classes:
                continue  # footnote markers like [1]
            else:
                parts.append(_inline_text(child))
    text = "".join(parts)
    return re.sub(r"\s+", " ", text).strip()


def html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for junk in soup.select(
        "table, figure, .infobox, .navbox, .reflist, .mw-references-wrap, "
        ".hatnote, .shortdescription, .noprint, .thumb, style, script, "
        "ol.references, .mw-empty-elt"
    ):
        junk.decompose()

    blocks: list[str] = []
    words = 0
    skipping = False
    body = soup.body or soup
    for el in body.find_all(["h2", "h3", "h4", "p", "ul", "ol", "dl"]):
        if words >= MAX_WORDS:
            break
        if el.name in {"h2", "h3", "h4"}:
            heading = el.get_text(" ", strip=True)
            skipping = heading.lower() in SKIP_SECTIONS
            if not skipping:
                blocks.append("#" * int(el.name[1]) + " " + heading)
            continue
        if skipping or el.find_parent(["ul", "ol", "dl", "table"]):
            continue
        if el.name == "p":
            text = _inline_text(el)
            if text:
                blocks.append(text)
                words += len(text.split())
        elif el.name in {"ul", "ol"}:
            items = [_inline_text(li) for li in el.find_all("li", recursive=False)]
            items = [i for i in items if i]
            if items:
                blocks.append("\n".join(f"- {i}" for i in items))
                words += sum(len(i.split()) for i in items)
        elif el.name == "dl":
            text = _inline_text(el)
            if text:
                blocks.append(text)
                words += len(text.split())

    # Drop headings that ended up with no content under them.
    cleaned: list[str] = []
    for i, block in enumerate(blocks):
        is_heading = block.startswith("#")
        next_is_heading = i + 1 >= len(blocks) or blocks[i + 1].startswith("#")
        if is_heading and next_is_heading:
            continue
        cleaned.append(block)
    return "\n\n".join(cleaned)


def build_article(slug: str, title: str) -> Path:
    html, revision = fetch_html(title)
    body = html_to_markdown(html)
    pretty_title = title.replace("_", " ")
    url = f"https://en.wikipedia.org/wiki/{title}"
    header = (
        "---\n"
        f"title: {pretty_title}\n"
        f"source: {url}\n"
        f"revision: https://en.wikipedia.org/w/index.php?oldid={revision}\n"
        "author: Wikipedia contributors\n"
        "license: CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)\n"
        f"retrieved: {date.today().isoformat()}\n"
        "changes: converted to Markdown; trimmed to the lead and first sections; "
        "tables, images and references removed\n"
        "---\n\n"
    )
    path = KB_DIR / f"wikipedia-{slug}.md"
    path.write_text(header + f"# {pretty_title}\n\n" + body + "\n", encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", help="fetch a single Wikipedia title")
    args = parser.parse_args()

    KB_DIR.mkdir(exist_ok=True)
    for slug, title in ARTICLES:
        if args.only and title != args.only:
            continue
        path = build_article(slug, title)
        n_words = len(path.read_text(encoding="utf-8").split())
        print(f"{path.name}: {n_words} words")
        time.sleep(3)  # be polite to the API


if __name__ == "__main__":
    main()
