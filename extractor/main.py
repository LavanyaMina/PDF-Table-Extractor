import os
import json
import click
import fitz  # PyMuPDF
from .pdf_utils import parse_pages_arg, is_scanned_page, render_page_to_image, save_image_bytes
from .camelot_extractor import extract_with_camelot
from .ocr_extractor import extract_tables_from_image
from .writer import to_json_file, to_markdown_files, markdown_to_html
from .batch import run_parallel

@click.group()
def cli():
    """PDF Table Extractor CLI"""

@cli.command()
@click.argument('pdf_path', type=click.Path(exists=True, dir_okay=False))
@click.option('--pages', default='', help="Pages to extract, e.g., '1,3-5'. Defaults to all pages.")
@click.option('--out', 'out_dir', default='out', type=click.Path(file_okay=False), help='Output directory.')
@click.option('--fmt', 'formats', multiple=True, default=['json', 'md'], type=click.Choice(['json', 'md']), help='Output formats.')
def extract(pdf_path, pages, out_dir, formats):
    """Extract tables from a single PDF."""
    os.makedirs(out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(pdf_path))[0]

    doc = fitz.open(pdf_path)
    page_indices = parse_pages_arg(pages, len(doc)) if pages else list(range(len(doc)))
    # Build Camelot page string (1-based)
    camelot_pages = ','.join(str(i+1) for i in page_indices)

    # 1) Try Camelot on requested pages
    camelot_tables = extract_with_camelot(pdf_path, camelot_pages)

    # 2) For pages that yielded no Camelot tables, try OCR
    pages_with_camelot = {t.get('page') for t in camelot_tables if t.get('page') is not None}
    ocr_tables_all = []
    for i in page_indices:
        page_no = i + 1
        if page_no in pages_with_camelot:
            # We already have at least one table via Camelot; still consider OCR
            # only if page looks scanned and Camelot produced zero (rare overlap)
            pass
        page = doc[i]
        if not any(t.get('page') == page_no for t in camelot_tables):
            # Either no Camelot tables or page was scanned
            if is_scanned_page(page):
                png = render_page_to_image(page, dpi=220)
                img_path = os.path.join(out_dir, f"{base}_p{page_no}.png")
                save_image_bytes(png, img_path)
                ocr_tables = extract_tables_from_image(img_path)
                for t in ocr_tables:
                    t['page'] = page_no
                ocr_tables_all.extend(ocr_tables)

    all_tables = camelot_tables + ocr_tables_all
    if not all_tables:
        click.echo("No tables found.")
        return

    if 'json' in formats:
        jpath = to_json_file(all_tables, out_dir, f"{base}")
        click.echo(f"JSON -> {jpath}")
    if 'md' in formats:
        md_paths = to_markdown_files(all_tables, out_dir, f"{base}")
        for p in md_paths:
            click.echo(f"MD -> {p}")

@cli.command(name='batch')
@click.argument('pdfs', nargs=-1, type=click.Path(exists=True, dir_okay=False))
@click.option('--pages', default='', help="Pages to extract, e.g., '1,3-5'. Defaults to all pages.")
@click.option('--out', 'out_dir', default='out', type=click.Path(file_okay=False), help='Output directory.')
@click.option('--fmt', 'formats', multiple=True, default=['json', 'md'], type=click.Choice(['json', 'md']), help='Output formats.')
@click.option('--jobs', default=2, type=int, help='Parallel jobs.')
def batch_cmd(pdfs, pages, out_dir, formats, jobs):
    """Batch process multiple PDFs in parallel."""
    if not pdfs:
        click.echo("Provide at least one PDF.")
        return
    os.makedirs(out_dir, exist_ok=True)

    from .main import extract  # import our single-file extractor

    def _run_one(pdf_path):
        # call the function directly instead of using click context
        import fitz
        from .pdf_utils import parse_pages_arg, is_scanned_page, render_page_to_image, save_image_bytes
        from .camelot_extractor import extract_with_camelot
        from .ocr_extractor import extract_tables_from_image
        from .writer import to_json_file, to_markdown_files

        base = os.path.splitext(os.path.basename(pdf_path))[0]
        doc = fitz.open(pdf_path)
        page_indices = parse_pages_arg(pages, len(doc)) if pages else list(range(len(doc)))
        camelot_pages = ','.join(str(i+1) for i in page_indices)
        camelot_tables = extract_with_camelot(pdf_path, camelot_pages)

        pages_with_camelot = {t.get('page') for t in camelot_tables if t.get('page') is not None}
        ocr_tables_all = []
        for i in page_indices:
            page_no = i + 1
            page = doc[i]
            if not any(t.get('page') == page_no for t in camelot_tables):
                if is_scanned_page(page):
                    png = render_page_to_image(page, dpi=220)
                    img_path = os.path.join(out_dir, f"{base}_p{page_no}.png")
                    save_image_bytes(png, img_path)
                    ocr_tables = extract_tables_from_image(img_path)
                    for t in ocr_tables:
                        t['page'] = page_no
                    ocr_tables_all.extend(ocr_tables)

        all_tables = camelot_tables + ocr_tables_all
        if not all_tables:
            click.echo(f"No tables found in {pdf_path}")
            return

        if 'json' in formats:
            jpath = to_json_file(all_tables, out_dir, f"{base}")
            click.echo(f"JSON -> {jpath}")
        if 'md' in formats:
            md_paths = to_markdown_files(all_tables, out_dir, f"{base}")
            for p in md_paths:
                click.echo(f"MD -> {p}")

    from .batch import run_parallel
    run_parallel(lambda p: _run_one(p), [(pdf,) for pdf in pdfs], n_jobs=jobs)


@cli.command(name='render-md')
@click.argument('md_path', type=click.Path(exists=True, dir_okay=False))
@click.option('--out', 'out_dir', default='out/html', type=click.Path(file_okay=False), help='Output directory.')
def render_md(md_path, out_dir):
    """Render a Markdown file created by this tool into a simple standalone HTML file."""
    out = markdown_to_html(md_path, out_dir)
    click.echo(f"HTML -> {out}")

if __name__ == '__main__':
    cli()
