#!/usr/bin/env python3
"""Export des Stammbaums nach GEDCOM 5.5.1 (für Gramps, Ahnenblatt, GES-2000, MyHeritage, Ancestry, GEDBAS …).

Aufruf (aus dem Projektordner, unter Windows `python -I -X utf8 tools/ged_export.py …`):
  python3 -I tools/ged_export.py                 -> arbeit/stammbaum.zip (stammbaum.ged + Ordner medien/ mit Bildern)
  python3 -I tools/ged_export.py --ordner        -> arbeit/stammbaum/ (stammbaum.ged + medien/ entpackt, Bildpfade
                                                    absolut – zum direkten Import in Gramps oder Family Tree Builder)
  python3 -I tools/ged_export.py --ohne-bilder   -> arbeit/stammbaum.ged (nur Text)
  … --wurzel <nummer>   nur diese Person und ihre Vorfahren (z. B. --wurzel 3 = Mutterseite); Nummern bleiben
  … --ausgabe <pfad>    andere Ausgabe (.zip, mit --ohne-bilder .ged, mit --ordner ein Ordner; nicht in web/)
  … --ueberschreiben    vorhandene Ausgabe ersetzen (sonst bricht das Werkzeug ab und ändert nichts)
  … --mit-lebenden      auch Angaben Lebender und kürzlich Verstorbener – nur auf ausdrücklichen Wunsch des Nutzers
                        (Claude fragt vorher); wer die Datei hochlädt, gibt die Daten an den Dienst; nie ins Web

Liest daten/personen.py, eintraege.json, buecher.json, transkriptionen.json, orte.json, dokumente.json und Bilder
aus ausschnitte/ (mit --ordner aus quellen/ in voller Auflösung). Familien ergeben sich aus den Kekule-Nummern,
Fakten (`* 14.2.1890 Esslingen Hausnr. 12`) werden zu GEDCOM-Ereignissen, `kon` zu RELI.
Ein Kirchenbucheintrag wird beim Ereignis nur zitiert, wenn Art und Jahr passen (die Taufe des Sohnes in `r` des
Vaters ist nicht die Geburt des Vaters); sonst bei der Person. Lebende bleiben nur als „Lebende Person“, vor weniger
als 30 Jahren Verstorbene als „Geschützte Person“ (ohne Angaben) im Baum. Am Ende eine Zusammenfassung.
"""
import datetime, json, os, re, shutil, sys, unicodedata, zipfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
DATEN = os.path.join(ROOT, "daten")
AUSSCHNITTE = os.path.join(ROOT, "ausschnitte")
QUELLEN = os.path.join(ROOT, "quellen")

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
DE_MONATE = {m: i for i, ms in enumerate((
    "januar jänner jan", "februar feber feb", "märz maerz mär mrz", "april apr", "mai", "juni jun",
    "juli jul", "august aug", "september sept sep", "oktober okt", "november nov", "dezember dez"))
    for m in ms.split()}
STATUS = {"doc": "im Kirchenbuch belegt", "prob": "wahrscheinlich", "fam": "Angabe der Familie",
          "mh": "nur aus fremdem Stammbaum", "unk": "unbekannt"}
QUAY = {"doc": "3", "prob": "2"}
KIND_EVENT = {"G": "BIRT", "H": "MARR", "T": "DEAT"}
MARKERS = {"*": "BIRT", "~": "BIRT", "†": "DEAT", "⚭": "MARR", "×": "MARR"}
RELI = {"ev": "evangelisch", "luth": "evangelisch-lutherisch", "ref": "evangelisch-reformiert", "uniert": "evangelisch-uniert",
        "altluth": "altlutherisch", "rk": "römisch-katholisch", "kath": "römisch-katholisch", "jued": "jüdisch",
        "menn": "mennonitisch"}
DATE_TOKEN = re.compile(r"^(?:um|ca\.?|≈\S*|etwa|vor|nach|zwischen|und|bis|von|ab|[\d./–-]+\??[,;]?|(?:"
                        + "|".join(DE_MONATE) + r")\.?[,;]?)$", re.I)
HAUSNR = re.compile(r"(?<!\w)(?:Hausnr\.|Haus\s?Nr\.|Hs\.?-?Nr\.)\s*(\d+\w*(?:/\d+)?)")
NICHT_BERUF = re.compile(r"^(Sohn|Tochter|Witwe|Witwer|Bruder|Schwester|wohnhaft|Einwohner|später|geb\.|verh\.|verw\.|"
                         r"unehelich|ledig|getauft|konfirmiert|gefirmt|Pate|Patin|DIESELBE|laut|nicht)(?:\b|(?<=\.))", re.I)
PLATZHALTER = ("Vater unbekannt", "Mutter unbekannt", "Vater nicht genannt", "Mutter nicht genannt")
SCHUTZ_TOD = 30        # vor weniger als 30 Jahren Verstorbene (Frist wie bei Sterberegistern nach PStG)
LEBEND_GEBURT = 100    # ohne Tod und vor weniger als 100 Jahren geboren = lebend
WOLKE = ("Google Drive", "My Drive", "Meine Ablage", "OneDrive", "Dropbox", "iCloud", "Nextcloud", "MagentaCLOUD")


def jload(name, default):
    path = os.path.join(DATEN, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_people():
    ns = {}
    exec(open(os.path.join(DATEN, "personen.py"), encoding="utf-8-sig").read(), ns)
    for name, default in (("P", {}), ("NEBEN", []), ("GLEICH", {})):
        ns.setdefault(name, default)
    return ns


def placeholder(p):
    return p["n"].startswith(PLATZHALTER) or p["n"] in ("", "?")


def is_portrait(key):
    """Porträt = Dokument mit „portraet“/„portrait“ im Namen und genau einer Person."""
    name = unicodedata.normalize("NFD", os.path.basename(key))
    n = "".join(c for c in name if not unicodedata.combining(c)).casefold()
    return "portrait" in n or "portraet" in n or "portrat" in n


def year(text):
    m = re.search(r"\d{4}", text or "")
    return int(m.group()) if m else None


def chunks(s, n=240):
    """Langer Text in Stücke für CONC (GEDCOM 5.5.1: Zeile höchstens 255 Zeichen); nicht an Leerzeichen trennen."""
    out = []
    while len(s) > n:
        i = n
        while i > n // 2 and (s[i - 1].isspace() or s[i].isspace()):
            i -= 1
        out.append(s[:i])
        s = s[i:]
    return out + [s]


def gtext(level, tag, value):
    out = []
    for k, line in enumerate((value or "").replace("\r", "").split("\n")):
        parts = chunks(line.rstrip())
        head = f"{level} {tag}" if k == 0 else f"{level + 1} CONT"
        out.append(f"{head} {parts[0]}" if parts[0] else head)
        out += [f"{level + 1} CONC {p}" for p in parts[1:]]
    return out


# ---------- Datum und Ort ----------

def _one_date(t):
    t = t.strip().rstrip(",;")
    m = re.fullmatch(r"(?:(\d{1,2})\.\s*)?([A-Za-zäÄöÖüÜ]+)\.?\s+(\d{3,4})", t)   # „14. Februar 1890“, „Feb. 1890“
    if m and m[2].lower() in DE_MONATE:
        mon = MONTHS[DE_MONATE[m[2].lower()]]
        return f"{int(m[1])} {mon} {m[3]}" if m[1] else f"{mon} {m[3]}"
    m = re.fullmatch(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{3,4})", t)               # „14.2.1890“, „14. 2. 1890“
    if m and 1 <= int(m[2]) <= 12:
        try:
            datetime.date(int(m[3]), int(m[2]), int(m[1]))
        except ValueError:
            return None
        return f"{int(m[1])} {MONTHS[int(m[2]) - 1]} {m[3]}"
    m = re.fullmatch(r"(\d{1,2})[./]\s*(\d{3,4})", t)                          # „3/1867“, „3.1867“
    if m and 1 <= int(m[1]) <= 12:
        return f"{MONTHS[int(m[1]) - 1]} {m[2]}"
    m = re.fullmatch(r"(\d{3,4})", t)
    return m[1] if m else None


def ged_date(text):
    """Deutsches Datum → GEDCOM. (Wert, umgewandelt); was nicht geht, wird zur Phrase in Klammern."""
    t = re.sub(r"\s+", " ", (text or "").strip())
    if not t:
        return "", True
    t = re.sub(r"^≈\s*", "um ", t)
    m = re.fullmatch(r"(.+?) ?\?", t)
    if m and _one_date(m[1]):
        return f"ABT {_one_date(m[1])}", True
    m = re.fullmatch(r"(\d{3,4}) ?[–-] ?(\d{3,4})", t)
    if m:
        return f"BET {m[1]} AND {m[2]}", True
    m = re.fullmatch(r"(?:zwischen|von) (.+?) (?:und|bis|–|-) (.+)", t)
    if m and _one_date(m[1]) and _one_date(m[2]):
        return f"BET {_one_date(m[1])} AND {_one_date(m[2])}", True
    for pre, tag in (("um ", "ABT"), ("ca. ", "ABT"), ("ca ", "ABT"), ("etwa ", "ABT"), ("vor ", "BEF"), ("nach ", "AFT")):
        if t.startswith(pre) and _one_date(t[len(pre):]):
            return f"{tag} {_one_date(t[len(pre):])}", True
    v = _one_date(t)
    if v:
        return v, True
    return "(" + t.replace("(", "").replace(")", "") + ")", False


class Places:
    """Orte aus orte.json (Ausdruck `muster`) → Name für PLAC und Koordinaten."""

    def __init__(self, orte):
        self.items = []
        for name, e in orte.items():
            if e.get("hypothese"):
                continue
            try:
                rx = re.compile(e.get("muster") or re.escape(name))
            except re.error:
                continue
            self.items.append((name, e, rx))

    def find(self, text):
        best = None
        for name, e, rx in self.items:
            m = rx.search(text)
            if m and (best is None or (m.start(), -(m.end() - m.start())) < (best[0], -best[1])):
                best = (m.start(), m.end() - m.start(), name, e)
        if not best:
            return None, None, text
        s, e = best[0], best[0] + best[1]
        while s > 0 and text[s - 1].isalnum():
            s -= 1
        while e < len(text) and (text[e].isalnum() or text[e] == "-"):
            e += 1
        # Rest eines mehrteiligen Namens („Esslingen| am Neckar“, „Bad| Cannstatt“)
        e += re.match(r"(?:\s+(?:(?:am|an der|im|ob der|bei|vor der)\s+)?[A-ZÄÖÜ][a-zäöüß]+)*", text[e:]).end()
        return best[2], best[3], re.sub(r"\s+", " ", text[:s] + " " + text[e:]).strip()

    @staticmethod
    def plac(name, e):
        """Voller Name aus OpenStreetMap (ohne Postleitzahl), wenn er mit dem Ortsnamen beginnt; sonst nur der Name."""
        parts = [p.strip() for p in (e.get("osm") or "").split(",") if p.strip()]
        parts = [p for p in parts if not re.fullmatch(r"\d{4,5}", p)]
        return ", ".join(parts) if parts and parts[0] == name else name


def parse_fact(fact, places):
    """„* 14.2.1890 Esslingen Hausnr. 12 (Notiz)“ → Ereignis-dict oder None (Fakt ohne Zeichen)."""
    fact = fact.strip()
    tag = MARKERS.get(fact[:1])
    if not tag:
        return None
    tokens = fact[1:].split()
    i = 0
    while i < len(tokens) and DATE_TOKEN.match(tokens[i]) and (re.search(r"\d", tokens[i]) or i + 1 < len(tokens) and re.search(r"\d", tokens[i + 1])):
        i += 1
        if tokens[i - 1].endswith((",", ";")):
            break
    date_text = " ".join(tokens[:i]).rstrip(",;")
    rest = " ".join(tokens[i:])
    date, ok = ged_date(date_text)
    notes = [n.strip() for n in re.findall(r"\(([^)]*)\)", rest) if n.strip()]
    rest = re.sub(r"\s*\([^)]*\)", "", rest)
    head, extra = rest.split(",", 1) if "," in rest else (rest, "")
    addr = None
    m = HAUSNR.search(head)
    if m:
        addr = "Hausnr. " + m[1]
        head = head[:m.start()] + " " + head[m.end():]
    head = re.sub(r"\s+", " ", head).strip()
    extra = extra.strip()
    cause = ""
    if tag == "DEAT":
        m = re.search(r"(?i)ursache:\s*([^,;]+)", extra)
        if m:
            cause = m[1].strip()
            extra = re.sub(r"^[\s,;]+|[\s,;]+$", "", extra[:m.start()] + extra[m.end():])
    name, entry, left = places.find(head) if head else (None, None, "")
    unclear = False
    if name:
        plac = Places.plac(name, entry)
        if left and not re.fullmatch(r"(?i)(?:in|zu|aus|bei|von)", left):
            notes.append(left)
    else:
        plac = head
        if tag == "MARR" and not extra and len(head.split()) > 1:   # Ort und Partner ohne Komma: nicht raten
            notes.append(head)
            plac, unclear = "", True
        if plac and not plac[:1].isupper():
            notes.append(plac)
            plac = ""
    partner = extra if tag == "MARR" else ""
    if tag != "MARR" and extra:
        notes.append(extra)
    return dict(tag=tag, date=date, date_ok=ok, date_text=date_text, plac=plac, place=entry, addr=addr, notes=notes,
                partner=partner, cause=cause, unclear=unclear, raw=fact, year=year(date_text),
                baptism=fact.startswith("~") or "Taufe" in " ".join(notes))


def coord(v, pos, neg):
    return f"{pos if v >= 0 else neg}{abs(v):.4f}"


# ---------- Datenschutz ----------

def life_years(p, events):
    by = next((e["year"] for e in events if e["tag"] == "BIRT" and e["year"]), None)
    dy = next((e["year"] for e in events if e["tag"] == "DEAT" and e["year"]), None)
    died = any(e["tag"] == "DEAT" for e in events)
    y = (p.get("y") or "").strip()
    head, dash, tail = y.partition("–")
    if y.startswith("†"):
        died, dy = True, dy or year(y)
    elif dash and year(tail) and not re.search(r"\bnach\b", tail):
        died, dy = True, dy or year(tail)
    if by is None and not y.startswith(("†", "?")) and year(head):
        by = year(head)
    return by, dy, died


def is_protected(p, events, now, est_birth=None):
    if (p.get("note") or "").strip().lower().startswith(("lebend", "lebt")):
        return True
    by, dy, died = life_years(p, events)
    by = by or est_birth
    if died:
        if dy is not None:
            return now - dy < SCHUTZ_TOD
        return by is not None and now - by < LEBEND_GEBURT
    if by is None:
        return p.get("st") == "fam"
    return now - by < LEBEND_GEBURT


# ---------- Export ----------

class Export:
    def __init__(self, with_images=True, living=False, now=None, root=None, folder=None):
        self.with_images, self.living, self.root, self.folder = with_images, living, root, folder
        self.now = now or datetime.date.today().year
        self.media = {}
        self.warn, self.unparsed, self.unclear = [], [], []
        self.stats = dict(protected=0, docs=0, records=0, persons=0, families=0)

    def load(self):
        ns = load_people()
        self.P, self.NEBEN, self.GLEICH = ns["P"], ns["NEBEN"], ns["GLEICH"]
        self.recs = {z["schluessel"]: z for z in jload("eintraege.json", [])}
        self.buecher = jload("buecher.json", {})
        self.trans = jload("transkriptionen.json", {})
        self.places = Places(jload("orte.json", {}))
        self.docs = jload("dokumente.json", [])
        keep = set(self.P)
        if self.root:
            if self.root not in self.P:
                sys.exit(f"--wurzel {self.root}: diese Person gibt es nicht in daten/personen.py")
            keep = {k for k in self.P if k >> max(0, k.bit_length() - self.root.bit_length()) == self.root}
            keep |= {c for a, c in self.GLEICH.items() if a in keep}
        self.keep = {k for k in keep if k not in self.GLEICH and not placeholder(self.P[k])}
        self.events = {k: [e for e in (parse_fact(f, self.places) for f in self.P[k].get("f", []) if isinstance(f, str)) if e]
                       for k in self.keep}
        self.protected = {}
        for k in sorted(self.keep, reverse=True):
            est = None
            child = k // 2
            if child in self.events:
                cb = next((e["year"] for e in self.events[child] if e["tag"] == "BIRT" and e["year"]), None)
                est = cb - 25 if cb else None
            self.protected[k] = not self.living and is_protected(self.P[k], self.events[k], self.now, est)
        self.ids = {k: f"@I{k}@" for k in self.keep}

    def canon(self, k):
        return self.GLEICH.get(k, k)

    def families(self):
        fams = {}
        for k in sorted(self.P):
            c = self.canon(k)
            if c not in self.keep:
                continue
            f, m = self.canon(2 * k), self.canon(2 * k + 1)
            f = f if f in self.keep else None
            m = m if m in self.keep else None
            if not f and not m:
                continue
            fid = (f, m)
            fams.setdefault(fid, {"children": []})
            if c not in fams[fid]["children"]:
                fams[fid]["children"].append(c)
        return {f"@F{i}@": dict(husb=h, wife=w, **v) for i, ((h, w), v) in enumerate(fams.items(), 1)}

    def obje(self, level, key, title):
        if not self.with_images:
            return []
        src_dir = QUELLEN if self.folder and os.path.exists(os.path.join(QUELLEN, key + ".jpg")) else AUSSCHNITTE
        src = os.path.join(src_dir, key + ".jpg")
        if not os.path.exists(src):
            return []
        rel = f"medien/{key}.jpg"
        self.media[rel] = src
        path = os.path.abspath(os.path.join(self.folder, rel)) if self.folder else rel
        return [f"{level} OBJE", f"{level + 1} FILE {path.replace(os.sep, '/')}", f"{level + 2} FORM jpg",
                *gtext(level + 2, "TITL", title)]

    def citation(self, level, key, st):
        z = self.recs.get(key, {})
        b = z.get("buch", "")
        out = [f"{level} SOUR @S{self.sour_index(b)}@"]
        page = ", ".join(x for x in (z.get("titel", key), f"Bild {z['bild']}" if z.get("bild") else "") if x)
        out += gtext(level + 1, "PAGE", page)
        txt = "\n".join(x for x in (z.get("zusammenfassung", ""), self.trans.get(key, {}).get("original", "")) if x)
        if txt or z.get("datum"):
            out.append(f"{level + 1} DATA")
            d, ok = ged_date(z.get("datum", ""))
            if d and ok:
                out.append(f"{level + 2} DATE {d}")
            if txt:
                out += gtext(level + 2, "TEXT", txt)
        if st in QUAY:
            out.append(f"{level + 1} QUAY {QUAY[st]}")
        if z.get("link"):
            out += gtext(level + 1, "NOTE", "Link: " + z["link"])
        out += self.obje(level + 1, key, z.get("titel", key))
        return out

    def sour_index(self, b):
        if b not in self._sources:
            self._sources[b] = len(self._sources) + 1
        return self._sources[b]

    def event_lines(self, e, recs, st):
        out = [f"1 {e['tag']}"]
        if e["date"]:
            out.append(f"2 DATE {e['date']}")
        if not e["date_ok"]:
            self.unparsed.append(e["raw"])
        if e["plac"]:
            out += gtext(2, "PLAC", e["plac"])
            if e["place"] and "lat" in e["place"]:
                out += ["3 MAP", f"4 LATI {coord(e['place']['lat'], 'N', 'S')}", f"4 LONG {coord(e['place']['lon'], 'E', 'W')}"]
        if e["addr"]:
            out.append(f"2 ADDR {e['addr']}")
        if e["cause"]:
            out += gtext(2, "CAUS", e["cause"])
        if e["tag"] == "BIRT" and e["baptism"]:
            out[0] = "1 CHR"
        for n in e["notes"]:
            out += gtext(2, "NOTE", n)
        if e["unclear"]:
            self.unclear.append(e["raw"])
        for r in recs:
            out += self.citation(2, r, st)
        return out

    def person_lines(self, k, fams_of):
        p = self.P[k]
        out = [f"0 {self.ids[k]} INDI"]
        sex = ("M" if p.get("sex", "M") == "M" else "F") if k == 1 else ("M" if k % 2 == 0 else "F")
        if self.protected[k]:
            self.stats["protected"] += 1
            by, dy, died = life_years(p, self.events[k])
            out += [f"1 NAME {'Geschützte' if died else 'Lebende'} /Person/", f"1 SEX {sex}"]
            out += [f"1 FAMC {f}" for f in fams_of["c"].get(k, [])] + [f"1 FAMS {f}" for f in fams_of["s"].get(k, [])]
            return out
        parts = p["n"].split()
        given, surname = (" ".join(parts[:-1]), parts[-1]) if len(parts) > 1 else (p["n"], "")
        out += [f"1 NAME {given} /{surname}/", f"2 GIVN {given}"] + ([f"2 SURN {surname}"] if surname else [])
        out.append(f"1 SEX {sex}")
        recs = [r for r in p.get("r", []) if r in self.recs]
        for a, c in self.GLEICH.items():
            if c == k:
                recs += [r for r in self.P.get(a, {}).get("r", []) if r in self.recs and r not in recs]
        used = set()
        for e in self.events[k]:
            match = [r for r in recs if KIND_EVENT.get(self.recs[r].get("art")) == e["tag"]
                     and year(self.recs[r].get("datum", "")) == e["year"] and e["year"]]
            used |= set(match)
            out += self.event_lines(e, match, p.get("st"))
        if p.get("kon"):
            out.append(f"1 RELI {RELI.get(p['kon'], p['kon'])}")
        for f in p.get("f", []):
            if isinstance(f, str) and not MARKERS.get(f.strip()[:1]) and not NICHT_BERUF.match(f.strip()) \
                    and not f.startswith("DIESELBE PERSON"):
                if len(f) < 60 and not re.search(r"\d{4}", f):
                    out += gtext(1, "OCCU", f)
                else:
                    out += gtext(1, "NOTE", f)
        for r in recs:
            if r not in used:
                out += self.citation(1, r, p.get("st"))
        notes = [p.get("note", "")] if p.get("note") else []
        notes.append(f"Herkunft der Angaben: {STATUS.get(p.get('st'), p.get('st', ''))}")
        for s in self.NEBEN:
            if s.get("k") == k:
                notes.append(f"Verwandt: {s.get('n')} – {s.get('t', '')}".rstrip(" –"))
        for n in notes:
            out += gtext(1, "NOTE", n)
        for d in self.docs:
            if k in d.get("personen", []) and not any(self.protected.get(o) for o in d.get("personen", [])):
                obj = self.obje(1, d["bild"], d.get("beschreibung", d["bild"]))
                if obj and is_portrait(d["bild"]) and len(d.get("personen", [])) == 1:
                    obj.insert(1, "2 _PRIM Y")
                out += obj
                self.stats["docs"] += bool(obj)
        out += [f"1 FAMC {f}" for f in fams_of["c"].get(k, [])] + [f"1 FAMS {f}" for f in fams_of["s"].get(k, [])]
        return out

    def family_lines(self, fid, f):
        out = [f"0 {fid} FAM"]
        if f["husb"]:
            out.append(f"1 HUSB {self.ids[f['husb']]}")
        if f["wife"]:
            out.append(f"1 WIFE {self.ids[f['wife']]}")
        out += [f"1 CHIL {self.ids[c]}" for c in f["children"]]
        if not any(self.protected.get(x) for x in (f["husb"], f["wife"]) if x):
            e = next((e for x in (f["husb"], f["wife"]) if x for e in self.events[x] if e["tag"] == "MARR"), None)
            if e:
                recs = [r for x in (f["husb"], f["wife"]) if x for r in self.P[x].get("r", [])
                        if r in self.recs and self.recs[r].get("art") == "H" and year(self.recs[r].get("datum", "")) == e["year"]]
                lines = self.event_lines(e, list(dict.fromkeys(recs)), self.P[f["husb"] or f["wife"]].get("st"))
                out += [l for l in lines]
        return out

    def build(self):
        self.load()
        self._sources = {}
        fams = self.families()
        fams_of = {"c": {}, "s": {}}
        for fid, f in fams.items():
            for c in f["children"]:
                fams_of["c"].setdefault(c, []).append(fid)
            for x in (f["husb"], f["wife"]):
                if x:
                    fams_of["s"].setdefault(x, []).append(fid)
        body = []
        for k in sorted(self.keep):
            body += self.person_lines(k, fams_of)
            self.stats["persons"] += 1
        for fid, f in fams.items():
            # Ereignis MARR steht schon bei den Personen als Fakt – in der Familie ist es das eigentliche GEDCOM-Ereignis
            body += self.family_lines(fid, f)
        self.stats["families"] = len(fams)
        body = _remove_person_marr(body)   # MARR gehört in die Familie, nicht zur Person
        head = ["0 HEAD", "1 SOUR ahnenforschung-skill", "2 NAME Ahnenforschung (Claude-Skill)", "1 GEDC", "2 VERS 5.5.1",
                "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", f"1 DATE {datetime.date.today().day} "
                f"{MONTHS[datetime.date.today().month - 1]} {datetime.date.today().year}", "1 LANG German"]
        srcs, repos = [], {}
        for b, i in self._sources.items():
            bd = self.buecher.get(b, {})
            arch = bd.get("archiv", "")
            if arch and arch not in repos:
                repos[arch] = f"@R{len(repos) + 1}@"
            srcs += [f"0 @S{i}@ SOUR"] + gtext(1, "TITL", bd.get("bezeichnung") or b or "Quelle ohne Buch")
            if bd.get("beschreibung"):
                srcs += gtext(1, "NOTE", bd["beschreibung"])
            if bd.get("url"):
                srcs += gtext(1, "NOTE", "Link: " + bd["url"])
            if arch:
                srcs.append(f"1 REPO {repos[arch]}")
        for arch, rid in repos.items():
            srcs += [f"0 {rid} REPO"] + gtext(1, "NAME", arch)
        self.stats["records"] = len(self._sources)
        return "\n".join(head + body + srcs + ["0 TRLR"]) + "\n"


def _remove_person_marr(lines):
    """Heirat steht als Ereignis in der Familie; bei der Person (1 MARR … bis zur nächsten Ebene 1) entfernen."""
    out, skip, in_indi = [], False, False
    for l in lines:
        if l.startswith("0 "):
            in_indi = l.endswith(" INDI")
            skip = False
        elif l.startswith("1 "):
            skip = in_indi and l == "1 MARR"
        if not skip:
            out.append(l)
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    if argv[:1] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    folder = "--ordner" in argv
    no_img = "--ohne-bilder" in argv
    root = None
    if "--wurzel" in argv:
        try:
            root = int(argv[argv.index("--wurzel") + 1])
        except (IndexError, ValueError):
            sys.exit("--wurzel braucht eine Personennummer, z. B. --wurzel 3")
    suffix = f"_wurzel{root}" if root else ""
    if "--ausgabe" in argv:
        try:
            out = os.path.abspath(argv[argv.index("--ausgabe") + 1])
        except IndexError:
            sys.exit("--ausgabe braucht einen Pfad")
    else:
        base = os.path.join(ROOT, "arbeit", "stammbaum" + suffix)
        out = base if folder else base + (".ged" if no_img else ".zip")
    if os.path.commonpath([out, os.path.join(ROOT, "web")]) == os.path.join(ROOT, "web"):
        sys.exit("Die GEDCOM-Datei gehört nicht in web/ (sie käme sonst womöglich auf die Website).")
    if not folder and not out.endswith(".ged" if no_img else ".zip"):
        sys.exit(f"Ausgabe muss auf {'.ged' if no_img else '.zip'} enden: {out}")
    if os.path.exists(out) and "--ueberschreiben" not in argv:
        sys.exit(f"{out} existiert schon – nichts geändert. Ersetzen mit --ueberschreiben.")
    if folder and os.path.isdir(out) and set(os.listdir(out)) - {"stammbaum.ged", "medien"}:
        sys.exit(f"{out} enthält andere Dateien – den Ordner überschreibe ich nie. Andere --ausgabe wählen.")
    ex = Export(with_images=not no_img, living="--mit-lebenden" in argv, root=root, folder=out if folder else None)
    ged = ex.build()
    if folder:
        if os.path.isdir(os.path.join(out, "medien")):
            shutil.rmtree(os.path.join(out, "medien"))
        os.makedirs(os.path.join(out, "medien"), exist_ok=True)
        with open(os.path.join(out, "stammbaum.ged"), "w", encoding="utf-8-sig", newline="\r\n") as f:
            f.write(ged)
        for rel, src in ex.media.items():
            shutil.copy2(src, os.path.join(out, rel))
    elif no_img:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(ged)
    else:
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("stammbaum.ged", ged)
            for rel, src in ex.media.items():
                z.write(src, rel)
    s = ex.stats
    print(f"geschrieben: {out}")
    print(f"{s['persons']} Personen ({s['protected']} geschützt/lebend ohne Angaben), {s['families']} Familien, "
          f"{s['records']} Quellen (Bücher), {len(ex.media)} Bilder")
    if ex.unparsed:
        print(f"Datum nicht umgewandelt (als Text übernommen), {len(ex.unparsed)}: " + "; ".join(ex.unparsed[:8]))
    if ex.unclear:
        print(f"Heiraten ohne erkennbaren Ort (Ort und Partner ohne Komma; Text als Notiz), {len(ex.unclear)} – in "
              "daten/personen.py zu „⚭ Datum Ort, Partner“ ändern und erneut exportieren: " + "; ".join(ex.unclear[:8]))
    if ex.living:
        print("ACHTUNG: Export MIT Lebenden. Nur an Stellen weitergeben, mit denen die Betroffenen einverstanden sind; nie auf die Website.")
        if any(w in out for w in WOLKE):
            print("Der Projektordner liegt in einem Cloud-Ordner – die Datei mit Lebenden landet auch dort. Nach dem Hochladen löschen?")


if __name__ == "__main__":
    main()
