"""Verba command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from verba import __version__
from verba.analyze import Analysis, analyze


def _summary(a: Analysis) -> str:
    out = []
    if a.assignment:
        info = a.assignment
        out.append(
            f"Assignment: {info.path.relative_to(a.root).as_posix()} "
            f"({info.pages} pages, {len(info.exercises)} exercises, detection: {info.method})"
        )
    out.append(f"Exercises ({a.exercises_source}): {len(a.exercises)}")
    for ex in a.exercises:
        files = ", ".join(f.path.as_posix() for f in a.files_for(ex.number)) or "(no files)"
        title = f"  {ex.title}" if ex.title else ""
        out.append(f"  {ex.number:>3}{title}\n       {files}")
    unmatched = a.unmatched()
    if unmatched:
        out.append("Unmatched:")
        out += [f"  {f.path.as_posix()} - {f.note}" for f in unmatched]
    if a.warnings:
        out.append("Warnings:")
        out += [f"  {w}" for w in a.warnings]
    return "\n".join(out)


def _cmd_analyze(args: argparse.Namespace) -> int:
    root = Path(args.folder)
    if not root.is_dir():
        print(f"verba: not a folder: {root}", file=sys.stderr)
        return 2
    forced = Path(args.assignment) if args.assignment else None
    if forced is not None and not forced.resolve().is_relative_to(root.resolve()):
        print(f"verba: assignment must be inside {root}", file=sys.stderr)
        return 2

    result = analyze(root, forced)
    data = json.dumps(result.to_dict(), ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(data + "\n", encoding="utf-8")
    print(data if args.json else _summary(result))
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="verba", description="From raw work to refined documents."
    )
    parser.add_argument("--version", action="version", version=f"verba {__version__}")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("analyze", help="inventory a folder and match files to exercises")
    p.add_argument("folder", help="folder with the assignment and the student's files")
    p.add_argument("--assignment", help="path to the assignment PDF (skips auto-detection)")
    p.add_argument("--json", action="store_true", help="print the full analysis as JSON")
    p.add_argument("-o", "--output", help="also write the JSON analysis to this file")
    p.set_defaults(func=_cmd_analyze)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
