---
type: Playbook
title: "Rättelser från webbsidan"
description: "Hur förslag från webbsidan tas emot och granskas, och hur en publik sida byggs."
---

# Rättelser från webbsidan

## Så går det till

Knapparna ”Rätta eller lägg till” och ”Saknas någon?” öppnar ett formulär. Det öppnar ett förifyllt ärende i [repots ärenden](https://github.com/wanyest/birath/issues), som förslagsställaren själv skickar in. Det kräver ett GitHub-konto, och ärendet kan läsas av alla. Trädet ändras först när någon har kontrollerat förslaget och infört det i personfilen, med förslagsställaren som källa.

Adressen för nya ärenden står som `arenden` i [installningar.json](installningar.json). Ingen nyckel eller mottagare behövs.

## Publik version

`python webb/bygg.py --publik --ut docs/index.html` bygger sidan som visas med GitHub Pages, med alla personer, även levande (Anders 2026-12-25). Dokumenten som sidan hänvisar till kopieras till `docs/dokument/` så att de går att öppna på rätt sida. Utelämnas gör punkter och källor märkta `(endast familjen)`, och meningar och avsnitt under `utelamna_publikt` i [installningar.json](installningar.json). Sidan ber sökmotorer att inte ta med den.

GitHub Pages ställs in under repots Settings, Pages: ”Deploy from a branch” med mappen `/docs`. Sidan uppdateras när `docs/index.html` ändras på den valda grenen.

Vill man utelämna alla som inte säkert är döda går det att lägga till `--utan-levande`. Då försvinner också all löpande text och namn utan egen sida.
