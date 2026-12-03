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

    background_color = "#f4f5f6"
    styles = {  # noqa: RUF012 - Pygments Style API expects a plain dict
        Text: "#1d1f24",
        Comment: "#767a83",
        Comment.Preproc: "noitalic #6f727b",
        Keyword: "#2e3aa8",
        Keyword.Constant: "#2e3aa8",
        Keyword.Type: "#2e3aa8",
        Name.Builtin: "#5b3a9e",
        Name.Function: "#1d1f24",
        Name.Class: "#1d1f24",
        Name.Decorator: "#5b3a9e",
        Name.Tag: "#2e3aa8",
        Name.Attribute: "#8a4b14",
        String: "#2d6a4f",
        String.Doc: "#767a83",
        Number: "#8a4b14",
        Operator: "#4a4d55",
        Operator.Word: "#2e3aa8",
        Punctuation: "#4a4d55",
        Generic.Heading: "",
        Generic.Emph: "",
        Generic.Strong: "",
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
    # Only the bundled Plex Mono weights (400/500) may be used: a bold or italic
    # the font does not have is synthesised and embedded as a Type3 font.
    return (HtmlFormatter(style=VerbaPaper, cssclass="hl").get_style_defs(".hl")
            + "\n.hl .nf, .hl .nc, .hl .fm { font-weight: 500; }"
            + "\n.hl * { font-style: normal; }")
