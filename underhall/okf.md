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

## File names

Lowercase ASCII with hyphens, for example `jacob-birath-kyrkefalla-1822-1894.md`. The display name, with å, ä and ö, goes in `title`.

## Person files

Frontmatter has `type: Person`, `title`, `description`, `sources`, `generation`, `fodd` and `dod`. The body uses these headings, in this order, where there is something to say: `Grunddata`, `Beskrivning`, `Maka/Make`, `Barn`, `Platser`, `Uppgifter från nätet`, `Att granska`, `Källor`. `Grunddata` lists `Generation`, `Född`, `Död`, `Föräldrar`, `Make/Maka`, `Barn` and `Födelseort`, with links to other person files.

## Review marking

`granskning` is an optional frontmatter field. Leave it out when the facts are backed by the family documents or by a family member.

- `granskning: "osaker"`: the person is in the family documents, but a fact or a link is uncertain, contradicted or inferred.
- `granskning: "mojlig"`: a possible new person or link found outside the family documents and not confirmed.
- `granskning: "webb"`: a person added from an online source that cites parish records. The originals have not been checked.

`Att granska` lists, as bullets, what needs review. `Uppgifter från nätet` lists web findings as bullets that start with `Bekräftar:`, `Tillägg:` or `Obekräftat:` and link to the page. Add the page to `sources` as well. A web finding never overwrites a fact from the documents. `oversikter/granskning.md` collects everything that is open.

## Rules

- Every `.md` file except `index.md` and `log.md` has `type`, `title` and `description`.
- Link with standard Markdown links and relative paths. Do not use wikilinks. A link to a person who has no file yet is allowed.
- Record sources in the `sources` frontmatter field. Do not add a list of citations to the body. To attribute a single claim, use a footnote whose label is the `id` of a source.
- `index.md` lists a directory: headings with entries `* [Title](path) - description`. Only the root `index.md` has frontmatter.
- `log.md` has no frontmatter. Entries are grouped under `## YYYY-MM-DD` headings, newest first.
- Never change facts or sources as part of a format or structure change.
