import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from arabic_text import normalize_arabic, text_quality
from config import IMAGE_EXTENSIONS, MIN_TEXT_CHARS, OUTPUT_DIR
from ocr import ocr_image, ocr_pdf
from pdf_reader import read_text_layer


def extract_pdf(path: str, force_ocr: bool = False) -> List[Dict[str, Any]]:
    text_pages = [] if force_ocr else read_text_layer(path)
    needs_ocr = force_ocr or any(len(page.strip()) < MIN_TEXT_CHARS for page in text_pages)
    ocr_pages = ocr_pdf(path) if needs_ocr else []

    pages = []
    total = max(len(text_pages), len(ocr_pages))

    for index in range(total):
        text = text_pages[index] if index < len(text_pages) else ""
        method = "text_layer"

        if force_ocr or len(text.strip()) < MIN_TEXT_CHARS:
            text = ocr_pages[index] if index < len(ocr_pages) else ""
            method = "ocr"

        pages.append({"page": index + 1, "method": method, "text": text})

    return pages


def extract(path: str, force_ocr: bool = False, strip_diacritics: bool = False) -> Dict[str, Any]:
    suffix = Path(path).suffix.lower()

    if suffix == ".pdf":
        pages = extract_pdf(path, force_ocr)
    elif suffix in IMAGE_EXTENSIONS:
        pages = [{"page": 1, "method": "ocr", "text": ocr_image(path)}]
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    for page in pages:
        page["text"] = normalize_arabic(page["text"], strip_diacritics)
        page["quality"] = text_quality(page["text"])

    return {
        "file":  str(path),
        "pages": pages,
        "text":  "\n\n".join(page["text"] for page in pages),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--force-ocr", action="store_true")
    ap.add_argument("--strip-diacritics", action="store_true")
    ap.add_argument("--output", "-o", default=str(OUTPUT_DIR))
    args = ap.parse_args()

    print("=" * 60)
    print("  Arabic PDF & Image Text Extraction")
    print("=" * 60)
    print(f"File    : {args.file}")
    print(f"Started : {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)

    result = extract(args.file, args.force_ocr, args.strip_diacritics)

    for page in result["pages"]:
        quality = page["quality"]
        print(f"Page {page['page']:<3} {page['method']:<11} words {quality['words']:<5} "
              f"arabic {quality['arabic_ratio']:.0%}  broken ligatures {quality['broken_ligatures']}")

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = Path(args.file).stem

    (output_dir / f"{stem}.txt").write_text(result["text"], encoding="utf-8")
    (output_dir / f"{stem}.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("=" * 60)
    print(f"Saved : {output_dir / (stem + '.txt')}")


if __name__ == "__main__":
    main()
