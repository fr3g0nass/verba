"""Completeness check per exercise.

Judges *presence*, never correctness:

- ``missing``  — no file matched the exercise.
- ``partial``  — material exists but something the statement explicitly asks
  for is absent (a screenshot), or every answer file is empty/unreadable.
- ``complete`` — otherwise.

Issues carry a stable ``code`` (for translation by the skill), a ``level``
(``warning`` makes the exercise partial, ``info`` does not) and a message.
"""

from __future__ import annotations

import re

from verba.naming import fold

_SCREENSHOT_RE = re.compile(
    r"captur|screenshot|pantallazo|(?:imatge|imagen|image) de (?:la )?pantalla|evidenci"
)
_CODE_RE = re.compile(
    r"\b(?:programa|script|codi|codigo|code|implementa\w*|consultas? sql|query)\b"
)


def _issue(code: str, level: str, message: str, source: str | None = None) -> dict:
    issue = {"code": code, "level": level, "message": message}
    if source:
        issue["source"] = source
    return issue


def check(statement: str, blocks: list[dict]) -> tuple[str, list[dict]]:
    """Return ``(status, issues)`` for one exercise."""
    if not blocks:
        return "missing", [_issue("no_files", "warning", "no files matched this exercise")]

    issues = [
        _issue("unreadable_file", "warning", b["message"], b["source"])
        for b in blocks if b["type"] == "error"
    ]
    kinds = {b["type"] for b in blocks}
    texts = [b for b in blocks if b["type"] == "text"]
    for b in texts:
        if not b["text"].strip():
            issues.append(_issue("empty_file", "info", "file has no text", b["source"]))

    if kinds <= {"text", "error"} and not any(b["text"].strip() for b in texts):
        issues.append(_issue("no_content", "warning", "all matched files are empty or unreadable"))

    wanted = fold(statement)
    if _SCREENSHOT_RE.search(wanted) and not kinds & {"image", "embedded_image"}:
        issues.append(_issue(
            "screenshot_requested", "warning",
            "the statement asks for a screenshot; none found",
        ))
    has_fenced_code = any("```" in b["text"] for b in texts)
    if _CODE_RE.search(wanted) and "code" not in kinds and not has_fenced_code:
        issues.append(_issue(
            "code_requested", "info",
            "the statement mentions code; no code file found (it may be inside the answer)",
        ))

    status = "partial" if any(i["level"] == "warning" for i in issues) else "complete"
    return status, issues
