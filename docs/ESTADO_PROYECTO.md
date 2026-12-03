# Estado del proyecto

**Versión:** 0.1.0 · **Fase actual:** 2 — Análisis (completada) · **Actualizado:** 2026-12-03
**Repositorio:** https://github.com/fr3g0nass/verba

## Hecho
- **Fase 1:** Git + GitHub, `pyproject.toml`, paquete `verba`, skill v0, docs,
  identidad, decisiones 0001–0004.
- **Fase 2:** `verba analyze <carpeta> [--assignment PDF] [--json] [-o archivo]`
  - `naming.py`: identificadores de ejercicio en nombres/carpetas/texto, versiones `-vN`.
  - `assignment.py`: ejercicios del enunciado (encabezados con palabra clave o secuencia numerada).
  - `analyze.py`: inventario, roles, detección del enunciado, emparejamiento,
    `superseded`, `unmatched` con motivo, JSON `verba.analysis/1`.
  - Skill actualizada para usar el comando. Decisión [0005](decisiones/0005-deteccion-ejercicios.md).
  - 39 tests (fixtures PDF/DOCX generados en el test); ruff limpio.
  - Ajustado tras probar con PDF reales: familias de palabras clave, `points`,
    enunciado en la línea del encabezado.

## No hecho (a propósito)
Informe de completitud, modelo de documento, extracción del texto de las
respuestas, plantillas HTML, PDF, ejemplo, capturas, GIFs. Chromium no instalado.

## Fases
| Fase | Alcance | Estado |
|---|---|---|
| 1 | Fundación | ✅ |
| 2 | Análisis (`verba analyze`) | ✅ |
| 3 | Validación (completo/parcial/falta) + modelo de documento JSON con el contenido de las respuestas | ⏳ siguiente |
| 4 | Vista previa HTML, línea académica | — |
| 5 | PDF (Playwright), índice, cabecera/pie, saltos | — |
| 6 | Línea técnica, ejemplo, capturas, GIFs, release | — |

## Pendientes / riesgos
- Probado con 2 enunciados reales + 3 PDF no-enunciado (ver 0005). Faltan más
  muestras: enunciados en castellano y con subapartados.
- Subapartados (a, b, 2.1) no se separan aún en el enunciado.
- Licencia AGPL de PyMuPDF: documentar antes de la primera release (0002).
- Índice con números de página en Chromium: dos pasadas vs Paged.js (Fase 5).
- La carpeta local se llama `verva`; paquete y marca son `verba`.

## Estructura
```
verva/
├── src/verba/            cli · analyze · assignment · naming
├── skills/verba/         SKILL.md + references/
├── tests/                conftest (fixtures) + tests por módulo
├── docs/                 estado, identidad, decisiones (0001–0005)
├── assets/brand/
└── pyproject.toml · README.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE
```
