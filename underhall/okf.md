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
- `fordjupning/` has one page per research topic, written in Swedish, with footnotes and a final `Källor` heading.
- `bilder/` has pictures used on person and topic pages.
- `beslut/` has one file per decision about a link or a fact, see below.
- `.github/README.md` is the repo's front page on GitHub. It is outside the bundle and has no frontmatter.
- `webb/` has the website built from the person files. Run `python webb/bygg.py` after changing them, and `python webb/bygg.py --publik --ut docs/index.html` for the public copy in `docs/`, which GitHub Pages shows. The page names living people.
- `AGENTS.md` has the instructions for every AI agent. `CLAUDE.md` only imports it, so change `AGENTS.md`. `.claude/` has the roles for the Claude Code research team, started with `/slaktteam`. They are outside the bundle.

## File names

Lowercase ASCII with hyphens, for example `jacob-birath-kyrkefalla-1822-1894.md`. The display name, with å, ä and ö, goes in `title`.

The display name never says whose son or daughter the person is (Anders, 2026-12-26): write `Lena Birath`, not `Lena Birath (Kents dotter)`, in titles and link texts. The parent belongs in `Föräldrar`, and the website's search shows it for namesakes. A file name may keep such a suffix to stay unique. Other additions, such as `(Lennarts hustru)`, stay.

## Person files

Frontmatter has `type: Person`, `title`, `description`, `sources`, `generation`, `fodd` and `dod`. The body uses these headings, in this order, where there is something to say: `Grunddata`, `Beskrivning`, `Maka/Make`, `Barn`, `Platser`, `Uppgifter från nätet`, `Att granska`, `Källor`. `Grunddata` lists `Generation`, `Född`, `Död`, `Föräldrar`, `Make/Maka`, `Barn` and `Födelseort`, with links to other person files.

## Review marking

`granskning` is an optional frontmatter field. Leave it out when the facts are backed by the family documents, by a family member, or by an original church book page that has been read.

- `granskning: "osaker"`: the person is in the family documents or an original church book, but a fact or a link is uncertain, contradicted or inferred.
- `granskning: "mojlig"`: a possible new person or link found outside the family documents and not confirmed.
- `granskning: "webb"`: a person added from an online source that cites parish records. The originals have not been checked.

`Att granska` lists, as bullets, what needs review. `Uppgifter från nätet` lists web findings as bullets that start with `Bekräftar:`, `Tillägg:` or `Obekräftat:` and link to the page. Add the page to `sources` as well. A web finding never overwrites a fact from the documents. What is open is listed in GitHub issues, see below.

## Issues for open questions

GitHub issues with the label `granskning` are the master list of everything that is open (Anders, 2026-12-26). There is one issue per question or branch, with a checklist. Do not keep a second list in the repository; `oversikter/granskning.md` only points to the issues. The website shows the issues under `Ärenden`.

When research turns up a new uncertainty, register it at once:

1. Add a checklist line to the issue that fits, or open a new issue with the label `granskning`.
2. For a person page the line is `- [ ] [Title](https://wanyest.github.io/birath/#granska/<file name without .md>) (osäker): text`. Use `(möjlig)` or `(från nätet)` to match `granskning`, and leave the marker out if the person has no `granskning`.
3. Set `granskning`, `arende` (the issue number, for example `arende: "17"`) and an `Att granska` bullet in the person file. Every sentence of the bullet must also be in the line.
4. Something without a person page, or a web finding about a person who is not under review, is a plain line or uses a `#familj/<file name>` link.

When a point is settled, tick the line in the issue and add the outcome, then remove `granskning`, `arende` and the bullet from the person file. Close the issue when every box is ticked. Anyone can tick a box on GitHub, so start research by running the check below and bring the person files up to date.

Run `python underhall/kontrollera_arenden.py` before every pull request that touches person files or after editing issues, and fix every difference it reports.

- Other labels: `pågår` (someone is working on it), `behöver Anders`, `behöver arkivbesök`, and `webbförslag` for proposals sent from the website.
- Living persons may be named in the issues (Anders, 2026-12-25).

## How a finding was checked

A finding from a church book or a state register ends with how it was checked, in parentheses:

- `(original: <volume>, bild N)`, with the image number linked: the page itself was read in Riksarkivet's image viewer. An original may settle a reading that the family documents leave open.
- `(avskrift: <volume>, Släktdata)`: read in a transcription of the church book, not in the original.
- `(Sveriges dödbok via Släktdata)`: the state death index, 1947–2006.

A finding without any of these rests on what others say.

## Decision log

Anders asked (2026-12-27) for a log of every decision: links between persons that are found or rejected, and other facts that are confirmed or rejected. `beslut/` has one file per decision, written in Swedish, and the website shows them under `Beslut` and on each person card.

A file is named `YYYY-MM-DD-short-name.md` and has this frontmatter:

```yaml
type: Decision
title: "Är Jean Pira far till Johan Byraat?"   # the question
description: "Troligen. Publicerad forskning säger det, men ingen handling som jag har sett."   # the answer
beslut: "troligt"          # bekräftat, troligt, obelagt or avfärdat
datum: "2026-12-25"        # when the decision was taken
av: "Claude"               # Claude, Anders or "Claude och Anders"
personer: [johan-byraat-1620-1690, jean-pira-1593-1679]   # file names without .md
samband: "förälder"        # optional: förälder (child listed first), make or "samma person"
arende: "17"               # optional: the GitHub issue
ersatter: [2026-12-25-...] # optional: the older decisions this one replaces
borttagna: [...]           # optional: persons in personer whose page has been removed
sources:                   # as in person files
```

The body starts with the answer and has the headings `Skäl för`, `Skäl emot` and `Vad som skulle ändra beslutet`. Cite with `[^id]` and say when a source was read in original.

The four levels:

- `bekräftat`: an original page, a state register or word from the family, and nothing speaks against it.
- `troligt`: good reasons but not checked, for example a transcription, the census, cashol.se or an identification by name, year and parish.
- `obelagt`: possible, but nothing settles it. A link may still be in the tree, marked with `granskning`.
- `avfärdat`: wrong or not holding together. The link is not in the tree.

Rules:

- Write the decision in the same change as the person files. Also write one when you reject something, so that nobody investigates it twice.
- Never change or delete an old decision. Write a new one with `ersatter`.
- An open question stays in its GitHub issue. When it is settled, the outcome goes into the log too.
- Entries written after the fact have `efterhand: "ja"`. Do not add reasons that were not recorded.
- When you finish a task, tell Anders which decisions you took.
- Run `python underhall/kontrollera_beslut.py` before every pull request. It fails when a parent or spouse link, a birth or death date or a `granskning` marking has changed, or a person has been added or removed, without a new decision naming those persons. It also fails when an old decision has been edited or a rejected link is still in the tree. It runs on every pull request in GitHub Actions too.

## Research log

`oversikter/forskningslogg.md` is written for the family to read, in Swedish. Whenever research adds or changes something about a person or a relationship, add an entry there: what was searched, what was found, what changed and what is still open. It has one `## YYYY-MM-DD` heading per day, newest first, and one `###` heading per entry. Link persons with relative links to their files. Changes to files or the website belong in `log.md`, not here.

## Pictures

A person or topic page shows pictures under a `Bilder` heading, one bullet each: a Markdown image with a caption that says what it shows, volume and image, followed by a link with the text `Originalet`. Keep files under 300 kB and at most 1600 px wide. End the bullet with `(endast familjen)` if the picture concerns living people or the right to show it is unclear. The mark is a note to readers only: the website shows every picture (Anders 2026-12-26). Riksarkivet marks most older records as public domain; books that need a login there get the mark.

## Citations

Every entry in a person file's `sources` has an `id` (a to z, digits and hyphens) and a `resource` that points as close to the fact as possible, such as a page in a PDF or an image in a church book. Put `[^id]` after each fact in the body. No footnote definitions are needed in person files.

Cite a source only for what it says. A fact that no listed source supports is marked `*(källa saknas)*`. Topic pages and the research log use ordinary footnotes with definitions at the bottom.

## Rules

- Every `.md` file except `index.md` and `log.md` has `type`, `title` and `description`.
- Link with standard Markdown links and relative paths. Do not use wikilinks. A link to a person who has no file yet is allowed.
- Record sources in the `sources` frontmatter field. Do not add a list of citations to the body. To attribute a single claim, use a footnote whose label is the `id` of a source.
- `index.md` lists a directory: headings with entries `* [Title](path) - description`. Only the root `index.md` has frontmatter.
- `log.md` has no frontmatter. Entries are grouped under `## YYYY-MM-DD` headings, newest first.
- Never change facts or sources as part of a format or structure change.
