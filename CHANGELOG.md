# Changelog

All notable changes to this project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [SemVer](https://semver.org/).

## [Unreleased]

## [0.3.0] — 2026-12-03

### Added
- `verba preview <folder>`: A4 HTML preview in the *academic* design line —
  configurable cover, contents, exercises in the teacher's order with
  statements and points, Markdown answers, numbered figures, numbered code
  listings with syntax highlighting, print CSS ready for PDF.
- Review mode (status, issues, source files, unassigned files) and `--final`
  mode; exercises without answers always remain visible.
- `verba.toml` for cover data, language and layout options (only filled fields
  are printed).
- Images embedded in DOCX are extracted into the preview's `assets/`.
- Interface and review messages in Spanish, Catalan and English, with language
  detection from the assignment.
- Dependencies: `markdown-it-py`, `pygments` (see decision 0007).

### Fixed
- The assignment title is read whole when it wraps onto two lines.
- Consecutive list items from DOCX form one compact list.

## [0.2.0] — 2026-12-03

### Added
- `verba validate <folder>`: per-exercise status `complete` / `partial` /
  `missing` with coded issues (requested screenshot absent, empty or
  unreadable files, code mentioned but not found).
- `verba model <folder>`: document model `verba.document/1` with each
  exercise's statement, points, status, issues and content blocks.
- Content readers: Markdown/TXT (UTF-8 or Windows-1252), DOCX → Markdown
  (headings, bold/italic, lists, tables, embedded images in place), PDF text,
  code with language, image dimensions.
- Skill: Validation phase uses `verba validate` / `verba model`; proofreading
  rules for editing the model.

### Fixed
- A document title such as "ACTIVITAT 4 – …" no longer hides the real
  "EXERCICI 1..3" headings: each keyword family is evaluated separately.
- Statements written on the heading line (`Exercici 2.- (tema)Realitza…`) are
  kept in the statement instead of becoming a huge title.

### Added
- `points` per exercise, parsed from headings like `EXERCICI 1 (2 punts)`.

## [0.1.0] — 2026-12-03

### Added
- `verba analyze <folder>`: detects the assignment PDF, extracts its exercises
  in order, classifies every file and matches it to an exercise by filename,
  parent folder or opening lines. Reports unmatched, unsupported and
  superseded (`-vN`) files. `--json` / `-o` output schema `verba.analysis/1`.
- Skill uses `verba analyze` for the Analysis phase.
- 35 new tests with synthetic PDF/DOCX fixtures.

## [0.0.1] — 2026-12-03

### Added
- Project foundation: `pyproject.toml`, `src/verba` package with a `--version` CLI.
- Claude Code skill `skills/verba/` (workflow, file matching, validation report).
- Docs: README, project status, brand proposal, architecture decision records.
- Brand banner (SVG) and MIT license.
