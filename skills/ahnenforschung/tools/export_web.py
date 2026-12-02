#!/usr/bin/env python3
"""Export der Forschungsdaten (daten/*) in die Familien-Website im Ordner web/.

Liest daten/personen.py, daten/eintraege.json, daten/buecher.json, daten/transkriptionen.json,
daten/markierungen.json, daten/orte.json, daten/web.json, daten/dokumente.json und die Markdown-Notizen.
Schreibt web/src/data/site.json, web/src/generated/* und web/public/{img,quellen}.

Aufruf aus web/ mit `npm run daten` (oder direkt `python3 -I tools/export_web.py`, unter Windows `python -I -X utf8 …`).
Die Website ist rein lokal: kein Login, kein Server, kein Deployment.
"""
import json, os, re, shutil, subprocess, sys, unicodedata
if sys.argv[1:2] in (["-h"], ["--help"]):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
DATEN = os.path.join(ROOT, "daten")
WEB = os.path.join(ROOT, "web")
AUSSCHNITTE = os.path.join(ROOT, "ausschnitte")   # Ausschnitte der Einträge und Dokumente (ca. 1800 px) – auf der Website
QUELLEN = os.path.join(ROOT, "quellen")           # dieselben Ausschnitte in voller Auflösung (Klick zum Vergrößern)

LINE_COLORS = {8: "#EFB45F", 9: "#F09A78", 10: "#E58AA6", 11: "#B99AE0",
               12: "#86B8E8", 13: "#6FCBB9", 14: "#9CD17A", 15: "#D3D46A"}
STATUS = {"doc": "im Kirchenbuch belegt", "prob": "wahrscheinlich", "fam": "Angabe der Familie",
          "mh": "nur aus fremdem Stammbaum", "unk": "unbekannt"}
KINDS = {"G": "Taufe / Geburt", "H": "Trauung / Heirat", "T": "Tod / Begräbnis", "K": "Konfirmation / Firmung",
         "R": "Register", "Z": "Liste / Zählung", "A": "andere Quelle"}
KONFESSION = {"ev": "evangelisch", "luth": "evangelisch-lutherisch", "ref": "evangelisch-reformiert",
              "rk": "römisch-katholisch", "kath": "römisch-katholisch", "jued": "jüdisch", "menn": "mennonitisch",
              "altluth": "altlutherisch", "uniert": "evangelisch-uniert"}
PLATZHALTER = ("Vater unbekannt", "Mutter unbekannt", "Vater nicht genannt", "Mutter nicht genannt")


def jload(name, default):
    path = os.path.join(DATEN, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_people():
    ns = {}
    exec(open(os.path.join(DATEN, "personen.py"), encoding="utf-8-sig").read(), ns)
    for name, default in (("P", {}), ("NEBEN", []), ("LINIEN", {}), ("FRAGEN", []), ("HYPOTHESEN", []), ("GLEICH", {})):
        ns.setdefault(name, default)
    return ns


def record_rows():
    buecher = jload("buecher.json", {})
    rows = []
    for z in jload("eintraege.json", []):
        b = buecher.get(z.get("buch", ""), {})
        key = z["schluessel"]
        rows.append(dict(
            key=key, kind=z.get("art", "A"), date=z.get("datum", ""), title=z.get("titel", key),
            summary=z.get("zusammenfassung", ""), scan=z.get("bild", ""),
            archive=b.get("archiv", ""), volume=b.get("bezeichnung", ""), vdesc=b.get("beschreibung", ""),
            confession=KONFESSION.get(b.get("konfession", ""), b.get("konfession", "")),
            portal=b.get("portal", "Archiv"), url=z.get("link") or b.get("url", ""),
            img=os.path.exists(os.path.join(AUSSCHNITTE, key + ".jpg")),
            full=os.path.exists(os.path.join(QUELLEN, key + ".jpg")),
        ))
    return rows


def strip_comments(md):
    """Kommentare <!-- … --> im Markdown sind für Claude, nicht für die Website."""
    return re.sub(r"<!--.*?-->\n?", "", md, flags=re.S)


def slugify(text):
    t = text.replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue") \
            .replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def years(y):
    """Kurzform der Lebensjahre für Übersichten („um 1720–1785“ → „≈1720–1785“)."""
    y = (y or "").strip()
    ys = re.findall(r"\d{4}", y)
    if not ys:
        return ""
    approx = "≈" if re.match(r"^(um|ca\.?|≈)", y) else ""
    head, dash, tail = y.partition("–")
    if y.startswith(("?", "†")) or (dash and not re.search(r"\d", head)) or re.match(r"nach\b", y):
        # Geburt unbekannt: nur Tod zeigen („? – vor 1743“ → „† vor 1743“, „– nach 1921“ → „lebte 1921“)
        if re.search(r"\bnach\b", tail or y):
            return "lebte " + ys[-1]
        return "† " + ("vor " if re.search(r"\bvor\b", y) else "") + ys[-1]
    if y.startswith("*"):
        return "* " + ys[0]
    if len(ys) == 1:
        return approx + ys[0]
    second = "?" if re.search(r"\bvor\b", tail) else ("nach " if re.search(r"\bnach\b", tail) else "") + \
        ("≈" if re.search(r"(um|ca\.?|≈)", tail) else "") + ys[-1]
    return f"{approx}{ys[0]}–{second}"


def gen(k):
    return k.bit_length() - 1


def relation(k):
    g, male = gen(k), (k % 2 == 0)
    if g == 0:
        return "Ausgangsperson des Stammbaums"
    if g == 1:
        return "Vater" if male else "Mutter"
    base = "großvater" if male else "großmutter"
    if g == 2:
        return base.capitalize()
    if g <= 5:
        return "Ur" + "ur" * (g - 3) + base
    return f"{'Vorfahr' if male else 'Vorfahrin'} in der {g}. Generation ({g - 2}× Urgroß{base[4:]})"


def placeholder(p):
    return p["n"].startswith(PLATZHALTER) or p["n"] in ("", "?")


def magick_bin():   # ImageMagick 7 (magick), sonst 6 (convert) – aber nicht unter Windows, dort ist convert.exe ein anderes Programm
    return shutil.which("magick") or (os.name != "nt" and shutil.which("convert")) or None


def size(path):
    w, h = subprocess.run([magick_bin(), path + "[0]", "-format", "%w %h", "info:"],
                          capture_output=True, text=True, check=True).stdout.split()
    return int(w), int(h)


def draw_boxes(src, dst, boxes, small):
    """Kopie des Ausschnitts in voller Auflösung mit eingezeichneten Rahmen (wenn das Seitenverhältnis zum
    Web-Ausschnitt passt, auf dem die Rahmen gemessen wurden). False → ohne Rahmen kopieren."""
    if not os.path.exists(small) or not magick_bin():
        return False
    (W, H), (w, h) = size(src), size(small)
    if abs(W / H - w / h) > 0.015 * (w / h):
        return False
    sw = max(4, round(W / 450))
    cmd = [magick_bin(), src, "-fill", "none", "-stroke", "#d7302a", "-strokewidth", str(sw)]
    for x0, y0, x1, y1 in boxes:
        cmd += ["-draw", f"rectangle {x0 * W:.0f},{y0 * H:.0f},{x1 * W:.0f},{y1 * H:.0f}"]
    subprocess.run(cmd + ["-quality", "90", dst], check=True)
    return True


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    ns = load_people()
    P, LINIEN, NEBEN, FRAGEN = ns["P"], ns["LINIEN"], ns["NEBEN"], ns["FRAGEN"]
    if 1 not in P:
        sys.exit("In daten/personen.py fehlt die Ausgangsperson (Nummer 1).")
    GLEICH = ns["GLEICH"]                   # Alias-Kekule → Haupt-Kekule (Ahnenschwund: Vorfahr mehrfach im Stammbaum)
    cfg = jload("web.json", {})
    docs_cfg = jload("dokumente.json", [])
    recs = {r["key"]: r for r in record_rows()}

    slugs, used = {}, set()
    for k in sorted(P):
        p = P[k]
        if placeholder(p) or k in GLEICH:
            continue
        yv = (p.get("y") or "").strip()
        ys = [] if yv.startswith(("?", "†")) else re.findall(r"\d{4}", yv)   # Todesjahr nicht in die Adresse
        s = slugify(p["n"] + (" " + ys[0] if ys else ""))
        if s in used or not s:
            s = f"{s}-{k}"
        used.add(s)
        slugs[k] = s
    for a, c in list(GLEICH.items()):
        if c not in slugs:   # Hauptperson ist Platzhalter oder fehlt – Alias hat kein Ziel
            print(f"ACHTUNG: GLEICH {a} -> {c} – Person {c} ist Platzhalter oder fehlt, Alias ausgelassen (daten/personen.py korrigieren)")
            del GLEICH[a]
            continue
        slugs[a] = slugs[c]
    aliases_of = {}
    for a, c in GLEICH.items():
        aliases_of.setdefault(c, []).append(a)

    def line_of(k):
        g = gen(k)
        return k >> (g - 3) if g >= 3 else None

    people = {}
    for k, p in sorted(P.items()):
        if k not in slugs or k in GLEICH:
            continue
        path, c = [], k
        while c >= 1:
            path.append(slugs.get(c))
            c //= 2
        people[slugs[k]] = dict(
            k=k, slug=slugs[k], name=p["n"], y=p.get("y", ""), years=years(p.get("y")), st=p.get("st", "unk"),
            status=STATUS.get(p.get("st"), ""), gen=gen(k), sex="M" if k == 1 and p.get("sex", "M") == "M" or k > 1 and k % 2 == 0 else "F",
            confession="" if (p.get("note") or "").strip().lower().startswith(("lebend", "lebt"))   # Konfession Lebender: besondere Kategorie (DSGVO)
            else KONFESSION.get(p.get("kon", ""), p.get("kon", "")),
            rel=relation(k), line=line_of(k), facts=p.get("f", []), note=p.get("note", ""), records=[r for r in p.get("r", []) if r in recs],
            father=slugs.get(2 * k), mother=slugs.get(2 * k + 1),
            fatherUnknown=(2 * k in P and placeholder(P[2 * k])), motherUnknown=(2 * k + 1 in P and placeholder(P[2 * k + 1])),
            child=slugs.get(k // 2) if k > 1 else None, spouse=slugs.get(k ^ 1) if k > 1 else None,
            family=None, ownFamily=None, path=path,
            side=[dict(name=s["n"], text=s.get("t", ""), records=[r for r in s.get("r", []) if r in recs]) for s in NEBEN if s["k"] == k],
            docs=[dict(img=d["bild"], caption=d.get("beschreibung", "")) for d in docs_cfg if k in d.get("personen", [])],
            children=[slugs[c] for c in [k // 2] + [a // 2 for a in aliases_of.get(k, [])] if k > 1 and c in slugs],
            also=[dict(k=a, rel=relation(a), line=line_of(a), child=slugs.get(a // 2)) for a in aliases_of.get(k, [])],
        )
        if aliases_of.get(k):
            for a in aliases_of[k]:
                people[slugs[k]]["records"] = list(dict.fromkeys(people[slugs[k]]["records"] + [r for r in P.get(a, {}).get("r", []) if r in recs]))
            people[slugs[k]]["facts"] = [f for f in people[slugs[k]]["facts"] if not f.startswith("DIESELBE PERSON")]

    families = {}
    for k in sorted(P):
        f, m = 2 * k, 2 * k + 1
        if k not in slugs or k in GLEICH or (f not in slugs and m not in slugs):
            continue
        fs, ms = slugs.get(f), slugs.get(m)
        fid = "-und-".join(x for x in (fs, ms) if x) if fs and ms else (fs or ms) + "-familie"
        surname = ((P[m]["n"].split() or [""])[-1] if m in P else "").strip("()?")   # auch Platzhalter-Mutter ohne Namen
        mfacts = [x for x in P.get(f, {}).get("f", []) + P.get(m, {}).get("f", []) if x.startswith(("⚭", "×"))]
        marriage = [x for x in mfacts if surname and surname[:5] in x] or mfacts
        frec = P.get(f, {}).get("r", []) + P.get(m, {}).get("r", [])
        child_rec = [r for r in P[k].get("r", []) if r in recs and recs[r]["kind"] == "G"]
        rlist = [r for r in dict.fromkeys(frec) if r in recs and recs[r]["kind"] == "H"] + child_rec
        if fid in families:   # dasselbe Paar zweimal (Ahnenschwund) – eine Familie, mehrere Kinder
            fam = families[fid]
            fam["children"].append(slugs[k])
            fam["records"] = list(dict.fromkeys(fam["records"] + rlist))
            fam["side"] += people[slugs[k]]["side"]
        else:
            families[fid] = dict(id=fid, father=fs, mother=ms, fatherUnknown=f in P and placeholder(P[f]),
                                 child=slugs[k], children=[slugs[k]], marriage=marriage, records=rlist,
                                 line=line_of(f) if f in P else line_of(m), gen=gen(f), side=list(people[slugs[k]]["side"]))
        people[slugs[k]]["family"] = fid
        for x in (fs, ms):
            if x:
                people[x]["ownFamily"] = fid

    refs = {}
    for s, p in people.items():
        for r in p["records"] + [r for e in p["side"] for r in e["records"]]:
            refs.setdefault(r, []).append(s)
    hl = jload("markierungen.json", {})
    trans = jload("transkriptionen.json", {})
    records = []
    for key, r in recs.items():
        r = dict(r)
        r["boxes"] = hl.get(key, {}).get("rahmen", [])
        tr = trans.get(key, {})
        r["orig"], r["tr"] = tr.get("original", ""), tr.get("de", "")
        r["kindName"] = KINDS.get(r["kind"], r["kind"])
        r["people"] = list(dict.fromkeys(refs.get(key, [])))
        records.append(r)

    lines = {}
    for k, (name, desc) in sorted(LINIEN.items()):
        if k not in LINE_COLORS:
            continue
        members = [(p["k"], p) for p in people.values() if p["line"] == k]
        members += [(a["k"], p) for p in people.values() for a in p["also"] if a["line"] == k]
        members.sort(key=lambda x: x[0])
        ls = slugify(name)
        if ls in lines:   # zwei Linien gleichen Namens (z. B. Müller von beiden Seiten) – sonst verschwände eine still
            print(f"ACHTUNG: Linien {lines[ls]['k']} und {k} heißen beide „{name}“ – in LINIEN (daten/personen.py) unterscheiden")
            ls = f"{ls}-{k}"
        lines[ls] = dict(k=k, slug=ls, name=name, desc=desc, color=LINE_COLORS[k],
                         root=slugs.get(k), people=[p["slug"] for _, p in members],
                         gens={p["slug"]: gen(kk) for kk, p in members})
    lines = {s: l for s, l in lines.items() if l["root"]}
    for p in people.values():
        p["lineSlug"] = next((l["slug"] for l in lines.values() if l["k"] == p["line"]), None)

    places = []
    for name, e in jload("orte.json", {}).items():
        if "lat" not in e:
            continue
        rx = re.compile(e.get("muster") or re.escape(name))
        hits = [p for p in people.values() if rx.search(" ".join(p["facts"]))]
        byline = {}
        for p in sorted(hits, key=lambda p: p["k"]):
            byline.setdefault(p["line"] or 0, []).append(p["slug"])
        if e.get("hypothese"):
            byline = {e.get("linie", 0): []}
        if not byline:
            continue
        yrs = [int(y) for p in hits for y in re.findall(r"\b1[4-9]\d\d\b", p["y"] or "")]
        places.append(dict(name=name, lat=e["lat"], lon=e["lon"], lines=[dict(k=k, people=v) for k, v in sorted(byline.items())],
                           years=[min(yrs), max(yrs)] if yrs else None, hypothesis=bool(e.get("hypothese"))))

    known = [p for p in people.values() if p["k"] > 1]
    stats = dict(ancestors=len(known), documented=sum(p["st"] == "doc" for p in known), records=len(records),
                 generations=max(p["gen"] for p in people.values()) + 1)
    hypotheses = [dict(line=h.get("linie"), title=h.get("titel", "Hypothese"), text=h.get("text", ""),
                       items=[dict(name=x[0], text=x[1]) for x in h.get("punkte", [])
                              if isinstance(x, (tuple, list)) and len(x) == 2],
                       records=[r for r in h.get("eintraege", []) if r in recs])
                  for h in ns["HYPOTHESEN"] if isinstance(h, dict)]   # andere Form meldet kontrolle.py

    has_story = os.path.exists(os.path.join(DATEN, "geschichte.md"))
    public_cfg = dict(cfg)
    public_cfg["hatGeschichte"] = has_story
    site = dict(config=public_cfg, places=places, root=slugs[1], aliases={a: slugs[a] for a in GLEICH}, people=people,
                families=families, records=records, lines=lines,
                issues=[dict(title=i, text="") if isinstance(i, str) else dict(title=i[0], text=i[1]) for i in FRAGEN
                        if isinstance(i, str) or (isinstance(i, (tuple, list)) and len(i) == 2)],   # andere Form meldet kontrolle.py
                stats=stats, hypotheses=hypotheses,
                docs=[dict(img=d["bild"], caption=d.get("beschreibung", ""), people=[slugs[k] for k in d.get("personen", []) if k in slugs])
                      for d in docs_cfg if os.path.exists(os.path.join(AUSSCHNITTE, d["bild"] + ".jpg"))])

    write(os.path.join(WEB, "src", "data", "site.json"), json.dumps(site, ensure_ascii=False, indent=1))
    gen_dir = os.path.join(WEB, "src", "generated")
    for src, dst in (("archivanfragen.md", "anfragen.md"), ("rechercheprotokoll.md", "protokoll.md"), ("wissenswertes.md", "wissenswertes.md")):
        path = os.path.join(DATEN, src)
        text = open(path, encoding="utf-8-sig").read() if os.path.exists(path) else ""
        write(os.path.join(gen_dir, dst), strip_comments(re.sub(r"^# .*\n", "", text, count=1)))
    story = os.path.join(DATEN, "geschichte.md")
    write(os.path.join(gen_dir, "geschichte.md"), strip_comments(open(story, encoding="utf-8-sig").read()) if has_story else "---\ntitle: Geschichte\nlead: ''\n---\n")

    hrefs = os.path.join(gen_dir, "fan_hrefs.json")
    with open(hrefs, "w", encoding="utf-8", newline="\n") as f:
        json.dump({k: f"/person/{s}/" for k, s in slugs.items()}, f)
    subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "ahnenfaecher.py"),
                    os.path.join(gen_dir, "fan.svg"), "--web", hrefs], check=True, capture_output=True)

    copied = 0
    mk = os.path.join(DATEN, "markierungen.json")
    hl_mtime = os.path.getmtime(mk) if os.path.exists(mk) else 0
    for sub, src_dir in (("img", AUSSCHNITTE), ("quellen", QUELLEN)):
        dst_dir = os.path.join(WEB, "public", sub)
        os.makedirs(dst_dir, exist_ok=True)
        foto = (cfg.get("startseite") or {}).get("foto")
        for key in list(recs) + [d["bild"] for d in docs_cfg] + ([foto] if foto else []):
            src = os.path.join(src_dir, key + ".jpg")
            dst = os.path.join(dst_dir, key + ".jpg")
            if not os.path.exists(src):
                continue
            boxes = hl.get(key, {}).get("rahmen", [])
            stale = not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst) \
                or (sub == "quellen" and boxes and hl_mtime > os.path.getmtime(dst))
            if not stale:
                continue
            if sub == "quellen" and boxes and draw_boxes(src, dst, boxes, os.path.join(AUSSCHNITTE, key + ".jpg")):
                copied += 1
                continue
            shutil.copy2(src, dst)
            copied += 1
    print(f"{len(people)} Personen, {len(families)} Familien, {len(records)} Einträge, {len(lines)} Linien, {len(places)} Orte; "
          f"{copied} Bilder kopiert")

    # Links in Texten, die ins Leere führen (die Adresse einer Person ändert sich z. B., wenn ein Geburtsjahr dazukommt)
    targets = dict(person=people, quelle=recs, linie=lines, familie=families)
    texts = {f: open(os.path.join(gen_dir, f), encoding="utf-8").read() for f in ("geschichte.md", "wissenswertes.md")}
    texts["web.json"] = json.dumps(cfg, ensure_ascii=False)
    texts["personen.py (Hypothesen)"] = json.dumps(hypotheses, ensure_ascii=False)
    broken = [(f, m.group(0)) for f, t in texts.items()
              for m in re.finditer(r"/(person|quelle|linie|familie)/([^/\s)\"'#?<>\]]+)", t) if m.group(2) not in targets[m.group(1)]]
    for f, link in dict.fromkeys(broken):
        print(f"ACHTUNG: toter Link {link}/ in {f} – bitte korrigieren (Seitenadressen stehen in web/src/data/site.json)")


if __name__ == "__main__":
    main()
