from typing import List

from pypdf import PdfReader


def read_text_layer(pdf_path: str) -> List[str]:
    reader = PdfReader(pdf_path)
    pages = []

    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception as exc:
            print(f"Text layer failed on a page: {exc}")
            pages.append("")

    return pages
