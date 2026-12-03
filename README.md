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

> **Pre-alpha.** Analysis, validation, the document model and the HTML preview
> and the final PDF work today. See [Roadmap](#roadmap).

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

The final PDF is printed with a Chromium-based browser already on your
machine (Microsoft Edge, which ships with Windows, Google Chrome or Chromium).
Nothing else is downloaded.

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

```bash
verba preview path/to/practica-3                 # out/preview/index.html (review mode)
verba preview path/to/practica-3 --final         # without review marks, as the PDF will be
verba preview path/to/practica-3 --model document.json   # render an edited model
```

Once the preview is approved:

```bash
verba build path/to/practica-3 --model document.json     # out/practica-3.pdf
verba build path/to/practica-3 -o entrega.pdf --browser "C:/path/to/chrome.exe"
```

`build` prints the final layout (no review marks) and fills the contents with
real page numbers. It refuses to build while an exercise has no answer, unless
you pass `--allow-incomplete`; the browser can also be set with `VERBA_BROWSER`.

The preview is an A4 editorial layout: cover, contents, exercises in the
teacher's order with their statements, numbered figures and code listings with
syntax highlighting. Review mode adds status notes, issues and source files.
Cover details come from an optional `verba.toml` in the activity folder; only
the fields you fill in are printed:

```toml
[cover]
student = "Laia Ferrer Soler"
subject = "Programación"
course  = "1.º DAW"
date    = "3 de diciembre de 2026"
```

### Using the skill in Claude Code

Copy or symlink `skills/verba/` into your skills directory
(`~/.claude/skills/verba` for all projects, or `.claude/skills/verba` inside a
project), then ask Claude Code to *"turn this folder into a Verba document"*.

## Roadmap

- [x] **Phase 1 — Foundation:** architecture, repo layout, skill v0, docs.
- [x] **Phase 2 — Analysis:** read assignment PDF, extract exercises, inventory and match files.
- [x] **Phase 3 — Validation & model:** completeness report, document model (JSON).
- [x] **Phase 4 — Preview:** HTML rendering in the Verba editorial system.
- [x] **Phase 5 — PDF:** `verba build` with the local Chromium browser, real contents page numbers, font check.
- [ ] **Phase 6 — Release:** example activity, screenshots, demo GIFs.

Full status lives in [`docs/ESTADO_PROYECTO.md`](docs/ESTADO_PROYECTO.md).

## Design

One editorial system for every subject: a technical dossier set like a book.
IBM Plex Serif for reading, Plex Sans and Condensed for structure, Plex Mono for
code, a single indigo accent. Exercise numbers, labels and apartat letters hang
in a 32 mm zone beside the reading column, so the teacher's "a)" and the
student's "a" line up; every exercise has a fixed edge marker, and the cover
holds a drawing-style title block. Screenshots are sized by their real
proportions (never enlarged), tables and code listings are numbered, and the
contents carry real page numbers.

Full specification: [`docs/SISTEMA_VISUAL.md`](docs/SISTEMA_VISUAL.md).
Design proofs (PDF + page images through a local Edge/Chrome):

```bash
python tools/proof.py path/to/practica-3
```

Brand notes: [`docs/IDENTIDAD.md`](docs/IDENTIDAD.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Technical decisions are recorded in
[`docs/decisiones/`](docs/decisiones/).

## License

[MIT](LICENSE). Bundled IBM Plex fonts are under the SIL Open Font License 1.1;
see [NOTICE.md](NOTICE.md).
