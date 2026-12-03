"""Per-activity settings from ``verba.toml`` (optional).

Example::

    language = "ca"            # es | ca | en  (default: detected)

    [cover]
    title   = "Activitat 4 - Perfils mòbils"   # default: assignment title
    subtitle = ""
    subject = "Sistemes operatius en xarxa"
    course  = "SMX 2"
    group   = "B"
    student = "Nom Cognom"
    teacher = ""
    school  = "Institut ..."
    date    = "3 de desembre de 2026"

    [layout]
    exercise_page_break = true    # start every exercise on a new page
    show_statements     = true    # print the teacher's statement above each answer
    annex_files         = true    # closing annex listing the submitted files

Only what the user writes here appears on the cover: nothing is guessed.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_NAME = "verba.toml"
COVER_KEYS = ("title", "subtitle", "subject", "course", "group", "student", "teacher",
              "school", "date")
LANGUAGES = ("es", "ca", "en")


@dataclass
class Config:
    language: str | None = None
    cover: dict[str, str] = field(default_factory=dict)
    exercise_page_break: bool = True
    show_statements: bool = True
    annex_files: bool = True
    warnings: list[str] = field(default_factory=list)


def load(path: Path | None) -> Config:
    cfg = Config()
    if path is None or not path.is_file():
        return cfg
    with path.open("rb") as fh:
        data = tomllib.load(fh)

    lang = data.pop("language", None)
    if lang is not None:
        if lang in LANGUAGES:
            cfg.language = lang
        else:
            cfg.warnings.append(f"language '{lang}' not supported; use one of {LANGUAGES}")

    for key, value in data.pop("cover", {}).items():
        if key not in COVER_KEYS:
            cfg.warnings.append(f"unknown cover field '{key}'")
        elif str(value).strip():
            cfg.cover[key] = str(value).strip()

    layout = data.pop("layout", {})
    cfg.exercise_page_break = bool(layout.pop("exercise_page_break", True))
    cfg.show_statements = bool(layout.pop("show_statements", True))
    cfg.annex_files = bool(layout.pop("annex_files", True))
    cfg.warnings += [f"unknown layout option '{k}'" for k in layout]
    cfg.warnings += [f"unknown setting '{k}'" for k in data]
    return cfg
