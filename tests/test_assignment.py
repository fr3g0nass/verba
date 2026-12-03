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


def test_document_title_does_not_hide_exercises(tmp_path):
    # Real-world layout: activity title on page 1, EXERCICI headings after it.
    pdf = make_pdf(
        tmp_path / "act4.pdf",
        [
            "ACTIVITAT 4 - Perfils mobils i\nobligatoris\nIntroduccio.",
            "EXERCICI 1 (2 punts)\nCrea un perfil.\nEXERCICI 2 (2,5 punts)\nCopia'l.",
            "EXERCICI 3 (3 punts)\nComprova.\n7. Ara ja pots entrar a la carpeta",
        ],
    )
    a = extract(pdf)
    assert [(e.number, e.title, e.points) for e in a.exercises] == [
        (1, None, 2.0), (2, None, 2.5), (3, None, 3.0),
    ]
    assert "7. Ara ja pots" in a.exercises[2].statement


def test_wrapped_title_is_kept_whole(tmp_path):
    import pymupdf

    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((60, 80), "ACTIVITAT 4 - Perfils mobils i", fontsize=24)
    page.insert_text((60, 110), "obligatoris", fontsize=24)
    body = "Llegeix atentament tot l'enunciat abans de començar la practica.\n" * 4
    page.insert_text((60, 150), f"{body}Exercici 1\nFes-ho.", fontsize=11)
    doc.save(tmp_path / "t.pdf")
    assert extract(tmp_path / "t.pdf").title == "ACTIVITAT 4 - Perfils mobils i obligatoris"


def test_statement_on_heading_line_is_kept(tmp_path):
    # Real-world layout: theory sections "1."-"5." first, then one exercise
    # whose statement starts on the heading line after ".-".
    long = "Realitza un programa Java que creï un fitxer binari"
    pdf = make_pdf(
        tmp_path / "ex2.pdf",
        [
            "1. FileInputStream\nteoria\n2. ObjectInputStream\nteoria",
            f"Exercici 2.- (fitxers serialitzables){long}\nMes.\nExercici 3: {long}",
        ],
    )
    a = extract(pdf)
    assert a.method == "keyword"
    ex2, ex3 = a.exercises
    assert (ex2.number, ex2.title) == (2, "fitxers serialitzables")
    assert ex2.statement.startswith("Realitza un programa Java")
    assert ex3.title is None and ex3.statement == long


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
