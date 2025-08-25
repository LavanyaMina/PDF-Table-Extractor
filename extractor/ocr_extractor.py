from typing import Any, Dict, List, Optional
import io
import os

def _try_paddle_table(image_path: str) -> Optional[List[Dict[str, Any]]]:
    """Attempt table extraction using PaddleOCR PP-Structure (if installed)."""
    try:
        # Lazy import to avoid hard dependency
        from paddleocr import PPStructure, save_structure_res
        import cv2  # PaddleOCR PP-Structure expects OpenCV images
        table_engine = PPStructure(show_log=False)
        img = cv2.imread(image_path)
        if img is None:
            return None
        res = table_engine(img)
        tables = []
        for item in res:
            if item.get('type') == 'table':
                # item['res'] contains HTML table + cell boxes. We'll map to rows.
                html = item.get('res', {}).get('html', '')
                # Basic parse: keep HTML as-is; also create simple rows if available
                tables.append({
                    "method": "ocr-paddle-ppstructure",
                    "page": None,
                    "bbox": item.get('bbox'),
                    "html": html,
                    "header": None,
                    "rows": None
                })
        return tables if tables else None
    except Exception:
        return None

def _fallback_tesseract(image_path: str) -> List[Dict[str, Any]]:
    """Very coarse fallback: use pytesseract to get text and split into rows by lines."""
    try:
        import pytesseract
        from PIL import Image
        img = Image.open(image_path)
        raw = pytesseract.image_to_string(img)
        lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
        # Heuristic split into rows by double spaces or tabs
        rows = []
        for ln in lines:
            if '\t' in ln:
                rows.append(ln.split('\t'))
            else:
                parts = [p for p in ln.split('  ') if p]
                rows.append(parts if len(parts) > 1 else [ln])
        return [{
            "method": "ocr-tesseract-lines",
            "page": None,
            "bbox": None,
            "header": None,
            "rows": rows
        }]
    except Exception:
        return []

def extract_tables_from_image(image_path: str) -> List[Dict[str, Any]]:
    """Try PaddleOCR PP-Structure for tables; fallback to pytesseract line grouping."""
    tables = _try_paddle_table(image_path)
    if tables:
        return tables
    return _fallback_tesseract(image_path)
