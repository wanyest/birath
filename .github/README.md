# Släkten Birath

Släktforskning om familjen Birath, från stamfadern **Johan Byraat** (1620–1690), kolbärare och senare hammarsmed, till idag. Namnet har stavats Byraat, Bierhatt, Birat och Birath.

## [Öppna släktsidan](https://wanyest.github.io/birath/)

På sidan kan du klicka dig runt bland närmare 700 personer:

- **Solfjädern** visar ättlingarna i ringar utåt från stamfadern.
- **Familjen** visar en persons närmaste släkt, hela släktlinjen eller hela trädet.
- **Tidslinjen** och **Kartan** visar när och var släkten har levt.
- **Fördjupning** har artiklar om till exempel smederna, emigranterna och namnet.
- **Loggen** berättar vad forskningen har kommit fram till och när.
- **Att granska** samlar uppgifter som inte är säkra.

## Rätta ett fel eller lägg till något

1. Öppna [släktsidan](https://wanyest.github.io/birath/) och sök upp personen.
2. Tryck **Rätta eller lägg till**. Saknas någon helt, tryck **Saknas någon?**
3. Fyll i formuläret, gärna med hur du vet det.
4. Sidan öppnar ett ärende på GitHub. Skicka in det där.

Du kan också [skriva ett ärende direkt](https://github.com/wanyest/birath/issues/new).

Du behöver ett GitHub-konto, och **alla kan läsa ärendet**, så skriv inget som inte får synas. Vill du ha uppgifter om dig själv borttagna kan du hellre höra av dig direkt till Anders. Ett förslag ändrar ingenting förrän det har kontrollerats.

## Hur säkra är uppgifterna?

Varje person har en källista längst ner på sin sida. Uppgifter som är osäkra eller bara möjliga är markerade, och där belägg saknas står det *källa saknas*. Kopplingen mellan Johan Byraat och vallonsmeden Jean Pira bygger på publicerad forskning och är inte belagd i någon handling från 1600-talet som vi har sett.

## Vad finns här?

| Mapp | Innehåll |
|---|---|
| [`personer/`](../personer/index.md) | En sida per person |
| [`fordjupning/`](../fordjupning/index.md) | Artiklar om enskilda frågor |
| [`oversikter/`](../oversikter/slakten.md) | Stamlinjen, forskningsloggen och det som återstår att utreda |
| [`dokument/`](../dokument/index.md) | Släktboken, släktregistret, brev och släkttidningen |
| `bilder/` | Utsnitt ur kyrkböcker och andra bilder |
| [`webb/`](../webb/index.md) | Koden som bygger släktsidan |
| `docs/` | Den färdiga sidan som visas på nätet |
| [`underhall/`](../underhall/index.md) | Regler för hur uppgifterna skrivs |

## För den som sköter sidan

Efter ändringar i personfilerna byggs sidan om med Python 3, utan extra paket:

```
python webb/bygg.py --publik --ut docs/index.html
```

GitHub Pages visar mappen `docs/` på grenen `main`.
