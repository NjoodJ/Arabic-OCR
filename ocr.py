import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List

from config import OCR_DPI, OCR_LANG, OCR_PSM


def check_tools():
    missing = [tool for tool in ["tesseract", "pdftoppm"] if shutil.which(tool) is None]
    if missing:
        raise RuntimeError(
            f"Missing system tools: {', '.join(missing)}. "
            "Install tesseract-ocr, tesseract-ocr-ara and poppler-utils."
        )


def ocr_image(image_path: str, lang: str = OCR_LANG, psm: int = OCR_PSM) -> str:
    check_tools()

    result = subprocess.run(
        ["tesseract", str(image_path), "stdout", "-l", lang, "--psm", str(psm)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout


def render_pdf_pages(pdf_path: str, output_dir: str, dpi: int = OCR_DPI) -> List[Path]:
    check_tools()

    prefix = Path(output_dir) / "page"
    subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-png", str(pdf_path), str(prefix)],
        capture_output=True,
        check=True,
    )
    return sorted(Path(output_dir).glob("page-*.png"))


def ocr_pdf(pdf_path: str, lang: str = OCR_LANG, dpi: int = OCR_DPI) -> List[str]:
    with tempfile.TemporaryDirectory() as tmp:
        return [ocr_image(page, lang) for page in render_pdf_pages(pdf_path, tmp, dpi)]
