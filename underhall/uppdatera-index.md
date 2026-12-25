---
type: Playbook
title: "Uppdatera index"
description: "Instruction for regenerating the index files."
---

Walk through all the files and update the index files based on what you find. Follow [the format rules](okf.md).

- The root `index.md` lists the overviews and the folders. Keep its frontmatter.
- Each folder has its own `index.md` that lists every file in it: `* [Title](path) - one-line description`. In `personer/`, group the entries by generation.
- Relationships, places, open questions and missing persons belong in the pages under [oversikter](../oversikter/index.md), not in the index files.

For the PDF files, use the pdf-mcp connector where possible. Where that does not work, use the standard pdf-viewer connector.
