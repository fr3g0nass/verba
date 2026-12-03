"""Read student files into document blocks.

Blocks are plain dicts (JSON-ready). Types:

- ``text``  — ``{"format": "markdown"|"plain", "text"}``
- ``code``  — ``{"language", "text"}`` (never edited downstream)
- ``image`` — ``{"width", "height", "caption"}``
- ``embedded_image`` — image inside a DOCX, ``{"rel_id", "index"}``; extracted
  at render time so this step never writes files.

Every block carries ``source`` (path relative to the analysed root).
Readers never raise on bad input: they return an ``error`` block instead.
"""

from __future__ import annotations

import re
from pathlib import Path

from verba.text import decode, normalize

LANGUAGES = {
    ".py": "python", ".java": "java", ".html": "html", ".htm": "html", ".css": "css",
    ".js": "javascript", ".mjs": "javascript", ".ts": "typescript", ".jsx": "jsx",
    ".tsx": "tsx", ".sql": "sql", ".c": "c", ".h": "c", ".cpp": "cpp", ".hpp": "cpp",
    ".cs": "csharp", ".php": "php", ".rb": "ruby", ".go": "go", ".rs": "rust",
    ".kt": "kotlin", ".swift": "swift", ".sh": "bash", ".ps1": "powershell",
    ".bat": "batch", ".xml": "xml", ".json": "json", ".yaml": "yaml", ".yml": "yaml",
    ".r": "r", ".m": "matlab",
}


def read_text_file(path: Path) -> str:
    """Decode (UTF-8/16, Windows-1252 or CP850, see :mod:`verba.text`) with
    newlines normalised to ``\\n``."""
    return decode(path.read_bytes())[0]


def _error(source: str, message: str) -> list[dict]:
    return [{"type": "error", "source": source, "message": message}]


# --- DOCX -------------------------------------------------------------------

_MD_SPECIAL = re.compile(r"([\\`*_\[\]<>])")
_MD_LINE_START = re.compile(r"^(\s*)([#>+-]|\d+[.)])(\s)")


def md_escape(text: str) -> str:
    """Escape Markdown syntax so DOCX text is shown exactly as written
    (``\\\\SRV\\Perfils`` keeps both backslashes, ``*`` stays an asterisk)."""
    return _MD_SPECIAL.sub(r"\\\1", text)


def _runs_markdown(paragraph) -> str:
    out = []
    for run in paragraph.runs:
        text = md_escape(run.text)
        core = text.strip()
        if not core:
            out.append(text)
            continue
        lead, trail = text[: len(text) - len(text.lstrip())], text[len(text.rstrip()):]
        if run.bold and run.italic:
            core = f"***{core}***"
        elif run.bold:
            core = f"**{core}**"
        elif run.italic:
            core = f"*{core}*"
        out.append(f"{lead}{core}{trail}")
    return "".join(out).strip()


def _paragraph_markdown(paragraph) -> str:
    text = _runs_markdown(paragraph)
    if not text:
        return ""
    style = (paragraph.style.name or "").lower() if paragraph.style is not None else ""
    if style.startswith(("heading", "título", "titulo", "títol", "titol")):
        level = next((int(c) for c in style if c.isdigit()), 1)
        return f"{'#' * min(level + 1, 6)} {md_escape(paragraph.text.strip())}"
    if "list" not in style and "lista" not in style and "llista" not in style:
        # a paragraph that merely starts with "- " or "1." is not a list
        text = _MD_LINE_START.sub(r"\1\\\2\3", text)
    if "list number" in style or "lista con números" in style:
        return f"1. {text}"
    if "list" in style or "lista" in style or "llista" in style:
        return f"- {text}"
    return text


def _table_markdown(table) -> str:
    rows = [[md_escape(c.text.strip()).replace("|", "\\|").replace("\n", " ") for c in r.cells]
            for r in table.rows]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + " --- |" * width]
    lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
    return "\n".join(lines)


def read_docx(path: Path, source: str) -> list[dict]:
    import docx
    from docx.table import Table

    try:
        document = docx.Document(path)
    except Exception as exc:  # noqa: BLE001 - corrupt file becomes an error block
        return _error(source, f"cannot read DOCX: {exc}")

    blocks: list[dict] = []
    buffer: list[str] = []
    image_index = 0

    def flush() -> None:
        # Consecutive list items stay in one tight list; other blocks get a blank line.
        text = ""
        for chunk in (s for s in buffer if s):
            is_item = chunk.startswith(("- ", "1. "))
            sep = "\n" if is_item and text.split("\n")[-1].startswith(("- ", "1. ")) else "\n\n"
            text = f"{text}{sep}{chunk}" if text else chunk
        text = text.strip()
        if text:
            blocks.append({"type": "text", "format": "markdown", "text": text,
                           "source": source})
        buffer.clear()

    for item in document.iter_inner_content():
        if isinstance(item, Table):
            buffer.append(_table_markdown(item))
            continue
        buffer.append(_paragraph_markdown(item))
        rel_ids = item._p.xpath(".//a:blip/@r:embed")
        if rel_ids:
            flush()
            for rel_id in rel_ids:
                image_index += 1
                blocks.append({"type": "embedded_image", "rel_id": rel_id,
                               "index": image_index, "source": source})
    flush()
    return blocks


# --- other formats ----------------------------------------------------------

def read_pdf(path: Path, source: str) -> list[dict]:
    import pymupdf

    try:
        with pymupdf.open(path) as doc:
            text = "\n\n".join(page.get_text("text").strip() for page in doc).strip()
    except Exception as exc:  # noqa: BLE001
        return _error(source, f"cannot read PDF: {exc}")
    return [{"type": "text", "format": "plain", "text": text, "source": source}]


def read_image(path: Path, source: str) -> list[dict]:
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(path) as img:
            width, height = img.size
    except (OSError, UnidentifiedImageError) as exc:
        return _error(source, f"cannot read image: {exc}")
    return [{"type": "image", "width": width, "height": height, "caption": None,
             "source": source}]


def read_blocks(root: Path, rel: Path, role: str) -> list[dict]:
    """Blocks for one matched file. Prose is normalised (see
    :func:`verba.text.normalize`); code keeps every character as written."""
    path, source, ext = root / rel, rel.as_posix(), rel.suffix.lower()
    if role == "screenshot":
        return read_image(path, source)
    if role == "code":
        return [{"type": "code", "language": LANGUAGES.get(ext, ext.lstrip(".")),
                 "text": read_text_file(path), "source": source}]
    if ext == ".docx":
        blocks = read_docx(path, source)
    elif ext == ".pdf":
        blocks = read_pdf(path, source)
    else:
        fmt = "markdown" if ext in {".md", ".markdown"} else "plain"
        blocks = [{"type": "text", "format": fmt, "text": read_text_file(path).strip(),
                   "source": source}]
    for b in blocks:
        if b["type"] == "text":
            b["text"] = normalize(b["text"])
    return blocks
