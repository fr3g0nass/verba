"""Verba command-line entry point.

Phase 1 only exposes ``--version``. Pipeline commands (analyze, preview,
build) arrive in later phases; see docs/ESTADO_PROYECTO.md.
"""

from __future__ import annotations

import argparse

from verba import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="verba",
        description="From raw work to refined documents.",
    )
    parser.add_argument("--version", action="version", version=f"verba {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
