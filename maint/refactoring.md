---
type: Playbook
title: "Lint och refaktorering"
description: "Instruction for lint and refactoring runs."
---

Read every file in /journal, /personer and /notes. Find contradictions between pages, orphan pages with no inbound links, concepts, meetings, people and so on that are mentioned repeatedly but have no dedicated page, and claims that seem outdated based on newer files. Also check that every file follows [the OKF rules](okf.md).

Write a lint report to /lint-report.md with specific fixes and improvements of the files and structure you find. Give the report `type: Report` frontmatter. Add each new report at the top of the body with a six-digit serial number starting at 000001, followed by today's date as yyyy-mm-dd.
