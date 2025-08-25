from typing import Any, Dict, List
import os, json
from tabulate import tabulate

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def to_json_file(tables: List[Dict[str, Any]], out_dir: str, base: str) -> str:
    ensure_dir(out_dir)
    out_path = os.path.join(out_dir, f"{base}.json")
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(tables, f, ensure_ascii=False, indent=2)
    return out_path

def to_markdown_files(tables: List[Dict[str, Any]], out_dir: str, base: str) -> List[str]:
    ensure_dir(out_dir)
    paths = []
    for i, t in enumerate(tables):
        header = t.get('header')
        rows = t.get('rows') or []
        html = t.get('html')
        method = t.get('method')
        page = t.get('page')
        filename = f"{base}_p{page or 'na'}_t{i}.md"
        path = os.path.join(out_dir, filename)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"# Table {i}\n\n")
            f.write(f"**Method:** {method}  ") 
            if page is not None:
                f.write(f"**Page:** {page}\n\n")
            else:
                f.write("\n\n")
            if html:
                # If Paddle returned HTML, embed it and also provide a simple note
                f.write("<details><summary>HTML from OCR</summary>\n\n")
                f.write(html)
                f.write("\n\n</details>\n\n")
            if rows:
                f.write(tabulate(rows, headers=header, tablefmt="github"))
                f.write("\n")
        paths.append(path)
    return paths

def markdown_to_html(md_path: str, out_dir: str) -> str:
    ensure_dir(out_dir)
    with open(md_path, 'r', encoding='utf-8') as f:
        md = f.read()
    # Very simple conversion; for full fidelity you could use markdown-it/markdown2
    body = md.replace("\n", "\n\n")
    html = f"""<!doctype html>
<html>
  <head>
    <meta charset='utf-8'/>
    <meta name='viewport' content='width=device-width, initial-scale=1'/>
    <title>{os.path.basename(md_path)}</title>
    <style>
      body {{ font-family: system-ui, sans-serif; margin: 2rem; }}
      table {{ border-collapse: collapse; width: 100%; }}
      th, td {{ border: 1px solid #ccc; padding: 6px 8px; }}
      details {{ margin: 1rem 0; }}
      code {{ background: #f6f8fa; padding: 2px 4px; border-radius: 4px; }}
    </style>
  </head>
  <body>
    <pre>{body}</pre>
  </body>
</html>"""
    out_path = os.path.join(out_dir, os.path.basename(md_path).rsplit('.', 1)[0] + ".html")
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    return out_path
