# 0002 — Dependencias del motor

- **Estado:** aceptada · 2026-12-03

| Paquete      | Motivo                                                        | Alternativa descartada |
|--------------|---------------------------------------------------------------|------------------------|
| pymupdf      | Texto + estructura + imágenes de PDF, rápido, ruedas para 3.14 | pypdf (peor extracción de layout) |
| python-docx  | Respuestas en DOCX (párrafos, imágenes incrustadas)           | docx2txt (pierde estructura) |
| pillow       | Dimensiones, orientación EXIF, recorte/normalización de capturas | — (estándar de facto) |
| jinja2       | Plantillas HTML compartidas por vista previa y PDF            | f-strings (inmantenible) |
| pytest, ruff | Solo desarrollo                                               | — |

Notas:
- Usar `import pymupdf`; el alias `fitz` está obsoleto (emite `FutureWarning`).
- PyMuPDF es **AGPL-3.0** (o licencia comercial). Es compatible con un proyecto
  MIT que la *usa* como dependencia, pero quien redistribuya Verba empaquetado
  con PyMuPDF debe cumplir la AGPL. Se documentará en el README antes de la
  primera release. Si fuera un problema, `pypdfium2` (Apache/BSD) es el plan B.
- HTML → PDF usa el navegador Chromium instalado, sin dependencia Python
  (0009); `playwright` se retiró.
- Ninguna dependencia nueva sin actualizar este registro.
