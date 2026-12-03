"""Exercise extraction from the teacher's assignment PDF.

Heuristic, in two passes:

1. **keyword** — lines that start with an exercise word and a number
   ("Ejercicio 3: ...", "EXERCICI 2 (2 punts)", "Activity 4."). Each word
   family (exercise, activity, question…) is tried separately and the one with
   most headings wins, so a document title like "ACTIVITAT 4 – …" does not
   hide "EXERCICI 1..3". A number is accepted only if it is greater than the
   last accepted one, which filters back references ("Ejercicio 1 ya visto").
2. **numbered** — fallback when no keyword heading exists: lines like
   "1. Title" / "2) Title", accepted only as a strict 1, 2, 3… sequence.

Sub-parts (a, b, 2.1) are not split out yet; they stay inside the statement.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from verba.naming import fold
from verba.text import normalize

# Tie-break priority follows this order.
_FAMILIES = (
    ("ejercicio", "exercici", "exercise"),
    ("actividad", "activitat", "activity"),
    ("pregunta", "question"),
    ("apartado", "apartat"),
    ("problema", "problem"),
    ("tarea", "tasca", "task"),
)
_KW_HEADING_RES = [
    re.compile(
        rf"^\s*(?:{'|'.join(words)})\s*(?:n\.?o\.?\s*)?0*(?P<n>\d{{1,3}})(?![\d.]\d)"
        r"\s*[.):\-–—]*\s*(?P<title>.*)$"
    )
    for words in _FAMILIES
]
_NUM_HEADING_RE = re.compile(r"^\s*0*(?P<n>\d{1,2})\s*[.)]\s+(?P<title>\S.*)$")
_POINTS_RE = re.compile(
    r"\(\s*(?P<p>\d+(?:[.,]\d+)?)\s*(?:punts?|puntos?|points?|pts?)\.?\s*\)", re.IGNORECASE
)
_ITEM_LINE_RE = re.compile(r"^\s*(?:[-•·*–]|[a-zA-Z][.)]|\d{1,2}[.)])\s")
# A heading "title" longer than this is really the statement on the same line.
_TITLE_MAX = 70
_TITLE_WORDS = 8


@dataclass
class Exercise:
    number: int
    title: str | None
    statement: str
    page: int  # 1-based
    points: float | None = None

    def to_dict(self) -> dict:
        return {
            "number": self.number,
            "title": self.title,
            "points": self.points,
            "page": self.page,
            "statement": self.statement,
        }


@dataclass
class Assignment:
    path: Path
    pages: int
    title: str | None
    method: str  # "keyword" | "numbered" | "none"
    exercises: list[Exercise] = field(default_factory=list)


def _lines(pdf: Path) -> tuple[int, list[tuple[int, str]], str | None]:
    with pymupdf.open(pdf) as doc:
        lines = [
            (page_no, line.rstrip())
            for page_no, page in enumerate(doc, start=1)
            for line in normalize(page.get_text("text")).splitlines()
        ]
        title = _title(doc)
        return doc.page_count, lines, normalize(title) if title else None


def _rows(page) -> list[tuple[float, str]]:
    rows = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text:
                rows.append((round(max(s["size"] for s in line["spans"]), 1), text))
    return rows


def _title(doc) -> str | None:
    """Document title: the consecutive largest-type lines at the top of page 1
    (a title that wraps onto two lines is kept whole). ``None`` when page 1 has
    no type clearly larger than the body text."""
    if not doc.page_count:
        return None
    rows = _rows(doc[0])[:15]
    if not rows:
        return None
    weight: dict[float, int] = {}
    for page in list(doc)[:3]:
        for size, text in _rows(page):
            weight[size] = weight.get(size, 0) + len(text)
    body = max(weight, key=weight.get)
    biggest = max(size for size, _ in rows)
    if biggest < body * 1.15:
        return None
    start = next(i for i, (size, _) in enumerate(rows) if size >= biggest * 0.92)
    parts = []
    for size, text in rows[start : start + 3]:
        if size < biggest * 0.92:
            break
        parts.append(text)
    return " ".join(parts)


def _headings(lines: list[tuple[int, str]], pattern: re.Pattern[str], strict: bool):
    found: list[tuple[int, int, str]] = []  # (line index, number, title)
    last = -1
    for i, (_, line) in enumerate(lines):
        m = pattern.match(fold(line))
        if not m:
            continue
        n = int(m.group("n"))
        if (strict and n != (last + 1 if found else 1)) or n <= last:
            continue
        found.append((i, n, line[m.start("title"):].strip()))
        last = n
    return found


def extract(pdf: Path) -> Assignment:
    """Read ``pdf`` and return its exercises in the teacher's order."""
    pages, lines, title = _lines(pdf)
    title = title or next((t.strip() for _, t in lines if t.strip()), None)

    method = "keyword"
    # max() keeps the first family on ties, so _FAMILIES order is the priority.
    heads = max((_headings(lines, rx, strict=False) for rx in _KW_HEADING_RES), key=len)
    if not heads:
        method = "numbered"
        heads = _headings(lines, _NUM_HEADING_RE, strict=True)
    if not heads:
        return Assignment(pdf, pages, title, "none")

    exercises = []
    for k, (i, n, head_title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = "\n".join(t for _, t in lines[i + 1 : end]).strip()
        points = None
        if m := _POINTS_RE.search(head_title):
            points = float(m.group("p").replace(",", "."))
            head_title = (head_title[: m.start()] + head_title[m.end() :]).strip(" -:.")
        bare_heading = not head_title  # "EXERCICI 1 (2 punts)" and nothing else
        if len(head_title) > _TITLE_MAX or len(head_title.split()) > _TITLE_WORDS:
            # Statement written on the heading line; a leading "(…)" is the title.
            m = re.match(r"\((?P<t>[^()]{3,60})\)\s*(?P<rest>.*)", head_title)
            rest = m.group("rest") if m else head_title
            body, head_title = f"{rest}\n{body}".strip(), (m.group("t").strip() if m else "")
        if bare_heading and body:
            # "EXERCICI 1 (2 punts)" with the teacher's title on the next line.
            first, _, rest = body.partition("\n")
            first = first.strip()
            if (first and len(first) <= 90 and not first.endswith((".", ":", "?"))
                    and not _ITEM_LINE_RE.match(first)):
                head_title, body = first, rest.strip()
        body = re.sub(r"\n{3,}", "\n\n", body)
        exercises.append(Exercise(n, head_title or None, body, lines[i][0], points))
    return Assignment(pdf, pages, title[:160] if title else None, method, exercises)
