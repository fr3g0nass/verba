# Estado del proyecto

**Versión:** 0.3.0 · **Fase actual:** 4 — Vista previa HTML (completada) · **Actualizado:** 2026-12-03
**Repositorio:** https://github.com/fr3g0nass/verba

## Hecho
- **Fase 1:** Git + GitHub, `pyproject.toml`, paquete `verba`, skill v0, docs,
  identidad, decisiones 0001–0004.
- **Fase 2:** `verba analyze` (enunciado, ejercicios, inventario,
  emparejamiento). Ajustado con PDF reales. Decisión 0005.
- **Fase 3:** `verba validate` y `verba model` (`verba.document/1`). Decisión 0006.
- **Fase 4:** `verba preview` (línea académica). Decisión [0007](decisiones/0007-vista-previa-html.md).
  - `preview.py` + `templates/academic/` (Jinja2 + CSS de pantalla e impresión).
  - `highlight.py` (Pygments, paleta propia), `config.py` (`verba.toml`),
    `i18n.py` (es/ca/en + detección de idioma).
  - Modo revisión y modo `--final`; extracción de imágenes de DOCX; numeración
    de figuras y listados; capturas a tamaño real o reducidas a la columna.
  - Skill: fase de vista previa + `references/preview.md`.
  - 63 tests; ruff limpio. Revisión visual en navegador con dos ejemplos.

## No hecho (a propósito)
PDF, números de página en el índice, cabecera/pie, fuentes empaquetadas,
línea técnica, ejemplo en el repo, capturas para el README, GIFs.

## Fases
| Fase | Alcance | Estado |
|---|---|---|
| 1 | Fundación | ✅ |
| 2 | Análisis (`verba analyze`) | ✅ |
| 3 | Validación + modelo de documento (`verba validate`, `verba model`) | ✅ |
| 4 | Vista previa HTML, línea académica (`verba preview`) | ✅ |
| 5 | PDF con Playwright tras aprobación (`verba build`): números de página en el índice, cabecera/pie, fuentes empaquetadas, comprobación visual de páginas | ⏳ siguiente |
| 6 | Línea técnica, ejemplo, capturas, GIFs, release | — |

## Pendientes / riesgos
- La vista previa carga las fuentes de Google Fonts (sin red: fuentes del
  sistema). Empaquetarlas en Fase 5 para un PDF reproducible.
- En pantalla el cuerpo es una hoja continua; la paginación real se verá en el PDF.
- Probado con 2 enunciados reales en catalán; faltan muestras en castellano y
  con subapartados (a, b, 2.1), que aún no se separan.
- Detección de "pide captura/código" por palabras clave.
- Los avisos técnicos del motor (warnings) siguen en inglés.
- Licencia AGPL de PyMuPDF: documentar antes de la primera release (0002).
- La carpeta local se llama `verva`; paquete y marca son `verba`.

## Estructura
```
verva/
├── src/verba/            cli · analyze · assignment · naming · content · validate ·
│                         document · preview · highlight · config · i18n
│   └── templates/academic/   document.html.j2 · style.css
├── skills/verba/         SKILL.md + references/ (file-matching, validation, preview)
├── tests/                conftest (fixtures) + tests por módulo
├── docs/                 estado, identidad, decisiones (0001–0007)
├── assets/brand/
└── pyproject.toml · README.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE
```
