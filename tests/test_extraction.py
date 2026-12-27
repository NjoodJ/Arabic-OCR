import shutil
from pathlib import Path

import pytest

from arabic_text import normalize_arabic, text_quality
from extract import extract


EXAMPLES = Path(__file__).parent.parent / "examples"
SAMPLE_PDF = EXAMPLES / "arabic_numerals_article.pdf"
BROKEN_OUTPUT = EXAMPLES / "pypdf2_output_broken.txt"


def test_presentation_forms_are_normalized():
    assert normalize_arabic("\ufefb") == "لا"
    assert normalize_arabic("العـــربية") == "العربية"


def test_diacritics_can_be_removed():
    assert normalize_arabic("يُستخدم", strip_diacritics=True) == "يستخدم"


def test_broken_ligatures_detected_in_old_output():
    old_text = BROKEN_OUTPUT.read_text(encoding="utf-8")
    assert text_quality(old_text)["broken_ligatures"] > 10


def test_text_layer_extraction_has_no_broken_ligatures():
    result = extract(str(SAMPLE_PDF))
    page = result["pages"][0]

    assert page["method"] == "text_layer"
    assert "الأرقام" in result["text"]
    assert page["quality"]["broken_ligatures"] == 0


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="tesseract not installed")
def test_ocr_reads_the_title():
    result = extract(str(SAMPLE_PDF), force_ocr=True)
    assert "الأرقام العربية" in result["text"]
