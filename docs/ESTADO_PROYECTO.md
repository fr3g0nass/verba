# Estado del proyecto

**Versión:** 0.4.0 (sin commit) · **Fase actual:** 5 completada, pendiente de revisión · **Actualizado:** 2026-12-03
**Repositorio:** https://github.com/fr3g0nass/verba

## Hecho
- **Fase 1:** Git + GitHub, `pyproject.toml`, paquete `verba`, skill v0, docs,
  identidad, decisiones 0001–0004.
- **Fase 2:** `verba analyze` (enunciado, ejercicios, inventario,
  emparejamiento). Ajustado con PDF reales. Decisión 0005.
- **Fase 3:** `verba validate` y `verba model` (`verba.document/1`). Decisión 0006.
- **Fase 4:** `verba preview` (modo revisión y final). Decisión 0007.
- **Cierre del diseño:** sistema editorial definitivo. Decisión
  [0008](decisiones/0008-sistema-editorial.md), especificación
  [SISTEMA_VISUAL.md](SISTEMA_VISUAL.md).
  - Plantilla `templates/editorial/`, fuentes IBM Plex incluidas (OFL, `NOTICE.md`).
  - Cabeceras, folios y marcador lateral con cajas de margen y páginas con nombre.
  - Índice con páginas reales (dos pasadas) y anexo de archivos.
  - `verba/text.py`: UTF-16, CP850, normalización de texto de PDF/DOCX.
  - Escape de Markdown en DOCX; título de ejercicio en la línea siguiente.
  - Evidencias colocadas tras su apartado cuando el nombre del archivo lo declara.
  - `tools/proof.py`: PDF con Edge/Chrome + imágenes por página + control de fuentes.
  - 81 tests; ruff limpio. Revisión visual página a página con dos casos
    (ACTIVITAT 4 en catalán con capturas; práctica de Python en castellano sin capturas).
- **Fase 5:** `verba build` (PDF final). Decisión [0009](decisiones/0009-pdf-navegador-local.md).
  - `verba/pdf.py`: navegador local (Edge/Chrome/Chromium) en headless, pasadas
    hasta estabilizar el índice (máx. 3), control de fuentes.
  - Búsqueda: `--browser` → `VERBA_BROWSER` → rutas conocidas → `PATH`.
  - Ejercicios `missing` bloquean el PDF salvo `--allow-incomplete`.
  - Se retira `playwright`; `tools/proof.py` reutiliza `verba.pdf`.
  - Skill: paso 6 con `verba build` y `references/build.md`.
  - 88 tests (uno de integración con navegador real, se salta si no hay); ruff limpio.

## No hecho (a propósito)
Línea técnica separada (el sistema único cubre ambos usos), ejemplo en el repo,
capturas para el README, GIFs.

## Fases
| Fase | Alcance | Estado |
|---|---|---|
| 1 | Fundación | ✅ |
| 2 | Análisis (`verba analyze`) | ✅ |
| 3 | Validación + modelo de documento (`verba validate`, `verba model`) | ✅ |
| 4 | Vista previa HTML (`verba preview`) | ✅ |
| 4b | Sistema editorial definitivo | ✅ |
| 5 | PDF tras aprobación (`verba build`) con navegador local | ✅ (pendiente de commit) |
| 6 | Ejemplo público, capturas, GIFs, release | ⏳ siguiente |

## Pendientes / riesgos
- En pantalla la vista previa no está paginada; la paginación real solo se ve en el PDF.
- `verba build` depende de los flags de Chromium (`--headless=new`, `--print-to-pdf`).
- La aprobación la garantiza la skill, no el motor: `verba build` no comprueba que el modelo sea el aprobado.
- Las capturas sin apartado en el nombre del archivo van al final de la respuesta.
- La detección de «pide captura/código» es por palabras clave.
- Subapartados del enunciado (a, b) se muestran, pero no se separan en el modelo.
- Licencia AGPL de PyMuPDF: documentar antes de la primera release (0002).
- La carpeta local se llama `verva`; paquete y marca son `verba`.

## Estructura
```
verva/
├── src/verba/            cli · analyze · assignment · naming · content · text ·
│                         validate · document · preview · pdf · highlight · config · i18n
│   └── templates/        editorial/ (document.html.j2, style.css) · fonts/ (IBM Plex + licencia)
├── skills/verba/         SKILL.md + references/ (file-matching, validation, preview)
├── tools/proof.py        prueba visual: PDF + páginas en imagen + fuentes
├── tests/                conftest (fixtures) + tests por módulo
├── docs/                 estado, identidad, sistema visual, decisiones (0001–0009)
├── assets/brand/
└── pyproject.toml · README.md · CHANGELOG.md · CONTRIBUTING.md · LICENSE · NOTICE.md
```
