# 0006 — Modelo de documento y validación de completitud

- **Estado:** aceptada · 2026-12-03

## Decisión
- **`verba.document/1`** (JSON) es la pieza central entre análisis, skill y
  renderizado: ejercicios en orden del profesor, cada uno con `status`,
  `issues` y `blocks` (`text`, `code`, `image`, `embedded_image`, `error`).
- **La skill corrige la redacción editando el JSON** (`text`), nunca `code`.
  El motor no usa un LLM: lee y estructura; el juicio lingüístico es de la skill.
- **Lectura pura:** construir el modelo no escribe archivos. Las imágenes dentro
  de DOCX se referencian (`rel_id`) y se extraerán al renderizar (Fase 4).
- **DOCX → Markdown** sencillo: títulos, negrita/cursiva, listas, tablas e
  imágenes intercaladas en su posición original.
- **Orden dentro del ejercicio:** respuestas → código → capturas. Es un punto
  de partida predecible; la skill puede reordenar con criterio.
- **Completitud = presencia, no corrección.** `missing` sin archivos; `partial`
  si falta algo pedido explícitamente (captura) o todo está vacío/ilegible.
  "Pide código" es solo `info`, porque el código suele ir pegado dentro del DOCX.
- Textos normalizados: UTF-8 con alternativa Windows-1252 y saltos `\n`.

## Consecuencias
- Pillow entra en uso (dimensiones de capturas, detección de imágenes rotas).
- La detección de requisitos es por palabras clave (es/ca/en): puede fallar;
  la skill lee el enunciado cuando algo parece mal marcado.
- Probado con un enunciado real (ACTIVITAT 4): ninguno de sus ejercicios pide
  captura explícitamente, así que se marcan completos con texto solo.
