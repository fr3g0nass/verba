# 0005 — Detección de ejercicios y emparejamiento por heurísticas

- **Estado:** aceptada · 2026-12-03

## Contexto
Hay que extraer los ejercicios del enunciado y asignarles los archivos del
alumno, sin gastar tokens del modelo en lo que es mecánico.

## Decisión
- **Heurísticas deterministas en el Core**, sin modelo de lenguaje:
  - Enunciado: líneas que empiezan por palabra de ejercicio + número
    (es/ca/en), aceptadas solo en orden creciente; si no hay, secuencia
    estricta `1.` `2.` `3.`. Subapartados dentro del enunciado del ejercicio.
  - Archivos: nombre → carpeta contenedora → primeras 15 líneas del contenido.
  - Versiones `-vN` del mismo archivo: gana la mayor; las demás `superseded`.
- La **skill revisa y resuelve** lo dudoso (`content`, `unmatched`, enunciado
  ambiguo) preguntando al usuario. El motor nunca adivina en silencio: todo
  lo no emparejado aparece con un motivo.
- Texto normalizado con `fold()` (minúsculas, sin acentos, misma longitud) para
  poder buscar sin acentos y recortar el texto original.
- Salida JSON versionada `verba.analysis/1`: es el contrato con la skill (0001).
- Los tests generan sus PDF/DOCX al vuelo: no hay binarios en el repositorio.

## Consecuencias
- Rápido, reproducible y probado; falla de forma visible, no silenciosa.
- Enunciados sin encabezados reconocibles → `detection: "none"`; los ejercicios
  se infieren de los nombres de archivo y la skill avisa.
- Pillow aún no se usa (llegará con el maquetado de capturas).

## Prueba con PDF reales (2026-12-03)
Cinco PDF académicos locales (no incluidos en el repo). Hallazgos y ajustes:
- El título "ACTIVITAT 4 – …" se tomaba como ejercicio 4 y ocultaba
  "EXERCICI 1..3" → cada familia de palabras se evalúa por separado; gana la
  que tiene más encabezados.
- `Exercici 2.- (tema)Enunciado…` → separadores múltiples; un "título" largo
  pasa al enunciado y un `(…)` inicial se usa como título.
- `(2 punts)` → campo `points`.
- Apuntes de teoría y entregas terminadas dan secciones con `numbered` o
  `none`: el modo numerado es de baja confianza y la skill lo confirma.
