# Preview

Load this only during the Preview phase. The visual system is specified in
`docs/SISTEMA_VISUAL.md`; you do not choose layout, fonts or colours.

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
exercise_page_break = true    # each exercise opens a page (needed for running heads and edge markers)
show_statements     = true    # print the teacher's statement above each answer
annex_files         = true    # closing annex listing every submitted file and whether it was used
```

## Commands

```
verba preview <folder> --model <folder>/out/verba.document.json   # review mode
verba preview <folder> --model ... --final                         # as the PDF will look
```

Output: `<folder>/out/preview/index.html` + `assets/` (copies of images and the
bundled IBM Plex fonts; the student's files are never modified).

## Placing evidence next to its apartat

A screenshot or code file goes right after the matching "a) …" section of the
written answer **only** when its file name declares the apartat
(`exercici-1b-compartir.png` → apartat b). Without that, it goes at the end of
the answer in file order. Never rename student files to force a placement; if
the user wants a different order, ask and edit the order of `blocks` in the
model instead.

## Captions

A figure shows "Figura N" and, only if the model has one, a caption. You may set
`caption` on an `image` block only from words the student wrote (or the user
gives you). Never describe what you think a screenshot shows.

## What the user sees

- **Review mode** (default): status under every exercise (grey when complete,
  red when partial or missing), issues, files used, source file under each
  figure, reasons for unused files in the annex. None of this reaches the PDF.
- **Final mode**: cover, contents, exercises in the teacher's order, annex. An
  exercise without files still appears with its statement and a neutral note.
- On screen the body is one continuous sheet: real pagination, page numbers in
  the contents, running heads and edge markers exist only in the printed PDF.

## Before asking for approval

Ask the user to check: order, missing/partial exercises, figure placement,
captions and cover data. Approval of an earlier preview does not cover a later one.
