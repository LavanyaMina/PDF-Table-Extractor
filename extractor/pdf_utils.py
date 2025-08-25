from typing import List, Tuple
import fitz  # PyMuPDF
import os

def parse_pages_arg(pages_str: str, page_count: int) -> List[int]:
    """Parse page spec like '1,3-5' into 0-based page indices, clipped to page_count."""
    if not pages_str:
        return list(range(page_count))
    wanted = set()
    for part in pages_str.split(','):
        part = part.strip()
        if '-' in part:
            a, b = part.split('-', 1)
            try:
                start = max(1, int(a))
                end = min(page_count, int(b))
                for p in range(start, end + 1):
                    wanted.add(p - 1)
            except ValueError:
                continue
        else:
            try:
                p = int(part)
                if 1 <= p <= page_count:
                    wanted.add(p - 1)
            except ValueError:
                continue
    return sorted(wanted)

def is_scanned_page(page: fitz.Page) -> bool:
    """Heuristic: if text extraction returns too little, assume scanned."""
    txt = page.get_text("text").strip()
    # If there are no characters, likely a scanned image
    return len(txt) < 10

def render_page_to_image(page: fitz.Page, dpi: int = 200) -> bytes:
    """Render page to PNG bytes."""
    zoom = dpi / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    return pix.tobytes("png")  # PNG bytes

def save_image_bytes(img_bytes: bytes, path: str) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(img_bytes)
    return path
