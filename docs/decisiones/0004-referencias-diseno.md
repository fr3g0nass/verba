# 0004 — Referencias de diseño y licencias

- **Estado:** aceptada · 2026-12-03

## Verificación de las URLs indicadas
| URL indicada | Resultado | Ubicación real | Licencia |
|---|---|---|---|
| `anthropics/claude-code/tree/main/plugins/frontend-design` | 404 (la carpeta `plugins/` solo tiene un README; el repo es "All rights reserved") | `anthropics/skills` → `skills/frontend-design` | Apache-2.0 (LICENSE.txt de la skill) |
| `janus-tiu/pdf-design-skill` | 404 | `janus-tiu/pdf-design-skills` (plural) | MIT © 2026 Janus Tiu |

## Decisión
**No se copia contenido** de ninguna de las dos. Se toman como inspiración
conceptual (las ideas no son objeto de copyright); si en el futuro se reutiliza
texto o código, se conservará el aviso de licencia y se citará aquí.

## Principios adoptados (en nuestras palabras)
- Una o dos familias tipográficas claramente distintas; escala definida; líneas
  de ≤ ~80 caracteres.
- Paleta corta y con nombre; nada de degradados decorativos, tarjetas
  redondeadas repetidas ni sombras uniformes.
- La numeración y los separadores codifican estructura real, no decoran.
- Evitar tics de "documento IA": etiquetas en mayúsculas sobre cada bloque,
  palabras resaltadas en titulares, iconos de relleno.
- El documento debe parecer *diseñado*, no un Word con estilos.
- Componentes fijos y limitados (tablas ≤ 4 columnas como guía).
- Ilustraciones solo cuando aportan; cero es una respuesta válida.
- **Revisión visual página a página** antes de dar por bueno un PDF (desbordes,
  viudas/huérfanas, pies y numeración).

## Diferencias deliberadas
- A4 (no US Letter).
- Dos líneas de diseño (académica / técnica) en lugar de cinco estilos.
- Chromium en lugar de WeasyPrint (ver 0003).
