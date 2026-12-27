import re
import unicodedata
from typing import Any, Dict


ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
DIACRITICS_RE = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
TATWEEL = "\u0640"
BIDI_MARKS_RE = re.compile(r"[\u200e\u200f\u202a-\u202e\u2066-\u2069]")

BROKEN_LIGATURE_RE = re.compile(r"(?:^|(?<=\s))[وفبكل]?ا[أإآ]ل")


def normalize_arabic(text: str, strip_diacritics: bool = False) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = BIDI_MARKS_RE.sub("", text)
    text = text.replace(TATWEEL, "")

    if strip_diacritics:
        text = DIACRITICS_RE.sub("", text)

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def text_quality(text: str) -> Dict[str, Any]:
    letters = [char for char in text or "" if char.isalpha()]
    arabic = [char for char in letters if ARABIC_CHAR_RE.match(char)]
    words = (text or "").split()

    return {
        "characters":         len(text or ""),
        "words":              len(words),
        "arabic_ratio":       round(len(arabic) / len(letters), 3) if letters else 0.0,
        "broken_ligatures":   len(BROKEN_LIGATURE_RE.findall(text or "")),
    }
