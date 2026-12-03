"""Text decoding and normalisation shared by every reader.

Students hand in text produced on Windows in several encodings:

- UTF-8 (with or without BOM) from editors and Notepad,
- UTF-16 from PowerShell 5.1 redirection (``ipconfig > out.txt``),
- Windows-1252 from old Notepad "ANSI",
- CP850 from ``cmd`` redirection on Spanish/Catalan systems.

:func:`decode` picks the right one; :func:`normalize` cleans what PDF and DOCX
extraction leaves behind (zero-width spaces, look-alike characters, decorative
bullet glyphs that the document fonts do not contain).
"""

from __future__ import annotations

import codecs
import re
import unicodedata

_LETTERS = set("áéíóúàèòïüñçÁÉÍÓÚÀÈÒÏÜÑÇ")
_BOMS = (
    (codecs.BOM_UTF32_LE, "utf-32"), (codecs.BOM_UTF32_BE, "utf-32"),
    (codecs.BOM_UTF8, "utf-8-sig"),
    (codecs.BOM_UTF16_LE, "utf-16"), (codecs.BOM_UTF16_BE, "utf-16"),
)


def detect_encoding(data: bytes) -> str:
    for bom, name in _BOMS:
        if data.startswith(bom):
            return name
    sample = data[:4000]
    if len(sample) >= 4:
        odd = sample[1::2].count(0) / (len(sample) / 2)
        even = sample[0::2].count(0) / (len(sample) / 2)
        if odd > 0.3 and even < 0.05:
            return "utf-16-le"
        if even > 0.3 and odd < 0.05:
            return "utf-16-be"
    try:
        data.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        pass
    # Legacy 8-bit: the right code page yields real Spanish/Catalan letters,
    # the wrong one yields symbols (configuraci¢n, pr…ctica).
    scores = {enc: sum(c in _LETTERS for c in data.decode(enc, errors="replace"))
              for enc in ("cp1252", "cp850")}
    return "cp850" if scores["cp850"] > scores["cp1252"] else "cp1252"


def decode(data: bytes) -> tuple[str, str]:
    """Return ``(text, encoding)`` with newlines normalised to ``\\n``."""
    encoding = detect_encoding(data)
    text = data.decode(encoding, errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n"), encoding


_INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"), None)
_LOOKALIKE = str.maketrans({
    "\ua78f": "\u00b7",  # "sinological dot" some PDFs emit for the Catalan l·l
    "\u2219": "\u00b7",  # bullet operator used as middle dot
    "\u25cf": "\u2022", "\u25aa": "\u2022", "\u25a0": "\u2022", "\u2023": "\u2022",
    "\u25cb": "\u2013", "\u25e6": "\u2013", "\u2043": "\u2013",
    "\uf0b7": "\u2022",  # Symbol-font bullet from Word (private use area)
    "\u00a0": " ",  # PDF generators often encode every space as a no-break space
})
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def normalize(text: str) -> str:
    """NFC, no zero-width or control characters, common look-alikes mapped to
    the characters the document fonts actually contain."""
    text = unicodedata.normalize("NFC", text)
    text = text.translate(_INVISIBLE).translate(_LOOKALIKE)
    return _CONTROL.sub("", text)
