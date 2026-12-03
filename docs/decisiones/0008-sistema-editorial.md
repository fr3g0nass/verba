# 0008 — Sistema editorial definitivo

- **Estado:** aceptada · 2026-12-03 · sustituye a la plantilla de 0007 (la
  arquitectura de vista previa de 0007 sigue vigente)

## Skills y referencias revisadas

| Referencia | Disponible | Licencia | Dependencias | Valor para Verba |
|---|---|---|---|---|
| Frontend Design (Anthropic) | Sí, plugin instalado | Apache-2.0 | ninguna | **Usada** como proceso: plan de tokens, revisión contra el encargo, lista de rasgos de diseño generado por IA, autocrítica con capturas |
| `janus-tiu/pdf-design-skills` | No (no instalada) | MIT, © 2026 Janus Tiu | WeasyPrint, Poppler, fuentes por script | Conocimiento: control de calidad página a página con imágenes. Sus 5 plantillas (Letter, folios a mano, sin código ni índice paginado) no encajan |
| `jamditis/claude-skills-journalism` · `pdf-design` | No | MIT, © 2025 Joe Amditis | Chromium headless, Poppler | Conocimiento: mismo motor que Verba (Chromium), reglas de pie sin solapamiento, «recortar contenido antes que añadir espacio». Estética de informe institucional, no aplicable |
| `mxyhi/ok-skills` · `minimax-pdf` | No existe en ese repositorio; el original es `MiniMax-AI/skills` | MIT, © 2026 MiniMax | reportlab, pypdf, Node 18, Playwright | Conocimiento: un único acento con frecuencia limitada, imágenes que solo se reducen. Su portada «académica» (primera palabra en color) es justo un rasgo de IA |

No se instala ninguna: se solapan entre sí, traen dependencias que Verba no
necesita y ninguna resuelve el caso (entregas con enunciado, apartados, capturas
y código). No se ha copiado código ni recursos de ninguna.

## Revisión de las propuestas A, B y C

- **A «Manual»**: retícula con títulos laterales clara, pero identidad atada a
  PowerShell (color) y un «04» gigante decorativo. Se conserva la zona colgante.
- **B «Memòria»**: la mejor lectura (serif, pies, índice con guías). Se conserva
  la tipografía de libro, las láminas y el índice paginado; se descarta el
  número romano decorativo y el exceso de versalitas.
- **C «Dossier»**: la mejor estructura para corregir (cajetín, pestañas,
  apartados como requisitos, registro de evidencias). Se conservan cajetín,
  marcador lateral y hechos por ejercicio; se descarta el amarillo marcador y la
  imagen de portada (no todas las entregas tienen capturas).

## Decisión

Sistema único descrito en [SISTEMA_VISUAL.md](../SISTEMA_VISUAL.md): IBM Plex
(Serif/Sans/Condensed/Mono), una zona colgante de 32 mm, índigo como único
acento, cajetín en portada, marcador lateral por ejercicio, letras de apartado
alineadas entre enunciado y respuesta.

Implementación con lo que Chromium ya soporta (sin dependencias nuevas):
cajas de margen `@page` para cabeceras, folios y marcador; páginas con nombre
por ejercicio; números de página del índice a partir de los destinos de los
enlaces internos del PDF (dos pasadas, `tools/proof.py`).

Cambios en el motor necesarios para el diseño:

- Fuentes estáticas incluidas (OFL, 2,1 MB) y copiadas a `assets/fonts`.
- `verba/text.py`: detección UTF-8/UTF-16/Windows-1252/CP850 y normalización
  (espacios de anchura cero, `ꞏ`→`·`, viñetas, espacios de no separación).
- Escape de Markdown al convertir DOCX (las barras de `\\SRV\Perfils` se perdían).
- Título del ejercicio tomado de la línea siguiente a «EXERCICI 1 (2 punts)».
- Bloques con el apartado que declara el nombre de archivo (`exercici-1b-…`) y
  colocación tras la sección correspondiente de la respuesta.
- Anexo de archivos; salto de página por ejercicio activado por defecto.

## Consecuencias

- El PDF solo incrusta fuentes Plex TrueType (verificado; sin Type3).
- La vista previa HTML en pantalla no está paginada: la paginación real se
  revisa con `tools/proof.py` hasta que la fase 5 genere el PDF definitivo.
- Las capturas sin apartado declarado se colocan al final de la respuesta.
