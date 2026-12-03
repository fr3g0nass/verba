import pytest

from verba.naming import (
    ExerciseRef,
    find_in_text,
    fold,
    parse_name,
    parse_version,
    version_group,
)


@pytest.mark.parametrize(
    "stem, expected",
    [
        ("ejercicio-01", ExerciseRef(1)),
        ("Ejercicio_1", ExerciseRef(1)),
        ("exercise 12", ExerciseRef(12)),
        ("Exercíci-02B", ExerciseRef(2, "b")),
        ("ex2.1", ExerciseRef(2, "1")),
        ("ej3", ExerciseRef(3)),
        ("e01", ExerciseRef(1)),
        ("p4", ExerciseRef(4)),
        ("act-5", ExerciseRef(5)),
        ("ejercicio-03-final", ExerciseRef(3)),
        ("ejercicio-04-v2", ExerciseRef(4)),
        ("ejercicio-01_captura", ExerciseRef(1)),
        ("captura ejercicio 6", ExerciseRef(6)),
        ("01-captura", ExerciseRef(1)),
        ("2b", ExerciseRef(2, "b")),
        ("practica-3", None),
        ("notas", None),
        ("2024-informe", None),
        ("type1", None),
    ],
)
def test_parse_name(stem, expected):
    assert parse_name(stem) == expected


def test_fold_keeps_length():
    s = "Exercíci nº 2 — Àrea"
    assert len(fold(s)) == len(s)
    assert fold(s).startswith("exercici no 2")


def test_find_in_text():
    assert find_in_text("# Ejercicio 3\nprint()") == ExerciseRef(3)
    assert find_in_text("Pregunta nº 2.1: ...") == ExerciseRef(2, "1")
    assert find_in_text("sin referencias") is None
    assert find_in_text("\n" * 30 + "Ejercicio 9") is None  # beyond the opening lines


def test_versions():
    assert parse_version("ejercicio-04-v2") == 2
    assert parse_version("ejercicio-04") is None
    assert version_group("Ejercicio-04-v1") == version_group("ejercicio_04_v2")


def test_ref_str():
    assert str(ExerciseRef(2, "b")) == "2.b"
    assert str(ExerciseRef(7)) == "7"
