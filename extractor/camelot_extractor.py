from typing import Any, Dict, List
import camelot
import pandas as pd

def extract_with_camelot(pdf_path: str, pages_str: str) -> List[Dict[str, Any]]:
    """Try lattice first, then stream, and merge results per page."""
    results: List[Dict[str, Any]] = []
    # Try lattice
    try:
        tables_lattice = camelot.read_pdf(pdf_path, pages=pages_str, flavor="lattice")
    except Exception:
        tables_lattice = []
    # Try stream
    try:
        tables_stream = camelot.read_pdf(pdf_path, pages=pages_str, flavor="stream")
    except Exception:
        tables_stream = []

    # Collect both
    def collect(camelot_tables, method: str):
        for t in camelot_tables:
            try:
                df = t.df
                # Normalize headers: assume first row as header if it looks like one
                header = df.iloc[0].tolist() if len(df) > 1 else None
                rows = df.iloc[1:].values.tolist() if len(df) > 1 else df.values.tolist()
                results.append({
                    "method": f"camelot-{method}",
                    "page": t.page,  # 1-based
                    "bbox": getattr(t, "_bbox", None),
                    "shape": df.shape,
                    "header": header,
                    "rows": rows,
                })
            except Exception:
                continue

    collect(tables_lattice, "lattice")
    collect(tables_stream, "stream")

    # Sort by page then by method
    results.sort(key=lambda x: (x.get("page", 0), x.get("method", "")))
    return results
