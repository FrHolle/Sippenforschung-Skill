#!/usr/bin/env python3
"""Fügt einen Eintrag in die Projektdaten ein oder ersetzt ihn – das Dateiformat bleibt gleich (Einrückung 1,
Umlaute, Zeilenenden LF), sodass in der Versionsgeschichte nur dieser eine Eintrag geändert ist.

Aufruf (aus dem Projektordner):
  eintragen.py <datei> <schlüssel> <eingabe.json> [--zusammenfuehren | --ersetzen]
    datei      eintraege | buecher | transkriptionen | markierungen | orte | dokumente   (= daten/<datei>.json)
    schlüssel  eintraege: „schluessel“ des Eintrags; dokumente: „bild“; sonst: Schlüssel im Wörterbuch
               (Buch-ID, Eintragsschlüssel, Ortsname)
    eingabe    Datei mit genau einem JSON-Objekt (mit dem Write-Werkzeug nach arbeit/ schreiben), „-“ = Standardeingabe
    --zusammenfuehren  ändert / ergänzt nur die angegebenen Felder, die übrigen Felder bleiben
    --ersetzen         ersetzt den Eintrag ganz, auch wenn die neue Eingabe bisherige Felder nicht hat (die gehen verloren)
Ein Eintrag mit gleichem Schlüssel wird ersetzt, sonst ans Ende angefügt. Fehlten im Ersatz Felder, die der Eintrag
hatte, ändert das Werkzeug nichts und nennt sie (dann --zusammenfuehren oder --ersetzen). Keine Python-Skripte und
kein `sed -i` auf die Daten anwenden.

  eintragen.py beleg <person> <eintragsschlüssel> [<schlüssel> …]
    Fügt Schlüssel in die Liste `r` in daten/personen.py ein: person = Kekule-Nummer (P) oder Teil des Namens
    eines Seitenverwandten (NEBEN, muss eindeutig sein). Der Rest der Datei bleibt wörtlich, der Schlüssel muss in
    eintraege.json stehen.

  eintragen.py ged <personennummer> <@I…@> [<uid>]
    Verknüpfung der Person mit dem ursprünglichen Stammbaum (GEDCOM aus MyHeritage, Ancestry …): setzt in
    daten/personen.py das Feld ged (und uid = _UID). Für den ganzen Baum: ged_import.py <baum.ged> "Ausgangsperson" --ged-id --schreiben.
"""
import ast, json, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdin, "reconfigure"):   # Eingabe „-“ (Pipe, Heredoc) ist UTF-8; unter Windows sonst cp1252
    sys.stdin.reconfigure(encoding="utf-8-sig")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTEN = {"eintraege": "schluessel", "dokumente": "bild"}   # Dateien mit Liste: Feld, an dem der Eintrag erkannt wird
WOERTERBUECHER = {"buecher", "transkriptionen", "markierungen", "orte"}
NAMEN = ("P", "NEBEN", "LINIEN", "FRAGEN", "HYPOTHESEN", "GLEICH")
WS = re.compile(r"\s*")


def eintraege_der_datei(text):
    """Einträge der obersten Ebene: [(Schlüssel oder None, Anfang des Werts, Ende des Werts)] – Positionen im Originaltext."""
    dec, i = json.JSONDecoder(), WS.match(text).end()
    oeffnung, i, out = text[i], i + 1, []
    while True:
        i = WS.match(text, i).end()
        if text[i] in "]}":
            return out
        schl = None
        if oeffnung == "{":
            schl, i = dec.raw_decode(text, i)
            i = WS.match(text, WS.match(text, i).end() + 1).end()   # hinter den Doppelpunkt
        _, j = dec.raw_decode(text, i)
        out.append((schl, i, j))
        i = WS.match(text, j).end()
        if text[i] == ",":
            i += 1


def wie(text, s, e, v):
    """Wert als JSON im selben Stil wie text[s:e] (einzeilig oder mit einem Leerzeichen eingerückt)."""
    if "\n" not in text[s:e]:
        return json.dumps(v, ensure_ascii=False)
    einzug = text[text.rfind("\n", 0, s) + 1:s]
    einzug = einzug[:len(einzug) - len(einzug.lstrip())]
    return json.dumps(v, ensure_ascii=False, indent=1).replace("\n", "\n" + einzug)


def byte_position(src):
    """(Zeile, Spalte in UTF-8-Bytes) aus ast → Byteposition in der ganzen Datei."""
    starts, n = [0], 0
    for zeile in src.split(b"\n"):
        n += len(zeile) + 1
        starts.append(n)
    return lambda line, col: starts[line - 1] + col


def lade_personen(src):
    ns = {}
    exec(compile(src, "daten/personen.py", "exec"), ns)
    return ns


def beleg(person, schluessel):
    path = os.path.join(ROOT, "daten", "personen.py")
    src = open(path, "rb").read()
    try:
        baum = ast.parse(src)
        vorher = lade_personen(src)
    except Exception as e:
        sys.exit(f"daten/personen.py lässt sich nicht laden ({e}) – zuerst reparieren (git diff zeigt die letzte Änderung).")
    try:
        vorhanden = {z.get("schluessel") for z in json.load(open(os.path.join(ROOT, "daten", "eintraege.json"), encoding="utf-8-sig"))}
    except (OSError, ValueError) as e:
        sys.exit(f"daten/eintraege.json lässt sich nicht lesen ({e}).")
    fehlt = [k for k in schluessel if k not in vorhanden]
    if fehlt:
        sys.exit(f"Eintrag {', '.join(fehlt)} steht nicht in daten/eintraege.json – zuerst eintragen (eintragen.py eintraege …).")

    def wert(name):   # P = {…} / NEBEN = […] auf oberster Ebene
        for knoten in baum.body:
            if isinstance(knoten, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in knoten.targets):
                return knoten.value
        return None

    if re.fullmatch(r"\d+", person):
        P, k = wert("P"), int(person)
        aufruf = None
        if isinstance(P, ast.Dict):
            aufruf = next((v for kl, v in zip(P.keys, P.values) if isinstance(kl, ast.Constant) and kl.value == k), None)
        if aufruf is None:
            sys.exit(f"Person {k} steht nicht in P (daten/personen.py).")
        beschr, alt = f"Person {k} ({vorher['P'][k].get('n')})", vorher["P"][k]
    else:
        neben = wert("NEBEN")
        kandidaten = []
        for i, v in enumerate(neben.elts if isinstance(neben, ast.List) else []):
            n = next((kw.value.value for kw in getattr(v, "keywords", []) if kw.arg == "n" and isinstance(kw.value, ast.Constant)), "")
            if person.lower() in str(n).lower():
                kandidaten.append((i, v, n))
        if len(kandidaten) != 1:
            sys.exit(f"Seitenverwandter „{person}“ " + ("steht nicht in NEBEN." if not kandidaten else
                     "ist mehrdeutig: " + "; ".join(n for _, _, n in kandidaten) + " – längeren Namensteil angeben."))
        i, aufruf, n = kandidaten[0]
        beschr, alt = f"Seitenverwandter {n}", vorher["NEBEN"][i]
    als_dict = isinstance(aufruf, ast.Call) and getattr(aufruf.func, "id", "") == "dict" and not aufruf.args
    if not (als_dict or isinstance(aufruf, ast.Dict)):
        sys.exit(f"{beschr}: dict(…) oder {{…}} erwartet – bitte von Hand ändern.")

    neu = [k for k in schluessel if k not in (alt.get("r") or [])]
    if not neu:
        print(f"{beschr}: Beleg schon vorhanden, nichts geändert.")
        return
    pos = byte_position(src)
    if als_dict:
        r = next((kw.value for kw in aufruf.keywords if kw.arg == "r"), None)
    else:
        r = next((v for kl, v in zip(aufruf.keys, aufruf.values) if isinstance(kl, ast.Constant) and kl.value == "r"), None)
    # Anführungszeichen wie in der Datei: erste Zeichenkette im Eintrag (im Beispiel und aus dem Import oft Apostrophe)
    erste = next((n for n in ast.walk(aufruf) if isinstance(n, ast.Constant) and isinstance(n.value, str)), None)
    apostroph = erste is not None and src[pos(erste.lineno, erste.col_offset):][:1] == b"'"
    kette = lambda k: (repr(k) if apostroph else json.dumps(k, ensure_ascii=False))
    einfuegen = ", ".join(kette(k) for k in neu).encode("utf-8")
    if r is not None:
        if not isinstance(r, ast.List):
            sys.exit(f"{beschr}: r ist keine Liste [ … ] – bitte von Hand ändern.")
        ende = pos(r.end_lineno, r.end_col_offset) - 1          # Position von „]“
        davor = src[:ende].rstrip()
        trenner = b"" if not r.elts else (b" " if davor.endswith(b",") else b", ")
    else:
        ende = pos(aufruf.end_lineno, aufruf.end_col_offset) - 1   # Position von „)“ oder „}“
        davor = src[:ende].rstrip()
        schl_r = b"r=[" if als_dict else (kette("r") + ": [").encode()
        trenner = (b" " if davor.endswith(b",") else b", ") + schl_r
        einfuegen += b"]"
    if r is not None and not r.elts:   # r=[] → r=["schluessel"]
        neuer = src[:ende] + einfuegen + src[ende:]
    else:   # hinter das letzte Element / Argument; Leerraum und Zeilenende vor „]“ bzw. „)“ bleiben
        neuer = davor + trenner + einfuegen + src[len(davor):]

    # Absicherung: Datei lädt, bei der Person kamen nur diese Schlüssel dazu, sonst hat sich nichts geändert
    try:
        nachher = lade_personen(neuer)
    except Exception as e:
        sys.exit(f"Die Änderung würde daten/personen.py beschädigen ({e}) – nichts geschrieben, bitte von Hand ändern.")
    erwartet = dict(vorher)
    if beschr.startswith("Person"):
        erwartet["P"] = {**vorher["P"], k: {**alt, "r": (alt.get("r") or []) + neu}}
    else:
        erwartet["NEBEN"] = [*vorher["NEBEN"][:i], {**alt, "r": (alt.get("r") or []) + neu}, *vorher["NEBEN"][i + 1:]]
    for name in NAMEN:
        if nachher.get(name) != erwartet.get(name):
            sys.exit(f"Die Änderung würde auch {name} verändern – nichts geschrieben, bitte von Hand ändern.")

    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(neuer)
    os.replace(tmp, path)
    print(f"daten/personen.py: {beschr} – Beleg {', '.join(neu)} hinzugefügt")


def setze(k, felder):
    """Setzt bei Person k in P (daten/personen.py) Textfelder (z. B. ged, uid): vorhandenen Wert ersetzen, fehlendes
    Feld ans Ende von dict(…) anfügen. Der Rest der Datei bleibt wörtlich; Absicherung wie bei beleg()."""
    path = os.path.join(ROOT, "daten", "personen.py")
    src = open(path, "rb").read()
    try:
        vorher = lade_personen(src)
    except Exception as e:
        sys.exit(f"daten/personen.py lässt sich nicht laden ({e}) – zuerst reparieren (git diff zeigt die letzte Änderung).")
    if k not in vorher.get("P", {}):
        sys.exit(f"Person {k} steht nicht in P (daten/personen.py).")
    alt = vorher["P"][k]
    aenderungen = {kl: v for kl, v in felder.items() if alt.get(kl) != v}
    if not aenderungen:
        print(f"daten/personen.py: Person {k} ({alt.get('n')}) – hat schon {', '.join(f'{a}={b}' for a, b in felder.items())}")
        return
    neuer = src
    for kl, v in aenderungen.items():
        baum = ast.parse(neuer)
        P = next((u.value for u in baum.body if isinstance(u, ast.Assign)
                  and any(isinstance(t, ast.Name) and t.id == "P" for t in u.targets)), None)
        aufruf = next((v2 for kk, v2 in zip(P.keys, P.values) if isinstance(kk, ast.Constant) and kk.value == k), None) \
            if isinstance(P, ast.Dict) else None
        als_dict = isinstance(aufruf, ast.Call) and getattr(aufruf.func, "id", "") == "dict" and not aufruf.args
        if not (als_dict or isinstance(aufruf, ast.Dict)):
            sys.exit(f"Person {k}: dict(…) oder {{…}} erwartet – bitte von Hand ändern.")
        pos = byte_position(neuer)
        erste = next((n for n in ast.walk(aufruf) if isinstance(n, ast.Constant) and isinstance(n.value, str)), None)
        apostroph = erste is not None and neuer[pos(erste.lineno, erste.col_offset):][:1] == b"'"
        kette = lambda s: (repr(s) if apostroph else json.dumps(s, ensure_ascii=False)).encode("utf-8")
        if als_dict:
            knoten = next((kw.value for kw in aufruf.keywords if kw.arg == kl), None)
        else:
            knoten = next((v2 for kk, v2 in zip(aufruf.keys, aufruf.values)
                           if isinstance(kk, ast.Constant) and kk.value == kl), None)
        if knoten is not None:   # Wert ersetzen
            a, b = pos(knoten.lineno, knoten.col_offset), pos(knoten.end_lineno, knoten.end_col_offset)
            neuer = neuer[:a] + kette(v) + neuer[b:]
        else:                    # hinter das letzte Argument / Element anfügen
            ende = pos(aufruf.end_lineno, aufruf.end_col_offset) - 1   # „)“ oder „}“
            davor = neuer[:ende].rstrip()
            trenner = b" " if davor.endswith(b",") else b", "
            schl = (kl + "=").encode() if als_dict else kette(kl) + b": "
            neuer = davor + trenner + schl + kette(v) + neuer[len(davor):]
    try:
        nachher = lade_personen(neuer)
    except Exception as e:
        sys.exit(f"Die Änderung würde daten/personen.py beschädigen ({e}) – nichts geschrieben, bitte von Hand ändern.")
    erwartet = dict(vorher)
    erwartet["P"] = {**vorher["P"], k: {**alt, **aenderungen}}
    for name in NAMEN:
        if nachher.get(name) != erwartet.get(name):
            sys.exit(f"Die Änderung würde auch {name} verändern – nichts geschrieben, bitte von Hand ändern.")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(neuer)
    os.replace(tmp, path)
    print(f"daten/personen.py: Person {k} ({alt.get('n')}) – " + ", ".join(f"{a}={b}" for a, b in aenderungen.items()))


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    if sys.argv[1:2] == ["ged"]:
        if len(sys.argv) not in (4, 5) or not re.fullmatch(r"\d+", sys.argv[2]) \
                or not re.fullmatch(r"@[^@\s]+@", sys.argv[3]):
            sys.exit("Aufruf: eintragen.py ged <personennummer> <@I…@> [<uid>]  (ID der Person aus dem ursprünglichen GEDCOM, z. B. @I500001@)")
        return setze(int(sys.argv[2]), {"ged": sys.argv[3], **({"uid": sys.argv[4]} if len(sys.argv) == 5 else {})})
    if sys.argv[1:2] == ["beleg"]:
        if len(sys.argv) < 4:
            sys.exit(__doc__)
        return beleg(sys.argv[2], sys.argv[3:])
    args = [a for a in sys.argv[1:] if a not in ("--zusammenfuehren", "--ersetzen")]
    zusammen, ersetzen = "--zusammenfuehren" in sys.argv, "--ersetzen" in sys.argv
    if zusammen and ersetzen:
        sys.exit("--zusammenfuehren und --ersetzen gehen nicht zusammen – eines wählen.")
    if len(args) != 3 or args[0] not in {*LISTEN, *WOERTERBUECHER}:
        sys.exit(__doc__)
    name, schl, eingabe = args
    path = os.path.join(ROOT, "daten", name + ".json")
    try:
        obj = json.load(sys.stdin if eingabe == "-" else open(eingabe, encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(f"Eingabe {eingabe} ist kein gültiges JSON: {e}")
    if not isinstance(obj, dict):
        sys.exit("Die Eingabe muss genau ein JSON-Objekt sein ({…}).")
    liste = name in LISTEN
    if liste and obj.setdefault(LISTEN[name], schl) != schl:
        sys.exit(f"Schlüssel „{schl}“ passt nicht zu „{LISTEN[name]}“ in der Eingabe („{obj[LISTEN[name]]}“).")
    text = open(path, encoding="utf-8-sig").read() if os.path.exists(path) else ""
    try:
        data = json.loads(text) if text.strip() else ([] if liste else {})
        if not isinstance(data, list if liste else dict):
            raise ValueError("erwartet " + ("Liste [ … ]" if liste else "Wörterbuch { … }"))
    except ValueError as e:
        sys.exit(f"daten/{name}.json lässt sich nicht lesen ({e}) – zuerst reparieren (git diff zeigt die letzte Änderung).")

    poz = eintraege_der_datei(text) if data else []
    if liste:
        idx = next((n for n, x in enumerate(data) if isinstance(x, dict) and x.get(LISTEN[name]) == schl), None)
    else:
        idx = next((n for n, (k, _, _) in enumerate(poz) if k == schl), None)
    alt = None if idx is None else (data[idx] if liste else data[schl])
    neu = {**alt, **obj} if zusammen and isinstance(alt, dict) else obj
    verloren = sorted(set(alt) - set(neu)) if isinstance(alt, dict) and not ersetzen else []
    if verloren:   # stilles Überschreiben würde Felder löschen (z. B. die Ortsliste eines Buchs)
        sys.exit(f"daten/{name}.json: „{schl}“ existiert schon und dem Ersatz fehlen die Felder {', '.join(verloren)} – nichts "
                 "geändert. Nur angegebene Felder ergänzen/ändern: --zusammenfuehren; ganz ersetzen (Felder gehen verloren): --ersetzen.")
    if not poz:   # leere oder neue Datei
        text = json.dumps([neu] if liste else {schl: neu}, ensure_ascii=False, indent=1) + "\n"
    elif idx is not None:   # nur den Text dieses einen Eintrags ersetzen, der Rest bleibt wörtlich
        _, s, e = poz[idx]
        text = text[:s] + wie(text, s, e, neu) + text[e:]
    else:   # hinter den letzten Eintrag im selben Stil anfügen
        _, s, e = poz[-1]
        zeile = text[text.rfind("\n", 0, s) + 1:s]
        einzug = zeile[:len(zeile) - len(zeile.lstrip())]
        text = (text[:e] + ",\n" + einzug + ("" if liste else json.dumps(schl, ensure_ascii=False) + ": ")
                + wie(text, s, e, neu) + text[e:])
    json.loads(text)   # Absicherung: Ergebnis muss gültiges JSON sein

    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)   # ganze Datei auf einmal – bei einem Fehler bleibt nichts halb geschrieben
    print(f"daten/{name}.json: „{schl}“ {'hinzugefügt' if idx is None else 'geändert'}")


if __name__ == "__main__":
    main()
