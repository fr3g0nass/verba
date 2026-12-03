# Estado del proyecto

**Versión:** 0.0.1 · **Fase actual:** 1 — Fundación (completada) · **Actualizado:** 2026-12-03

## Hecho
- Repositorio Git (`main`), `pyproject.toml` (hatchling, layout `src/`), venv local.
- Paquete `verba` con CLI mínima (`verba --version`). 2 tests pasan; ruff limpio.
- Skill `skills/verba/` v0: flujo de 6 fases + referencias de emparejamiento y validación.
- README, CHANGELOG, CONTRIBUTING, LICENSE (MIT), identidad y banner SVG.
- Decisiones: [0001](decisiones/0001-separacion-core-skill.md) Core/Skill ·
  [0002](decisiones/0002-dependencias.md) dependencias ·
  [0003](decisiones/0003-motor-pdf.md) Playwright ·
  [0004](decisiones/0004-referencias-diseno.md) referencias y licencias.

## No hecho (a propósito)
Motor de análisis, modelo de documento, plantillas HTML, generación de PDF,
ejemplo de actividad, capturas, GIFs. Chromium de Playwright **no** instalado aún.

## Fases
| Fase | Alcance | Estado |
|---|---|---|
| 1 | Fundación | ✅ |
| 2 | Análisis: extraer ejercicios del enunciado, inventario y emparejamiento de archivos (`verba analyze`) | ⏳ siguiente |
| 3 | Validación + modelo de documento JSON | — |
| 4 | Vista previa HTML, línea académica | — |
| 5 | PDF (Playwright), índice, cabecera/pie, saltos | — |
| 6 | Línea técnica, ejemplo, capturas, GIFs, release | — |

## Pendientes / riesgos
- Licencia AGPL de PyMuPDF: documentar antes de la primera release (ver 0002).
- Índice con números de página en Chromium: dos pasadas vs Paged.js (Fase 5).
- La carpeta local se llama `verva`; el paquete y la marca son `verba`.

## Estructura
```
verva/
├── src/verba/            Core (Python)
├── skills/verba/         Skill de Claude Code (SKILL.md + references/)
├── tests/
├── docs/                 Estado, identidad, decisiones (ADR)
├── assets/brand/         Banner
└── pyproject.toml · README.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE
```
