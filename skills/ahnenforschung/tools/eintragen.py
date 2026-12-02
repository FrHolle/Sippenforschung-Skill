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

  eintragen.py person <nummer> <eingabe.json> [--zusammenfuehren | --ersetzen]
    Legt Person <nummer> (Kekule) in daten/personen.json an oder ändert sie; Eingabe = ein Objekt mit den Feldern
    n, y, st, f, r, kon, note (sex, ged, uid). Gleiche Regeln wie oben für fehlende Felder.

  eintragen.py beleg <person> <eintragsschlüssel> [<schlüssel> …]
    Fügt Schlüssel in die Liste `r` in daten/personen.json ein: person = Kekule-Nummer oder Teil des Namens
    eines Seitenverwandten („neben“, muss eindeutig sein). Der Schlüssel muss in eintraege.json stehen.

  eintragen.py ged <personennummer> <@I…@> [<uid>]
    Verknüpfung der Person mit dem ursprünglichen Stammbaum (GEDCOM aus MyHeritage, Ancestry …): setzt in
    daten/personen.json das Feld ged (und uid = _UID). Für den ganzen Baum: ged_import.py <baum.ged> "Ausgangsperson" --ged-id --schreiben.
"""
import json, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdin, "reconfigure"):   # Eingabe „-“ (Pipe, Heredoc) ist UTF-8; unter Windows sonst cp1252
    sys.stdin.reconfigure(encoding="utf-8-sig")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTEN = {"eintraege": "schluessel", "dokumente": "bild"}   # Dateien mit Liste: Feld, an dem der Eintrag erkannt wird
WOERTERBUECHER = {"buecher", "transkriptionen", "markierungen", "orte"}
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


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stamm  # noqa: E402 – daten/personen.json

DATEN = os.path.join(ROOT, "daten")


def lade_roh():
    try:
        return stamm.lade_roh(DATEN)
    except stamm.Datenfehler as e:
        sys.exit(f"{e}\nZuerst reparieren (git diff zeigt die letzte Änderung).")


def beleg(person, schluessel):
    """Hängt Eintragsschlüssel an die Liste r einer Person (Kekule-Nummer) oder eines Seitenverwandten (Namensteil)."""
    roh = lade_roh()
    try:
        vorhanden = {z.get("schluessel") for z in json.load(open(os.path.join(DATEN, "eintraege.json"), encoding="utf-8-sig"))}
    except (OSError, ValueError) as e:
        sys.exit(f"daten/eintraege.json lässt sich nicht lesen ({e}).")
    fehlt = [k for k in schluessel if k not in vorhanden]
    if fehlt:
        sys.exit(f"Eintrag {', '.join(fehlt)} steht nicht in daten/eintraege.json – zuerst eintragen (eintragen.py eintraege …).")
    if re.fullmatch(r"\d+", person):
        ziel = roh["personen"].get(str(int(person)))
        if not isinstance(ziel, dict):
            sys.exit(f"Person {person} steht nicht in daten/personen.json („personen“).")
        beschr = f"Person {int(person)} ({ziel.get('n')})"
    else:
        kandidaten = [x for x in roh["neben"] if isinstance(x, dict) and person.lower() in str(x.get("n", "")).lower()]
        if len(kandidaten) != 1:
            sys.exit(f"Seitenverwandter „{person}“ " + ("steht nicht in „neben“." if not kandidaten else
                     "ist mehrdeutig: " + "; ".join(str(x.get("n")) for x in kandidaten) + " – längeren Namensteil angeben."))
        ziel = kandidaten[0]
        beschr = f"Seitenverwandter {ziel.get('n')}"
    r = ziel.setdefault("r", [])
    if not isinstance(r, list):
        sys.exit(f"{beschr}: „r“ ist keine Liste [ … ] – bitte von Hand ändern.")
    neu = [k for k in dict.fromkeys(schluessel) if k not in r]
    if not neu:
        print(f"{beschr}: Beleg schon vorhanden, nichts geändert.")
        return
    r.extend(neu)
    stamm.speichere(DATEN, roh)
    print(f"daten/personen.json: {beschr} – Beleg {', '.join(neu)} hinzugefügt")


def setze(k, felder):
    """Setzt bei Person k Felder (z. B. ged, uid)."""
    roh = lade_roh()
    alt = roh["personen"].get(str(k))
    if not isinstance(alt, dict):
        sys.exit(f"Person {k} steht nicht in daten/personen.json („personen“).")
    aenderungen = {kl: v for kl, v in felder.items() if alt.get(kl) != v}
    if not aenderungen:
        print(f"daten/personen.json: Person {k} ({alt.get('n')}) – hat schon {', '.join(f'{a}={b}' for a, b in felder.items())}")
        return
    alt.update(aenderungen)
    stamm.speichere(DATEN, roh)
    print(f"daten/personen.json: Person {k} ({alt.get('n')}) – " + ", ".join(f"{a}={b}" for a, b in aenderungen.items()))


def person(k, obj, zusammen, ersetzen):
    """Person k anlegen oder ändern (Felder n, y, st, f, r, kon, note, sex, ged, uid)."""
    roh = lade_roh()
    unbekannt = sorted(set(obj) - PERSONENFELDER)
    if unbekannt:
        sys.exit(f"Unbekannte Felder {unbekannt} – erlaubt sind {', '.join(sorted(PERSONENFELDER))} (reference/daten.md).")
    alt = roh["personen"].get(str(k))
    neu = {**alt, **obj} if zusammen and isinstance(alt, dict) else obj
    verloren = sorted(set(alt) - set(neu)) if isinstance(alt, dict) and not ersetzen else []
    if verloren:
        sys.exit(f"Person {k} existiert schon und dem Ersatz fehlen die Felder {', '.join(verloren)} – nichts geändert. "
                 "Nur angegebene Felder ändern: --zusammenfuehren; ganz ersetzen: --ersetzen.")
    if not neu.get("n"):
        sys.exit("Feld „n“ (Name) fehlt.")
    roh["personen"][str(k)] = neu
    stamm.speichere(DATEN, roh)
    print(f"daten/personen.json: Person {k} ({neu.get('n')}) {'hinzugefügt' if alt is None else 'geändert'}")


PERSONENFELDER = {"n", "y", "st", "f", "r", "kon", "note", "sex", "ged", "uid"}


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    if sys.argv[1:2] == ["ged"]:
        if len(sys.argv) not in (4, 5) or not re.fullmatch(r"\d+", sys.argv[2]) \
                or not re.fullmatch(r"@[^@\s]+@", sys.argv[3]):
            sys.exit("Aufruf: eintragen.py ged <personennummer> <@I…@> [<uid>]  (ID der Person aus dem ursprünglichen GEDCOM, z. B. @I500001@)")
        return setze(int(sys.argv[2]), {"ged": sys.argv[3], **({"uid": sys.argv[4]} if len(sys.argv) == 5 else {})})
    if sys.argv[1:2] == ["person"]:
        rest = [a for a in sys.argv[2:] if a not in ("--zusammenfuehren", "--ersetzen")]
        if len(rest) != 2 or not re.fullmatch(r"\d+", rest[0]):
            sys.exit("Aufruf: eintragen.py person <nummer> <eingabe.json> [--zusammenfuehren | --ersetzen]")
        try:
            obj = json.load(sys.stdin if rest[1] == "-" else open(rest[1], encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(f"Eingabe {rest[1]} ist kein gültiges JSON: {e}")
        if not isinstance(obj, dict):
            sys.exit("Die Eingabe muss genau ein JSON-Objekt sein ({…}).")
        return person(int(rest[0]), obj, "--zusammenfuehren" in sys.argv, "--ersetzen" in sys.argv)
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
