# 0009 — PDF final con el navegador local (`verba build`)

- **Estado:** aceptada · 2026-12-03 · cierra la parte abierta de 0003

## Decisión
`verba build` imprime el HTML en modo final con un navegador Chromium ya
instalado (Edge, Chrome o Chromium) en modo *headless* (`--print-to-pdf`).
Se elimina la dependencia `playwright`.

- **Mismo motor que la vista previa:** lo que se aprueba es lo que se imprime
  (requisito de 0003), y es el flujo con el que se validó página a página el
  sistema editorial (0008, `tools/proof.py`).
- **Sin descargas:** Edge viene con Windows; no hace falta
  `playwright install chromium` (~150 MB) ni una dependencia que no se usaba.
- **Índice con páginas reales:** dos pasadas (máximo 3): imprimir → leer con
  PyMuPDF la página de cada destino interno → reinyectar. Se descarta Paged.js.
- **Control de fuentes:** tras imprimir se comprueba que solo hay IBM Plex
  incrustada y ningún glifo Type3; si no, aviso y código de salida 1.

## Búsqueda del navegador
`--browser` → variable `VERBA_BROWSER` → rutas conocidas (Windows, Linux,
macOS) → `PATH`. Si no hay ninguno, error claro sin PDF.

## Salvaguardas
- Ejercicios sin respuesta (`missing`) bloquean el PDF salvo `--allow-incomplete`.
- La aprobación sigue siendo responsabilidad de la skill: `verba build` solo se
  ejecuta tras un «sí» explícito a la vista previa vigente.

## Consecuencias
- Requiere un navegador Chromium instalado; Firefox/Safari no sirven.
- Los flags de Chromium pueden cambiar entre versiones: están en un solo sitio
  (`verba/pdf.py`) y un test de integración los cubre cuando hay navegador.
- `tools/proof.py` reutiliza `verba.pdf` y solo añade imágenes por página.
