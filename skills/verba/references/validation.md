# Validation report

Load this only during the Validation phase.

Present one compact report before rendering anything:

```
Exercises found in the assignment: N
✔ Complete:   1, 2, 4
◐ Partial:    3 — answer present, no screenshot (assignment asks for one)
✖ Missing:    5 — no files matched
? Unmatched:  captura-final.png, notas.txt
⚠ Resolved:   ex2-v1.md ignored in favour of ex2-v2.md
```

## Completeness rules

- **Complete:** every deliverable the exercise explicitly asks for is present
  (e.g. "include a screenshot" → at least one image).
- **Partial:** some material exists but an explicit deliverable is missing.
- **Missing:** nothing matched.

Do not judge whether answers are *correct* — only whether they are *present*.

## Text editing log

When the user approves the preview, they should be able to see what changed in
their prose. Keep a short list of non-trivial edits (not every comma) and offer
it on request.
