from conftest import ASSIGNMENT_PAGES, make_pdf

from verba.assignment import extract


def test_keyword_headings(tmp_path):
    a = extract(make_pdf(tmp_path / "enunciado.pdf", ASSIGNMENT_PAGES))
    assert a.method == "keyword"
    assert a.pages == 2
    assert a.title == "Practica 3 - Bases de datos"
    assert [e.number for e in a.exercises] == [1, 2, 3, 4]
    assert [e.title for e in a.exercises] == [
        "Modelo entidad-relacion", "Normalizacion", "Consultas SQL", None,
    ]
    assert [e.page for e in a.exercises] == [1, 1, 2, 2]
    # back reference stays inside exercise 2, sub-part stays inside exercise 3
    assert "ya visto" in a.exercises[1].statement
    assert "a) Clientes de Lleida" in a.exercises[2].statement


def test_accents_and_catalan(tmp_path):
    # Base-14 test font has no em dash, so ':' is used as separator here.
    pdf = make_pdf(tmp_path / "e.pdf", ["Exercici 1: Àrees\nCalcula.\nExercici 2\nFi."])
    a = extract(pdf)
    assert [(e.number, e.title) for e in a.exercises] == [(1, "Àrees"), (2, None)]


def test_numbered_fallback_requires_sequence(tmp_path):
    pdf = make_pdf(
        tmp_path / "e.pdf",
        ["Tema 5\n1. Instala Python\n2. Crea un script\n7. Nota al pie\n3. Ejecutalo"],
    )
    a = extract(pdf)
    assert a.method == "numbered"
    assert [e.number for e in a.exercises] == [1, 2, 3]


def test_no_exercises(tmp_path):
    a = extract(make_pdf(tmp_path / "e.pdf", ["Solo texto sin estructura."]))
    assert a.method == "none"
    assert a.exercises == []
