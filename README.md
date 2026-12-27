<p align="center"><img src="assets/banner.png" width="100%"></p>

# Arabic OCR — PDF & Image Text Extraction

Extracting clean Arabic text from PDFs and images: the PDF text layer when it exists, Tesseract OCR when it does not, and Arabic-specific normalization and quality checks on the result.

<p align="center">
  <img width="400" height="190" src=https://github.com/user-attachments/assets/60823e3c-85a1-4a28-a946-603a43848e8a>
</p>

---

## Overview

Arabic text in PDFs breaks in ways English text does not. The first version of this project used PyPDF2, and its output (`examples/pypdf2_output_broken.txt`) shows the most common failure: the **lam-alef ligature is decoded in the wrong order**, so `الأرقام` comes out as `األرقام` and `بلاد` as `بالد`.

This version:

1. Reads the PDF text layer with **pypdf** (the maintained successor of PyPDF2), which decodes the ligatures correctly.
2. Falls back to **Tesseract OCR** (`ara` model) for scanned pages or images with no text layer.
3. **Normalizes** the text: Arabic presentation forms → standard letters (NFKC), tatweel removed, bidi control marks removed, optional diacritics removal.
4. **Scores** every page: word count, share of Arabic letters, and a count of broken-ligature words.

---

## Project Structure

```
Arabic-OCR/
│
├── extract.py
├── pdf_reader.py
├── ocr.py
├── arabic_text.py
├── config.py
├── Arabic_OCR.ipynb
├── requirements.txt
├── README.md
│
├── examples/
│   ├── arabic_numerals_article.pdf
│   └── pypdf2_output_broken.txt
│
└── tests/
    └── test_extraction.py
```

---

## Pipeline

```mermaid
flowchart LR
    A[PDF or image] --> B{PDF?}
    B -->|yes| C[pypdf text layer]
    C --> D{page has<br/>≥ 30 chars?}
    D -->|yes| N
    D -->|no| R[pdftoppm 300 dpi] --> T[Tesseract ara]
    B -->|image| T
    T --> N[normalize_arabic<br/>NFKC · tatweel · bidi marks]
    N --> Q[text_quality<br/>Arabic ratio · broken ligatures]
    Q --> O[(.txt + .json per page)]
    style D fill:#6a3fb5,color:#fff
```

---

## Results

Sample: `examples/arabic_numerals_article.pdf` (1 page, an Arabic article on Arabic numerals).

| Method | Words | Broken-ligature words | Notes |
|--------|-------|-----------------------|-------|
| PyPDF2 (original version) | 380 | **36** | `األرقام`, `بالد`, `ال تزل` |
| pypdf text layer (this version) | 380 | **0** | Correct ligatures |
| Tesseract OCR, forced (`--force-ocr`) | 350 | **0** | Correct letters; some commas read as `ء` or `»` |

Word-level agreement between the pypdf text and the OCR text is **0.84** (difflib sequence ratio). The text layer is the better source when it exists; OCR is the fallback for scanned documents.

---

## Installation & Running

```bash
conda create -n arabic-ocr python=3.11 -y
conda activate arabic-ocr

pip install -r requirements.txt

sudo apt-get install tesseract-ocr tesseract-ocr-ara poppler-utils -y
```

On macOS: `brew install tesseract tesseract-lang poppler`.

---

## CLI Runner

```bash
python extract.py examples/arabic_numerals_article.pdf

python extract.py scanned_document.pdf --force-ocr

python extract.py photo_of_page.jpg --strip-diacritics --output ./results
```

```
Page 1   text_layer  words 380   arabic 100%  broken ligatures 0
Saved : output/arabic_numerals_article.txt
```

Each run saves `<name>.txt` (clean text) and `<name>.json` (per-page text, method, and quality scores).

---

## Tests

```bash
pytest
```

The tests check presentation-form normalization, diacritics removal, broken-ligature detection on the old output, correct text-layer extraction, and OCR of the sample title (skipped if Tesseract is not installed). They also run on every push through GitHub Actions.

---

## Examples

Original output from the first version:

<p align="center">
<img src="https://github.com/NjoodJ/Arabic-OCR/assets/93571826/336a1f56-9f06-4e0d-86be-07baf18d36eb">
</p>

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| PDF text layer | pypdf |
| Page rendering | Poppler `pdftoppm` |
| OCR | Tesseract 5 (`ara`) |
| Normalization | Python `unicodedata` + regex |
| CI | GitHub Actions |
