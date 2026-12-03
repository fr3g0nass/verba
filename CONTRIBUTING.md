# Contributing to Verba

Thanks for your interest. Verba is pre-alpha, so the shape of things still moves.

## Setup

```bash
python -m venv .venv
.venv/Scripts/activate        # or: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Ground rules

- **Core and Skill stay separate.** `src/verba` must not depend on Claude Code.
- **No new dependency without a reason.** Add or update a record in
  `docs/decisiones/` explaining why the standard library or an existing
  dependency is not enough.
- **Never commit real student work.** Use synthetic examples only.
- **Don't document unfinished features as done.** README and roadmap must match
  reality.
- Update `CHANGELOG.md` under *Unreleased* and, for phase-level changes,
  `docs/ESTADO_PROYECTO.md`.

## Commits

Short imperative subject (`Add exercise matcher`), body explaining *why* when
not obvious.
