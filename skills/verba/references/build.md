# Build (final PDF)

Load this only after the user explicitly approved the current preview.

```bash
verba build <folder> --model <folder>/out/verba.document.json
```

- Use exactly the model and `verba.toml` of the approved preview. If anything
  changed after approval, show a new preview and ask again.
- Output: `<folder>/out/<folder-name>.pdf` (`-o other.pdf` to change it). The
  printed HTML stays in `out/build/`.
- **Exit 2, "exercises without answers"**: tell the user which ones. Add
  `--allow-incomplete` only if the user confirms they want to submit anyway.
- **Exit 2, "no Chromium-based browser found"**: ask the user to install or
  point to Edge/Chrome/Chromium (`--browser <exe>` or `VERBA_BROWSER`). Never
  produce the PDF another way.
- **Exit 1 with font warnings**: the PDF exists but uses fonts outside IBM
  Plex. Report it; do not hide it.
- "contents page numbers did not settle": ask the user to check the contents
  page of the PDF.

Report: PDF path, number of pages and any warning, in the user's language.
