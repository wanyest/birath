# Släkten Birath

Släktforskning som Markdown-filer, en publik webbsida (`docs/`) och öppna frågor som GitHub-ärenden. Svara och skriv på svenska.

- Läs [underhall/okf.md](underhall/okf.md) innan du ändrar något. Där står reglerna för personfiler, källor, granskning, ärenden och loggar.
- Hämta senaste `origin/main` först. Flera sessioner arbetar i repot och den lokala kopian är ofta gammal.
- Ärendena med etiketten `granskning` är facit för vad som är öppet. För inte en egen lista i repot.
- Hitta aldrig på en uppgift, en källa eller ett bildnummer. En lucka är ett bättre svar än en gissning.
- Repot och ärendena är publika. Sök inte efter levande personer på nätet om inte Anders har bett om det.
- Varje beslut om ett samband eller en uppgift, även det du avfärdar, får en post i `beslut/`. Tala om för Anders vilka beslut du tagit när du är klar.
- Efter ändringar i personfiler: `python underhall/kontrollera_beslut.py`, `python underhall/kontrollera_arenden.py`, `python webb/bygg.py` och `python webb/bygg.py --publik --ut docs/index.html`.
- Boken från 1988 är handskriven och textlagret i PDF:en är oläsligt. Läs sidorna som bild. Read kräver `pdftoppm` (`scoop install poppler`).

Forskarteamet startas med `/slaktteam`. Rollerna finns i `.claude/agents/`.
