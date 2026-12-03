"""Design proof: render a Verba document to PDF and page images for visual review.

Development tool for the editorial system (not part of the ``verba`` CLI; the
user-facing PDF step is Phase 5). It prints the preview with a locally
installed Chromium browser (Edge or Chrome), takes the real page of every
contents entry from the PDF's internal links, prints again with those page
numbers, then rasterises every page and checks the embedded fonts.

    python tools/proof.py <activity-folder> [-o OUT] [--mode final|review]

Output: OUT/verba.pdf, OUT/pages/p01.png..., OUT/contact.png.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image

from verba import config as config_mod
from verba import document, preview
from verba.analyze import analyze

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
BUNDLED = {"IBMPlexSerif", "IBMPlexSans", "IBMPlexSansCond", "IBMPlexMono"}


def find_browser(explicit: str | None) -> str:
    for candidate in [explicit, *BROWSERS, shutil.which("msedge"), shutil.which("chromium")]:
        if candidate and Path(candidate).exists():
            return candidate
    sys.exit("proof: no Chromium-based browser found (use --browser)")


def print_pdf(browser: str, html: Path, pdf: Path, profile: Path) -> None:
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run",
                    f"--user-data-dir={profile}", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", "--virtual-time-budget=10000",
                    f"--print-to-pdf={pdf}", html.as_uri()],
                   check=True, timeout=180, capture_output=True)


def page_map(pdf: Path) -> dict:
    """Anchor id -> 1-based page, from the named destinations of internal links."""
    doc = pymupdf.open(pdf)
    found: dict = {"pages": doc.page_count}
    for page in doc:
        for link in page.get_links():
            name = link.get("nameddest") or link.get("name")
            if name and link.get("page", -1) >= 0:
                found.setdefault(name.lstrip("#"), link["page"] + 1)
    return found


def font_report(pdf: Path) -> list[str]:
    doc = pymupdf.open(pdf)
    names, problems = set(), []
    for page in doc:
        for f in page.get_fonts():
            base, kind = f[3].split("+")[-1], f[2]
            names.add(f"{base} ({kind})")
            if kind == "Type3" or not any(base.startswith(b) for b in BUNDLED):
                problems.append(f"page {page.number + 1}: font {base!r} type {kind}")
    print("fonts:", ", ".join(sorted(names)))
    return sorted(set(problems))


def rasterise(pdf: Path, out: Path, dpi: int) -> list[Path]:
    pages_dir = out / "pages"
    shutil.rmtree(pages_dir, ignore_errors=True)
    pages_dir.mkdir(parents=True)
    paths = []
    for i, page in enumerate(pymupdf.open(pdf), 1):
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
    browser = find_browser(args.browser)
    html_dir, pdf = out / "html", out / "verba.pdf"

    with tempfile.TemporaryDirectory() as profile:
        pages: dict = {}
        for _ in range(3):  # contents page numbers can shift the pagination once
            index = preview.write(doc, html_dir, cfg, mode=args.mode, page_map=pages)
            print_pdf(browser, index, pdf, Path(profile))
            new = page_map(pdf)
            if new == pages:
                break
            pages = new
    print(f"pdf: {pdf} ({pages.get('pages')} pages)")
    print("page map:", {k: v for k, v in pages.items() if k != "pages"})
    problems = font_report(pdf)
    for p in problems:
        print("FONT PROBLEM:", p)
    rasterise(pdf, out, args.dpi)
    print(f"pages: {out / 'pages'}  contact sheet: {out / 'contact.png'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
