# File classification and matching

Load this only during the Analysis and Organization phases.

## Roles

| Role        | Extensions                                   | Notes                                   |
|-------------|----------------------------------------------|-----------------------------------------|
| assignment  | `.pdf`                                       | The teacher's statement. Usually one.   |
| answer      | `.md` `.txt` `.docx` `.pdf`                  | Student prose.                          |
| screenshot  | `.png` `.jpg` `.jpeg`                        | Evidence; captioned and numbered.       |
| code        | `.py` `.java` `.html` `.css` `.js` `.sql` …  | Rendered verbatim, never edited.        |
| unknown     | anything else                                | Reported, never silently dropped.       |

**Assignment detection:** the PDF whose name suggests a statement
(`enunciado`, `enunciat`, `assignment`, `practica`, `activitat`…) or, failing
that, the PDF without an exercise number. If two candidates remain, ask.

## Exercise identifiers in filenames

Match case-insensitively; accept `-`, `_`, `.` or space as separators:

- `ejercicio-01`, `ejercici_1`, `exercise 1`, `ex1`, `e01`, `p1`, `act-1`
- Sub-parts: `ejercicio-02b`, `ex2.1`, `2a` → exercise 2, part b / 1 / a.
- Trailing words (`-final`, `-v2`, `-resultado`) are descriptors, not new
  exercises. If `-v1` and `-v2` both exist, use the highest and mention it.

Leading zeros are ignored (`01` = `1`). Multiple screenshots for one exercise
keep filename order unless the answer text references them in another order.

## When the filename is not enough

Open the file only then. Look for an explicit exercise reference in the first
lines/text. If still unclear, mark it **unmatched** and ask the user.
