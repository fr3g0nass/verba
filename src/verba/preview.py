"""HTML preview from a ``verba.document/1`` model, in Verba's editorial system.

Writes ``<out>/index.html`` plus ``<out>/assets/`` (copies of screenshots,
images extracted from DOCX and the bundled fonts). The student's files are only
read, never changed. The visual system is documented in
``docs/SISTEMA_VISUAL.md``; the template lives in ``templates/editorial/``.

Two modes:

- ``review`` (default) adds status, issues and source filenames so the user can
  check everything before approving;
- ``final`` is exactly what the PDF will contain: no review marks.

Nothing is invented: captions appear only if the model has one; figures without
one carry their number and file name in the lists. Exercises without files stay
in place with a factual note.

The HTML is meant to be printed by Chromium: running heads, page numbers and
the per-exercise edge marker use CSS margin boxes and named pages. ``page_map``
(anchor id -> page number, plus ``"pages"``) fills real page numbers into the
contents; it comes from a first print pass (see ``tools/proof.py``).
"""

from __future__ import annotations

import io
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markdown_it import MarkdownIt
from markupsafe import Markup, escape

from verba.config import Config
from verba.highlight import code_html, stylesheet
from verba.i18n import detect_language, issue_text, note_text, strings

TEMPLATES = Path(__file__).parent / "templates"
DESIGN = TEMPLATES / "editorial"
FONTS = TEMPLATES / "fonts"
BROWSER_IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"}

# Grid (mm), see docs/SISTEMA_VISUAL.md: hang zone 32 + gutter 6 + column 122.
PX_MM = 25.4 / 96
SCREEN_SCALE = 0.8
FULL_MM, COLUMN_MM, SMALL_MM = 160.0, 122.0, 80.0
MAX_FIGURE_MM = 170.0  # tallest figure, leaves room for its caption on the page
EDGE_TOP_MM, EDGE_AREA_MM = 10.0, 231.0  # edge-marker band inside the right margin


# ---------------------------------------------------------------- text ----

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


_SUB_RE = re.compile(r"<(h[3-6])>([a-z])[).]\s+(.*?)</\1>")
_NUM_CELL_RE = re.compile(r"<td>([\s\d.,%€$+\-−]+)</td>")
_LIST_RE = re.compile(r"<(ul|ol)>((?:(?!</?(?:ul|ol)>).)*)</\1>", re.DOTALL)


def _text_html(state: _State, block: dict) -> Markup:
    text = block["text"]
    if block.get("format") != "markdown":
        reflow = block["source"].lower().endswith(".pdf")  # PDF lines are visual wraps
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        out = []
        for p in paras:
            if reflow:
                body = str(escape(" ".join(p.split())))
            else:
                body = "<br>".join(str(escape(x)) for x in p.splitlines())
            # "c) …" written by the student hangs its letter like a section heading
            m = re.match(r"([a-z])\)\s+", body)
            if m:
                body = f'<span class="sub-l">{m.group(1)}</span>{body[m.end():]}'
                out.append(f'<p class="sub-p">{body}</p>')
            else:
                out.append(f"<p>{body}</p>")
        return Markup("\n".join(out))

    tokens = state.md.parse(text)
    _shift_headings(tokens)
    html = state.md.renderer.render(tokens, state.md.options, {})
    # "a) ..." headings written by the student hang their letter in the margin,
    # aligned with the statement's apartats. The letter is the student's own.
    html = _SUB_RE.sub(r'<\1 class="sub"><span class="sub-l">\2</span>\3</\1>', html)
    html = _NUM_CELL_RE.sub(r'<td class="num">\1</td>', html)
    # short lists (up to 4 items) are never split across pages
    html = _LIST_RE.sub(
        lambda m: (f'<{m.group(1)} class="short">' if m.group(2).count("<li>") <= 4
                   else f"<{m.group(1)}>") + m.group(2) + f"</{m.group(1)}>", html)

    def number_table(m: re.Match[str]) -> str:
        state.table += 1
        state.ex_counts["tables"] += 1
        cols = html_head_cols(m.group(0))
        wide = " wide" if cols > 4 else ""
        heads = [re.sub(r"<[^>]+>", "", h).strip()
                 for h in re.findall(r"<th[^>]*>(.*?)</th>", m.group(0), flags=re.DOTALL)]
        label = _short(", ".join(h for h in heads if h), 70) or None  # the table's own headings
        state.lists.append({"kind": "table", "number": state.table, "id": f"table-{state.table}",
                            "label": label, "exercise": state.exercise})
        return (f'<figure class="table{wide}" id="table-{state.table}">'
                f'<figcaption class="hang-label">{state.s["table"]} {state.table}</figcaption>'
                f"{m.group(0)}</figure>")

    html = re.sub(r"<table>.*?</table>", number_table, html, flags=re.DOTALL)
    return Markup(html)


def html_head_cols(table_html: str) -> int:
    head = re.search(r"<tr>(.*?)</tr>", table_html, flags=re.DOTALL)
    return len(re.findall(r"<th[ >]", head.group(1))) if head else 0


_ITEM_RE = re.compile(r"^\s*(?:(?P<b>[-•·*–])|(?P<l>(?:[a-zA-Z]|\d{1,2})[.)]))\s+(?P<t>.*)$")


def statement_parts(text: str) -> list[dict]:
    """Re-flow PDF statement lines into paragraphs and lettered/numbered items.

    A line starts a new paragraph if it is a list item, or if the previous line
    ended a sentence and this one starts with a capital letter.
    """
    parts: list[dict] = []
    prev = ""
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            prev = ""
            continue
        m = _ITEM_RE.match(line)
        if m:
            mark = m.group("l") or "•"
            parts.append({"mark": mark, "text": m.group("t")})
        elif (not parts or not prev
              or (prev.endswith((".", ":", "?", "!")) and line[:1].isupper())):
            parts.append({"mark": None, "text": line})
        else:
            parts[-1]["text"] += " " + line
        prev = line
    return parts


def statement_html(text: str) -> Markup:
    out = []
    for p in statement_parts(text):
        if p["mark"]:
            out.append(f'<p class="item"><span class="mark">{escape(p["mark"])}</span>'
                       f"{escape(p['text'])}</p>")
        else:
            out.append(f"<p>{escape(p['text'])}</p>")
    return Markup("\n".join(out))


_SECTION_RE = re.compile(r"^#{1,6}\s+([a-z])[).]\s+\S")


def _split_sections(block: dict) -> list[dict]:
    """Split a Markdown answer at the student's "a) …" headings."""
    chunks: list[tuple[str | None, list[str]]] = [(None, [])]
    fence = False
    for line in block["text"].splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else _SECTION_RE.match(line)
        if m:
            chunks.append((m.group(1), []))
        chunks[-1][1].append(line)
    out = []
    for letter, lines in chunks:
        text = "\n".join(lines).strip()
        if text:
            out.append({**block, "text": text, "section": letter})
    return out


def arrange(blocks: list[dict]) -> list[dict]:
    """Place each file the student tagged with an apartat (``exercici-1a-…``)
    right after that apartat's section of the written answer.

    Only the student's own file names and headings are used; untagged blocks
    and tags without a matching section keep their original order.
    """
    expanded: list[dict] = []
    for b in blocks:
        if b["type"] == "text" and b.get("format") == "markdown" and not b.get("part"):
            expanded.extend(_split_sections(b))
        else:
            expanded.append(b)
    sections = {b["section"] for b in expanded if b.get("section")}
    tagged = [b for b in expanded if b.get("part") in sections]
    rest = [b for b in expanded if b.get("part") not in sections]
    def section_of(b: dict, current: tuple) -> tuple:
        if b["type"] == "text":
            return (b.get("section"), b["source"])
        # an image inside the same DOCX belongs to the section around it
        return current if b["source"] == current[1] else (None, b["source"])

    result: list[dict] = []
    current: tuple = (None, None)
    for i, b in enumerate(rest):
        current = section_of(b, current)
        result.append(b)
        nxt = section_of(rest[i + 1], current) if i + 1 < len(rest) else (None, None)
        letter = current[0]
        if letter and nxt[0] != letter:
            result.extend(t for t in tagged if t["part"] == letter)
            tagged = [t for t in tagged if t["part"] != letter]
    return result + tagged


# -------------------------------------------------------------- figures ----

def figure_layout(width: int, height: int) -> tuple[str, float]:
    """Pick the figure treatment and its printed width in mm.

    ``full`` (hang zone + column) for wide screenshots, ``column`` for most,
    ``small`` for narrow or portrait ones. Never wider than the image's own
    size at 96 dpi, never taller than :data:`MAX_FIGURE_MM`.
    """
    # Printed at 80 % of 96 dpi, interface text in a screenshot comes out a
    # little smaller than the body text instead of competing with it.
    natural = width * PX_MM * SCREEN_SCALE
    aspect = width / height if height else 1.6
    if aspect >= 1.3 and width >= 1000:
        kind, target = "full", FULL_MM
    elif aspect < 1.05 or width < 420:  # dialogs, phones, small crops
        kind, target = "small", SMALL_MM
    else:
        kind, target = "column", COLUMN_MM
    w = min(target, natural)
    if w / aspect > MAX_FIGURE_MM:
        w = MAX_FIGURE_MM * aspect
    if kind == "full" and w <= COLUMN_MM:
        kind = "column"
    return kind, round(w, 1)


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


# ---------------------------------------------------------------- state ----

@dataclass
class _State:
    root: Path
    assets: Path
    md: MarkdownIt
    s: dict
    figure: int = 0
    listing: int = 0
    table: int = 0
    exercise: int = 0
    ex_counts: dict = field(default_factory=dict)
    lists: list = field(default_factory=list)  # figures, tables, listings in order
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
    state.ex_counts["figures"] += 1
    caption = block.get("caption")
    fig = {"kind": "figure", "number": state.figure, "caption": caption,
           "source": block["source"], "src": None, "width": None, "layout": "column"}
    state.lists.append({"kind": "figure", "number": state.figure, "id": f"figure-{state.figure}",
                        "label": caption or Path(block["source"]).name,
                        "exercise": state.exercise})
    if data is None or ext not in BROWSER_IMAGE_EXT:
        fig["unsupported"] = True
        state.warnings.append(f"figure {state.figure} ({block['source']}) cannot be shown")
        return fig
    size = (block.get("width"), block.get("height"))
    if not all(size):
        size = _image_size(data) or (int(COLUMN_MM / PX_MM), 0)
    fig["src"] = state.save_asset(data, ext)
    fig["layout"], fig["width"] = figure_layout(*size)
    return fig


def _render_block(state: _State, block: dict) -> dict | None:
    kind = block["type"]
    if kind == "text":
        return {"kind": "text", "html": _text_html(state, block), "source": block["source"]}
    if kind == "code":
        state.listing += 1
        state.ex_counts["listings"] += 1
        name = Path(block["source"]).name
        state.lists.append({"kind": "listing", "number": state.listing,
                            "id": f"listing-{state.listing}", "label": name,
                            "exercise": state.exercise})
        return {"kind": "code", "number": state.listing, "language": block["language"],
                "source": block["source"], "name": name,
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


# --------------------------------------------------------------- output ----

def _prepare_assets(out: Path) -> Path:
    assets = out / "assets"
    (assets / "fonts").mkdir(parents=True, exist_ok=True)
    for old in assets.glob("fig-*"):  # only files this module created
        old.unlink()
    for font in FONTS.iterdir():
        target = assets / "fonts" / font.name
        if not target.exists() or target.stat().st_size != font.stat().st_size:
            shutil.copyfile(font, target)
    return assets


def _number(value: float, lang: str) -> str:
    n = f"{value:g}"
    return n if lang == "en" else n.replace(".", ",")


def _points(value: float | None, s: dict, lang: str) -> str | None:
    if value is None:
        return None
    return f"{_number(value, lang)} {s['point'] if value == 1 else s['points']}"


def _count(n: int, s: dict, key: str) -> str:
    return f"{n} {s[key][0] if n == 1 else s[key][1]}"


def css_string(value: str) -> Markup:
    """A CSS string literal (for margin-box ``content``)."""
    value = " ".join(str(value).split())
    return Markup('"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"')


def _short(text: str, limit: int = 64) -> str:
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def _annex_rows(document: dict, s: dict, lang: str) -> list[dict]:
    kinds = {"text": "role_answer", "code": "role_code", "image": "role_screenshot",
             "embedded_image": "role_answer", "error": "role_answer"}
    rows, seen = [], set()
    for ex in document["exercises"]:
        for b in ex["blocks"]:
            if b["source"] in seen:
                continue
            seen.add(b["source"])
            rows.append({"path": b["source"], "exercise": str(ex["number"]),
                         "type": s[kinds[b["type"]]], "status": s["file_included"],
                         "note": None})
    for u in document["unmatched"]:
        rows.append({"path": u["path"], "exercise": "—", "type": "",
                     "status": s["file_not_used"], "note": note_text(u["note"], lang)})
    return rows


def write(document: dict, out: Path, config: Config | None = None,
          mode: str = "review", page_map: dict | None = None) -> Path:
    """Render the preview into ``out`` and return the path of ``index.html``."""
    if mode not in {"review", "final"}:
        raise ValueError(f"unknown mode {mode!r}")
    config = config or Config()
    page_map = page_map or {}
    root = Path(document["meta"]["root"])
    out = out.resolve()
    if out == root or root.is_relative_to(out):
        raise ValueError("output folder must not contain the activity folder")

    sample = " ".join([document["meta"].get("title") or ""]
                      + [e["statement"] for e in document["exercises"]])
    lang = config.language or detect_language(sample)
    s = strings(lang)
    state = _State(root, _prepare_assets(out), _markdown(), s)

    exercises = []
    n_ex = len(document["exercises"])
    slot = min(18.0, (EDGE_AREA_MM - (n_ex - 1)) / max(n_ex, 1))
    for i, ex in enumerate(document["exercises"]):
        state.exercise = ex["number"]
        state.ex_counts = {"figures": 0, "tables": 0, "listings": 0}
        blocks = [b for b in (_render_block(state, blk) for blk in arrange(ex["blocks"])) if b]
        parts = statement_parts(ex["statement"])
        items = sum(1 for p in parts if p["mark"] and p["mark"] != "•")
        facts = [_points(ex["points"], s, lang)] if ex["points"] is not None else []
        if items:
            facts.append(_count(items, s, "n_parts"))
        for key, word in (("figures", "n_figures"), ("tables", "n_tables"),
                          ("listings", "n_listings")):
            if state.ex_counts[key]:
                facts.append(_count(state.ex_counts[key], s, word))
        title = ex["title"] or f"{s['exercise']} {ex['number']}"
        exercises.append({
            **ex,
            "display_title": title,
            "points_label": _points(ex["points"], s, lang),
            "statement_html": statement_html(ex["statement"]),
            "issues": [{**i, "text": issue_text(i, lang)} for i in ex["issues"]],
            "rendered": blocks,
            "sources": sorted({b["source"] for b in ex["blocks"]}),
            "facts": facts,
            "page_name": f"ex{ex['number']}",
            "head": css_string(f"{ex['number']}  {_short(title)}"),
            "edge_top": round(EDGE_TOP_MM + i * (slot + 1), 2),
            "edge_h": round(slot, 2),
            "doc_page": page_map.get(f"ex-{ex['number']}"),
        })

    meta = document["meta"]
    cover = dict(config.cover)
    cover.setdefault("title", meta.get("title") or root.name)
    summary = document["summary"]
    answered = summary["complete"] + summary["partial"]
    total_points = sum(e["points"] for e in document["exercises"] if e["points"] is not None)
    facts = [(s["cover_answered"], f"{answered} / {summary['exercises']}")]
    if all(e["points"] is not None for e in document["exercises"]) and document["exercises"]:
        facts.append((s["cover_points"], _number(total_points, lang)))
    if page_map.get("pages"):
        facts.append((s["cover_pages"], str(page_map["pages"])))
    people = [(s[k], cover[k]) for k in ("student", "group", "teacher", "date") if cover.get(k)]

    for item in state.lists:
        item["page"] = page_map.get(item["id"])
        item["name"] = s[item["kind"]]

    env = Environment(loader=FileSystemLoader(DESIGN),
                      autoescape=select_autoescape(["html", "j2"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["css_string"] = css_string
    css = (DESIGN / "style.css").read_text(encoding="utf-8")
    html = env.get_template("document.html.j2").render(
        lang=lang, s=s, mode=mode, cover=cover, config=config,
        css=Markup(css + "\n" + stylesheet()),
        document=document, exercises=exercises, people=people, cover_facts=facts,
        lists=state.lists, page_map=page_map,
        head_title=css_string(_short(cover["title"], 70)),
        head_student=css_string(cover.get("student", "")),
        annex=_annex_rows(document, s, lang) if config.annex_files else [],
        unmatched=[{**u, "text": note_text(u["note"], lang)} for u in document["unmatched"]],
        warnings=list(document.get("warnings", [])) + config.warnings + state.warnings,
    )
    index = out / "index.html"
    index.write_text(html, encoding="utf-8")
    return index
