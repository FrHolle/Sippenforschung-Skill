#!/usr/bin/env python3
"""Laden und Speichern von daten/personen.json (Vorfahren, Linien, Seitenverwandte, Fragen, Hypothesen, Ahnenschwund).

Format (ausführlich in reference/daten.md):
  {
   "personen":   {"1": {"n": "Lena Rieger", "y": "* 1985", "st": "fam", "f": ["* 1985 Esslingen"], "r": [], "kon": "ev"}, …},
   "linien":     {"8": {"name": "Rieger", "text": "Schmiede in Esslingen …"}, …},
   "neben":      [{"k": 16, "n": "Gottlob Rieger (1862–1917)", "t": "Bruder von …", "r": []}],
   "fragen":     [{"frage": "Woher kam …?", "antwort": "Offen: …"}],
   "hypothesen": [{"linie": 8, "titel": "Hypothese: …", "text": "…", "punkte": [{"name": "…", "text": "…"}], "eintraege": []}],
   "gleich":     {"350": 140}
  }
Schlüssel von "personen", "linien" und "gleich" sind Kekule-Nummern als Text (JSON kennt nur Text-Schlüssel).

Die Werkzeuge arbeiten mit lade(): P {int: dict}, LINIEN {int: (name, text)}, NEBEN [dict], FRAGEN [(frage, antwort)],
HYPOTHESEN [dict mit punkte [(name, text)]], GLEICH {int: int}.

Aufruf direkt:  stamm.py   -> prüft, ob daten/personen.json lesbar ist (Code 0) oder nennt Zeile und Spalte des Fehlers
"""
import json, os, sys

DATEI = "personen.json"
TEILE = ("personen", "linien", "neben", "fragen", "hypothesen", "gleich")


class Datenfehler(ValueError):
    """personen.json ist kein gültiges JSON oder hat die falsche Form."""


def pfad(daten):
    return os.path.join(daten, DATEI)


def leer():
    return {"personen": {}, "linien": {}, "neben": [], "fragen": [], "hypothesen": [], "gleich": {}}


def lade_roh(daten):
    """Die JSON-Struktur wie in der Datei (fehlende Teile ergänzt). Wirft Datenfehler mit verständlicher Meldung."""
    p = pfad(daten)
    if not os.path.exists(p):
        alt = os.path.join(daten, "personen.py")
        hinweis = " (gefunden wurde noch das alte personen.py – Format seit Version 0.2.0 ist JSON, reference/daten.md)" \
            if os.path.exists(alt) else ""
        raise Datenfehler(f"daten/{DATEI} fehlt{hinweis}")
    text = open(p, encoding="utf-8-sig").read()
    try:
        roh = json.loads(text) if text.strip() else {}
    except json.JSONDecodeError as e:
        zeile = text.splitlines()[e.lineno - 1] if 0 < e.lineno <= len(text.splitlines()) else ""
        raise Datenfehler(f"daten/{DATEI} ist kein gültiges JSON: {e.msg} in Zeile {e.lineno}, Spalte {e.colno}\n"
                          f"    {zeile.strip()[:160]}\n"
                          "  Häufig: fehlendes oder überzähliges Komma, Anführungszeichen „…“ statt \"…\" um Schlüssel, "
                          "Kommentar mit # (JSON kennt keine Kommentare – Notizen ins Feld \"note\").") from None
    if not isinstance(roh, dict):
        raise Datenfehler(f"daten/{DATEI} muss ein Objekt {{ … }} mit den Teilen {', '.join(TEILE)} sein")
    fremd = [k for k in roh if k not in TEILE and not k.startswith("_")]
    if fremd:
        raise Datenfehler(f"daten/{DATEI}: unbekannte Teile {fremd} – erlaubt sind {', '.join(TEILE)} (und Hinweise mit _)")
    for k, v in leer().items():
        roh.setdefault(k, v)
        if not isinstance(roh[k], type(v)):
            raise Datenfehler(f"daten/{DATEI}: „{k}“ muss {'eine Liste [ … ]' if isinstance(v, list) else 'ein Objekt { … }'} sein")
    return roh


def _nummer(k, wo):
    try:
        return int(k)
    except (TypeError, ValueError):
        raise Datenfehler(f"daten/{DATEI}: Schlüssel „{k}“ in „{wo}“ ist keine Kekule-Nummer") from None


def aus_roh(roh):
    """JSON-Struktur → Form der Werkzeuge (P, LINIEN, NEBEN, FRAGEN, HYPOTHESEN, GLEICH)."""
    P = {}
    for k, p in roh["personen"].items():
        if not isinstance(p, dict):
            raise Datenfehler(f"daten/{DATEI}: Person {k} muss ein Objekt {{ \"n\": …, … }} sein")
        P[_nummer(k, "personen")] = p
    LINIEN = {}
    for k, l in roh["linien"].items():
        if isinstance(l, dict):
            LINIEN[_nummer(k, "linien")] = (l.get("name", ""), l.get("text", ""))
        elif isinstance(l, list) and len(l) == 2:
            LINIEN[_nummer(k, "linien")] = tuple(l)
        else:
            raise Datenfehler(f"daten/{DATEI}: Linie {k} muss {{\"name\": …, \"text\": …}} sein")
    FRAGEN = []
    for f in roh["fragen"]:
        if isinstance(f, dict):
            FRAGEN.append((f.get("frage", ""), f.get("antwort", "")))
        else:
            FRAGEN.append(f)   # andere Form meldet kontrolle.py
    HYP = []
    for h in roh["hypothesen"]:
        if isinstance(h, dict):
            h = dict(h)
            h["punkte"] = [(x.get("name", ""), x.get("text", "")) if isinstance(x, dict) else x for x in h.get("punkte", [])]
        HYP.append(h)
    GLEICH = {_nummer(a, "gleich"): _nummer(b, "gleich") for a, b in roh["gleich"].items()}
    return {"P": P, "LINIEN": LINIEN, "NEBEN": list(roh["neben"]), "FRAGEN": FRAGEN, "HYPOTHESEN": HYP, "GLEICH": GLEICH}


def lade(daten):
    """Daten in der Form der Werkzeuge. Wirft Datenfehler."""
    return aus_roh(lade_roh(daten))


def lade_oder_ende(daten):
    """Wie lade(), bricht aber mit verständlicher Meldung ab."""
    try:
        return lade(daten)
    except Datenfehler as e:
        sys.exit(f"FEHLER: {e}")


def text(roh):
    """Einheitliche Schreibweise: Personen nach Nummer sortiert, Einrückung 1, Umlaute lesbar, LF."""
    roh = dict(roh)
    for teil in ("personen", "linien", "gleich"):
        roh[teil] = dict(sorted(roh.get(teil, {}).items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0))
    geordnet = {k: roh[k] for k in [k for k in roh if k.startswith("_")] + list(TEILE) if k in roh}
    return json.dumps(geordnet, ensure_ascii=False, indent=1) + "\n"


def speichere(daten, roh):
    """Schreibt personen.json ganz (atomar); prüft vorher, dass das Ergebnis wieder lesbar ist."""
    t = text(roh)
    aus_roh(json.loads(t))   # Absicherung
    p = pfad(daten)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(t)
    os.replace(tmp, p)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ns = lade_oder_ende(os.path.join(root, "daten"))
    print(f"daten/{DATEI} ist in Ordnung: {len(ns['P'])} Personen, {len(ns['LINIEN'])} Linien, {len(ns['NEBEN'])} Seitenverwandte.")
