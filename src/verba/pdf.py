"""Final PDF: print the approved document with a locally installed Chromium browser.

Edge or Chrome runs headless and prints the final-mode preview (decision 0003).
The contents need real page numbers, which CSS cannot give in Chromium, so the
document is printed, the page of every anchor is read back from the PDF's
internal links and the HTML is printed again with those numbers, until the map
is stable (at most ``MAX_PASSES``). Then the embedded fonts are checked: only
the bundled IBM Plex faces are expected and no Type3 glyphs.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from verba import preview
from verba.config import Config

MAX_PASSES = 3
BROWSER_ENV = "VERBA_BROWSER"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
COMMANDS = ["msedge", "chrome", "google-chrome", "chromium", "chromium-browser"]
BUNDLED = ("IBMPlexSerif", "IBMPlexSans", "IBMPlexSansCond", "IBMPlexMono")

Printer = Callable[[Path, Path], None]


class PdfError(RuntimeError):
    """The PDF could not be produced (no browser, browser failure...)."""


@dataclass
class BuildResult:
    pdf: Path
    pages: int
    page_map: dict
    passes: int
    stable: bool = True
    fonts: list[str] = field(default_factory=list)
    font_problems: list[str] = field(default_factory=list)


def find_browser(explicit: str | None = None) -> str:
    """Path of a Chromium-based browser: explicit > $VERBA_BROWSER > known paths > PATH."""
    if explicit:
        if Path(explicit).is_file():
            return explicit
        raise PdfError(f"browser not found: {explicit}")
    env = os.environ.get(BROWSER_ENV)
    candidates = [env, *BROWSERS, *(shutil.which(c) for c in COMMANDS)]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise PdfError("no Chromium-based browser found (Edge, Chrome or Chromium); "
                   f"pass --browser or set {BROWSER_ENV}")


def browser_printer(browser: str, profile: Path, timeout: int = 180) -> Printer:
    """A printer that runs ``browser`` headless with a throwaway profile."""
    def print_pdf(html: Path, pdf: Path) -> None:
        pdf.unlink(missing_ok=True)
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run",
               "--no-default-browser-check", f"--user-data-dir={profile}",
               "--no-pdf-header-footer", "--allow-file-access-from-files",
               "--virtual-time-budget=10000", f"--print-to-pdf={pdf}", html.as_uri()]
        try:
            subprocess.run(cmd, check=True, timeout=timeout, capture_output=True)
        except subprocess.TimeoutExpired as exc:
            raise PdfError(f"browser timed out after {timeout} s") from exc
        except (OSError, subprocess.CalledProcessError) as exc:
            raise PdfError(f"browser failed: {exc}") from exc
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise PdfError("browser exited without writing the PDF")
    return print_pdf


def page_map(pdf: Path) -> dict:
    """Anchor id -> 1-based page, from the named destinations of internal links."""
    with pymupdf.open(pdf) as doc:
        found: dict = {"pages": doc.page_count}
        for page in doc:
            for link in page.get_links():
                name = link.get("nameddest") or link.get("name")
                if name and link.get("page", -1) >= 0:
                    found.setdefault(name.lstrip("#"), link["page"] + 1)
    return found


def check_fonts(pdf: Path) -> tuple[list[str], list[str]]:
    """(fonts used, problems): any Type3 font or one outside the bundled family."""
    names, problems = set(), set()
    with pymupdf.open(pdf) as doc:
        for page in doc:
            for f in page.get_fonts():
                base, kind = f[3].split("+")[-1], f[2]
                names.add(f"{base} ({kind})")
                if kind == "Type3" or not base.startswith(BUNDLED):
                    problems.add(f"page {page.number + 1}: font {base!r} type {kind}")
    return sorted(names), sorted(problems)


def render(document: dict, pdf: Path, work: Path, config: Config | None = None,
           printer: Printer | None = None, mode: str = "final",
           browser: str | None = None) -> BuildResult:
    """Write ``document`` as a PDF at ``pdf``; HTML and assets go to ``work``.

    ``printer(html, pdf)`` turns the HTML into a PDF; by default the local
    browser found by :func:`find_browser` (or ``browser``) is used.
    """
    pdf = pdf.resolve()
    pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="verba-") as tmp:
        if printer is None:
            printer = browser_printer(find_browser(browser), Path(tmp) / "profile")
        draft = Path(tmp) / "draft.pdf"
        pages: dict = {}
        passes, stable = 0, False
        while passes < MAX_PASSES:
            passes += 1
            index = preview.write(document, work, config, mode=mode, page_map=pages)
            printer(index, draft)
            new = page_map(draft)
            if new == pages:
                stable = True
                break
            pages = new
        shutil.copyfile(draft, pdf)
    fonts, problems = check_fonts(pdf)
    return BuildResult(pdf, pages.get("pages", 0), pages, passes, stable, fonts, problems)
