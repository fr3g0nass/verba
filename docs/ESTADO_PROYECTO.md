# Estado del proyecto

**Versión:** 0.2.0 · **Fase actual:** 3 — Validación y modelo (completada) · **Actualizado:** 2026-12-03
**Repositorio:** https://github.com/fr3g0nass/verba

## Hecho
- **Fase 1:** Git + GitHub, `pyproject.toml`, paquete `verba`, skill v0, docs,
  identidad, decisiones 0001–0004.
- **Fase 2:** `verba analyze` (enunciado, ejercicios, inventario,
  emparejamiento). Ajustado con PDF reales. Decisión 0005.
- **Fase 3:** `verba validate` y `verba model`.
  - `content.py`: lectores MD/TXT/DOCX/PDF/código/imagen → bloques.
  - `validate.py`: completo / parcial / falta con incidencias codificadas.
  - `document.py`: modelo `verba.document/1` + informe de texto.
  - Skill: fase de validación y reglas de corrección. Decisión [0006](decisiones/0006-modelo-documento.md).
  - 47 tests; ruff limpio.

## No hecho (a propósito)
Plantillas HTML, extracción de imágenes de DOCX, PDF, ejemplo, capturas, GIFs.
Chromium no instalado.

## Fases
| Fase | Alcance | Estado |
|---|---|---|
| 1 | Fundación | ✅ |
| 2 | Análisis (`verba analyze`) | ✅ |
| 3 | Validación + modelo de documento (`verba validate`, `verba model`) | ✅ |
| 4 | Vista previa HTML (línea académica) desde el modelo: portada, índice, ejercicios, figuras numeradas, código; extracción de imágenes DOCX (`verba preview`) | ⏳ siguiente |
| 5 | PDF (Playwright), números de página en el índice, cabecera/pie, saltos (`verba build`) | — |
| 6 | Línea técnica, ejemplo, capturas, GIFs, release | — |

## Pendientes / riesgos
- Probado con 2 enunciados reales en catalán. Faltan muestras en castellano y
  con subapartados.
- Subapartados (a, b, 2.1) no se separan aún.
- Detección de "pide captura/código" por palabras clave: puede fallar.
- Licencia AGPL de PyMuPDF: documentar antes de la primera release (0002).
- Índice con números de página en Chromium: dos pasadas vs Paged.js (Fase 5).
- La carpeta local se llama `verva`; paquete y marca son `verba`.

## Estructura
```
verva/
├── src/verba/            cli · analyze · assignment · naming · content · validate · document
├── skills/verba/         SKILL.md + references/ (file-matching, validation)
├── tests/                conftest (fixtures) + tests por módulo
├── docs/                 estado, identidad, decisiones (0001–0006)
├── assets/brand/
└── pyproject.toml · README.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE
```
