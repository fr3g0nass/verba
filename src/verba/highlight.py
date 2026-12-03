"""Static syntax highlighting (Pygments) with a print-friendly Verba palette."""

from __future__ import annotations

from markupsafe import Markup
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import TextLexer, get_lexer_by_name
from pygments.style import Style
from pygments.token import (
    Comment,
    Error,
    Generic,
    Keyword,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
    Text,
)
from pygments.util import ClassNotFound


class VerbaPaper(Style):
    """Restrained light palette: graphite text, one indigo, muted accents."""

    background_color = "#f6f5f1"
    styles = {  # noqa: RUF012 - Pygments Style API expects a plain dict
        Text: "#1d1f24",
        Comment: "italic #6f727b",
        Comment.Preproc: "noitalic #6f727b",
        Keyword: "#3d3dc4",
        Keyword.Constant: "#3d3dc4",
        Keyword.Type: "#3d3dc4",
        Name.Builtin: "#5b3a9e",
        Name.Function: "#1d1f24 bold",
        Name.Class: "#1d1f24 bold",
        Name.Decorator: "#5b3a9e",
        Name.Tag: "#3d3dc4",
        Name.Attribute: "#8a4b14",
        String: "#2d6a4f",
        String.Doc: "italic #6f727b",
        Number: "#8a4b14",
        Operator: "#4a4d55",
        Operator.Word: "#3d3dc4",
        Punctuation: "#4a4d55",
        Generic.Heading: "bold",
        Generic.Emph: "italic",
        Generic.Strong: "bold",
        Error: "#b42318",
    }


def _lexer(language: str | None):
    try:
        return get_lexer_by_name(language or "text", stripnl=False)
    except ClassNotFound:
        return TextLexer(stripnl=False)


def code_html(code: str, language: str | None, line_prefix: str | None = None) -> Markup:
    """Highlighted ``<pre>``; with ``line_prefix`` every line gets its own span
    (``id=<prefix>-N``) so CSS can number lines and wrap them cleanly."""
    formatter = HtmlFormatter(
        style=VerbaPaper, nowrap=False, cssclass="hl",
        linespans=line_prefix or "", wrapcode=True,
    )
    return Markup(highlight(code.rstrip("\n") + "\n", _lexer(language), formatter))


def stylesheet() -> str:
    return HtmlFormatter(style=VerbaPaper, cssclass="hl").get_style_defs(".hl")
