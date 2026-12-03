# Preview

Load this only during the Preview phase.

## Cover: `verba.toml`

Write it in the activity folder, with **only** the fields the user gave you.
Empty or absent fields are simply not printed: never fill them in yourself.

```toml
language = "es"            # es | ca | en; omit to detect from the assignment

[cover]
title    = "..."           # omit to use the assignment's own title
subtitle = "..."
subject  = "..."
course   = "..."
group    = "..."
student  = "..."
teacher  = "..."
school   = "..."
date     = "..."           # write it as the user wants it shown

[layout]
exercise_page_break = false   # true: each exercise starts on a new page
show_statements     = true    # print the teacher's statement above each answer
```

## Commands

```
verba preview <folder> --model <folder>/out/verba.document.json   # review mode
verba preview <folder> --model ... --final                         # as the PDF will look
```

Output: `<folder>/out/preview/index.html` + `assets/` (copies; the student's
files are never modified). Re-running replaces the previous preview.

## What the user sees

- **Review mode** (default): a top bar with complete/partial/missing counts,
  a status note under every exercise (files used, issues), source filenames
  under figures, and an appendix of unassigned files. None of this goes in the PDF.
- **Final mode**: cover, contents, exercises in the teacher's order. An
  exercise without files still appears, with a neutral "no answer found" note.
- Figures are numbered ("Figura 3"); a caption is shown only if the model's
  `caption` is set. Code listings are numbered with their filename and
  syntax-highlighted. Screenshots are never enlarged beyond their real size.

## Before asking for approval

Ask the user to check: order, missing/partial exercises, figure placement,
captions, cover data. Mention that fonts load from Google Fonts when online
(system fonts otherwise) and that page numbers in the contents arrive with the
PDF step.
