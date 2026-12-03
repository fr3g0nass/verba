from pathlib import Path

import docx
import pytest
from conftest import make_pdf, touch

from verba.assignment import extract
from verba.content import md_escape, read_blocks
from verba.text import decode, normalize

LINE = "Configuració, desinfección, pràctica, qüestió, això, ñ, ç, col·lecció, Àrea."


@pytest.mark.parametrize(
    "data, encoding",
    [
        (LINE.encode("utf-8"), "utf-8"),
        (LINE.encode("utf-8-sig"), "utf-8-sig"),
        (LINE.encode("utf-16"), "utf-16"),          # PowerShell 5.1 redirection
        (LINE.encode("utf-16-le"), "utf-16-le"),    # UTF-16 without BOM
        (LINE.encode("cp1252"), "cp1252"),          # old Notepad "ANSI"
        (LINE.encode("cp850"), "cp850"),            # cmd redirection
    ],
)
def test_decode_windows_encodings(data, encoding):
    text, detected = decode(data)
    assert text == LINE
    assert detected == encoding


def test_decode_normalises_newlines():
    assert decode(b"a\r\nb\rc")[0] == "a\nb\nc"


def test_normalize_cleans_pdf_artefacts():
    raw = "col\ua78flecció\u200b a)\u200b \u25cf punt \u25cb sub e\u0301\x07"
    assert normalize(raw) == "col·lecció a) • punt – sub é"


def test_text_answers_are_normalised_but_code_is_not(tmp_path):
    (tmp_path / "a.txt").write_bytes("col\ua78flecció\u200b".encode("utf-16"))
    touch(tmp_path / "a.py", "x = 'a\u200bb'\n")
    [t] = read_blocks(tmp_path, Path("a.txt"), "answer")
    [c] = read_blocks(tmp_path, Path("a.py"), "code")
    assert t["text"] == "col·lecció"
    assert c["text"] == "x = 'a\u200bb'\n"


def test_docx_text_is_escaped_for_markdown(tmp_path):
    d = docx.Document()
    d.add_paragraph("Ruta \\\\SRV\\Perfils amb *asteriscos* i nom_fitxer")
    d.add_paragraph("- no és una llista")
    d.save(tmp_path / "a.docx")
    [b] = read_blocks(tmp_path, Path("a.docx"), "answer")
    assert "\\\\\\\\SRV\\\\Perfils" in b["text"]
    assert "\\*asteriscos\\*" in b["text"] and "nom\\_fitxer" in b["text"]
    assert "\\- no és una llista" in b["text"]
    assert md_escape("a_b") == "a\\_b"


def test_title_on_the_line_after_the_heading(tmp_path):
    page = (
        "EXERCICI 1 (2 punts)\nPreparar la carpeta dels perfils\n(Explorador)\na) Crea la unitat.\n"
        "EXERCICI 2 (1 punt)\nExplica per què cal fer-ho.\n"
    )
    pdf = make_pdf(tmp_path / "e.pdf", [page])
    a = extract(pdf)
    assert a.exercises[0].title == "Preparar la carpeta dels perfils"
    assert a.exercises[0].statement.startswith("(Explorador)")
    assert a.exercises[1].title is None  # a sentence is not a title
