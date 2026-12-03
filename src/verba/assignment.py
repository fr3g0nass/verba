"""Exercise extraction from the teacher's assignment PDF.

Heuristic, in two passes:

1. **keyword** — lines that start with an exercise word and a number
   ("Ejercicio 3: ...", "Exercici 2 —", "Activity 4."). A number is accepted
   only if it is greater than the last accepted one, which filters back
   references such as "Ejercicio 1 ya resuelto" further down.
2. **numbered** — fallback when no keyword heading exists: lines like
   "1. Title" / "2) Title", accepted only as a strict 1, 2, 3… sequence.

Sub-parts (a, b, 2.1) are not split out yet; they stay inside the statement.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

from verba.naming import HEADING_WORDS, fold

_KW_HEADING_RE = re.compile(
    rf"^\s*(?:{'|'.join(sorted(HEADING_WORDS, key=len, reverse=True))})"
    r"\s*(?:n\.?o\.?\s*)?0*(?P<n>\d{1,3})(?![\d.]\d)\s*[.):\-–—]?\s*(?P<title>.*)$"
)
_NUM_HEADING_RE = re.compile(r"^\s*0*(?P<n>\d{1,2})\s*[.)]\s+(?P<title>\S.*)$")
_TITLE_MAX = 160


@dataclass
class Exercise:
    number: int
    title: str | None
    statement: str
    page: int  # 1-based

    def to_dict(self) -> dict:
        return {
            "number": self.number,
            "title": self.title,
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


def _lines(pdf: Path) -> tuple[int, list[tuple[int, str]]]:
    with pymupdf.open(pdf) as doc:
        lines = [
            (page_no, line.rstrip())
            for page_no, page in enumerate(doc, start=1)
            for line in page.get_text("text").splitlines()
        ]
        return doc.page_count, lines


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
    pages, lines = _lines(pdf)
    title = next((t.strip() for _, t in lines if t.strip()), None)

    method = "keyword"
    heads = _headings(lines, _KW_HEADING_RE, strict=False)
    if not heads:
        method = "numbered"
        heads = _headings(lines, _NUM_HEADING_RE, strict=True)
    if not heads:
        return Assignment(pdf, pages, title, "none")

    exercises = []
    for k, (i, n, head_title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = "\n".join(t for _, t in lines[i + 1 : end]).strip()
        body = re.sub(r"\n{3,}", "\n\n", body)
        exercises.append(
            Exercise(n, head_title[:_TITLE_MAX] or None, body, lines[i][0])
        )
    return Assignment(pdf, pages, title[:_TITLE_MAX] if title else None, method, exercises)
