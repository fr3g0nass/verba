# 0001 — Separación Verba Core / Verba Skill

- **Estado:** aceptada · 2026-12-03

## Contexto
El análisis tiene una parte determinista (leer PDF/DOCX, inventariar, renderizar)
y otra que requiere juicio (clasificar archivos ambiguos, corregir redacción,
pedir aprobación).

## Decisión
- `src/verba/` (Core): paquete Python sin dependencia de Claude Code. Expondrá
  una CLI (`verba analyze | preview | build`) que produce/consume un **modelo de
  documento en JSON**.
- `skills/verba/` (Skill): `SKILL.md` corto + `references/` cargadas solo en la
  fase que las necesita (divulgación progresiva → menos tokens).
- El contrato entre ambos es el JSON del modelo de documento, no código compartido.

## Consecuencias
- El motor se puede usar desde scripts, CI u otros agentes.
- La skill nunca debe "hacer de motor": si un paso determinista no existe aún,
  lo dice en lugar de improvisarlo.
