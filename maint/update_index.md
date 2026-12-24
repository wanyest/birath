---
type: Playbook
title: "Uppdatera index"
description: "Instruction for regenerating the index files."
---

Every run, walk through all the files in the project and update the index files based on what you find. Follow [the OKF rules](okf.md).

- The root `index.md` lists the root pages and the directories. Keep its frontmatter.
- Each directory has its own `index.md` that lists every file in it: `* [Title](path) - one-line description`. In the description, mention the people you know have a connection to the file.
- Overviews of relationships, places, definitions and todos belong in [Valvöversikt](../notes/Valv%C3%B6versikt.md), not in the index files, so that they can be located quickly.

For the PDF files, use the pdf-mcp connector where possible. Where that does not work, use the standard pdf-viewer connector.
