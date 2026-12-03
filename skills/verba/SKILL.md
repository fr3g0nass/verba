---
name: verba
description: Turn a folder of academic work (teacher's assignment PDF, screenshots, answers in MD/TXT/DOCX/PDF, code files) into a polished, professionally laid-out PDF submission. Use when the user asks to assemble, organize, format or "make a PDF" of a homework, lab, practice or activity from its raw files. Always produces an HTML preview and waits for explicit approval before the final PDF.
---

# Verba

From raw work to refined documents.

Verba turns a student's raw files into a submission-ready PDF that follows the
teacher's exercise order. You orchestrate; the deterministic work (reading
files, rendering) belongs to the `verba` Python engine.

> **Status (v0.4.0):** `analyze`, `validate`, `model`, `preview` and `build`
> are implemented. Never pretend a step ran: report the engine's real output.

## Non-negotiable rules

1. **Never invent content.** No answers, results, outputs, screenshots or code
   that are not in the user's files. A missing answer is reported, not written.
2. **Edit, don't rewrite.** Fix spelling, grammar and clarity; keep meaning,
   technical claims, numbers and the author's voice. Never touch code.
3. **Teacher's order wins.** The assignment defines exercise order and numbering.
4. **No final PDF without explicit approval** of the HTML preview in chat.
5. **Read only what is needed.** Inventory by filename first; open file
   contents only to resolve classification or to extract text for the document.

## Workflow

Run the phases in order. Stop and report at each checkpoint marked ⏸.

1. **Analysis** — run `verba analyze <folder> --json` (add
   `--assignment <pdf>` if it reports several candidates). It returns the
   assignment's exercises in order, every file with its role, status
   (`matched`, `unmatched`, `superseded`, `unsupported`) and how it was matched
   (`filename`, `folder`, `content`). Work from this JSON; don't re-open files
   it already classified. Detection rules:
   [references/file-matching.md](references/file-matching.md).
2. **Organization** — check the engine's result against the assignment
   statements: confirm `content` matches, resolve `unmatched` files (ask the
   user when unsure) and build the outline in the teacher's order.
3. **Validation** — run `verba model <folder> -o <folder>/out/verba.document.json`
   (same `--assignment` as step 1), then show ⏸ the report from
   `verba validate <folder>` in the user's language, plus any ambiguous match
   you resolved. Ask before guessing on anything ambiguous.
   Then proofread the `text` blocks of the model in place (never `code`).
   See [references/validation.md](references/validation.md).
4. **Preview** — ask for the cover details (name, subject, course, group,
   teacher, school, date; all optional) and write them to `<folder>/verba.toml`
   only with what the user gave. Then run
   `verba preview <folder> --model <folder>/out/verba.document.json` and give
   the user the path of `out/preview/index.html` ⏸. Point out exercises marked
   partial/missing and unassigned files: they stay visible, never hidden.
   See [references/preview.md](references/preview.md).
5. **Approval** — wait for an explicit "yes / approve / generate". Any change
   request goes back to step 2, 3 or 4. Approval of an earlier preview does
   not cover a later one.
6. **Final PDF** — only after step 5, run
   `verba build <folder> --model <folder>/out/verba.document.json` (the same
   model and `verba.toml` the approved preview used) and report the PDF path
   and page count. See [references/build.md](references/build.md).

## Output language

Write all generated text (headings, captions, report messages) in the language
of the assignment unless the user asks otherwise.
