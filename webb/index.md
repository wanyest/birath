# Webbsida

* [Släkten Birath](slakten-birath.html) - Interaktiv sida med solfjäder, familjevy, tidslinje och karta. Öppnas direkt i webbläsaren.
* [Byggskript](bygg.py) - Bygger om sidan från personfilerna med `python webb/bygg.py`.
* [Rättelser från webbsidan](rattelser.md) - Hur förslag tas emot och hur den publika versionen byggs.
* [Förslag utan GitHub-konto](cloudflare.md) - Guide för att koppla formuläret till GitHubs ärenden via Cloudflare.
* [Mottagaren](mottagare-worker.js) - Koden som tar emot förslag och skapar ärenden.
* [Inställningar](installningar.json) - Adressen för nya ärenden och vad den publika sidan utelämnar.
* [Sidmall](mall.html) - Utseende och funktioner.
* [Kartdata](karta.json) - Kustlinjer från Natural Earth och sjöar © OpenStreetMap-bidragsgivare (ODbL).

# Bilder på personerna

Lägg bildfilen i `bilder/` (JPEG eller PNG, gärna under 300 kB) och skriv en
punkt under `## Bilder` i personfilen:

    - ![Vad bilden visar, bok och sida](../bilder/namn.jpg) [Originalet](https://…)

Bilderna bäddas in i sidan. Alla visas, även i bygget för webben (Anders
2026-12-26), också punkter märkta `(endast familjen)`.

# Fördjupningar

En fil per ämne i mappen `fordjupning/`, med `title` och `description` i
frontmatter, visas under fliken Fördjupning.

# Källhänvisningar

Skriv `[^id]` efter en uppgift, där `id` är samma som en post i `sources`.
Sidan numrerar hänvisningarna och visar källorna längst ner på profilen. I
loggen och fördjupningarna skrivs förklaringen längst ner i filen som
`[^id]: text`.
