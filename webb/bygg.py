#!/usr/bin/env python3
"""Bygger webbsidan för släkten Birath (en enda HTML-fil) från personfilerna.

    python webb/bygg.py           # för eget bruk, med länkar till dokumenten
    python webb/bygg.py --publik  # för webben: samma innehåll utan dokumentlänkar

Lägg till --utan-levande för att utelämna levande och möjligen levande personer.

Alla .md-filer med `type: Person` i frontmatter tas med, oavsett var i mappen
de ligger. Inga filer utöver den byggda sidan ändras. Kräver bara Python 3.
"""
import argparse
import base64
import datetime
import html
import json
import posixpath
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote, unquote

HERE = Path(__file__).resolve().parent

# Ungefärliga koordinater (lat, lon) för orter som nämns i personfilerna.
PLATSER = {
    "Kvistbro": (59.15, 14.72), "Nysund": (59.20, 14.42), "Ramundeboda": (58.98, 14.62),
    "Svartå bruk": (59.13, 14.52), "Kyrkefalla": (58.44, 14.17), "Hova": (58.86, 14.22),
    "Mariestad": (58.71, 13.82), "Boxholm": (58.20, 15.05), "Godegård": (58.73, 15.17),
    "Åkerby bruk": (60.36, 17.53), "Tierp": (60.34, 17.51), "Stockholm": (59.33, 18.07),
    "Göteborg": (57.71, 11.97), "Eskilstuna": (59.37, 16.51),
    "Amnehärad": (58.97, 14.07), "Undenäs": (58.67, 14.43), "Karlskoga": (59.33, 14.52),
    "Södra Råda": (59.00, 14.15), "Visnum": (59.10, 14.13), "Svennevad": (59.02, 15.38),
    "Torsö": (58.80, 13.85), "Ransäter": (59.77, 13.44), "Vetlanda": (57.43, 15.08),
    "Mölltorp": (58.50, 14.42), "Karlsborg": (58.54, 14.51), "Aspa bruk": (58.76, 14.80),
    "Askersund": (58.88, 14.90), "Örebro": (59.27, 15.21), "Degerfors": (59.24, 14.43),
    "Kristinehamn": (59.31, 14.11),
}
# Delplatser och stavningar som räknas till en av orterna ovan.
ALIAS = {
    "Gothenburg": "Göteborg", "Svartå": "Svartå bruk", "Svartå bruk, Kvistbro": "Svartå bruk",
    "Nyövre, Kvistbro": "Kvistbro", "Toppedo, Kvistbro": "Kvistbro",
    "Bodilsbergs masugn": "Kvistbro", "Lidefors bruk, Ramundeboda": "Ramundeboda",
    "Vedevågs bruk, Nysund": "Nysund", "Godegård, Östra Götland": "Godegård",
    "Åkerby bruk, Uppland": "Åkerby bruk", "Bofors": "Karlskoga", "Aspa": "Aspa bruk",
}
ROMERSKA = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV"]
RELATIONSRUBRIKER = {"Grunddata", "Beskrivning", "Maka/Make", "Make", "Maka", "Makor", "Barn", "Platser"}
# anteckningarna som visas under fliken Loggen, relativt valvets rot
LOGGFIL = "oversikter/forskningslogg.md"
# fördjupningar under egen flik, en fil per ämne
AMNESMAPP = "fordjupning"
BILD = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:[^()]|\([^)]*\))+)\)")
# bildfiler som bäddas in i sidan, så att de syns var HTML-filen än öppnas
BILDTYPER = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
# beslutsloggen, en fil per beslut, se underhall/okf.md
BESLUTSMAPP = "beslut"
BESLUTSNIVAER = ("bekräftat", "troligt", "obelagt", "avfärdat")
# källhänvisning som fotnot, [^id], och raden som förklarar den, [^id]: text
NOT = re.compile(r"\[\^([A-Za-z0-9_.-]+)\](?![(:])")
NOTRAD = re.compile(r"^\[\^([A-Za-z0-9_.-]+)\]:[ \t]*(.*?)[ \t\r]*$\n?", re.M)
LANK = re.compile(r"\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:[^()]|\([^)]*\))+)\)")


MANADER = ["januari", "februari", "mars", "april", "maj", "juni", "juli",
           "augusti", "september", "oktober", "november", "december"]


def frontmatter(text):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    if not m:
        return {}, text, []
    meta, sources, in_sources = {}, [], False
    for line in m.group(1).splitlines():
        if in_sources:
            s = re.match(r"\s+(?:- )?(resource|title|id):\s*(.*)", line)
            if s:
                if line.lstrip().startswith("- "):
                    sources.append({})
                sources[-1][s.group(1)] = avcitera(s.group(2))
                continue
            in_sources = False
        k = re.match(r"([A-Za-z_]+):\s*(.*)", line)
        if k:
            if k.group(1) == "sources":
                in_sources = True
            else:
                meta[k.group(1)] = avcitera(k.group(2))
    return meta, m.group(2), sources


def avcitera(v):
    v = v.strip()
    if len(v) > 1 and v[0] == v[-1] == '"':
        return v[1:-1].replace('\\"', '"')
    if len(v) > 1 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def slug(namn, tagna):
    s = unicodedata.normalize("NFKD", namn).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "person"
    bas, n = s, 2
    while s in tagna:
        s, n = f"{bas}-{n}", n + 1
    tagna.add(s)
    return s


def stamlista(v):
    """Filnamnen i ett fält som skrivs [ett, två]."""
    return [x.strip().strip('"\'') for x in (v or "").strip().strip("[]").split(",") if x.strip()]


def sektioner(body):
    delar = re.split(r"^## +(.+?)\s*$", body.replace("\r", ""), flags=re.M)
    return {delar[i]: delar[i + 1].strip() for i in range(1, len(delar), 2)}


def grunddata(sek):
    return dict(re.findall(r"^- \*\*([^*]+):\*\*[ \t]*(.*)$", sek.get("Grunddata", ""), re.M))


UTAN = re.compile(r"\s*\*{0,2}\(källa saknas\)\*{0,2}", re.I)  # märkning för uppgift utan belägg


def sida(url):
    """PDF-länkens sidhänvisning (#page=N), om den har en."""
    m = re.search(r"#page=\d+$", url.strip())
    return m.group(0) if m else ""


def malet(fran, url):
    """Sökväg (relativt valvets rot) som en markdownlänk pekar på."""
    url = unquote(url.split("#")[0].strip())
    return posixpath.normpath(posixpath.join(posixpath.dirname(fran), url))


class Valv:
    def __init__(self, rot, repo=""):
        self.rot = rot
        self.repo = repo
        self.filer = set()  # dokument (PDF) som sidan länkar till
        self.personer = {}  # sökväg -> rådata
        for f in sorted(rot.rglob("*.md")):
            rel = f.relative_to(rot).as_posix()
            if any(d.startswith(".") for d in rel.split("/")):
                continue
            meta, body, sources = frontmatter(f.read_text(encoding="utf-8-sig"))
            if meta.get("type", "").lower() == "person":
                self.personer[rel] = (meta, body, sources)
        tagna = set()
        self.id = {p: slug(Path(p).stem, tagna) for p in self.personer}
        self.brutna = []
        self.bilder = {}  # sökväg -> data-URI
        self.saknade_bilder = []
        self.nummer = lambda ident: None  # fotnotens nummer i filen som byggs
        self.saknade_noter = []
        # sökväg -> nyckel för varje ämnesfil, så att länkar dit kan följas
        self.amnen = {f.relative_to(rot).as_posix(): f.stem for f in sorted((rot / AMNESMAPP).glob("*.md"))
                      if f.name != "index.md"}
        self.beslutsfiler = {f.relative_to(rot).as_posix(): f.stem for f in sorted((rot / BESLUTSMAPP).glob("*.md"))
                             if f.name != "index.md"}

    def pa_github(self, mal):
        """Adressen där en annan fil i repot kan läsas, eller tom sträng."""
        if not self.repo or mal.startswith("..") or not (self.rot / mal).is_file():
            return ""
        return f"{self.repo}/blob/main/{quote(mal)}"

    def fordjupningar(self):
        ut = []
        for rel, nyckel in self.amnen.items():
            meta, body, _ = frontmatter((self.rot / rel).read_text(encoding="utf-8-sig"))
            rubrik = re.match(r"\s*# +(.+)\n", body)
            if rubrik:
                body = body[rubrik.end():]
            ut.append({"id": nyckel, "titel": meta.get("title") or (rubrik.group(1).strip() if rubrik else nyckel),
                       "kort": meta.get("description", ""), "html": self.logg(rel, body, anteckningar=False)})
        return sorted(ut, key=lambda a: a["titel"].lower())

    def beslut(self, personer):
        """Posterna i beslutsloggen, de nyaste först."""
        ut = []
        for rel, nyckel in self.beslutsfiler.items():
            meta, body, sources = frontmatter((self.rot / rel).read_text(encoding="utf-8-sig"))
            idn = [k.get("id") for k in sources]
            self.nummer = lambda ident: idn.index(ident) + 1 if ident in idn else None
            text = self.block(rel, body)
            self.nummer = lambda ident: None
            namnda = [self.id.get(f"personer/{s}.md") for s in stamlista(meta.get("personer"))]
            nr = meta.get("arende", "").strip()
            ut.append({"id": nyckel, "titel": meta.get("title", nyckel), "svar": self.inline(rel, meta.get("description", "")),
                       "niva": meta.get("beslut", ""), "datum": meta.get("datum", ""), "av": meta.get("av", ""),
                       "personer": [i for i in namnda if i in personer], "arende": nr if nr.isdigit() else "",
                       "ersatter": stamlista(meta.get("ersatter")), "ersatt": [],
                       "efterhand": meta.get("efterhand") == "ja", "html": text,
                       "kallor": self.kallista(rel, sources)})
        finns = {b["id"]: b for b in ut}
        for b in ut:
            for gammal in b["ersatter"]:
                if gammal in finns:
                    finns[gammal]["ersatt"].append(b["id"])
        return sorted(ut, key=lambda b: (b["datum"], b["id"]), reverse=True)

    def kallista(self, rel, sources):
        """Källorna i en fils frontmatter, med det som behövs för att länka dem."""
        kallor = []
        for s in sources:
            res = s.get("resource", "")
            lokal = not re.match(r"https?://", res) and re.search(r"\.(pdf|md)(#.*)?$", res, re.I)
            mal = malet(rel, res) if lokal else ""
            k = {"t": s.get("title") or res}
            if re.match(r"https?://", res):
                k["u"] = res
            if mal.lower().endswith(".pdf") and (self.rot / mal).is_file():
                self.filer.add(mal)
                k["f"] = quote(mal) + sida(res)
            elif mal and (adress := self.pa_github(mal)):
                k["u"] = adress
            if res and Path(res).suffix.lower() in BILDTYPER and not re.match(r"https?://", res):
                nyckel = self.bild(rel, res)
                if nyckel:
                    k["b"] = nyckel
            kallor.append(k)
        return kallor

    def bild(self, fran, url):
        """Nyckeln för en bildfil i valvet, eller None om den inte går att visa."""
        mal = malet(fran, url)
        if mal not in self.bilder:
            fil = (self.rot / mal).resolve()
            typ = BILDTYPER.get(fil.suffix.lower())
            if not typ or not fil.is_relative_to(self.rot) or not fil.is_file():
                self.saknade_bilder.append((fran, url))
                return None
            self.bilder[mal] = f"data:{typ};base64,{base64.b64encode(fil.read_bytes()).decode()}"
        return mal

    def bildrader(self, fran, text):
        """Sektionen Bilder: en bild per rad, med bildtext och länk till originalet."""
        ut = []
        for rad in text.split("\n"):
            b = BILD.search(rad)
            nyckel = b and self.bild(fran, b.group(2))
            if nyckel:
                original = next((u for _, u in LANK.findall(BILD.sub("", rad)) if re.match(r"https?://", u)), "")
                ut.append({"b": nyckel, "t": b.group(1), "u": original})
        return ut

    def lankar(self, fran, text):
        """(personer som länkas, övriga namn i en kommaseparerad relationsrad)."""
        ids, fritext = [], []
        text = NOT.sub("", text)
        for namn, url in LANK.findall(text):
            mal = malet(fran, url)
            if mal in self.id:
                ids.append(self.id[mal])
            elif url.endswith(".md"):
                fritext.append(namn)
                self.brutna.append((fran, namn))
        rest = LANK.sub("", text)
        rest = re.sub(r"\([^)]*\)", "", rest)
        fritext += [r.strip() for r in rest.split(",") if r.strip(" —-.*")]
        return ids, fritext

    def inline(self, fran, text):
        lankar = []

        def lank(m):
            namn, url = m.group(1), m.group(2)
            etikett = self.enkel(namn)
            if re.match(r"https?://", url):
                ut = f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{etikett}</a>'
            else:
                mal = malet(fran, url)
                if mal in self.id:
                    ut = f'<a href="#" data-p="{self.id[mal]}">{etikett}</a>'
                elif mal in self.beslutsfiler:
                    ut = f'<a href="#" data-beslut="{html.escape(self.beslutsfiler[mal])}">{etikett}</a>'
                elif mal in self.amnen:
                    ut = f'<a href="#" data-amne="{html.escape(self.amnen[mal])}">{etikett}</a>'
                elif mal.lower().endswith(".pdf") and (self.rot / mal).is_file():
                    self.filer.add(mal)
                    ut = f'<a data-fil="{html.escape(quote(mal) + sida(url))}">{etikett}</a>'
                elif (adress := self.pa_github(mal)):
                    ut = f'<a href="{html.escape(adress)}" target="_blank" rel="noopener">{etikett}</a>'
                else:
                    ut = etikett
            lankar.append(ut)
            return f"\x00{len(lankar) - 1}\x00"

        def bild(m):
            nyckel = self.bild(fran, m.group(2))
            lankar.append(f'<img data-bild="{html.escape(nyckel)}" alt="{html.escape(m.group(1))}">' if nyckel
                          else self.enkel(m.group(1)))
            return f"\x00{len(lankar) - 1}\x00"

        def fotnot(m):
            n = self.nummer(m.group(1))
            if not n:
                self.saknade_noter.append((fran, m.group(1)))
                return ""
            lankar.append(f'<sup class="ref"><button data-ref="{n}">{n}</button></sup>')
            return f"\x00{len(lankar) - 1}\x00"

        # länkarna lyfts ut först så att fetstil och kursiv kan omsluta dem
        rest = self.enkel(NOT.sub(fotnot, LANK.sub(lank, BILD.sub(bild, text))))
        return re.sub("\x00(\\d+)\x00", lambda m: lankar[int(m.group(1))], rest)

    @staticmethod
    def enkel(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        return re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", t)

    def block(self, fran, text):
        ut, lista, stycke = [], [], []

        def toms():
            if stycke:
                ut.append(f"<p>{self.inline(fran, ' '.join(stycke))}</p>")
                stycke.clear()
            if lista:
                ut.append("<ul>" + "".join(f"<li>{self.inline(fran, x)}</li>" for x in lista) + "</ul>")
                lista.clear()

        for rad in text.split("\n"):
            r = rad.strip()
            punkt = re.match(r"(?:[-*]|\d+\.)\s+(.*)", r)
            if not r or r == "---":
                toms()
            elif r.startswith("#"):
                toms()
                ut.append(f"<h4>{self.inline(fran, r.lstrip('# '))}</h4>")
            elif punkt:
                if stycke:
                    toms()
                lista.append(punkt.group(1))
            else:
                if lista:
                    toms()
                stycke.append(r.lstrip("> "))
        toms()
        return "".join(ut)

    def logg(self, fran, text, anteckningar=True):
        """Löptext i markdown som HTML. I loggen är varje "##" en dag och varje "###" en anteckning."""
        ut, lista, stycke, tabell, citat = [], [], [], [], []
        oppen = False  # en anteckning som ska stängas
        noter = dict(NOTRAD.findall(text))
        text = NOTRAD.sub("", text)
        ordning = []  # fotnoterna numreras i den ordning de används

        def nummer(ident):
            if ident not in noter:
                return None
            if ident not in ordning:
                ordning.append(ident)
            return ordning.index(ident) + 1

        self.nummer = nummer

        def rad_html(t):
            return re.sub(r"`([^`]+)`", r"<code>\1</code>", self.inline(fran, t))

        def toms():
            if stycke:
                ut.append(f"<p>{rad_html(' '.join(stycke))}</p>")
                stycke.clear()
            if citat:
                ut.append(f"<blockquote>{rad_html(' '.join(citat))}</blockquote>")
                citat.clear()
            if lista:
                djup = 0
                for niva, punkt in lista:
                    niva = min(niva, djup + 1)
                    if niva > djup:
                        # en underlista hör hemma inuti punkten före
                        if djup:
                            ut[-1] = ut[-1].removesuffix("</li>")
                        ut.append("<ul>")
                    while djup > niva:
                        ut.append("</ul></li>")
                        djup -= 1
                    djup = niva
                    ut.append(f"<li>{rad_html(punkt)}</li>")
                ut.append("</ul>" + "</li></ul>" * (djup - 1))
                lista.clear()
            if tabell:
                rader = [[c.strip() for c in r.strip("|").split("|")] for r in tabell
                         if not re.fullmatch(r"[|\s:-]+", r)]
                huvud, *resten = rader or [[]]
                ut.append('<div class="tabell"><table><tr>' + "".join(f"<th>{rad_html(c)}</th>" for c in huvud) + "</tr>"
                          + "".join("<tr>" + "".join(f"<td>{rad_html(c)}</td>" for c in r) + "</tr>" for r in resten)
                          + "</table></div>")
                tabell.clear()

        def stang():
            nonlocal oppen
            toms()
            if oppen:
                ut.append("</article>")
                oppen = False

        for rad in text.replace("\r", "").split("\n"):
            r = rad.strip()
            rubrik = re.match(r"(#{1,6})\s+(.*)", r)
            punkt = re.match(r"(\s*)(?:[-*]|\d+\.)\s+(.*)", rad)
            if not r or r == "---":
                # en tom rad mellan två punkter bryter inte listan
                if not lista:
                    toms()
            elif rubrik:
                niva, titel = len(rubrik.group(1)), rubrik.group(2)
                if niva <= 2:
                    stang()
                    datum = re.match(r"(\d{4})-(\d\d)-(\d\d)\b(.*)", titel)
                    if datum and 1 <= int(datum.group(2)) <= 12:
                        titel = f"{int(datum.group(3))} {MANADER[int(datum.group(2)) - 1]} {datum.group(1)}{datum.group(4)}"
                    klass = ' class="dag"' if niva == 2 and anteckningar else ""
                    ut.append(f"<h{niva + 1}{klass}>{rad_html(titel)}</h{niva + 1}>")
                elif niva == 3 and anteckningar:
                    stang()
                    ut.append(f"<article><h4>{rad_html(titel)}</h4>")
                    oppen = True
                else:
                    toms()
                    ut.append(f"<h5>{rad_html(titel)}</h5>")
            elif punkt:
                if stycke or tabell or citat:
                    toms()
                lista.append([1 + len(punkt.group(1).expandtabs()) // 2, punkt.group(2)])
            elif r.startswith("|"):
                if stycke or lista or citat:
                    toms()
                tabell.append(r)
            elif r.startswith(">"):
                if stycke or lista or tabell:
                    toms()
                citat.append(r.lstrip("> "))
            elif lista and rad[:1].isspace():
                lista[-1][1] += " " + r  # fortsättningsrad i en punkt
            else:
                if lista or tabell or citat:
                    toms()
                stycke.append(r)
        stang()
        if ordning:
            ut.append('<h3>Källor</h3><ol class="kallor">')
            for n, ident in enumerate(ordning, 1):
                ut.append(f'<li data-not="{n}">{rad_html(noter[ident])}</li>')
            ut.append("</ol>")
        self.nummer = lambda ident: None
        return "".join(ut)

    def bygg(self):
        ut = {}
        for rel, (meta, body, sources) in self.personer.items():
            noter = dict(NOTRAD.findall(body))
            body = NOTRAD.sub("", body)
            sek, pid = sektioner(body), self.id[rel]
            # fotnoterna numreras efter platsen i källistan
            idn = [k.get("id") for k in sources]
            idn += [i for i in noter if i not in idn]
            self.nummer = lambda ident: idn.index(ident) + 1 if ident in idn else None
            med_noter = grunddata(sek)
            gd = {k: UTAN.sub("", NOT.sub("", v)).strip() for k, v in med_noter.items()}
            ref, utan, utan_ort = {}, [], []
            for falt, rubrik in (("fodd", "Född"), ("fort", "Födelseort"), ("dod", "Död"),
                                 ("foraldrar", "Föräldrar"), ("make", "Make/Maka"), ("barn", "Barn")):
                nr = [self.nummer(i) for i in NOT.findall(med_noter.get(rubrik, ""))]
                ref[falt] = unika([n for n in nr if n])
                if UTAN.search(med_noter.get(rubrik, "")):
                    utan.append(falt)
            titel = meta.get("title") or Path(rel).stem
            namn = re.sub(r"\s*\((?:\d{4})?\s*-\s*(?:\d{4})?\)\s*$", "", titel)
            fodd = meta.get("fodd") or rensa(gd.get("Född", ""))
            dod = meta.get("dod") or rensa(gd.get("Död", ""))
            orter = []
            fo = rensa(gd.get("Födelseort", ""))
            for o in [fo] + re.findall(r"^- (.+)$", sek.get("Platser", ""), re.M):
                belagd = not UTAN.search(o)
                o = LANK.sub(r"\1", UTAN.sub("", NOT.sub("", o))).strip()
                o = re.sub(r"\s*\(.*\)$", "", o)
                o = ALIAS.get(o, o)
                # "Mark, Kvistbro" räknas till Kvistbro
                socken = o.rsplit(", ", 1)[-1]
                if o not in PLATSER and socken in PLATSER:
                    o = socken
                if o and o not in orter:
                    orter.append(o)
                    if not belagd:
                        utan_ort.append(o)
            foraldrar, _ = self.lankar(rel, gd.get("Föräldrar", ""))
            make, make_fri = self.lankar(rel, gd.get("Make/Maka", ""))
            for rubrik in ("Maka/Make", "Make", "Maka", "Makor"):
                for rad in re.findall(r"^(?:-|\d+\.) (.+)$", sek.get(rubrik, ""), re.M):
                    make += self.lankar(rel, rad.split("—")[0])[0]
            barn, barn_fri = self.lankar(rel, gd.get("Barn", ""))
            yrke = re.search(r"^Yrke:\s*\**([^*\n.]+)", NOT.sub("", body), re.M)
            texter = []
            for rubrik, inneh in sek.items():
                if rubrik == "Grunddata" or (rubrik in RELATIONSRUBRIKER and rubrik != "Beskrivning"):
                    continue
                if rubrik in ("Att granska", "Bilder") or rubrik == "Källor" and "Inga källor registrerade" in inneh:
                    continue
                texter.append([rubrik, self.block(rel, inneh)])
            # Rader i Barn/Make-sektioner med egna uppgifter (inte bara ett namn) tas med.
            for rubrik in ("Maka/Make", "Make", "Maka", "Makor", "Barn"):
                inneh = sek.get(rubrik, "")
                extra = LANK.sub("", NOT.sub("", inneh))
                if len(re.sub(r"[\s\d.\-—–*]|f\.|d\.", "", extra)) > 25:
                    texter.append([rubrik, self.block(rel, inneh)])
            kallor = self.kallista(rel, sources)
            kallor += [{"t": "", "h": self.inline(rel, noter[i])} for i in idn[len(sources):]]
            romersk = (meta.get("generation") or "").strip()
            ut[pid] = {
                "id": pid, "namn": namn, "titel": titel, "fodd": fodd, "dod": dod,
                "fy": artal(fodd), "dy": artal(dod),
                "gen": ROMERSKA.index(romersk) + 1 if romersk in ROMERSKA else None,
                "orter": orter, "fort": fo, "yrke": yrke.group(1).strip() if yrke else "",
                "foraldrar": unika(foraldrar), "make": unika(make), "barn": unika(barn),
                "makeFri": make_fri, "barnFri": barn_fri, "texter": texter, "kallor": kallor,
                "kort": meta.get("description", ""),
                "bilder": self.bildrader(rel, sek.get("Bilder", "")),
                "ref": ref, "utan": utan, "utanOrt": utan_ort,
                # tomt = belagd, annars "osaker", "mojlig" eller "webb" (se underhall/okf.md)
                # ärendet på GitHub där uppgiften diskuteras
                "arende": nr if (nr := meta.get("arende", "").strip().strip('"')).isdigit() else "",
                "gransk": meta.get("granskning") if meta.get("granskning") in ("osaker", "mojlig", "webb") else "",
                "granska": [self.inline(rel, x) for x in re.findall(r"^[-*] (.+)$", sek.get("Att granska", ""), re.M)],
            }
            self.nummer = lambda ident: None
        # Gör relationerna ömsesidiga, oavsett vilken sida uppgiften står på.
        for pid, p in ut.items():
            for f in p["foraldrar"]:
                if pid not in ut[f]["barn"]:
                    ut[f]["barn"].append(pid)
            for b in p["barn"]:
                if pid not in ut[b]["foraldrar"]:
                    ut[b]["foraldrar"].append(pid)
            for m in p["make"]:
                if pid not in ut[m]["make"]:
                    ut[m]["make"].append(pid)
        def ord_i(namn):
            n = re.sub(r"\(.*?\)", "", namn).replace("\u00ad", "").lower().replace("birath", "birat")
            return set(re.findall(r"\w+", n)) - {"ersson"}

        for p in ut.values():
            for fri, lankade in (("barnFri", "barn"), ("makeFri", "make")):
                p[fri] = [n for n in unika(p[fri]) if n[:1].isupper() and not any(ord_i(n) <= ord_i(ut[i]["titel"]) for i in p[lankade])]
            p["barn"].sort(key=lambda i: (ut[i]["fy"] or 9999, ut[i]["namn"]))
        return ut


def rensa(v):
    v = v.strip()
    return "" if v in ("—", "-") else v


def artal(v):
    m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", v or "")
    return int(m.group(1)) if m else None


def unika(lista):
    return list(dict.fromkeys(lista))


def mojligen_levande(personer):
    """Id för alla som inte säkert är döda.

    Död räknas den som har ett dödsår, eller som måste vara född för mer än 110
    år sedan enligt egna eller släktingarnas årtal. Allt annat räknas som levande.
    """
    grans = datetime.date.today().year - 110
    okand = 9999
    senast = {i: min(p["fy"] or okand, p["dy"] or okand) for i, p in personer.items()}
    andrad = True
    while andrad:
        andrad = False
        for i, p in personer.items():
            varden = [senast[i]]
            varden += [senast[b] - 13 for b in p["barn"]]  # förälder före barn
            varden += [senast[f] + 70 for f in p["foraldrar"]]
            varden += [personer[m]["dy"] for m in p["make"] if personer[m]["dy"]]
            if min(varden) < senast[i]:
                senast[i], andrad = min(varden), True
    return {i for i, p in personer.items() if not p["dy"] and senast[i] >= grans}


def utan_levande(personer):
    """Tar bort levande personer och all fri text ur sidans data."""
    dolda = mojligen_levande(personer)

    def stam(namn):
        return re.sub(r"\s*\(.*?\)", "", namn).strip().lower()

    dolda_namn = {stam(personer[i]["namn"]) for i in dolda}
    dolda_namn = {n for n in dolda_namn if " " in n}
    kvar = {}
    for i, p in personer.items():
        if i in dolda:
            continue
        for k in ("foraldrar", "make", "barn"):
            p[k] = [x for x in p[k] if x not in dolda]
        # Fri text och namn utan egen sida kan nämna levande och tas därför inte med.
        p.update(texter=[], granska=[], makeFri=[], barnFri=[], kort="", yrke="", bilder=[], ref={})
        p["kallor"] = [s for s in p["kallor"] if not any(n in s["t"].lower() for n in dolda_namn)]
        kvar[i] = p
    return kvar, len(dolda)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--valv", type=Path, default=HERE.parent, help="mappen med släktmaterialet")
    ap.add_argument("--ut", type=Path, help="filen som byggs")
    ap.add_argument("--publik", action="store_true", help="bygg för webben, utan länkar till dokumenten")
    ap.add_argument("--utan-levande", action="store_true", help="utelämna levande personer och fri text")
    args = ap.parse_args()
    args.ut = args.ut or (HERE / "publik" / "index.html" if args.publik else HERE / "slakten-birath.html")
    installningar = json.loads((HERE / "installningar.json").read_text(encoding="utf-8"))

    valv = Valv(args.valv.resolve(), installningar.get("repo", ""))
    if not valv.personer:
        sys.exit(f"Hittade inga personfiler (type: Person) under {valv.rot}")
    personer = valv.bygg()
    dolda = 0
    if args.utan_levande:
        personer, dolda = utan_levande(personer)
    if args.publik and args.utan_levande:
        # dokumenten nämner levande och följer då inte med
        for p in personer.values():
            p["kallor"] = [{k: v for k, v in s.items() if k != "f"} for s in p["kallor"]]
    loggfil = valv.rot / LOGGFIL
    # loggen är fri text som kan nämna levande
    logg = ""
    if loggfil.exists() and not args.utan_levande:
        text = frontmatter(loggfil.read_text(encoding="utf-8-sig"))[1]
        logg = valv.logg(LOGGFIL, text)
    # fri text som kan nämna levande, precis som loggen
    amnen = [] if args.utan_levande else valv.fordjupningar()
    beslut = [] if args.utan_levande else valv.beslut(personer)
    bilder = {} if args.utan_levande else valv.bilder
    if args.utan_levande:
        for p in personer.values():
            p["kallor"] = [{k: v for k, v in s.items() if k != "b"} for s in p["kallor"]]
    data = {
        "personer": personer,
        "logg": logg,
        "amnen": amnen,
        "beslut": beslut,
        "bilder": bilder,
        "publik": args.publik,
        "dolda": dolda,
        # adressen för nytt ärende på GitHub, dit förslagen går, se webb/rattelser.md
        "arenden": installningar["arenden"],
        # mellantjänsten som tar emot förslag utan GitHub-konto, se webb/cloudflare.md
        "mottagare": installningar.get("mottagare", ""),
        "turnstile": installningar.get("turnstile", ""),
        "sida": installningar.get("webbadress", ""),
        # namnet tas bara med om personen själv finns med i sidan
        "mstad": next((p["namn"] for p in personer.values() if p["namn"] == "Sven-Erik Birath"), ""),
        "platser": PLATSER,
        "karta": json.loads((HERE / "karta.json").read_text(encoding="utf-8")),
        # sökväg från den byggda filen till valvets rot, för länkar till PDF:erna
        "rot": "" if args.publik else posixpath.relpath(valv.rot.as_posix(), args.ut.resolve().parent.as_posix()),
        # dit dokumentlänkarna går när sidan inte öppnas från en fil i repot
        "dokbas": "" if args.publik else installningar.get("webbadress", ""),
    }
    mall = (HERE / "mall.html").read_text(encoding="utf-8")
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    args.ut.parent.mkdir(parents=True, exist_ok=True)
    sida_html = mall.replace("/*DATA*/null", js)
    if args.publik:
        # sidan nämner levande personer och ska inte komma upp i sökmotorer
        sida_html = sida_html.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex, nofollow">', 1)
    args.ut.write_text(sida_html, encoding="utf-8", newline="\n")
    if args.publik and not args.utan_levande:
        # den publika mappen får egna kopior, så att dokumenten går att öppna på rätt sida
        for mal in sorted(valv.filer):
            kopia = args.ut.parent / mal
            if kopia.resolve() == (valv.rot / mal).resolve():
                continue
            kopia.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(valv.rot / mal, kopia)
        print(f"{len(valv.filer)} dokument kopierade till {args.ut.parent}.")
    print(f"Byggde {args.ut} med {len(personer)} personer ({args.ut.stat().st_size // 1024} kB).")
    if args.utan_levande:
        print(f"{dolda} levande eller möjligen levande personer är utelämnade.")
    if bilder:
        storlek = sum(len(v) for v in bilder.values()) // 1024
        print(f"{len(bilder)} bilder inbäddade ({storlek} kB).")
    for fran, ident in unika(valv.saknade_noter):
        print(f"Fotnoten [^{ident}] saknar källa (i {fran})")
    for fran, url in unika(valv.saknade_bilder):
        print(f"Bilden går inte att visa: {url} (i {fran})")
    if valv.brutna:
        print(f"{len(valv.brutna)} länkar pekar på personfiler som inte finns:")
        for fran, namn in unika(valv.brutna):
            print(f"  {fran}: {namn}")


if __name__ == "__main__":
    main()
