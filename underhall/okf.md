---
type: Playbook
title: "Format och struktur"
description: "Open Knowledge Format v0.3 rules and folder structure for this repository."
---

# Format and structure

This repository is an [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md) v0.3 bundle. It is not an Obsidian vault.

## Folders

- `personer/` has one file per person.
- `dokument/` has the scanned source documents and the page about the book.
- `oversikter/` has pages that summarise across persons.
- `underhall/` has these instructions.
- `webb/` has the website built from the person files. Run `python webb/bygg.py` after changing them. The page contains living people. Do not publish it until Anders says so.

## File names

Lowercase ASCII with hyphens, for example `jacob-birath-kyrkefalla-1822-1894.md`. The display name, with å, ä and ö, goes in `title`.

## Person files

Frontmatter has `type: Person`, `title`, `description`, `sources`, `generation`, `fodd` and `dod`. The body uses these headings, in this order, where there is something to say: `Grunddata`, `Beskrivning`, `Maka/Make`, `Barn`, `Platser`, `Källor`. `Grunddata` lists `Generation`, `Född`, `Död`, `Föräldrar`, `Make/Maka`, `Barn` and `Födelseort`, with links to other person files.

## Rules

- Every `.md` file except `index.md` and `log.md` has `type`, `title` and `description`.
- Link with standard Markdown links and relative paths. Do not use wikilinks. A link to a person who has no file yet is allowed.
- Record sources in the `sources` frontmatter field. Do not add a list of citations to the body. To attribute a single claim, use a footnote whose label is the `id` of a source.
- `index.md` lists a directory: headings with entries `* [Title](path) - description`. Only the root `index.md` has frontmatter.
- `log.md` has no frontmatter. Entries are grouped under `## YYYY-MM-DD` headings, newest first.
- Never change facts or sources as part of a format or structure change.
