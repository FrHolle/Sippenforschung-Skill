#!/usr/bin/env python3
"""Wertet einen Familienstammbaum aus (GEDCOM .ged aus MyHeritage, Ancestry, Gramps, GEDBAS, FamilySearch …).

Aufruf (aus dem Projektordner):
  python3 -I tools/ged_import.py dokumente/baum.ged                 -> Personenliste (ID | Name | Geburt)
  python3 -I tools/ged_import.py dokumente/baum.ged "Vorname Nachname"
                                                                    -> Vorfahren dieser Person mit Kekule-Nummern
                                                                       (1 = sie, 2 = Vater, 3 = Mutter …), alle
                                                                       Ereignisse, Notizen und die SUCHLISTE
  … "Vorname Nachname" --personen   -> dasselbe als Gerüst für daten/personen.py (Status "fam", zum Prüfen und
                                       Ergänzen); bei jeder Person auch ged="@I…@" und uid (_UID) – Verknüpfung mit
                                       diesem Baum für einen späteren Abgleich (ged_export.py --differenz)
  … "Vorname Nachname" --ged-id [--schreiben]
                                    -> ergänzt die Verknüpfung in einem bestehenden daten/personen.py: geht den Baum
                                       ab der Ausgangsperson durch, gleiche Kekule-Nummer = gleiche Person, prüft
                                       Name und Geburtsjahr; listet Treffer und Abweichungen. Mit --schreiben werden
                                       die Treffer eingetragen (eintragen.py ged).

Suchliste: bei jedem Vorfahren das jüngste bekannte Ereignis mit Ort (Tod, dann Heirat, dann Geburt) – Sterbe- und
Heiratseinträge nennen oft Geburtsdatum, -ort und Eltern, deshalb sucht man vom jüngsten Eintrag aus.
E-Mail-Adressen und Anschriften aus dem Baum werden nicht ausgegeben.
Kodierung: UTF-8 (auch UTF-16); ältere Dateien mit „1 CHAR ANSI“ werden als Windows-1252 gelesen.
"""
import datetime, os, re, sys, unicodedata
# Das Modul lässt sich auch importieren (read() nutzen ged_export.py und Tests) – Hilfe und Ausgabe stehen in main().

EVENTS = {"BIRT": "*", "CHR": "* (Taufe)", "BAPM": "* (Taufe)", "DEAT": "†", "BURI": "† (Begräbnis)", "MARR": "⚭"}
MONTHS = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
FRISTEN = {"Tod": 30, "Heirat": 80}   # Personenstandsgesetz § 5: Geburt 110, Ehe 80, Tod 30 Jahre


def decode(data):
    """UTF-8; ist die Datei kein UTF-8 und sagt der Kopf „1 CHAR ANSI“, dann Windows-1252."""
    # CONC schon in Bytes verbinden: manche Programme trennen lange Zeilen mitten in einem UTF-8-Zeichen
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):   # UTF-16 („1 CHAR UNICODE“, ältere Family Tree Maker, Legacy …)
        data = data.decode("utf-16").encode("utf-8")
    data = re.sub(rb"\r?\n[ \t]*\d+[ \t]+CONC(?: |(?=\r?\n))", b"", data)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    m = re.search(rb"^\s*1\s+CHAR\s+(\S+)", data[:5000], re.M)
    char = m.group(1).decode("ascii", "replace").upper() if m else ""
    if char in ("ANSI", "WINDOWS-1252", "CP1252", "IBMPC", "IBM_WINDOWS"):
        return data.decode("cp1252", "replace")
    if char == "ANSEL":
        print("ACHTUNG: der Baum ist in ANSEL kodiert – Umlaute können kaputt sein; bitte erneut in UTF-8 exportieren.", file=sys.stderr)
    return data.decode("utf-8", "replace")


def read(path):
    with open(path, "rb") as fh:
        raw = decode(fh.read()).lstrip("\ufeff")
    recs, cur, stack = {}, None, []
    for line in raw.splitlines():
        m = re.match(r"\s*(\d+)\s+(@[^@]+@\s+)?(\S+)\s?(.*)$", line)
        if not m:
            continue
        lvl, xref, tag, val = int(m.group(1)), (m.group(2) or "").strip(), m.group(3), m.group(4)
        if lvl == 0:
            cur = {"_id": xref, "_type": tag, "_sub": [], "val": val} if xref else None   # val: Text einer geteilten Notiz
            if cur:
                recs[xref] = cur
            stack = [cur]
            continue
        if cur is None:
            continue
        stack = stack[:lvl]
        parent = stack[-1] if stack else cur
        if tag in ("CONC", "CONT") and parent is not None:
            parent["val"] = parent.get("val", "") + ("\n" if tag == "CONT" else "") + val
            stack.append(parent)
            continue
        node = {"tag": tag, "val": val, "_sub": []}
        parent["_sub"].append(node)
        stack.append(node)
    return recs


def sub(node, tag):
    return [n for n in node["_sub"] if n["tag"] == tag]


def first(node, tag, default=""):
    s = sub(node, tag)
    return s[0].get("val", "").strip() if s else default


def de_date(d):
    """'14 FEB 1890' -> '14.2.1890', 'ABT 1850' -> 'um 1850', 'BET 1850 AND 1855' -> 'zwischen 1850 und 1855'."""
    d = d.strip()
    pre = ""
    for k, v in (("ABT", "um "), ("EST", "um "), ("CAL", "um "), ("BEF", "vor "), ("AFT", "nach "), ("BET", "zwischen ")):
        if d.startswith(k):
            pre, d = v, d[len(k):].strip()
    d = d.replace(" AND ", " und ")

    def one(m):
        day, mon, yr = m.group(1), m.group(2), m.group(3)
        return f"{day + '.' if day else ''}{str(MONTHS[mon]) + '.' if mon else ''}{yr}"
    d = re.sub(r"(?:(\d{1,2}) )?(?:(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) )?(\d{3,4})", one, d)
    return pre + d


cz_date = de_date   # alter Name (Tests, ged_export)


def year(d):
    m = re.search(r"\d{4}", d or "")
    return int(m.group()) if m else None


def name(ind):
    n = first(ind, "NAME").replace("/", "").strip()
    return re.sub(r"\s+", " ", n) or "(ohne Namen)"


def events(ind, recs):
    out = []
    for n in ind["_sub"]:
        if n["tag"] in EVENTS:
            d, p = first(n, "DATE"), first(n, "PLAC")
            extra = first(n, "CAUS")
            out.append((n["tag"], de_date(d) if d else "", p, extra))
    for fam_id in [n["val"] for n in sub(ind, "FAMS")]:
        fam = recs.get(fam_id.strip())
        if not fam:
            continue
        spouse = [recs.get(n["val"].strip()) for n in fam["_sub"] if n["tag"] in ("HUSB", "WIFE") and n["val"].strip() != ind["_id"]]
        for m in sub(fam, "MARR"):
            d, p = first(m, "DATE"), first(m, "PLAC")
            out.append(("MARR", de_date(d) if d else "", p, name(spouse[0]) if spouse and spouse[0] else ""))
    return out


def parents(ind, recs):
    for n in sub(ind, "FAMC"):
        fam = recs.get(n["val"].strip())
        if fam:
            h, w = first(fam, "HUSB"), first(fam, "WIFE")
            return recs.get(h), recs.get(w)
    return None, None


def ancestors(recs, start):
    """Vorfahren der Ausgangsperson mit Kekule-Nummern {1: Person, 2: Vater, 3: Mutter, …}."""
    tree, todo = {1: start}, [1]
    while todo:
        k = todo.pop(0)
        f, m = parents(tree[k], recs)
        for kk, p in ((2 * k, f), (2 * k + 1, m)):
            if p:
                linie, j = [], k   # eigene Linie über kk: Kind, Enkel … bis zur Ausgangsperson
                while j >= 1:
                    linie.append(tree[j]["_id"])
                    j //= 2
                if p["_id"] in linie:   # Fehler im Baum: Person ist ihr eigener Vorfahr → Endlosschleife
                    print(f"ACHTUNG: Schleife im Baum – {name(p)} ist als eigener Vorfahr eingetragen (Fehler im Baum, "
                          "mit der Familie klären); diesen Zweig verfolge ich nicht weiter.", file=sys.stderr)
                    continue
                tree[kk] = p
                todo.append(kk)
    return tree


def find(recs, query):
    q = query.lower().split()
    hits = [r for r in recs.values() if r["_type"] == "INDI" and all(w in name(r).lower() for w in q)]
    if not hits:
        sys.exit(f"Person „{query}“ steht nicht im Baum. Ohne Namen ausführen für die Personenliste.")
    if len(hits) > 1:
        print("Mehrere Personen passen, bitte die ID statt des Namens verwenden:", file=sys.stderr)
        for h in hits:
            print(f"  {h['_id']} | {name(h)}", file=sys.stderr)
        sys.exit(1)
    return hits[0]


def tokens(text, keep_brackets=False):
    """Namenswörter ohne Diakritika, klein, ohne „?“; Text in Klammern nur mit keep_brackets."""
    text = (text or "").replace("ß", "ss")
    text = unicodedata.normalize("NFD", text if keep_brackets else re.sub(r"\([^)]*\)", " ", text))
    text = "".join(c for c in text if not unicodedata.combining(c)).casefold()
    return [w for w in re.split(r"[^\w]+", text.replace("/", " ")) if w]


def same_name(project_name, tree_name, married=()):
    """Treffer: erster Vorname und Nachname aus dem Projekt stehen im Namen im Baum (der Baum hat oft weitere Vornamen).
    Nachnamen werden nach dem Anfang verglichen (Schmid × Schmidt, Maier × Mayer nur bei gleichem Anfang);
    married = Nachname nach der Heirat aus dem Fakt „verh. Müller“ (Bäume führen Frauen oft darunter)."""
    a = tokens(project_name)
    alt = [w for w in tokens(project_name, True) if w not in a]   # „Johann Bauer (Baur)“ – zweiter Nachname in Klammern
    if len(a) >= 2 and any(same_name(f"{a[0]} {m}", tree_name) for m in [*married, *alt]):
        return True
    b = tokens(tree_name, True)
    if len(a) < 2 or not b:
        return bool(a) and a[0] in b

    def similar(x, y, least):   # gemeinsamer Anfang: Johann/Johannes, Schmid/Schmidt
        common = len(os.path.commonprefix([x, y]))
        return x == y or (common >= least and common >= min(len(x), len(y)) - 2)
    # Vorname nach mindestens 4 gleichen Anfangsbuchstaben: Johann × Johannes, Christiane × Christina (Maria × Martha nicht);
    # Nachname reichen 3 (Rosalie × Rosina prüft ein Mensch)
    return any(similar(a[0], w, 4) for w in b) and any(similar(a[-1], w, 3) for w in b[1:] or b)


def ged_id(recs, tree, write):
    """Verknüpft ein bestehendes daten/personen.py mit dem Baum: gleiche Kekule-Nummer = gleiche Person, Name und Geburtsjahr prüfen."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ns = {}
    try:
        exec(open(os.path.join(root, "daten", "personen.py"), encoding="utf-8-sig").read(), ns)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"daten/personen.py lässt sich nicht laden ({e}) – zuerst reparieren.")
    P, GLEICH = ns.get("P", {}), ns.get("GLEICH", {})
    ok, bad, have, conflict = [], [], [], []
    for k in sorted(P):
        if k in GLEICH or k not in tree:
            continue
        p, ind = P[k], tree[k]
        gid, uid = ind["_id"], first(ind, "_UID").strip()
        by = next((year(d) for t, d, pl, x in events(ind, recs) if t in ("BIRT", "CHR", "BAPM") and year(d)), None)
        py = next((int(m) for m in re.findall(r"\b(\d{4})\b", str(p.get("y", "")) + " " + " ".join(
            f for f in p.get("f", []) if str(f).lstrip().startswith("*")))), None)
        row = (k, p.get("n", ""), name(ind), gid, uid, py, by)
        married = [m for f in p.get("f", []) for m in re.findall(r"verh\.\s+(\S+)", str(f))]
        if p.get("ged"):
            (have if p["ged"] == gid else conflict).append(row)
        elif not same_name(p.get("n", ""), name(ind), married) or (py and by and abs(py - by) > 1):
            bad.append(row)
        else:
            ok.append(row)
    fmt = lambda r: f"  {r[0]:>4} {r[1]} ({r[5] or '?'}) ↔ {r[3]} {r[2]} ({r[6] or '?'})"
    print(f"Treffer ({len(ok)}):")
    for r in ok:
        print(fmt(r))
    if bad:
        print(f"\nPASST NICHT – Name oder Geburtsjahr weichen um mehr als ein Jahr ab, nicht eingetragen ({len(bad)}); prüfen und"
              " ggf. von Hand eintragen: eintragen.py ged <nummer> <@I…@> [<uid>]")
        for r in bad:
            print(fmt(r))
    if conflict:
        print(f"\nANDERE ID – die Person hat schon ein ged, aber der Baum hat an dieser Stelle eine andere Person ({len(conflict)}); nichts geändert:")
        for r in conflict:
            print(fmt(r) + f"  (in den Daten {P[r[0]]['ged']})")
    if have:
        print(f"\nHaben schon das richtige ged: {len(have)}")
    rest = [k for k in P if k not in GLEICH and k not in tree and not P[k].get("ged")]
    if rest:
        print(f"\nNicht im Baum (neu gefundene Vorfahren, beim Abgleich neue Personen): {len(rest)} – "
              + ", ".join(str(k) for k in sorted(rest)[:30]) + (" …" if len(rest) > 30 else ""))
    if not write:
        if ok:
            print("\nTreffer eintragen: dasselbe mit --schreiben.")
        return
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import eintragen
    for k, n, tn, gid, uid, py, by in ok:
        eintragen.setze(k, {"ged": gid, **({"uid": uid} if uid else {})})


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):   # Hilfe statt Absturz
        sys.exit(__doc__.strip())
    for s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    recs = read(sys.argv[1])
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    as_py = "--personen" in sys.argv
    if not args:
        for r in recs.values():
            if r["_type"] == "INDI":
                b = next((e for e in events(r, recs) if e[0] == "BIRT"), None)
                print(f"{r['_id']} | {name(r)} | {('* ' + b[1] + ' ' + b[2]).strip() if b and (b[1] or b[2]) else ''}")
        return
    start = recs.get(args[0]) or find(recs, args[0])
    tree = ancestors(recs, start)
    if "--ged-id" in sys.argv:
        return ged_id(recs, tree, "--schreiben" in sys.argv)
    queue = []
    if as_py:
        print("P = {")
    for k in sorted(tree):
        ind = tree[k]
        ev = events(ind, recs)
        facts = []
        for tag, d, p, extra in ev:
            p = p.split(",")[0].strip()   # nur der Ort – Kreis und Land ergänzt orte.json; das Komma trennt den Partner ab
            if tag == "MARR":
                facts.append(" ".join(x for x in ("⚭", d, p) if x) + (f", {extra}" if extra and p else f" {extra}" if extra else ""))
            elif d or p:   # Todesursache nur in die Liste, nicht ins Datengerüst (Gesundheitsangabe)
                facts.append(" ".join(x for x in (EVENTS[tag], d, p) if x) + (f" ({extra})" if extra and not as_py else ""))
        facts += [first(n, "OCCU") or n.get("val", "") for n in sub(ind, "OCCU")]
        rel = first(ind, "RELI")
        notes = [n.get("val", "") for n in sub(ind, "NOTE")]
        notes = [(recs.get(t.strip(), {}).get("val", "") if re.fullmatch(r"\s*@[^@]+@\s*", t) else t) for t in notes]   # geteilte Notiz @N1@
        notes = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).strip() for t in notes]
        notes = [n for n in notes if n]
        b = next((year(d) for t, d, p, x in ev if t in ("BIRT", "CHR", "BAPM")), None)
        dd = next((year(d) for t, d, p, x in ev if t in ("DEAT", "BURI")), None)
        y = f"{b}–{dd}" if b and dd else (f"* {b}" if b else (f"† {dd}" if dd else ""))
        if as_py:
            note = " ".join(notes)   # !r = gültiges Python auch bei Anführungszeichen und „\“ (personen.py läuft über exec)
            ids = f", ged={ind['_id']!r}" + (f", uid={first(ind, '_UID').strip()!r}" if first(ind, "_UID").strip() else "")
            kon = _konfession(rel)
            print(f' {k}: dict(n={name(ind)!r}, y={y!r}, st="fam", f={facts!r}, r=[]' + ids
                  + (f", kon={kon!r}" if kon else "") + (f', note={note[:300]!r}' if note else "") + "),")
        else:
            print(f"\n{k} | {name(ind)} | {y}" + (f" | {rel}" if rel else ""))
            for f in facts:
                print("   ", f)
            for n in notes:
                print("    Notiz:", n.replace("\n", " ")[:600])
        dated = [(t, d, p) for t, d, p, x in ev if p or d]
        for pref in ("DEAT", "BURI", "MARR", "BIRT", "CHR", "BAPM"):
            hit = [e for e in dated if e[0] == pref and e[2]]
            if hit:
                t, d, p = max(hit, key=lambda e: year(e[1]) or 0)
                queue.append((k, name(ind), {"DEAT": "Tod", "BURI": "Tod", "MARR": "Heirat"}.get(t, "Geburt"), d, p))
                break
    if as_py:
        print("}")
        return
    print("\nSUCHLISTE (jüngstes bekanntes Ereignis mit Ort; Sperrfristen Standesamt nach PStG: Geburt 110, Ehe 80, Tod 30 Jahre):")
    now = datetime.date.today().year
    for k, n, what, d, p in queue:
        y = year(d)
        limit = FRISTEN.get(what, 110)
        if not y:
            where = ""
        elif y < 1876:
            where = "  → nur Kirchenbuch (vor den Standesämtern; Preußen ab Okt. 1874, Reich ab 1876)"
        elif now - y > limit:
            where = "  → Kirchenbuch und Standesamtsregister (frei zugänglich, oft im Stadt-/Kreis-/Landesarchiv)"
        else:
            where = "  → noch beim Standesamt (Sperrfrist; Auskunft nur mit berechtigtem Interesse, z. B. direkte Nachkommen)"
        print(f"  {k:>4} {n}: {what} {d} {p}".rstrip() + where)


def _konfession(rel):
    r = (rel or "").lower()
    if not r:
        return ""
    if re.search(r"kath|rk\b|r\.-k|römisch", r):
        return "rk"
    if re.search(r"reform", r):
        return "ref"
    if re.search(r"luth", r):
        return "luth"
    if re.search(r"ev|prot", r):
        return "ev"
    if re.search(r"jüd|jued|isr|mos", r):
        return "jued"
    return ""


if __name__ == "__main__":
    main()
