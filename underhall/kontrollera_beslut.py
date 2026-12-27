#!/usr/bin/env python3
"""Kontrollerar beslutsloggen i beslut/ mot personfilerna.

    python underhall/kontrollera_beslut.py                    # jämför med origin/main
    python underhall/kontrollera_beslut.py --mot <gren|sha>   # eller med något annat

Avslutas med fel om
- ett samband (förälder eller make), ett födelse- eller dödsdatum eller en granskningsmärkning har ändrats,
  eller en person har lagts till eller tagits bort, utan en ny beslutspost som nämner personerna,
- en gammal beslutspost har ändrats eller tagits bort,
- ett avfärdat samband finns kvar i personfilerna, eller
- en post saknar något eller pekar fel.

Reglerna står i underhall/okf.md.
"""
import argparse
import io
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROT / "webb"))
from bygg import BESLUTSMAPP, BESLUTSNIVAER, NOT, Valv, frontmatter, stamlista  # noqa: E402


def git(*arg):
    return subprocess.run(["git", "-C", str(ROT), *arg], check=True, capture_output=True).stdout


def laget(rot):
    """Personerna i ett träd av filer: {filnamn utan .md: uppgifterna som kräver ett beslut}."""
    valv = Valv(rot)
    personer = valv.bygg()
    stam = {ident: Path(rel).stem for rel, ident in valv.id.items()}
    return {stam[i]: {"foralder": {stam[x] for x in p["foraldrar"]}, "make": {stam[x] for x in p["make"]},
                      "född": p["fodd"], "död": p["dod"], "märkningen": p["gransk"]}
            for i, p in personer.items()}


def andringar(fore, efter):
    """(beskrivning, personer som en ny post måste nämna)."""
    ut, sedda = [], set()
    for s in sorted(set(fore) | set(efter)):
        if s not in fore:
            ut.append((f"ny person {s}", {s}))
        elif s not in efter:
            ut.append((f"personen {s} är borttagen", {s}))
    for s in sorted(set(fore) | set(efter)):
        a, b = fore.get(s), efter.get(s)
        for slag, ord_ in (("foralder", "förälder"), ("make", "make eller maka")):
            gamla, nya = (a or {}).get(slag, set()), (b or {}).get(slag, set())
            for andra, vad in [(x, "tillagd") for x in nya - gamla] + [(x, "borttagen") for x in gamla - nya]:
                nyckel = (slag, frozenset((s, andra)) if slag == "make" else (s, andra))
                if nyckel not in sedda:
                    sedda.add(nyckel)
                    ut.append((f"{ord_} {vad}: {s} och {andra}", {s, andra}))
        if a and b:
            for falt in ("född", "död", "märkningen"):
                if a[falt] != b[falt]:
                    ut.append((f"{falt} ändrad för {s}: {a[falt] or '—'} → {b[falt] or '—'}", {s}))
    return ut


def poster():
    for fil in sorted((ROT / BESLUTSMAPP).glob("*.md")):
        if fil.name != "index.md":
            meta, body, sources = frontmatter(fil.read_text(encoding="utf-8-sig"))
            yield fil.stem, meta, body, sources


def formfel(alla, personer):
    fel, stammar = [], {s for s, *_ in alla}
    for stam, meta, body, sources in alla:
        def f(text):
            fel.append(f"{BESLUTSMAPP}/{stam}.md: {text}")
        for falt in ("type", "title", "description", "beslut", "datum", "av"):
            if not meta.get(falt):
                f(f"saknar {falt}")
        if meta.get("type") != "Decision":
            f("type ska vara Decision")
        if meta.get("beslut") not in BESLUTSNIVAER:
            f(f"beslut ska vara {', '.join(BESLUTSNIVAER)}")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", meta.get("datum", "")):
            f("datum ska vara ÅÅÅÅ-MM-DD")
        borta = set(stamlista(meta.get("borttagna")))
        for p in stamlista(meta.get("personer")):
            if p not in personer and p not in borta:
                f(f"personen {p} finns inte (borttagna personer anges också under borttagna)")
        for gammal in stamlista(meta.get("ersatter")):
            if gammal not in stammar or gammal == stam:
                f(f"ersatter pekar på {gammal!r}, som inte är en annan post")
        idn = [k.get("id") for k in sources]
        if len(idn) != len(set(idn)):
            f("två källor har samma id")
        for i in NOT.findall(body):
            if i not in idn:
                f(f"källan [^{i}] finns inte under sources")
    return fel


def avfarde_som_finns_kvar(alla, personer):
    """Ett avfärdat samband ska inte finnas i trädet, om inte en senare post har ersatt beslutet."""
    ersatta = {g for _, meta, _, _ in alla for g in stamlista(meta.get("ersatter"))}
    fel = []
    for stam, meta, _, _ in alla:
        slag = {"förälder": "foralder", "make": "make"}.get(meta.get("samband"))
        namnda = stamlista(meta.get("personer"))
        if meta.get("beslut") != "avfärdat" or not slag or stam in ersatta or len(namnda) < 2:
            continue
        a, b = namnda[:2]  # förälder: barnet först
        if b in personer.get(a, {}).get(slag, set()):
            fel.append(f"{BESLUTSMAPP}/{stam}.md avfärdar sambandet, men {a} och {b} är fortfarande kopplade")
    return fel


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mot", default="origin/main", help="grenen eller incheckningen att jämföra med")
    args = ap.parse_args()
    try:
        bas = git("merge-base", args.mot, "HEAD").decode().strip()
    except subprocess.CalledProcessError:
        sys.exit(f"Hittar inte {args.mot}. Kör git fetch origin först.")

    nu = laget(ROT)
    alla = list(poster())
    fel = formfel(alla, nu) + avfarde_som_finns_kvar(alla, nu)

    gamla_poster = [r for r in git("ls-tree", "-r", "--name-only", bas, "--", BESLUTSMAPP).decode().splitlines()
                    if r.endswith(".md") and not r.endswith("/index.md")]
    for rel in gamla_poster:
        fil = ROT / rel
        if not fil.is_file():
            fel.append(f"{rel}: en gammal post är borttagen. Skriv i stället en ny post med ersatter.")
        elif fil.read_text(encoding="utf-8") != git("show", f"{bas}:{rel}").decode("utf-8"):
            fel.append(f"{rel}: en gammal post är ändrad. Skriv i stället en ny post med ersatter.")

    nya = [set(stamlista(meta.get("personer"))) for stam, meta, _, _ in alla
           if f"{BESLUTSMAPP}/{stam}.md" not in gamla_poster]
    with tempfile.TemporaryDirectory() as mapp:
        with tarfile.open(fileobj=io.BytesIO(git("archive", bas, "personer"))) as tar:
            tar.extractall(mapp, filter="data")
        andrat = andringar(laget(Path(mapp).resolve()), nu)
    fel += [f"{text}, men ingen ny beslutspost nämner {' och '.join(sorted(vilka))}"
            for text, vilka in andrat if not any(vilka <= n for n in nya)]

    print("\n".join(fel) if fel else f"{len(alla)} beslutsposter stämmer. {len(andrat)} ändringar i personfilerna har beslut.")
    return 1 if fel else 0


if __name__ == "__main__":
    sys.exit(main())
