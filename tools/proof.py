"""Design proof: render a Verba document to PDF and page images for visual review.

Development tool for the editorial system. The PDF comes from ``verba.pdf``
(the same code as ``verba build``); this tool adds the page images, a contact
sheet and the font report on screen.

    python tools/proof.py <activity-folder> [-o OUT] [--mode final|review]

Output: OUT/verba.pdf, OUT/pages/p01.png..., OUT/contact.png.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import pymupdf
from PIL import Image

from verba import config as config_mod
from verba import document, pdf
from verba.analyze import analyze


def rasterise(pdf_path: Path, out: Path, dpi: int) -> list[Path]:
    pages_dir = out / "pages"
    shutil.rmtree(pages_dir, ignore_errors=True)
    pages_dir.mkdir(parents=True)
    paths = []
    for i, page in enumerate(pymupdf.open(pdf_path), 1):
        p = pages_dir / f"p{i:02d}.png"
        page.get_pixmap(dpi=dpi).save(p)
        paths.append(p)
    images = [Image.open(p) for p in paths]
    w, h = images[0].size
    cols, gap = 4, 20
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), (205, 208, 213))
    for i, im in enumerate(images):
        sheet.paste(im, (gap + (i % cols) * (w + gap), gap + (i // cols) * (h + gap)))
    sheet.thumbnail((3200, 3200 * rows // cols + 400))
    sheet.save(out / "contact.png")
    return paths


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("folder")
    ap.add_argument("-o", "--output", help="output folder (default: <folder>/out/proof)")
    ap.add_argument("--mode", choices=["final", "review"], default="final")
    ap.add_argument("--browser")
    ap.add_argument("--dpi", type=int, default=110)
    args = ap.parse_args()

    root = Path(args.folder).resolve()
    out = Path(args.output).resolve() if args.output else root / "out" / "proof"
    out.mkdir(parents=True, exist_ok=True)
    doc = document.build(analyze(root))
    cfg = config_mod.load(root / config_mod.CONFIG_NAME)
    try:
        result = pdf.render(doc, out / "verba.pdf", out / "html", cfg,
                            mode=args.mode, browser=args.browser)
    except pdf.PdfError as exc:
        sys.exit(f"proof: {exc}")
    print(f"pdf: {result.pdf} ({result.pages} pages, {result.passes} passes)")
    print("page map:", {k: v for k, v in result.page_map.items() if k != "pages"})
    print("fonts:", ", ".join(result.fonts))
    for p in result.font_problems:
        print("FONT PROBLEM:", p)
    rasterise(result.pdf, out, args.dpi)
    print(f"pages: {out / 'pages'}  contact sheet: {out / 'contact.png'}")
    return 1 if result.font_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
