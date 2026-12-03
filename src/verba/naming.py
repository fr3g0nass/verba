"""Exercise identifiers in filenames, folder names and free text.

All matching runs on :func:`fold`-ed text (lower case, accents stripped) so
``Exercíci-02B`` and ``exercici_2b`` are the same thing.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class ExerciseRef:
    number: int
    part: str = ""

    def __str__(self) -> str:
        return f"{self.number}.{self.part}" if self.part else str(self.number)


def fold(text: str) -> str:
    """Lower-case and strip accents, keeping a 1:1 character mapping.

    Preserving length lets callers match on folded text and slice the original.
    """
    out = []
    for ch in text:
        decomposed = unicodedata.normalize("NFKD", ch)
        base = next((c for c in decomposed if not unicodedata.combining(c)), ch)
        out.append(base.lower()[:1] or ch)
    return "".join(out)


def _alt(words: tuple[str, ...]) -> str:
    return "|".join(sorted(words, key=len, reverse=True))


# Words that introduce one exercise (singular forms are used for headings).
HEADING_WORDS = (
    "ejercicio", "exercici", "exercise", "actividad", "activitat", "activity",
    "apartado", "apartat", "pregunta", "question", "problema", "problem",
    "tarea", "tasca", "task",
)
_PLURALS = ("ejercicios", "exercicis", "exercises", "actividades", "activitats", "activities")
_SHORT = ("act", "ex", "ej", "e", "p", "q")

# Words that name a whole assignment document.
ASSIGNMENT_RE = re.compile(
    r"enunciado|enunciat|assignment|statement|instrucciones|instruccions|consigna|practica"
)
# Exercise-like words that teachers also use for the whole document ("Activitat 3.pdf").
ASSIGNMENT_WEAK_RE = re.compile(r"activ|tarea|tasca|task")

_SEP = r"[\s._-]*"
_PART = r"(?:\.(?P<num_part>\d{1,2})|[._-]?(?P<let_part>[a-z]))?"
_FILENAME_RE = re.compile(
    rf"(?<![a-z0-9])(?:{_alt(HEADING_WORDS + _PLURALS + _SHORT)}){_SEP}"
    rf"0*(?P<n>\d{{1,3}}){_PART}(?![a-z0-9])"
)
_LEADING_RE = re.compile(rf"^0*(?P<n>\d{{1,3}}){_PART}(?=[\s._-]|$)")
_TEXT_RE = re.compile(
    rf"(?<![a-z0-9])(?:{_alt(HEADING_WORDS + _PLURALS)})\s*(?:n\.?o\.?\s*)?"
    rf"0*(?P<n>\d{{1,3}})(?:\.(?P<num_part>\d{{1,2}})|\s*(?P<let_part>[a-z])\))?"
)
_VERSION_RE = re.compile(r"(?<![a-z0-9])v(?:er(?:sion)?)?[\s._-]*(\d{1,2})(?![a-z0-9])")


def _ref(m: re.Match[str]) -> ExerciseRef:
    part = m.group("num_part") or m.group("let_part") or ""
    return ExerciseRef(int(m.group("n")), part)


def parse_name(stem: str) -> ExerciseRef | None:
    """Exercise reference in a file stem or folder name, if any."""
    s = _VERSION_RE.sub(" ", fold(stem))
    m = _FILENAME_RE.search(s) or _LEADING_RE.match(s.strip())
    return _ref(m) if m else None


def find_in_text(text: str, max_lines: int = 15) -> ExerciseRef | None:
    """First explicit exercise mention ("Ejercicio 3") in the opening lines."""
    head = "\n".join(text.splitlines()[:max_lines])
    m = _TEXT_RE.search(fold(head))
    return _ref(m) if m else None


def parse_version(stem: str) -> int | None:
    m = _VERSION_RE.search(fold(stem))
    return int(m.group(1)) if m else None


def version_group(stem: str) -> str:
    """Stem without its version token, used to find versions of the same file."""
    s = _VERSION_RE.sub(" ", fold(stem))
    return re.sub(r"[\s._-]+", "-", s).strip("-")


def natural_key(text: str) -> list[object]:
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", fold(text))]
