"""Document model: the editable, render-ready description of a submission.

Built from an :class:`~verba.analyze.Analysis`. The skill edits prose in the
``text`` blocks (spelling, clarity), never ``code`` blocks, then the renderer
turns the model into HTML/PDF. Schema: ``verba.document/1``.

Block order inside an exercise: answers, then code, then screenshots; files of
the same role keep their natural filename order. DOCX blocks keep their
internal order (text and embedded images interleaved).
"""

from __future__ import annotations

from verba import __version__
from verba.analyze import Analysis
from verba.content import read_blocks
from verba.validate import check

SCHEMA = "verba.document/1"
_ROLE_ORDER = {"answer": 0, "code": 1, "screenshot": 2}


def build(analysis: Analysis) -> dict:
    a = analysis
    exercises = []
    for ex in a.exercises:
        files = sorted(a.files_for(ex.number), key=lambda f: _ROLE_ORDER[f.role])
        blocks = []
        for f in files:
            for b in read_blocks(a.root, f.path, f.role):
                if f.ref and f.ref.part:  # apartat declared in the file name (ex. 1a)
                    b["part"] = f.ref.part
                blocks.append(b)
        status, issues = check(f"{ex.title or ''}\n{ex.statement}", blocks)
        exercises.append({
            "number": ex.number,
            "title": ex.title,
            "points": ex.points,
            "page": ex.page,
            "statement": ex.statement,
            "status": status,
            "issues": issues,
            "blocks": blocks,
        })

    counts = {s: sum(e["status"] == s for e in exercises)
              for s in ("complete", "partial", "missing")}
    unmatched = [{"path": f.path.as_posix(), "note": f.note} for f in a.unmatched()]
    return {
        "schema": SCHEMA,
        "meta": {
            "title": a.assignment.title if a.assignment else None,
            "assignment": a.assignment.path.relative_to(a.root).as_posix()
            if a.assignment else None,
            "exercises_source": a.exercises_source,
            "root": str(a.root),
            "verba_version": __version__,
        },
        "summary": {"exercises": len(exercises), **counts, "unmatched": len(unmatched)},
        "exercises": exercises,
        "unmatched": unmatched,
        "warnings": list(a.warnings),
    }


_MARK = {"complete": "OK ", "partial": "~  ", "missing": "-- "}


def report(document: dict) -> str:
    """Human-readable validation report (format in skills/.../validation.md)."""
    s = document["summary"]
    out = [
        (
            f"Exercises: {s['exercises']}  complete {s['complete']} · partial {s['partial']}"
            f" · missing {s['missing']} · unmatched files {s['unmatched']}"
        ),
    ]
    for ex in document["exercises"]:
        title = f"  {ex['title']}" if ex["title"] else ""
        out.append(f"  {_MARK[ex['status']]}{ex['number']:>3}{title}")
        for i in ex["issues"]:
            where = f" ({i['source']})" if "source" in i else ""
            out.append(f"         [{i['level']}] {i['message']}{where}")
    if document["unmatched"]:
        out.append("Unmatched:")
        out += [f"  {u['path']} - {u['note']}" for u in document["unmatched"]]
    if document["warnings"]:
        out.append("Warnings:")
        out += [f"  {w}" for w in document["warnings"]]
    return "\n".join(out)
