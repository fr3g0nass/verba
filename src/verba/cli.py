"""Verba command-line entry point.

    verba analyze  <folder>   inventory + file-to-exercise matching
    verba validate <folder>   completeness report (complete / partial / missing)
    verba model    <folder>   full document model JSON for the skill/renderer
    verba preview  <folder>   HTML preview for review
    verba build    <folder>   final A4 PDF, printed with a local Chromium browser
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from verba import __version__, document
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


def _run_analysis(args: argparse.Namespace) -> Analysis | None:
    root = Path(args.folder)
    if not root.is_dir():
        print(f"verba: not a folder: {root}", file=sys.stderr)
        return None
    forced = Path(args.assignment) if args.assignment else None
    if forced is not None and not forced.resolve().is_relative_to(root.resolve()):
        print(f"verba: assignment must be inside {root}", file=sys.stderr)
        return None
    return analyze(root, forced)


def _emit(args: argparse.Namespace, data: dict, text: str) -> int:
    dumped = json.dumps(data, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(dumped + "\n", encoding="utf-8")
    print(dumped if args.json else text)
    return 0


def _cmd_analyze(args: argparse.Namespace) -> int:
    a = _run_analysis(args)
    return 2 if a is None else _emit(args, a.to_dict(), _summary(a))


def _cmd_validate(args: argparse.Namespace) -> int:
    a = _run_analysis(args)
    if a is None:
        return 2
    doc = document.build(a)
    return _emit(args, doc, document.report(doc))


def _cmd_model(args: argparse.Namespace) -> int:
    args.json = args.json or not args.output
    a = _run_analysis(args)
    if a is None:
        return 2
    doc = document.build(a)
    return _emit(args, doc, f"Document model written to {args.output}")


def _load_document(args: argparse.Namespace):
    """(document, config, activity root) from --model or a fresh analysis; None on error."""
    from verba import config as config_mod

    root = Path(args.folder)
    if args.model:
        doc = json.loads(Path(args.model).read_text(encoding="utf-8"))
        if doc.get("schema") != document.SCHEMA:
            print(f"verba: {args.model} is not a {document.SCHEMA} model", file=sys.stderr)
            return None
    else:
        a = _run_analysis(args)
        if a is None:
            return None
        doc = document.build(a)
        root = a.root
    cfg_path = Path(args.config) if args.config else root / config_mod.CONFIG_NAME
    if args.config and not cfg_path.is_file():
        print(f"verba: config not found: {cfg_path}", file=sys.stderr)
        return None
    return doc, config_mod.load(cfg_path), root


def _cmd_preview(args: argparse.Namespace) -> int:
    from verba import preview

    loaded = _load_document(args)
    if loaded is None:
        return 2
    doc, cfg, root = loaded
    out = Path(args.output) if args.output else root / "out" / "preview"
    try:
        index = preview.write(doc, out, cfg, mode="final" if args.final else "review")
    except ValueError as exc:
        print(f"verba: {exc}", file=sys.stderr)
        return 2
    print(f"Preview written to {index}")
    return 0


def _cmd_build(args: argparse.Namespace) -> int:
    from verba import pdf

    loaded = _load_document(args)
    if loaded is None:
        return 2
    doc, cfg, root = loaded
    missing = [str(e["number"]) for e in doc["exercises"] if e["status"] == "missing"]
    if missing and not args.allow_incomplete:
        print(f"verba: exercises without answers: {', '.join(missing)}; "
              "use --allow-incomplete to build anyway", file=sys.stderr)
        return 2
    target = Path(args.output) if args.output else root / "out" / f"{root.resolve().name}.pdf"
    if target.suffix.lower() != ".pdf":
        print(f"verba: output must be a .pdf file: {target}", file=sys.stderr)
        return 2
    work = target.resolve().parent / "build"
    try:
        result = pdf.render(doc, target, work, cfg, browser=args.browser)
    except (pdf.PdfError, ValueError) as exc:
        print(f"verba: {exc}", file=sys.stderr)
        return 2
    print(f"PDF written to {result.pdf} ({result.pages} pages)")
    if missing:
        print(f"warning: exercises without answers: {', '.join(missing)}")
    if not result.stable:
        print("warning: contents page numbers did not settle; check the contents page")
    for problem in result.font_problems:
        print(f"warning: {problem}")
    return 1 if result.font_problems else 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        prog="verba", description="From raw work to refined documents."
    )
    parser.add_argument("--version", action="version", version=f"verba {__version__}")
    sub = parser.add_subparsers(dest="command")

    for name, func, help_text in (
        ("analyze", _cmd_analyze, "inventory a folder and match files to exercises"),
        ("validate", _cmd_validate, "report complete / partial / missing exercises"),
        ("model", _cmd_model, "build the document model JSON (stdout or -o file)"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("folder", help="folder with the assignment and the student's files")
        p.add_argument("--assignment", help="path to the assignment PDF (skips auto-detection)")
        p.add_argument("--json", action="store_true", help="print JSON instead of a summary")
        p.add_argument("-o", "--output", help="also write the JSON to this file")
        p.set_defaults(func=func)

    p = sub.add_parser("preview", help="render the HTML preview (out/preview/index.html)")
    p.add_argument("folder", help="activity folder (also where verba.toml is looked up)")
    p.add_argument("--model", help="render this verba.document/1 JSON (e.g. after proofreading)")
    p.add_argument("--assignment", help="path to the assignment PDF (when no --model)")
    p.add_argument("--config", help="settings file (default: <folder>/verba.toml)")
    p.add_argument("-o", "--output", help="output folder (default: <folder>/out/preview)")
    p.add_argument("--final", action="store_true", help="hide review marks (as in the PDF)")
    p.set_defaults(func=_cmd_preview)

    p = sub.add_parser("build", help="print the final A4 PDF (after the preview is approved)")
    p.add_argument("folder", help="activity folder (also where verba.toml is looked up)")
    p.add_argument("--model", help="build this verba.document/1 JSON (the approved one)")
    p.add_argument("--assignment", help="path to the assignment PDF (when no --model)")
    p.add_argument("--config", help="settings file (default: <folder>/verba.toml)")
    p.add_argument("-o", "--output", help="PDF path (default: <folder>/out/<folder>.pdf)")
    p.add_argument("--browser", help="Chromium-based browser executable (Edge, Chrome)")
    p.add_argument("--allow-incomplete", action="store_true",
                   help="build even if some exercises have no answer")
    p.set_defaults(func=_cmd_build)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
