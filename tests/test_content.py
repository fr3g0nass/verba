from pathlib import Path

import docx
from conftest import make_pdf, make_png, touch

from verba.content import read_blocks, read_text_file


def test_docx_structure_and_embedded_images(tmp_path):
    img = make_png(tmp_path / "shot.png")
    d = docx.Document()
    d.add_heading("Resultado", level=1)
    p = d.add_paragraph("El modelo es ")
    p.add_run("correcto").bold = True
    d.add_paragraph("primer punto", style="List Bullet")
    d.add_picture(str(img))
    t = d.add_table(rows=2, cols=2)
    t.cell(0, 0).text, t.cell(0, 1).text = "A", "B"
    t.cell(1, 0).text, t.cell(1, 1).text = "1", "2"
    d.add_picture(str(img))
    d.save(tmp_path / "ej1.docx")

    blocks = read_blocks(tmp_path, Path("ej1.docx"), "answer")
    assert [b["type"] for b in blocks] == ["text", "embedded_image", "text", "embedded_image"]
    first = blocks[0]["text"]
    assert "## Resultado" in first
    assert "El modelo es **correcto**" in first
    assert "- primer punto" in first
    assert "| A | B |" in blocks[2]["text"]
    assert [b["index"] for b in blocks if b["type"] == "embedded_image"] == [1, 2]
    assert all(b["source"] == "ej1.docx" for b in blocks)


def test_image_code_markdown_pdf(tmp_path):
    make_png(tmp_path / "a.png", (320, 200))
    touch(tmp_path / "a.py", "print('hola')\n")
    touch(tmp_path / "a.md", "  # Titulo\n\ntexto  \n")
    make_pdf(tmp_path / "a.pdf", ["Respuesta en PDF"])

    [img] = read_blocks(tmp_path, Path("a.png"), "screenshot")
    assert (img["type"], img["width"], img["height"]) == ("image", 320, 200)
    [code] = read_blocks(tmp_path, Path("a.py"), "code")
    assert (code["language"], code["text"]) == ("python", "print('hola')\n")
    [md] = read_blocks(tmp_path, Path("a.md"), "answer")
    assert (md["format"], md["text"]) == ("markdown", "# Titulo\n\ntexto")
    [pdf] = read_blocks(tmp_path, Path("a.pdf"), "answer")
    assert pdf["format"] == "plain" and "Respuesta en PDF" in pdf["text"]


def test_bad_files_become_error_blocks(tmp_path):
    touch(tmp_path / "broken.png", "not an image")
    touch(tmp_path / "broken.docx", "not a docx")
    for name, role in (("broken.png", "screenshot"), ("broken.docx", "answer")):
        [b] = read_blocks(tmp_path, Path(name), role)
        assert b["type"] == "error" and b["source"] == name


def test_legacy_encoding(tmp_path):
    (tmp_path / "w.txt").write_bytes("Exercici d'àrees".encode("cp1252"))
    assert read_text_file(tmp_path / "w.txt") == "Exercici d'àrees"
