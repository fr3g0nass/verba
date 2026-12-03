<p align="center">
  <img src="assets/brand/banner.svg" alt="Verba — From raw work to refined documents." width="100%">
</p>

<p align="center">
  <strong>An open-source document generation toolkit powered by Claude Code.</strong>
</p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-pre--alpha-5B5BF7">
  <img alt="python" src="https://img.shields.io/badge/python-3.11%2B-16181D">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-16181D">
</p>

---

> **Pre-alpha.** Analysis, validation and the document model work today;
> **HTML preview and PDF generation do not exist yet.** See [Roadmap](#roadmap).

## What Verba does

You hand Verba a folder with an assignment and your raw work:

```
practica-3/
├── enunciado.pdf          ← the teacher's statement
├── ejercicio-01.png
├── ejercicio-01.md
├── ejercicio-02.docx
├── ejercicio-03.py
└── ejercicio-03-final.png
```

Verba reads the statement, matches every file to its exercise, keeps the
teacher's order, flags anything missing, polishes your prose without changing
what you said — and lays it all out as a clean A4 PDF.

**It never invents answers.** A missing exercise is reported, not written.

## How it works

```
ANALYSIS → ORGANIZATION → VALIDATION → PREVIEW (HTML) → APPROVAL → FINAL PDF
```

Nothing final is produced until you approve the HTML preview.

Verba has two parts, kept deliberately separate:

| Part            | What it is                                    | Where             |
|-----------------|-----------------------------------------------|-------------------|
| **Verba Core**  | Python engine: reading, matching, rendering.  | `src/verba/`      |
| **Verba Skill** | Claude Code skill that orchestrates the flow. | `skills/verba/`   |

The engine is usable without Claude Code; the skill is the conversational layer
(classification of ambiguous files, prose editing, approval).

## Installation

Requires Python 3.11+.

```bash
git clone https://github.com/fr3g0nass/verba.git && cd verba
python -m venv .venv
# Windows: .venv\Scripts\activate   ·   macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

PDF rendering (not yet implemented) will additionally need Chromium:

```bash
playwright install chromium
```

## Usage

```bash
verba analyze path/to/practica-3          # human-readable summary
verba analyze path/to/practica-3 --json   # full analysis (schema verba.analysis/1)
```

```
Assignment: enunciado.pdf (2 pages, 4 exercises, detection: keyword)
Exercises (assignment): 4
    1  Modelo entidad-relacion
       ejercicio-01.md, ejercicio-01.png
    2  Normalizacion
       ejercicio-02.docx, ejercicio-02/captura.png
  ...
Unmatched:
  notas.txt - no exercise reference found
```

Files are matched by name (`ejercicio-01`, `ex2.1`, `exercici_3b`…), by the
folder they sit in, or by an explicit mention in their first lines. Nothing in
the input folder is modified.

```bash
verba validate path/to/practica-3                     # complete / partial / missing
verba model path/to/practica-3 -o document.json      # document model (verba.document/1)
```

```
Exercises: 3  complete 1 · partial 1 · missing 1 · unmatched files 0
  OK     2
  ~      1
         [warning] the statement asks for a screenshot; none found
  --     3
         [warning] no files matched this exercise
```

The document model holds every exercise with its statement, status and content
blocks (text from MD/TXT/DOCX/PDF, code, screenshots, images embedded in DOCX).
Verba checks that work is *present*, never whether it is *correct*.

### Using the skill in Claude Code

Copy or symlink `skills/verba/` into your skills directory
(`~/.claude/skills/verba` for all projects, or `.claude/skills/verba` inside a
project), then ask Claude Code to *"turn this folder into a Verba document"*.

## Roadmap

- [x] **Phase 1 — Foundation:** architecture, repo layout, skill v0, docs.
- [x] **Phase 2 — Analysis:** read assignment PDF, extract exercises, inventory and match files.
- [x] **Phase 3 — Validation & model:** completeness report, document model (JSON).
- [ ] **Phase 4 — Preview:** HTML rendering with the *academic* design line.
- [ ] **Phase 5 — PDF:** Playwright rendering, TOC, headers/footers, page breaks.
- [ ] **Phase 6 — Technical design line**, example activity, screenshots, demo GIFs.

Full status lives in [`docs/ESTADO_PROYECTO.md`](docs/ESTADO_PROYECTO.md).

## Design

Two planned editorial lines: **academic** (calm serif reading, classic
hierarchy) and **technical** (grid-led, code-forward). Both A4, with numbered
figures, readable code blocks, automatic table of contents and controlled page
breaks. Brand notes: [`docs/IDENTIDAD.md`](docs/IDENTIDAD.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Technical decisions are recorded in
[`docs/decisiones/`](docs/decisiones/).

## License

[MIT](LICENSE).
