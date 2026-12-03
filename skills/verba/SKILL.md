---
name: verba
description: Turn a folder of academic work (teacher's assignment PDF, screenshots, answers in MD/TXT/DOCX/PDF, code files) into a polished, professionally laid-out PDF submission. Use when the user asks to assemble, organize, format or "make a PDF" of a homework, lab, practice or activity from its raw files. Always produces an HTML preview and waits for explicit approval before the final PDF.
---

# Verba

From raw work to refined documents.

Verba turns a student's raw files into a submission-ready PDF that follows the
teacher's exercise order. You orchestrate; the deterministic work (reading
files, rendering) belongs to the `verba` Python engine.

> **Status (v0.0.1):** the engine only exposes `verba --version`. Until the
> pipeline commands exist, do the analysis and organization steps manually
> following this skill, and tell the user that HTML/PDF generation is not
> implemented yet. Never pretend a step ran if it did not.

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

1. **Analysis** — locate the assignment PDF, extract its exercises (number,
   title, what is asked). Inventory every other file. See
   [references/file-matching.md](references/file-matching.md).
2. **Organization** — map each file to an exercise and build the document
   outline in the teacher's order.
3. **Validation** — list ⏸ to the user:
   - exercises with no answer, no screenshot, or partial material;
   - files that could not be matched to any exercise;
   - ambiguous matches you resolved and how.
   Ask before guessing on anything ambiguous.
   See [references/validation.md](references/validation.md).
4. **Preview** — render the HTML preview and give the user its path ⏸.
5. **Approval** — wait for an explicit "yes / approve / generate". Any change
   request goes back to step 2 or 4.
6. **Final PDF** — render the approved document to A4 PDF and report the path.

## Output language

Write all generated text (headings, captions, report messages) in the language
of the assignment unless the user asks otherwise.
