# File classification and matching

Load this only during the Analysis and Organization phases. `verba analyze`
implements these rules (`src/verba/naming.py`, `src/verba/analyze.py`); this
file explains them so you can judge its output and resolve what it can't.

## Roles

| Role        | Extensions                                   | Notes                                   |
|-------------|----------------------------------------------|-----------------------------------------|
| assignment  | `.pdf`                                       | The teacher's statement. Usually one.   |
| answer      | `.md` `.txt` `.docx` `.pdf`                  | Student prose.                          |
| screenshot  | `.png` `.jpg` `.jpeg`                        | Evidence; captioned and numbered.       |
| code        | `.py` `.java` `.html` `.css` `.js` `.sql` …  | Rendered verbatim, never edited.        |
| unknown     | anything else                                | Reported, never silently dropped.       |

**Assignment detection**, first rule with exactly one candidate wins:
1. PDF named like a statement (`enunciado`, `enunciat`, `assignment`,
   `statement`, `instrucciones`, `consigna`, `practica`).
2. The only PDF without an exercise number.
3. The only PDF named `activitat/actividad/activity/tarea/tasca/task N`.
Several candidates at any step → the engine warns; ask the user.

**Exercises in the assignment:** lines starting with an exercise word +
number (`Ejercicio 3: …`), accepted only in increasing order (back references
are skipped). Without those, a strict `1.` `2.` `3.` sequence. Sub-parts stay
inside the exercise statement; `(2 punts)` becomes `points`.
`detection: "numbered"` is low confidence (theory notes and finished reports
also have numbered sections): show the list and confirm it with the user.
`detection: "none"` → exercises are inferred from filenames; tell the user.

**Folders:** a file inside `ejercicio-02/` belongs to exercise 2 unless its own
name says otherwise. Hidden folders, `out/`, Office lock files (`~$…`) are ignored.

## Exercise identifiers in filenames

Match case-insensitively; accept `-`, `_`, `.` or space as separators:

- `ejercicio-01`, `ejercici_1`, `exercise 1`, `ex1`, `e01`, `p1`, `act-1`
- Sub-parts: `ejercicio-02b`, `ex2.1`, `2a` → exercise 2, part b / 1 / a.
  The part is kept in the model (`part`) and the preview places that file
  after the answer's "b) …" section.
- Trailing words (`-final`, `-v2`, `-resultado`) are descriptors, not new
  exercises. If `-v1` and `-v2` of the same file exist, the highest wins and
  the others are marked `superseded` (an unversioned twin counts as v0).

Leading zeros are ignored (`01` = `1`). Multiple screenshots for one exercise
keep filename order unless the answer text references them in another order.

## When the filename is not enough

The engine reads the first 15 lines of answer/code files for an explicit
mention (`# Ejercicio 3`) → `match_source: "content"`. Verify those against
the statement. Anything still `unmatched`: ask the user, never guess.
