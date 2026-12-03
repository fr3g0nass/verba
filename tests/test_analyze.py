import json

from conftest import make_pdf, touch

from verba.analyze import SCHEMA, analyze
from verba.cli import main


def _by_path(result):
    return {f.path.as_posix(): f for f in result.files}


def test_full_activity(activity):
    r = analyze(activity)
    files = _by_path(r)

    assert r.exercises_source == "assignment"
    assert [e.number for e in r.exercises] == [1, 2, 3, 4]
    assert files["enunciado.pdf"].status == "assignment"

    def paths(n):
        return [f.path.as_posix() for f in r.files_for(n)]

    assert paths(1) == ["ejercicio-01.md", "ejercicio-01.png"]
    assert paths(2) == ["ejercicio-02.docx", "ejercicio-02/captura.png"]
    assert sorted(paths(3)) == ["ej3.sql", "ejercicio-03-final.png", "respuesta.py"]
    assert paths(4) == ["ejercicio-04-v2.md"]

    assert files["ejercicio-02/captura.png"].match_source == "folder"
    assert files["respuesta.py"].match_source == "content"
    assert files["ejercicio-04-v1.md"].status == "superseded"
    assert files["ejercicio-04-v1.md"].superseded_by.as_posix() == "ejercicio-04-v2.md"

    unmatched = {f.path.as_posix(): f.note for f in r.unmatched()}
    assert unmatched == {
        "datos.zip": "unsupported file type '.zip'",
        "ejercicio-07.png": "exercise 7 is not in the assignment",
        "notas.txt": "no exercise reference found",
    }
    # ignored: Office lock file and hidden folders
    assert "~$ejercicio-02.docx" not in files
    assert not any(p.startswith(".hidden") for p in files)


def test_to_dict_is_json_ready(activity):
    d = analyze(activity).to_dict()
    assert d["schema"] == SCHEMA
    assert d["assignment"]["path"] == "enunciado.pdf"
    assert d["exercises"][0]["files"] == ["ejercicio-01.md", "ejercicio-01.png"]
    json.dumps(d)


def test_without_assignment(tmp_path):
    touch(tmp_path / "ejercicio-2.md")
    touch(tmp_path / "ejercicio-1.png")
    r = analyze(tmp_path)
    assert r.assignment is None
    assert r.exercises_source == "filenames"
    assert [e.number for e in r.exercises] == [1, 2]
    assert any("No assignment PDF" in w for w in r.warnings)


def test_ambiguous_assignment_and_override(tmp_path):
    make_pdf(tmp_path / "enunciado-a.pdf", ["Ejercicio 1\nx"])
    make_pdf(tmp_path / "enunciado-b.pdf", ["Ejercicio 1\nEjercicio 2\ny"])
    r = analyze(tmp_path)
    assert r.assignment is None
    assert any("Several possible assignment" in w for w in r.warnings)

    r = analyze(tmp_path, tmp_path / "enunciado-b.pdf")
    assert [e.number for e in r.exercises] == [1, 2]
    other = _by_path(r)["enunciado-a.pdf"]
    assert other.status == "unmatched"
    assert other.note == "looks like another assignment PDF"


def test_weak_assignment_name(tmp_path):
    make_pdf(tmp_path / "Activitat 3.pdf", ["Exercici 1\nEnunciat"])
    touch(tmp_path / "exercici-1.md")
    r = analyze(tmp_path)
    assert r.assignment and r.assignment.path.name == "Activitat 3.pdf"
    assert [f.path.name for f in r.files_for(1)] == ["exercici-1.md"]


def test_cli_json(activity, capsys):
    assert main(["analyze", str(activity), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["schema"] == SCHEMA
    assert len(data["exercises"]) == 4


def test_cli_summary_and_output(activity, tmp_path, capsys):
    out = tmp_path / "analysis.json"
    assert main(["analyze", str(activity), "-o", str(out)]) == 0
    text = capsys.readouterr().out
    assert "Exercises (assignment): 4" in text
    assert "notas.txt - no exercise reference found" in text
    assert json.loads(out.read_text(encoding="utf-8"))["schema"] == SCHEMA


def test_cli_rejects_missing_folder(tmp_path, capsys):
    assert main(["analyze", str(tmp_path / "nope")]) == 2
