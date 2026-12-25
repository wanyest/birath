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

`python webb/bygg.py --publik` bygger `webb/publik/index.html`. Den utelämnar alla som inte säkert är döda, all löpande text, namn utan egen sida och länkar till dokumenten. Titta igenom resultatet innan det publiceras.
