import hashlib
import json
import re

import docx
import pytest
from conftest import make_pdf, make_png, touch

from verba import document, preview
from verba.analyze import analyze
from verba.cli import main
from verba.config import Config, load
from verba.i18n import detect_language


def _render(root, mode="review", config=None, doc=None):
    doc = doc or document.build(analyze(root))
    index = preview.write(doc, root / "out" / "preview", config or Config(), mode)
    return index, index.read_text(encoding="utf-8")


def _hashes(root):
    return {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*") if p.is_file() and "out" not in p.relative_to(root).parts
    }


def test_review_preview_structure(activity):
    before = _hashes(activity)
    index, html = _render(activity)

    assert _hashes(activity) == before  # student files untouched
    assert index == activity / "out" / "preview" / "index.html"

    # teacher's order
    positions = [html.index(f'id="ex-{n}"') for n in (1, 2, 3, 4)]
    assert positions == sorted(positions)
    # figures numbered 1..N in document order, copied as assets
    numbers = [int(n) for n in re.findall(r'id="figure-(\d+)"', html)]
    assert numbers == list(range(1, len(numbers) + 1)) and len(numbers) == 3
    assert sorted(p.name for p in (index.parent / "assets").iterdir()) == [
        "fig-001.png", "fig-002.png", "fig-003.png",
    ]
    # no caption invented: label only
    assert 'class="caption"' not in html
    # syntax highlighting + numbered listings
    assert 'id="listing-1"' in html and 'class="hl"' in html
    assert re.search(r'<span class="k">SELECT</span>', html)
    # review marks and unmatched files are visible
    assert 'class="review-bar"' in html
    assert "notas.txt" in html and "ejercicio-07.png" in html
    assert "<title>Practica 3 - Bases de datos</title>" in html


def test_final_mode_hides_review_but_not_missing_exercises(tmp_path):
    make_pdf(tmp_path / "enunciado.pdf", ["Ejercicio 1\nExplica.\nEjercicio 2\nResponde."])
    touch(tmp_path / "ejercicio-1.md", "Respuesta con el texto del alumno.")
    _, html = _render(tmp_path, mode="final")

    assert 'class="review-bar"' not in html and 'class="review-src"' not in html
    assert 'id="ex-2"' in html
    assert "No se ha encontrado ninguna respuesta para este ejercicio." in html


def test_docx_embedded_image_is_extracted(tmp_path):
    make_pdf(tmp_path / "enunciado.pdf", ["Ejercicio 1\nIncluye una captura."])
    img = make_png(tmp_path / "src" / "shot.png", (1600, 900))
    d = docx.Document()
    d.add_paragraph("Configuración aplicada:")
    d.add_picture(str(img))
    d.save(tmp_path / "ejercicio-1.docx")
    (tmp_path / "src" / "shot.png").unlink()

    index, html = _render(tmp_path)
    assert (index.parent / "assets" / "fig-001.png").is_file()
    assert f'style="width: {preview.COLUMN_PX}px"' in html  # scaled to the column
    assert "Configuración aplicada:" in html


def test_cover_shows_only_configured_fields(activity):
    toml = activity / "verba.toml"
    toml.write_text(
        'language = "ca"\n[cover]\nstudent = "Anna Puig"\ndate = "3/12/2026"\n'
        'subject = "Bases de dades"\nsurprise = "x"\n',
        encoding="utf-8",
    )
    cfg = load(toml)
    assert cfg.warnings == ["unknown cover field 'surprise'"]
    _, html = _render(activity, config=cfg)
    assert "Anna Puig" in html and "Bases de dades" in html
    assert "Alumne/a" in html and "Professor/a" not in html  # empty field omitted
    assert '<html lang="ca">' in html
    # verba.toml is not reported as an unmatched student file
    assert "verba.toml" not in [f.path.name for f in analyze(activity).files]


def test_markdown_is_safe_and_structured(tmp_path):
    make_pdf(tmp_path / "enunciado.pdf", ["Ejercicio 1\nExplica."])
    touch(
        tmp_path / "ejercicio-1.md",
        "# Titulo\n\n<script>alert(1)</script>\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n"
        "```python\nprint('x')\n```\n",
    )
    _, html = _render(tmp_path)
    assert "<script>alert(1)</script>" not in html
    assert "<h3>Titulo</h3>" in html
    assert "<table>" in html
    assert '<span class="nb">print</span>' in html


def test_caption_from_model_is_used(activity):
    doc = document.build(analyze(activity))
    doc["exercises"][0]["blocks"][1]["caption"] = "Diagrama entregado"
    _, html = _render(activity, doc=doc)
    assert '<span class="caption">. Diagrama entregado</span>' in html


def test_output_must_not_contain_activity(activity):
    doc = document.build(analyze(activity))
    with pytest.raises(ValueError):
        preview.write(doc, activity, Config())
    with pytest.raises(ValueError):
        preview.write(doc, activity.parent, Config())


@pytest.mark.parametrize(
    "size, expected",
    [((300, 200), 300), ((1920, 1080), preview.COLUMN_PX), ((800, 2400), 226)],
)
def test_display_width(size, expected):
    assert preview.display_width(*size) == expected


def test_statement_reflow():
    text = "Crea un perfil mobil per a\nl'usuari alumne.\nDesprés:\na) Inicia sessio\nb) Comprova"
    html = str(preview.statement_html(text))
    assert html.count("<p>") == 4
    assert "<p>Crea un perfil mobil per a l&#39;usuari alumne.</p>" in html


def test_review_messages_follow_document_language(activity):
    _, html = _render(activity)  # Spanish assignment
    assert "Sin referencia a ningún ejercicio." in html
    assert "El ejercicio 7 no existe en el enunciado." in html
    assert "no exercise reference found" not in html


def test_docx_lists_stay_tight(tmp_path):
    from verba.content import read_blocks

    d = docx.Document()
    d.add_paragraph("Pasos:")
    d.add_paragraph("uno", style="List Bullet")
    d.add_paragraph("dos", style="List Bullet")
    d.save(tmp_path / "a.docx")
    [block] = read_blocks(tmp_path, __import__("pathlib").Path("a.docx"), "answer")
    assert block["text"] == "Pasos:\n\n- uno\n- dos"


def test_language_detection():
    assert detect_language("Exercici 1. Crea un fitxer amb les dades dels alumnes") == "ca"
    assert detect_language("Ejercicio 1. Crea un archivo con los datos del alumno") == "es"
    assert detect_language("Exercise 1. Write the file with your data") == "en"
    assert detect_language("") == "es"


def test_cli_preview(activity, tmp_path, capsys):
    assert main(["preview", str(activity)]) == 0
    assert "Preview written to" in capsys.readouterr().out
    assert (activity / "out" / "preview" / "index.html").is_file()

    model = tmp_path / "doc.json"
    assert main(["model", str(activity), "-o", str(model)]) == 0
    out = tmp_path / "pv"
    assert main(["preview", str(activity), "--model", str(model), "-o", str(out), "--final"]) == 0
    assert 'class="review-bar"' not in (out / "index.html").read_text(encoding="utf-8")

    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"schema": "other"}), encoding="utf-8")
    assert main(["preview", str(activity), "--model", str(bad)]) == 2
