import json
from pathlib import Path

import pymupdf
import pytest

from verba import document, pdf
from verba.analyze import analyze
from verba.cli import main


def _fake_pdf(path: Path, pages: int = 2) -> None:
    doc = pymupdf.open()
    for _ in range(pages):
        doc.new_page().insert_text((72, 72), "Verba")  # Helvetica: not a bundled font
    doc.save(path)


class FakePrinter:
    """Records the HTML of every pass and writes a small PDF."""

    def __init__(self):
        self.html = []

    def __call__(self, html: Path, out: Path) -> None:
        self.html.append(html.read_text(encoding="utf-8"))
        _fake_pdf(out)


@pytest.fixture
def no_browser(monkeypatch):
    monkeypatch.setattr(pdf, "BROWSERS", [])
    monkeypatch.setattr(pdf, "COMMANDS", [])
    monkeypatch.delenv(pdf.BROWSER_ENV, raising=False)


def test_find_browser_order(tmp_path, monkeypatch, no_browser):
    with pytest.raises(pdf.PdfError, match="no Chromium-based browser"):
        pdf.find_browser()
    env_browser = tmp_path / "env-browser.exe"
    env_browser.write_text("")
    monkeypatch.setenv(pdf.BROWSER_ENV, str(env_browser))
    assert pdf.find_browser() == str(env_browser)
    explicit = tmp_path / "explicit.exe"
    explicit.write_text("")
    assert pdf.find_browser(str(explicit)) == str(explicit)
    with pytest.raises(pdf.PdfError, match="browser not found"):
        pdf.find_browser(str(tmp_path / "missing.exe"))


def test_render_reinjects_page_map_until_stable(activity, monkeypatch):
    maps = iter([{"pages": 7, "ex-1": 3, "ex-2": 4}, {"pages": 7, "ex-1": 3, "ex-2": 4}])
    monkeypatch.setattr(pdf, "page_map", lambda _: next(maps))
    printer = FakePrinter()
    doc = document.build(analyze(activity))
    out = activity / "out"

    result = pdf.render(doc, out / "entrega.pdf", out / "build", printer=printer)

    assert result.pdf == (out / "entrega.pdf").resolve() and result.pdf.is_file()
    assert result.passes == 2 and result.stable and result.pages == 7
    assert result.page_map["ex-1"] == 3
    assert 'class="review' not in printer.html[0]  # final mode, no review marks
    assert printer.html[0] != printer.html[1]  # second pass carries the page numbers
    assert any("Helvetica" in p for p in result.font_problems)


def test_render_stops_after_max_passes(activity, monkeypatch):
    counter = iter(range(100))
    monkeypatch.setattr(pdf, "page_map", lambda _: {"pages": next(counter)})
    result = pdf.render(document.build(analyze(activity)), activity / "out" / "x.pdf",
                        activity / "out" / "build", printer=FakePrinter())
    assert result.passes == pdf.MAX_PASSES and not result.stable


def test_cli_build_without_browser(activity, capsys, no_browser):
    assert main(["build", str(activity)]) == 2
    assert "no Chromium-based browser" in capsys.readouterr().err
    assert not (activity / "out" / "practica-3.pdf").exists()


def test_cli_build_refuses_missing_exercises(activity, tmp_path, capsys, monkeypatch):
    doc = document.build(analyze(activity))
    doc["exercises"][3]["status"] = "missing"
    model = tmp_path / "model.json"
    model.write_text(json.dumps(doc), encoding="utf-8")
    assert main(["build", str(activity), "--model", str(model)]) == 2
    assert "exercises without answers: 4" in capsys.readouterr().err

    def fake_render(document, target, work, config, browser=None):
        target.parent.mkdir(parents=True, exist_ok=True)
        _fake_pdf(target)
        return pdf.BuildResult(target, 2, {"pages": 2}, 1)

    monkeypatch.setattr(pdf, "render", fake_render)
    assert main(["build", str(activity), "--model", str(model), "--allow-incomplete"]) == 0
    out = capsys.readouterr().out
    assert "PDF written to" in out and "warning: exercises without answers: 4" in out


def test_cli_build_rejects_non_pdf_output(activity, capsys):
    assert main(["build", str(activity), "-o", str(activity / "out" / "x.html")]) == 2
    assert "must be a .pdf" in capsys.readouterr().err


def _has_browser() -> bool:
    try:
        pdf.find_browser()
    except pdf.PdfError:
        return False
    return True


@pytest.mark.skipif(not _has_browser(), reason="no Chromium-based browser installed")
def test_cli_build_with_real_browser(activity, capsys):
    assert main(["build", str(activity)]) == 0
    target = activity / "out" / "practica-3.pdf"
    assert target.is_file()
    mapping = pdf.page_map(target)
    assert all(f"ex-{n}" in mapping for n in (1, 2, 3, 4))
    assert [mapping[f"ex-{n}"] for n in (1, 2, 3, 4)] == sorted(
        mapping[f"ex-{n}"] for n in (1, 2, 3, 4))
    assert pdf.check_fonts(target)[1] == []
    assert "PDF written to" in capsys.readouterr().out
