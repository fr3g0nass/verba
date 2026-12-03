import json

from conftest import make_pdf, make_png, touch

from verba import document
from verba.analyze import analyze
from verba.cli import main
from verba.validate import check


def test_check_rules():
    text = {"type": "text", "format": "plain", "text": "respuesta", "source": "a.md"}
    empty = {**text, "text": "  "}
    image = {"type": "image", "width": 1, "height": 1, "caption": None, "source": "a.png"}

    assert check("x", [])[0] == "missing"
    assert check("Explica.", [text]) == ("complete", [])

    status, issues = check("Adjunta una captura de pantalla.", [text])
    assert status == "partial"
    assert [i["code"] for i in issues] == ["screenshot_requested"]
    assert check("Adjunta una captura.", [text, image])[0] == "complete"

    status, issues = check("Explica.", [empty])
    assert status == "partial"
    assert {i["code"] for i in issues} == {"empty_file", "no_content"}

    status, issues = check("Realitza un programa Java.", [text])
    assert status == "complete"  # code may be inside the answer: info only
    assert issues[0]["code"] == "code_requested" and issues[0]["level"] == "info"
    assert check("Escribe el script.", [{**text, "text": "```py\nx\n```"}])[1] == []


def test_build_full_activity(activity):
    doc = document.build(analyze(activity))
    assert doc["schema"] == document.SCHEMA
    assert doc["meta"]["title"] == "Practica 3 - Bases de datos"
    assert doc["summary"] == {
        "exercises": 4, "complete": 4, "partial": 0, "missing": 0, "unmatched": 3,
    }
    ex1, ex2, ex3, _ = doc["exercises"]
    # answers first, then code, then screenshots
    assert [b["type"] for b in ex1["blocks"]] == ["text", "image"]
    assert [b["type"] for b in ex3["blocks"]] == ["code", "code", "image"]
    assert ex2["blocks"][0]["text"] == "Primera forma normal..."
    json.dumps(doc)


def test_partial_and_missing(tmp_path):
    make_pdf(
        tmp_path / "enunciat.pdf",
        ["Exercici 1\nFes una captura del resultat.\nExercici 2\nExplica.\nExercici 3\nRes."],
    )
    touch(tmp_path / "exercici-1.md", "He fet la configuracio.")
    touch(tmp_path / "exercici-2.md", "")
    make_png(tmp_path / "exercici-2.png")
    doc = document.build(analyze(tmp_path))
    assert [e["status"] for e in doc["exercises"]] == ["partial", "complete", "missing"]
    assert doc["exercises"][1]["issues"][0]["code"] == "empty_file"

    text = document.report(doc)
    assert "complete 1 · partial 1 · missing 1" in text
    assert "the statement asks for a screenshot; none found" in text


def test_cli_validate_and_model(activity, tmp_path, capsys):
    assert main(["validate", str(activity)]) == 0
    assert "Exercises: 4" in capsys.readouterr().out

    out = tmp_path / "doc.json"
    assert main(["model", str(activity), "-o", str(out)]) == 0
    assert "written to" in capsys.readouterr().out
    assert json.loads(out.read_text(encoding="utf-8"))["schema"] == document.SCHEMA

    assert main(["model", str(activity)]) == 0  # no -o: JSON to stdout
    assert json.loads(capsys.readouterr().out)["summary"]["exercises"] == 4
