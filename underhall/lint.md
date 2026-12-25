---
type: Playbook
title: "Lint och refaktorering"
description: "Instruction for lint and refactoring runs."
---

Read every file in `personer/`, `oversikter/` and `dokument/`. Find contradictions between pages, orphan pages with no inbound links, people and topics that are mentioned repeatedly but have no page, one-sided relations (a parent that does not list the child), and claims that seem outdated based on newer files. Check that every file follows [the format rules](okf.md).

Write a report to `underhall/lint-rapport.md` with specific fixes. Give it `type: Report`, `title` and `description`. Add each new report at the top of the body with a six-digit serial number starting at 000001, followed by the date as yyyy-mm-dd.
