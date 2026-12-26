#!/usr/bin/env python3
"""Jämför personfilernas granskningsmärkning med ärendena på GitHub, som är facit för vad som är öppet.

    python underhall/kontrollera_arenden.py                # hämtar ärendena från GitHub
    python underhall/kontrollera_arenden.py arenden.json   # eller läser en sparad lista

Avslutas med fel om något skiljer. Reglerna står i underhall/okf.md.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROT / "webb"))
from bygg import frontmatter, sektioner  # noqa: E402

REPO = "wanyest/birath"
NIVA = {"osaker": "osäker", "mojlig": "möjlig", "webb": "från nätet"}
RUTA = re.compile(r"^\s*[-*] \[([ xX])\] (.*)$", re.M)
PERSONLANK = re.compile(r"^\[.*?\]\(https://[^)\s]*#granska/([a-z0-9-]+)\)")


def hamta():
    ut, sida = [], 1
    while True:
        url = f"https://api.github.com/repos/{REPO}/issues?state=all&per_page=100&page={sida}"
        with urllib.request.urlopen(url, timeout=30) as svar:
            del_ = json.load(svar)
        ut += del_
        if len(del_) < 100:
            return ut
        sida += 1


def rent(text):
    """Texten utan fotnoter, länkadresser, fetstil och blanktecken, så att den går att jämföra."""
    text = re.sub(r"\[\^[^\]]+\]", "", text)
    text = re.sub(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\((?:[^()]|\([^)]*\))*\)", r"\1", text)
    return re.sub(r"[\s*`_\\]+", "", text).lower()


def personer():
    for fil in sorted((ROT / "personer").glob("*.md")):
        meta, body, _ = frontmatter(fil.read_text(encoding="utf-8-sig"))
        if meta.get("type", "").lower() != "person":
            continue
        punkter = re.findall(r"^[-*] (.+)$", sektioner(body).get("Att granska", ""), re.M)
        yield fil.stem, meta.get("granskning", ""), meta.get("arende", "").strip().strip('"'), punkter


def main():
    arenden = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")) if len(sys.argv) > 1 else hamta()
    arenden = {str(a["number"]): a for a in arenden if "pull_request" not in a}
    rader = {}  # person -> [(ärende, avbockad, raden)]
    for nr, a in arenden.items():
        for kryss, rad in RUTA.findall((a["body"] or "").replace("\r", "")):
            if m := PERSONLANK.match(rad):
                rader.setdefault(m[1], []).append((nr, kryss != " ", rad))

    fel, granskas = [], set()
    for pid, niva, nr, punkter in personer():
        if not (niva or punkter):
            if nr:
                fel.append(f"{pid}: har arende {nr} men varken granskning eller Att granska")
            continue
        granskas.add(pid)
        if nr not in arenden:
            fel.append(f"{pid}: saknar arende, eller ärende {nr!r} finns inte")
            continue
        if arenden[nr]["state"] != "open":
            fel.append(f"{pid}: ärende {nr} är stängt men märkningen finns kvar")
        egna = [r for r in rader.get(pid, []) if r[0] == nr]
        if not egna:
            fel.append(f"{pid}: ingen rad med länken #granska/{pid} i ärende {nr}")
            continue
        if all(avbockad for _, avbockad, _ in egna):
            fel.append(f"{pid}: avbockad i ärende {nr} men märkningen finns kvar")
        text = rent(" ".join(rad for _, _, rad in egna))
        if niva in NIVA and rent(f"({NIVA[niva]})") not in text:
            fel.append(f"{pid}: raden i ärende {nr} saknar ({NIVA[niva]})")
        for punkt in punkter:
            for mening in re.split(r"(?<=[.?!])\s+", punkt):
                if rent(mening).rstrip(".") not in text:
                    fel.append(f"{pid}: ärende {nr} saknar ”{mening}”")
    for pid, lista in sorted(rader.items()):
        for nr, avbockad, _ in lista:
            if not avbockad and arenden[nr]["state"] == "open" and pid not in granskas:
                fel.append(f"{pid}: öppen rad i ärende {nr} men personfilen har ingen märkning")

    print("\n".join(fel) if fel else f"{len(granskas)} personer under granskning stämmer med ärendena.")
    return 1 if fel else 0


if __name__ == "__main__":
    sys.exit(main())
