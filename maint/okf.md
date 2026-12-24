---
type: Playbook
title: "OKF-regler för valvet"
description: "Format rules (Open Knowledge Format v0.3) that every file in the vault must follow."
---

# OKF v0.3 rules for this vault

The vault is an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md) v0.3 bundle. Follow these rules whenever you create or change a file.

- Every `.md` file except `index.md` and `log.md` starts with YAML frontmatter that has `type`, `title` and `description`. Person files use `type: Person` and keep `generation`, `fodd` and `dod`.
- Link with standard Markdown links and relative, percent-encoded paths, for example `[Johan Byraat](../personer/Johan%20Byraat%20%281620%20-%201690%29.md)`. Do not use wikilinks.
- Record sources in the `sources` frontmatter field, one entry per source with `resource` and `title`. Do not add a list of citations to the body. To attribute a single claim, use a footnote whose label is the `id` of a `sources` entry.
- `index.md` lists a directory: headings with entries `* [Title](path) - description`. Only the root `index.md` has frontmatter. Keep it.
- `log.md` has no frontmatter. Entries are grouped under `## YYYY-MM-DD` headings, newest first.
- Never change facts or sources as part of a format change.
