---
type: Playbook
title: "Rättelser från webbsidan"
description: "Hur förslag från webbsidan tas emot och granskas, och hur en publik sida byggs."
---

# Rättelser från webbsidan

## Så går det till

Knapparna ”Rätta eller lägg till” och ”Saknas någon?” öppnar ett formulär. Förslaget blir en rad i ett kalkylark med status `ny`. Trädet ändras först när någon har kontrollerat förslaget och infört det i personfilen, med förslagsställaren som källa.

## Koppla på mottagaren

1. Skapa ett nytt Google-kalkylark.
2. Välj Tillägg, Apps Script och klistra in [mottagare.gs](mottagare.gs).
3. Välj Implementera, Ny implementering, Webbapp. Kör som dig själv och ge åtkomst till alla.
4. Lägg in webbappens adress som `mottagare` i [installningar.json](installningar.json) och bygg om sidan.

Utan adress visar formuläret texten så att den kan kopieras och skickas för hand.

## Publik version

`python webb/bygg.py --publik --ut docs/index.html` bygger sidan som visas med GitHub Pages, med alla personer, även levande (Anders 2026-12-25). Länkarna till dokumenten tas bort, liksom punkter och källor märkta `(endast familjen)`, och meningar och avsnitt under `utelamna_publikt` i [installningar.json](installningar.json). Sidan ber sökmotorer att inte ta med den.

GitHub Pages ställs in under repots Settings, Pages: ”Deploy from a branch” med mappen `/docs`. Sidan uppdateras när `docs/index.html` ändras på den valda grenen.

Vill man utelämna alla som inte säkert är döda går det att lägga till `--utan-levande`. Då försvinner också all löpande text och namn utan egen sida.
