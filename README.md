PDF Table Extractor

A modular Python tool to extract table contents from specified pages of financial statement PDFs and output them in JSON and Markdown formats. It supports batch processing, optional OCR for scanned PDFs, and a simple CLI.

Key features

- Targeted page selection (e.g., `1,3-5`).
- Two extraction strategies:
  - Camelot (digital PDFs; lattice/stream).
  - OCR fallback for scanned pages (PaddleOCR PP-Structure if available, else `pytesseract` line grouping).
- Outputs JSON and/or Markdown (and simple HTML rendering for Markdown).
- Batch across multiple PDFs with joblib.
- Clean, extensible module layout.

Architecture (High-level)

```
+------------------+      +---------------------+
|   CLI (Click)    +----->+  Dispatcher         |
+------------------+      +----------+----------+
                                  /   \
                                 /     \
                          Camelot       OCR
                           (digital)    (scanned)
                         +---------+  +-----------+
                         | Tables  |  | Tables    |
                         +----+----+  +-----+-----+
                              |             |
                              v             v
                       +---------------------------+
                       | Writer (JSON/MD/HTML)     |
                       +---------------------------+
```

Quickstart

1. Create & activate a virtual environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
```

2. Install system dependencies

- Ghostscript (Camelot lattice mode)
- Tesseract OCR (if using OCR fallback)
- (Optional)PaddleOCR models for PP-Structure (tables)

````

3) Install Python dependencies
```bash
pip install -r requirements.txt
````

> If you want PaddleOCR-based table extraction, also install:

```bash
pip install "paddleocr>=2.7"
```

4. Run extraction (examples)
   Extract pages 1–3 of a single PDF into `out/` as JSON + MD:

```bash
python -m extractor.main extract "C:\Users\Dell\Desktop\abc\pdf-table-extractor\pdf-table-extractor\Document1.pdf" --pages 1-3 --out out --fmt json --fmt md
```

Batch process multiple PDFs in parallel:

```bash
python -m extractor.main batch "Document1.pdf" "Document4.pdf" "Document5.pdf" --pages 1,3-4 --out out --fmt json --fmt md --jobs 2
```

Render Markdown to standalone HTML (basic):

```bash
python -m extractor.main render-md out/Document1_p1_t0.md --out out/html
```

5. Output formats

- `*.json`: structured with metadata (page, method, bbox when available), headers + rows
- `*.md`: Markdown tables per extracted table

Notes

- Camelot works best on vector/digital PDFs (with selectable text). For scanned pages, the tool will route to OCR if Camelot returns no tables.
- For OCR:
  - If PaddleOCR (PP-Structure) is present, we'll try table recognition.
  - Else we fallback to `pytesseract` and produce best-effort row-wise tables.

License
Apache 2.0
