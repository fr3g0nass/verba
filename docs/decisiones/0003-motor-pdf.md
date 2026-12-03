# 0003 — Motor de PDF: Playwright (Chromium)

- **Estado:** sustituida en lo práctico por [0009](0009-pdf-navegador-local.md):
  se mantiene Chromium, pero el navegador local y no Playwright · 2026-12-03

## Opciones
- **WeasyPrint:** el mejor soporte de CSS Paged Media (`@page`, contadores,
  `string-set`, `target-counter` para números de página en el índice). Lo usa
  `janus-tiu/pdf-design-skills`. Pero en **Windows exige GTK/Pango** instalado
  aparte, y el usuario principal trabaja en Windows. Sin JavaScript.
- **Playwright + Chromium:** `pip install` + `playwright install chromium`, sin
  dependencias nativas del sistema. **El mismo motor renderiza la vista previa
  HTML y el PDF** → lo que se aprueba es lo que se imprime. Soporta `@page size`
  y márgenes, `break-before/after/inside`, cabecera/pie nativos con número de
  página. Carece de `target-counter` y cajas de margen CSS.

## Decisión
Playwright. Para el índice con números de página: renderizado en dos pasadas
(generar PDF → leer con PyMuPDF en qué página cae cada título → reinyectar),
o Paged.js como polyfill si la primera opción resulta frágil. Se decide en Fase 5.

## Consecuencias
- Descarga de Chromium (~150 MB) en la primera instalación.
- La paridad vista previa/PDF es un requisito del flujo de aprobación, y esta
  opción la cumple por construcción.
