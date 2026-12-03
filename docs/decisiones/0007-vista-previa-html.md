# 0007 — Vista previa HTML (línea académica)

- **Estado:** aceptada · 2026-12-03 · la plantilla visual queda sustituida por [0008](0008-sistema-editorial.md)

## Decisión
- **Entrada:** el modelo `verba.document/1` (ya corregido por la skill), no la
  carpeta: lo que se previsualiza es exactamente lo que se aprobará.
- **Salida:** `<carpeta>/out/preview/index.html` + `assets/` con copias de las
  capturas e imágenes extraídas de los DOCX. CSS en línea. Los archivos del
  alumno solo se leen; el motor se niega a escribir en una carpeta que
  contenga la actividad.
- **Dos modos:** `review` (barra de estado, incidencias, archivos de origen,
  apéndice de archivos sin asignar) y `final` (lo que contendrá el PDF).
  Los ejercicios sin respuesta aparecen siempre, con un aviso neutro.
- **Sin invención:** pie de figura solo si el modelo trae `caption`; si no,
  "Figura N". Portada solo con los campos de `verba.toml`.
- **Dependencias nuevas:**
  - `markdown-it-py` (MIT): CommonMark con HTML crudo desactivado (seguro),
    tablas y tachado. `Python-Markdown` permite HTML crudo por defecto.
  - `pygments` (BSD): resaltado estático, sin JavaScript, imprimible; paleta
    propia `VerbaPaper`. highlight.js exigiría JS en la vista previa y en el PDF.
- **Tipografía:** Source Serif 4 (lectura), Inter (estructura), JetBrains Mono
  (código), todas OFL, cargadas desde Google Fonts con alternativas del
  sistema. **En Fase 5 se empaquetarán** para que el PDF sea reproducible sin red.
- **Impresión:** `@page` A4 con márgenes 22/22/24 mm, cada hoja (portada,
  índice, cuerpo) en página propia, figuras y tablas sin partir, títulos
  pegados a su contenido, viudas/huérfanas 3. Las capturas nunca se amplían:
  ancho = mín(real, columna 627 px, alto máx. 680 px).
- **Idioma:** es/ca/en por `verba.toml` o detectado en el enunciado; textos de
  interfaz e incidencias traducidos.

## Pendiente (Fase 5)
Números de página en el índice, cabecera/pie, fuentes empaquetadas, PDF.

## Verificación
Revisado visualmente en el navegador con un ejemplo sintético (castellano,
código, tabla, DOCX con imagen, ejercicio sin respuesta, archivos sin asignar)
y con el enunciado real de ACTIVITAT 4 (catalán). Correcciones surgidas de esa
revisión: mensajes de revisión en el idioma del documento, listas de DOCX
compactas, título del enunciado en dos líneas y título duplicado en ejercicios
sin nombre.
