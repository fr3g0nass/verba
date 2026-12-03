# Validation and proofreading

Load this only during the Validation phase.

## The report

`verba validate <folder>` prints it; `verba model` contains the same data in
`summary` and in each exercise's `status` / `issues`. Relay it in the user's
language, compactly:

```
Exercises in the assignment: 4 — complete 2 · partial 1 · missing 1
✔ 1, 2
◐ 3 — the statement asks for a screenshot; none found
✖ 4 — no files
? Unmatched: captura-final.png, notas.txt
```

Statuses judge **presence, not correctness**:

| status     | meaning                                                            |
|------------|--------------------------------------------------------------------|
| `complete` | material present, nothing explicitly requested is missing          |
| `partial`  | a `warning` issue: requested screenshot absent, files empty/unreadable |
| `missing`  | no file matched                                                     |

Issue codes: `no_files`, `screenshot_requested`, `unreadable_file`,
`no_content` (warnings) · `empty_file`, `code_requested` (info).
`code_requested` is info only: code is often pasted inside a DOCX. Check the
blocks before mentioning it. Requirement detection is keyword-based: read the
statement yourself when an exercise looks wrongly flagged.

## The document model (`verba.document/1`)

```
meta, summary, unmatched[], warnings[]
exercises[]: number, title, points, page, statement, status, issues[], blocks[]
blocks[]: text{format, text} · code{language, text} · image{width, height, caption}
          embedded_image{rel_id, index} (picture inside a DOCX) · error{message}
          every block has `source`
```

Block order: answers → code → screenshots; DOCX keeps its internal order.
You may reorder blocks inside an exercise if the student's text clearly refers
to a screenshot before/after it.

## Proofreading rules

Edit `text` blocks in place:

- Fix spelling, grammar, punctuation and clumsy phrasing.
- Keep meaning, technical terms, numbers, commands and the author's voice.
- Don't add content, conclusions or explanations that aren't there.
- Never edit `code` blocks, or inline code / command output inside text.
- You may set `caption` on `image` blocks only from what the student wrote
  or the filename. Never describe what you imagine the image shows.

Keep a short list of non-trivial edits (not every comma) and offer it on
request.
