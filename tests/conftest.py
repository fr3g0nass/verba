"""Synthetic fixtures: tests build their own PDFs/DOCX so no binaries live in the repo."""

from __future__ import annotations

from pathlib import Path

import pymupdf
import pytest


def make_pdf(path: Path, pages: list[str]) -> Path:
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page()
        page.insert_text((72, 72), text, fontsize=11)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)
    doc.close()
    return path


def make_docx(path: Path, paragraphs: list[str]) -> Path:
    import docx

    d = docx.Document()
    for p in paragraphs:
        d.add_paragraph(p)
    path.parent.mkdir(parents=True, exist_ok=True)
    d.save(path)
    return path


def make_png(path: Path, size: tuple[int, int] = (64, 40)) -> Path:
    from PIL import Image

    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", size, (91, 91, 247)).save(path)
    return path


def touch(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


ASSIGNMENT_PAGES = [
    (
        "Practica 3 - Bases de datos\n"
        "Lee con atencion.\n"
        "Ejercicio 1: Modelo entidad-relacion\n"
        "Dibuja el modelo E/R. Incluye una captura.\n"
        "Ejercicio 2 - Normalizacion\n"
        "Normaliza la tabla hasta 3FN.\n"
        "Ejercicio 1 ya visto: no lo repitas.\n"
    ),
    (
        "Ejercicio 3. Consultas SQL\n"
        "Escribe las consultas.\n"
        "a) Clientes de Lleida\n"
        "Ejercicio 4\n"
        "Explica el resultado.\n"
    ),
]


@pytest.fixture
def activity(tmp_path: Path) -> Path:
    root = tmp_path / "practica-3"
    make_pdf(root / "enunciado.pdf", ASSIGNMENT_PAGES)
    touch(root / "ejercicio-01.md", "El modelo tiene tres entidades.")
    make_png(root / "ejercicio-01.png")
    make_docx(root / "ejercicio-02.docx", ["Primera forma normal..."])
    touch(root / "ej3.sql", "SELECT * FROM clientes;")
    make_png(root / "ejercicio-03-final.png", (800, 600))
    touch(root / "ejercicio-04-v1.md", "borrador")
    touch(root / "ejercicio-04-v2.md", "version buena")
    touch(root / "notas.txt", "cosas sueltas")
    touch(root / "respuesta.py", "# Ejercicio 3\nprint('hola')\n")
    touch(root / "ejercicio-07.png")
    make_png(root / "ejercicio-02" / "captura.png")
    touch(root / "datos.zip")
    touch(root / "~$ejercicio-02.docx")
    touch(root / ".hidden" / "x.md")
    return root
