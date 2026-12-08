"""OCR a scanned PDF (no text layer) into a .txt file the knowledge base can load.

Needs the tesseract binary (apt install tesseract-ocr / brew install tesseract)
and pypdfium2 (pip install pypdfium2).

Usage:
    python scripts/ocr_pdf.py scan.pdf kb_private/scan.txt --title "Duration and convexity"
"""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

import pypdfium2 as pdfium


def ocr_pdf(pdf: Path, scale: float = 3.0) -> str:
    doc = pdfium.PdfDocument(str(pdf))
    pages = []
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(len(doc)):
            img = doc[i].render(scale=scale).to_pil()
            png = Path(tmp) / f"page{i}.png"
            img.save(png)
            out = subprocess.run(["tesseract", str(png), "-", "--psm", "3"],
                                 capture_output=True, text=True, check=True)
            pages.append(out.stdout.strip())
            print(f"  page {i + 1}/{len(doc)}")
    return "\n\n".join(pages)


def main() -> None:
    parser = argparse.ArgumentParser(description="OCR a scanned PDF to text.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--title", help="document title (default: file name)")
    args = parser.parse_args()

    text = ocr_pdf(args.pdf)
    title = args.title or args.pdf.stem.replace("_", " ")
    header = f"---\ntitle: {title}\nsource: {args.pdf.name} (OCR)\nlicense: private, not for redistribution\n---\n\n"
    args.out.write_text(header + text + "\n", encoding="utf-8")
    print(f"wrote {len(text.split())} words to {args.out}")


if __name__ == "__main__":
    main()
