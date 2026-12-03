"""HTML preview from a ``verba.document/1`` model.

Writes ``<out>/index.html`` plus ``<out>/assets/`` (copies of screenshots and
images extracted from DOCX). The student's files are only read, never changed.

Two modes:

- ``review`` (default) — adds a review banner, per-exercise status, issues and
  source filenames, so the user can check everything before approving.
- ``final`` — exactly what the PDF will contain (Phase 5): no review marks.

Nothing is invented: captions appear only if the model has one (written by the
student or set by the skill from the student's words); otherwise a figure just
gets its number. Exercises without files stay in place with a factual notice.
"""

from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown_it import MarkdownIt
from markupsafe import Markup, escape

from verba.config import Config
from verba.highlight import code_html, stylesheet
from verba.i18n import detect_language, issue_text, note_text, strings

TEMPLATES = Path(__file__).parent / "templates"
BROWSER_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"}

# A4 text column at 96 dpi (210 mm - 2 x 22 mm margins ≈ 166 mm ≈ 627 px) and
# the tallest a figure may be so it fits on one page with its caption.
COLUMN_PX = 627
MAX_FIGURE_PX = 680


def _markdown() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False, "highlight": _fence})
    md.enable(["table", "strikethrough"])
    return md


def _fence(code: str, lang: str, _attrs: str) -> str:
    return str(code_html(code, lang or None))


def _shift_headings(tokens) -> None:
    """Answer headings start at h3: h1/h2 belong to the document structure."""
    for t in tokens:
        if t.type in {"heading_open", "heading_close"}:
            t.tag = f"h{min(int(t.tag[1]) + 2, 6)}"


def _text_html(md: MarkdownIt, block: dict) -> Markup:
    text = block["text"]
    if block.get("format") == "markdown":
        tokens = md.parse(text)
        _shift_headings(tokens)
        return Markup(md.renderer.render(tokens, md.options, {}))
    reflow = block["source"].lower().endswith(".pdf")  # PDF lines are visual wraps
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    out = []
    for p in paras:
        if reflow:
            out.append(f"<p>{escape(' '.join(p.split()))}</p>")
        else:
            out.append("<p>" + "<br>".join(str(escape(line)) for line in p.splitlines()) + "</p>")
    return Markup("\n".join(out))


_ITEM_RE = re.compile(r"^\s*(?:[-•·▪*]|\d{1,2}[.)]|[a-zA-Z][.)])\s+")


def statement_html(text: str) -> Markup:
    """Re-flow PDF statement lines into paragraphs, keeping list items apart.

    A line starts a new paragraph if it is a list item, or if the previous
    line ended a sentence and this one starts with a capital letter.
    """
    paras: list[str] = []
    prev = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            prev = ""
            continue
        new = (not paras or not prev or _ITEM_RE.match(line)
               or (prev.endswith((".", ":", "?", "!")) and line[:1].isupper()))
        if new:
            paras.append(line)
        else:
            paras[-1] += " " + line
        prev = line
    return Markup("\n".join(f"<p>{escape(p)}</p>" for p in paras))


def display_width(width: int, height: int) -> int:
    """CSS px width that fits the column and the page height, never upscaling."""
    w = min(width, COLUMN_PX)
    if height and height * w / width > MAX_FIGURE_PX:
        w = int(width * MAX_FIGURE_PX / height)
    return max(w, 1)


def _image_size(data: bytes) -> tuple[int, int] | None:
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(io.BytesIO(data)) as img:
            w, h = img.size
            if img.getexif().get(0x0112) in {5, 6, 7, 8}:  # rotated by EXIF
                w, h = h, w
            return w, h
    except (OSError, UnidentifiedImageError):
        return None


@dataclass
class _State:
    root: Path
    assets: Path
    md: MarkdownIt
    figure: int = 0
    listing: int = 0
    docx_cache: dict = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    def save_asset(self, data: bytes, ext: str) -> str:
        name = f"fig-{self.figure:03d}{ext}"
        (self.assets / name).write_bytes(data)
        return f"assets/{name}"

    def docx_image(self, source: str, rel_id: str) -> tuple[bytes, str] | None:
        if source not in self.docx_cache:
            import docx

            try:
                self.docx_cache[source] = docx.Document(self.root / source).part
            except Exception:  # noqa: BLE001 - reported as a missing figure
                self.docx_cache[source] = None
        part = self.docx_cache[source]
        if part is None or rel_id not in part.related_parts:
            return None
        image = part.related_parts[rel_id]
        return image.blob, Path(str(image.partname)).suffix.lower()


def _figure(state: _State, block: dict, data: bytes | None, ext: str) -> dict:
    state.figure += 1
    fig = {"kind": "figure", "number": state.figure, "caption": block.get("caption"),
           "source": block["source"], "src": None, "width": None}
    if data is None or ext not in BROWSER_IMAGE_EXT:
        fig["unsupported"] = True
        state.warnings.append(f"figure {state.figure} ({block['source']}) cannot be shown")
        return fig
    size = (block.get("width"), block.get("height"))
    if not all(size):
        size = _image_size(data) or (COLUMN_PX, 0)
    fig["src"] = state.save_asset(data, ext)
    fig["width"] = display_width(*size)
    return fig


def _render_block(state: _State, block: dict) -> dict | None:
    kind = block["type"]
    if kind == "text":
        return {"kind": "text", "html": _text_html(state.md, block), "source": block["source"]}
    if kind == "code":
        state.listing += 1
        return {"kind": "code", "number": state.listing, "language": block["language"],
                "source": block["source"], "lines": block["text"].count("\n") + 1,
                "html": code_html(block["text"], block["language"], f"L{state.listing}")}
    if kind == "image":
        path = state.root / block["source"]
        data = path.read_bytes() if path.is_file() else None
        return _figure(state, block, data, path.suffix.lower())
    if kind == "embedded_image":
        found = state.docx_image(block["source"], block["rel_id"])
        return _figure(state, block, *(found or (None, "")))
    if kind == "error":
        return {"kind": "error", "message": block["message"], "source": block["source"]}
    return None


def _prepare_assets(out: Path) -> Path:
    assets = out / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for old in assets.glob("fig-*"):  # only files this module created
        old.unlink()
    return assets


def _points(value: float | None, s: dict, lang: str) -> str | None:
    if value is None:
        return None
    n = f"{value:g}"
    if lang != "en":
        n = n.replace(".", ",")
    return f"{n} {s['point'] if value == 1 else s['points']}"


def write(document: dict, out: Path, config: Config | None = None,
          mode: str = "review") -> Path:
    """Render the preview into ``out`` and return the path of ``index.html``."""
    if mode not in {"review", "final"}:
        raise ValueError(f"unknown mode {mode!r}")
    config = config or Config()
    root = Path(document["meta"]["root"])
    out = out.resolve()
    if out == root or root.is_relative_to(out):
        raise ValueError("output folder must not contain the activity folder")
    state = _State(root, _prepare_assets(out), _markdown())

    sample = " ".join([document["meta"].get("title") or ""]
                      + [e["statement"] for e in document["exercises"]])
    lang = config.language or detect_language(sample)
    s = strings(lang)

    exercises = []
    for ex in document["exercises"]:
        blocks = [b for b in (_render_block(state, blk) for blk in ex["blocks"]) if b]
        exercises.append({**ex, "points_label": _points(ex["points"], s, lang),
                          "statement_html": statement_html(ex["statement"]),
                          "issues": [{**i, "text": issue_text(i, lang)} for i in ex["issues"]],
                          "rendered": blocks,
                          "sources": sorted({b["source"] for b in ex["blocks"]})})

    cover = dict(config.cover)
    cover.setdefault("title", document["meta"].get("title") or root.name)

    env = Environment(loader=FileSystemLoader(TEMPLATES / "academic"),
                      autoescape=select_autoescape(["html", "j2"]),
                      trim_blocks=True, lstrip_blocks=True)
    css = (TEMPLATES / "academic" / "style.css").read_text(encoding="utf-8")
    html = env.get_template("document.html.j2").render(
        lang=lang, s=s, mode=mode, cover=cover, config=config,
        css=Markup(css + "\n" + stylesheet()),
        document=document, exercises=exercises,
        unmatched=[{**u, "text": note_text(u["note"], lang)} for u in document["unmatched"]],
        warnings=list(document.get("warnings", [])) + config.warnings + state.warnings,
    )
    index = out / "index.html"
    index.write_text(html, encoding="utf-8")
    return index
