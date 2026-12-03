# Changelog

All notable changes to this project are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [SemVer](https://semver.org/).

## [Unreleased]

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
