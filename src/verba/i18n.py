"""Interface strings for generated documents (es / ca / en) and language detection."""

from __future__ import annotations

import re
from collections import Counter

from verba.naming import fold

STRINGS: dict[str, dict[str, object]] = {
    "es": {
        "exercise": "Ejercicio", "statement": "Enunciado", "contents": "Índice",
        "figure": "Figura", "listing": "Listado", "point": "punto", "points": "puntos",
        "no_answer": "No se ha encontrado ninguna respuesta para este ejercicio.",
        "student": "Alumno/a", "teacher": "Profesor/a", "subject": "Asignatura",
        "course": "Curso", "group": "Grupo", "school": "Centro", "date": "Fecha",
        "review_title": "Vista previa para revisión",
        "review_note": "Las marcas de revisión no aparecerán en el PDF final.",
        "complete": "Completo", "partial": "Parcial", "missing": "Sin respuesta",
        "unmatched": "Archivos sin asignar", "sources": "Archivos",
        "unsupported_image": "Imagen en un formato que el navegador no puede mostrar",
        "answer": "Respuesta", "table": "Tabla", "statement_page": "pág. {n} del enunciado",
        "n_parts": ("apartado", "apartados"), "n_figures": ("figura", "figuras"),
        "n_tables": ("tabla", "tablas"), "n_listings": ("listado", "listados"),
        "lists_title": "Figuras, tablas y listados",
        "cover_answered": "Ejercicios con respuesta", "cover_points": "Puntos",
        "cover_pages": "Páginas",
        "annex_title": "Anexo. Archivos de la entrega", "col_file": "Archivo",
        "col_exercise": "Ejercicio", "col_type": "Tipo", "col_status": "Estado",
        "role_answer": "respuesta", "role_code": "código", "role_screenshot": "captura",
        "file_included": "incluido", "file_not_used": "no incluido",
    },
    "ca": {
        "exercise": "Exercici", "statement": "Enunciat", "contents": "Índex",
        "figure": "Figura", "listing": "Llistat", "point": "punt", "points": "punts",
        "no_answer": "No s'ha trobat cap resposta per a aquest exercici.",
        "student": "Alumne/a", "teacher": "Professor/a", "subject": "Matèria",
        "course": "Curs", "group": "Grup", "school": "Centre", "date": "Data",
        "review_title": "Previsualització per revisar",
        "review_note": "Les marques de revisió no apareixeran al PDF final.",
        "complete": "Complet", "partial": "Parcial", "missing": "Sense resposta",
        "unmatched": "Fitxers sense assignar", "sources": "Fitxers",
        "unsupported_image": "Imatge en un format que el navegador no pot mostrar",
        "answer": "Resposta", "table": "Taula", "statement_page": "pàg. {n} de l'enunciat",
        "n_parts": ("apartat", "apartats"), "n_figures": ("figura", "figures"),
        "n_tables": ("taula", "taules"), "n_listings": ("llistat", "llistats"),
        "lists_title": "Figures, taules i llistats",
        "cover_answered": "Exercicis amb resposta", "cover_points": "Punts",
        "cover_pages": "Pàgines",
        "annex_title": "Annex. Fitxers del lliurament", "col_file": "Fitxer",
        "col_exercise": "Exercici", "col_type": "Tipus", "col_status": "Estat",
        "role_answer": "resposta", "role_code": "codi", "role_screenshot": "captura",
        "file_included": "inclòs", "file_not_used": "no inclòs",
    },
    "en": {
        "exercise": "Exercise", "statement": "Statement", "contents": "Contents",
        "figure": "Figure", "listing": "Listing", "point": "point", "points": "points",
        "no_answer": "No answer was found for this exercise.",
        "student": "Student", "teacher": "Teacher", "subject": "Subject",
        "course": "Course", "group": "Group", "school": "School", "date": "Date",
        "review_title": "Preview for review",
        "review_note": "Review marks will not appear in the final PDF.",
        "complete": "Complete", "partial": "Partial", "missing": "No answer",
        "unmatched": "Unassigned files", "sources": "Files",
        "unsupported_image": "Image in a format browsers cannot display",
        "answer": "Answer", "table": "Table", "statement_page": "p. {n} of the assignment",
        "n_parts": ("part", "parts"), "n_figures": ("figure", "figures"),
        "n_tables": ("table", "tables"), "n_listings": ("listing", "listings"),
        "lists_title": "Figures, tables and listings",
        "cover_answered": "Exercises answered", "cover_points": "Points",
        "cover_pages": "Pages",
        "annex_title": "Appendix. Submitted files", "col_file": "File",
        "col_exercise": "Exercise", "col_type": "Type", "col_status": "Status",
        "role_answer": "answer", "role_code": "code", "role_screenshot": "screenshot",
        "file_included": "included", "file_not_used": "not included",
    },
}

_MARKERS = {
    "ca": {"exercici", "amb", "dels", "els", "aquest", "aquesta", "fitxer", "tambe",
           "perque", "mitjancant", "pots", "fes", "cal", "tasca", "activitat", "i", "que",
           "una", "seguents", "crea", "realitza"},
    "es": {"ejercicio", "con", "los", "las", "del", "este", "esta", "archivo", "tambien",
           "porque", "mediante", "puedes", "haz", "hay", "tarea", "actividad", "y",
           "siguientes", "crea", "realiza", "el"},
    "en": {"the", "and", "with", "this", "file", "exercise", "write", "create", "your",
           "of", "following", "task", "activity", "is"},
}


def detect_language(text: str, default: str = "es") -> str:
    words = Counter(re.findall(r"[a-z]+", fold(text)))
    scores = {lang: sum(words[w] for w in markers) for lang, markers in _MARKERS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else default


def strings(lang: str) -> dict[str, str]:
    return STRINGS.get(lang, STRINGS["es"])


# Review messages keyed by issue code / analysis note. {n} and {ext} are filled in.
MESSAGES: dict[str, dict[str, str]] = {
    "es": {
        "no_files": "Ningún archivo corresponde a este ejercicio.",
        "screenshot_requested": "El enunciado pide una captura y no se ha encontrado ninguna.",
        "code_requested": "El enunciado menciona código y no hay archivo de código "
                          "(puede estar dentro de la respuesta).",
        "unreadable_file": "No se ha podido leer el archivo.",
        "empty_file": "El archivo no contiene texto.",
        "no_content": "Todos los archivos están vacíos o no se pueden leer.",
        "no_ref": "Sin referencia a ningún ejercicio.",
        "not_in_assignment": "El ejercicio {n} no existe en el enunciado.",
        "unsupported": "Tipo de archivo no admitido ({ext}).",
        "other_assignment": "Parece otro enunciado en PDF.",
    },
    "ca": {
        "no_files": "Cap fitxer correspon a aquest exercici.",
        "screenshot_requested": "L'enunciat demana una captura i no se n'ha trobat cap.",
        "code_requested": "L'enunciat esmenta codi i no hi ha cap fitxer de codi "
                          "(pot ser dins de la resposta).",
        "unreadable_file": "No s'ha pogut llegir el fitxer.",
        "empty_file": "El fitxer no conté text.",
        "no_content": "Tots els fitxers són buits o no es poden llegir.",
        "no_ref": "Sense referència a cap exercici.",
        "not_in_assignment": "L'exercici {n} no existeix a l'enunciat.",
        "unsupported": "Tipus de fitxer no admès ({ext}).",
        "other_assignment": "Sembla un altre enunciat en PDF.",
    },
}

_NOTE_PATTERNS = (
    (re.compile(r"^no exercise reference found$"), "no_ref"),
    (re.compile(r"^exercise (?P<n>\d+) is not in the assignment$"), "not_in_assignment"),
    (re.compile(r"^unsupported file type '(?P<ext>[^']*)'$"), "unsupported"),
    (re.compile(r"^looks like another assignment PDF$"), "other_assignment"),
)


def issue_text(issue: dict, lang: str) -> str:
    return MESSAGES.get(lang, {}).get(issue["code"], issue["message"])


def note_text(note: str | None, lang: str) -> str:
    table = MESSAGES.get(lang)
    if not note or not table:
        return note or ""
    for pattern, key in _NOTE_PATTERNS:
        if m := pattern.match(note):
            return table[key].format(**m.groupdict())
    return note
