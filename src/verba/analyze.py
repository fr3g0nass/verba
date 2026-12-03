"""Folder analysis: inventory, assignment detection and file-to-exercise matching.

Pure reading — nothing in the input folder is modified. Output schema:
``verba.analysis/1`` (see :meth:`Analysis.to_dict`).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from verba.assignment import Assignment, Exercise, extract
from verba.naming import (
    ASSIGNMENT_RE,
    ASSIGNMENT_WEAK_RE,
    ExerciseRef,
    find_in_text,
    fold,
    natural_key,
    parse_name,
    parse_version,
    version_group,
)

SCHEMA = "verba.analysis/1"

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
TEXT_EXT = {".md", ".markdown", ".txt"}
CODE_EXT = {
    ".py", ".java", ".html", ".htm", ".css", ".js", ".mjs", ".ts", ".jsx", ".tsx",
    ".sql", ".c", ".h", ".cpp", ".hpp", ".cs", ".php", ".rb", ".go", ".rs", ".kt",
    ".swift", ".sh", ".ps1", ".bat", ".xml", ".json", ".yaml", ".yml", ".r", ".m",
}
IGNORED_DIRS = {"out", "__pycache__", "node_modules", "venv", ".venv"}
IGNORED_FILES = {"thumbs.db", "desktop.ini", ".ds_store", "verba.toml"}


def role_for(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        return "screenshot"
    if ext in TEXT_EXT or ext in {".docx", ".pdf"}:
        return "answer"
    if ext in CODE_EXT:
        return "code"
    return "unknown"


@dataclass
class FileEntry:
    path: Path  # relative to the analysed root
    role: str  # assignment | answer | screenshot | code | unknown
    status: str = "unmatched"  # assignment | matched | unmatched | superseded | unsupported
    ref: ExerciseRef | None = None
    match_source: str | None = None  # filename | folder | content
    version: int | None = None
    superseded_by: Path | None = None
    note: str | None = None

    def to_dict(self) -> dict:
        return {
            "path": self.path.as_posix(),
            "role": self.role,
            "status": self.status,
            "exercise": str(self.ref) if self.ref else None,
            "match_source": self.match_source,
            "version": self.version,
            "superseded_by": self.superseded_by.as_posix() if self.superseded_by else None,
            "note": self.note,
        }


@dataclass
class Analysis:
    root: Path
    assignment: Assignment | None
    exercises: list[Exercise]
    exercises_source: str  # assignment | filenames | none
    files: list[FileEntry]
    warnings: list[str] = field(default_factory=list)

    def files_for(self, number: int) -> list[FileEntry]:
        return [f for f in self.files if f.status == "matched" and f.ref.number == number]

    def unmatched(self) -> list[FileEntry]:
        return [f for f in self.files if f.status in {"unmatched", "unsupported"}]

    def to_dict(self) -> dict:
        a = self.assignment
        return {
            "schema": SCHEMA,
            "root": str(self.root),
            "assignment": None if a is None else {
                "path": a.path.relative_to(self.root).as_posix(),
                "pages": a.pages,
                "title": a.title,
                "detection": a.method,
            },
            "exercises_source": self.exercises_source,
            "exercises": [
                {**e.to_dict(), "files": [f.path.as_posix() for f in self.files_for(e.number)]}
                for e in self.exercises
            ],
            "files": [f.to_dict() for f in self.files],
            "unmatched": [f.path.as_posix() for f in self.unmatched()],
            "warnings": self.warnings,
        }


def _scan(root: Path) -> list[Path]:
    files = []
    for p in root.rglob("*"):
        rel = p.relative_to(root)
        if not p.is_file():
            continue
        if any(part.startswith(".") or part.lower() in IGNORED_DIRS for part in rel.parts[:-1]):
            continue
        name = p.name.lower()
        if name.startswith((".", "~$")) or name in IGNORED_FILES:
            continue
        files.append(rel)
    return sorted(files, key=lambda r: natural_key(r.as_posix()))


def _pick_assignment(root: Path, files: list[Path]) -> tuple[Path | None, list[Path]]:
    """Return (assignment, ambiguous candidates)."""
    pdfs = [f for f in files if f.suffix.lower() == ".pdf"]
    for candidates in (
        [p for p in pdfs if ASSIGNMENT_RE.search(fold(p.stem))],
        [p for p in pdfs if parse_name(p.stem) is None],
        [p for p in pdfs if ASSIGNMENT_WEAK_RE.search(fold(p.stem))],
    ):
        if len(candidates) == 1:
            return candidates[0], []
        if candidates:
            return None, candidates
    return None, []


def _read_head(path: Path) -> str:
    """Opening text of an answer/code file, used only when its name has no id."""
    ext = path.suffix.lower()
    try:
        if ext == ".docx":
            import docx

            return "\n".join(p.text for p in docx.Document(path).paragraphs[:20])
        if ext == ".pdf":
            import pymupdf

            with pymupdf.open(path) as doc:
                return doc[0].get_text("text") if doc.page_count else ""
        with path.open(encoding="utf-8", errors="replace") as fh:
            return fh.read(4000)
    except Exception:  # noqa: BLE001 - any unreadable file just gives no hint
        return ""


def _locate(root: Path, entry: FileEntry) -> None:
    rel = entry.path
    entry.ref = parse_name(rel.stem)
    if entry.ref:
        entry.match_source = "filename"
        return
    for folder in reversed(rel.parts[:-1]):
        entry.ref = parse_name(folder)
        if entry.ref:
            entry.match_source = "folder"
            return
    if rel.suffix.lower() == ".pdf" and ASSIGNMENT_RE.search(fold(rel.stem)):
        entry.note = "looks like another assignment PDF"
        return
    if entry.role in {"answer", "code"}:
        entry.ref = find_in_text(_read_head(root / rel))
        if entry.ref:
            entry.match_source = "content"


def _supersede(entries: list[FileEntry], warnings: list[str]) -> None:
    groups: dict[tuple, list[FileEntry]] = {}
    for e in entries:
        if e.ref and e.status != "unsupported":
            key = (e.ref, e.role, e.path.parent, version_group(e.path.stem))
            groups.setdefault(key, []).append(e)
    for group in groups.values():
        if len(group) < 2 or all(e.version is None for e in group):
            continue
        newest = max(group, key=lambda e: e.version or 0)
        for e in group:
            if e is not newest:
                e.status, e.superseded_by = "superseded", newest.path
                warnings.append(f"{e.path.as_posix()} superseded by {newest.path.as_posix()}")


def analyze(root: Path, assignment: Path | None = None) -> Analysis:
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    files = _scan(root)
    warnings: list[str] = []

    if assignment is not None:
        a_rel = assignment.resolve().relative_to(root)
    else:
        a_rel, candidates = _pick_assignment(root, files)
        if candidates:
            names = ", ".join(c.as_posix() for c in candidates)
            warnings.append(f"Several possible assignment PDFs: {names}. Use --assignment.")
        elif a_rel is None:
            warnings.append("No assignment PDF found; exercises inferred from filenames.")

    info: Assignment | None = None
    if a_rel is not None:
        try:
            info = extract(root / a_rel)
        except Exception as exc:  # noqa: BLE001 - corrupt/encrypted PDF is reported, not fatal
            warnings.append(f"Could not read assignment {a_rel.as_posix()}: {exc}")
        if info and not info.exercises:
            warnings.append("No exercises detected in the assignment; inferred from filenames.")

    entries = []
    for rel in files:
        if rel == a_rel:
            entries.append(FileEntry(rel, "assignment", status="assignment"))
            continue
        e = FileEntry(rel, role_for(rel), version=parse_version(rel.stem))
        _locate(root, e)
        if e.role == "unknown":
            e.status, e.note = "unsupported", f"unsupported file type '{rel.suffix or '(none)'}'"
        entries.append(e)

    _supersede(entries, warnings)

    if info and info.exercises:
        exercises, source = info.exercises, "assignment"
    else:
        numbers = sorted({e.ref.number for e in entries if e.ref and e.status == "unmatched"})
        exercises = [Exercise(n, None, "", 0) for n in numbers]
        source = "filenames" if numbers else "none"

    known = {ex.number for ex in exercises}
    for e in entries:
        if e.status != "unmatched":
            continue
        if e.ref is None:
            e.note = e.note or "no exercise reference found"
        elif e.ref.number not in known:
            e.note = f"exercise {e.ref.number} is not in the assignment"
        else:
            e.status = "matched"

    return Analysis(root, info, exercises, source, entries, warnings)
