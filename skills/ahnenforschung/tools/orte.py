#!/usr/bin/env python3
"""Orte der Vorfahren für die Karte auf der Website (daten/orte.json).

Aufruf:
  orte.py neu "Name" ["regulärer Ausdruck"] ["Suchanfrage"]
      fügt einen Ort hinzu; der Ausdruck wird in den Fakten der Personen gesucht (Standard = der Name selbst,
      bei Namen ab 6 Buchstaben die ersten 6, damit auch „Esslingen/Eßlingen“ oder Flexionsformen passen),
      Suchanfrage für OpenStreetMap (Standard = "Name, Deutschland"; findet sie nichts, versucht das Werkzeug
      Nachbarländer und ehemalige Ostgebiete: at, ch, pl, cz, fr, nl, dk, lu, be, ru, lt);
      bei mehrdeutigen Namen (Neustadt, Hausen, Kirchberg) Landkreis oder Nachbarort angeben:
      "Kirchberg, Landkreis Zwickau" – und in der Ausgabe immer den Landkreis prüfen.
      Historische Namen in den Ostgebieten (Breslau, Königsberg) findet OpenStreetMap meist; sonst den heutigen
      Namen als Suchanfrage („Wrocław“) und den alten als Ortsnamen eintragen.
  orte.py neu "Name" --koordinaten 48.7412,9.3104
      kleiner Weiler, den OpenStreetMap nicht findet: Koordinaten selbst angeben (z. B. von openstreetmap.org)
  orte.py
      sucht Koordinaten für Orte, die noch keine haben (OpenStreetMap Nominatim, höchstens 1 Anfrage pro Sekunde
      über die Bremse tools/bremse.py) und gibt die Liste aus. Passt ein Punkt nicht, lat/lon in daten/orte.json
      von Hand korrigieren.

Sucht nur Siedlungen (featuretype=settlement); findet es keine, nimmt es irgendein Ergebnis und schreibt unter die
Liste „ACHTUNG: kein Ort“ (Gaststätte, Straße, Insel, Schutzgebiet). Unter der Liste warnt es auch bei einem neuen Punkt,
der weiter als WEIT_KM von allen anderen Orten entfernt ist – vermutlich ein anderer Ort gleichen Namens.
Auswanderer (Chicago, Wien) bekommen die Warnung auch, einmalig beim Hinzufügen; Adresse prüfen genügt.

Ein Eintrag kann "hypothese": true und "linie": <Kekule 8–15> haben – dann erscheint er auf der Karte als Hypothese ohne Personen.
"""
import json, math, os, re, sys, time, urllib.error, urllib.parse, urllib.request
if sys.argv[1:2] in (["-h"], ["--help"]):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bremse  # noqa: E402 – gemeinsames Anfrage-Limit pro Website (tools/bremse.py)
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "daten", "orte.json")
LAND = "Deutschland"
NACHBARN = "at,ch,pl,cz,fr,nl,dk,lu,be,ru,lt"
WEIT_KM = 80   # neuer Punkt weiter als das von allen anderen Orten des Projekts = wohl ein anderer Ort gleichen Namens


class NichtErreichbar(Exception):
    """Der Geocoder ist nicht nutzbar (Serverfehler, Netz), auch nicht beim zweiten Versuch."""


def nominatim(par):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(par)
    req = urllib.request.Request(url, headers={"User-Agent": "ahnenforschung-skill/1.0 (family genealogy map, occasional geocoding)"})
    for versuch in (1, 2):   # vorübergehender Server- (5xx) oder Netzfehler: einmal warten und erneut versuchen
        try:
            with bremse.oeffne(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 or versuch == 2:   # 429 = zu viele Anfragen – nicht erneut versuchen
                raise NichtErreichbar(f"HTTP {e.code}") from None
        except (urllib.error.URLError, OSError, ValueError) as e:
            if versuch == 2:
                raise NichtErreichbar(type(e).__name__) from None
        time.sleep(10)


SIEDLUNG = {"city", "town", "village", "hamlet", "suburb", "quarter", "neighbourhood", "isolated_dwelling", "farm",
            "municipality", "borough"}   # Typen der Klasse place; aus boundary nur administrative (Gemeinden)
# place=locality fehlt absichtlich: in OSM ein benannter unbewohnter Ort (Flur), keine Siedlung


def ist_siedlung(r):
    if r.get("class") == "place":
        return r.get("type") in SIEDLUNG
    if (r.get("class"), r.get("type")) != ("boundary", "administrative"):
        return False
    if r.get("addresstype"):   # Gemeinde hat „municipality“, „village“…; Land „state“, Kreis „county“
        return r["addresstype"] in SIEDLUNG | {"city_district"}
    return int(r.get("place_rank") or 0) >= 16


def auswahl(res):
    """Erste Siedlung als (Ergebnis, True); ohne Siedlung das erste Ergebnis mit False."""
    orte = [r for r in res if ist_siedlung(r)]
    return (orte[0], True) if orte else (res[0], False) if res else None


def geocode(q, laender=None):
    """(lat, lon, Adresse aus OSM, ist_ort); zuerst nur Siedlungen (featuretype=settlement), sonst irgendetwas."""
    fund = None
    for siedl in ({"featuretype": "settlement"}, {}):
        par = {"q": q, "format": "json", "limit": 5} | siedl | ({"countrycodes": laender} if laender else {})
        v = auswahl(nominatim(par))
        if v and v[1]:
            fund = v
            break
        fund = fund or v
    return (round(float(fund[0]["lat"]), 4), round(float(fund[0]["lon"]), 4), fund[0]["display_name"], fund[1]) if fund else None


def entfernung_km(a, b):
    """Luftlinie zwischen zwei Punkten (lat, lon) in km (Haversine)."""
    (f1, l1), (f2, l2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    h = math.sin((f2 - f1) / 2) ** 2 + math.cos(f1) * math.cos(f2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def punkt(e):
    """(lat, lon) als Zahlen oder None, wenn Koordinaten fehlen, unlesbar oder außerhalb des Bereichs sind."""
    try:
        lat, lon = float(e["lat"]), float(e["lon"])
    except (KeyError, TypeError, ValueError):
        return None
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else None


def naechster(name, orte):
    """(km, Name) des nächsten anderen Orts mit brauchbaren Koordinaten, oder None."""
    a = punkt(orte[name])
    d = [(entfernung_km(a, b), n) for n, o in orte.items() if n != name and (b := punkt(o))] if a else []
    return min(d) if d else None


def standard_muster(name):
    if len(name.split()) > 1:
        return re.escape(name)
    return re.escape(name[:6]) if len(name) >= 6 else r"\b" + re.escape(name) + r"\b"


def main():
    orte = json.load(open(OUT, encoding="utf-8-sig")) if os.path.exists(OUT) else {}
    argv = sys.argv
    koord = None
    if "--koordinaten" in argv:
        i = argv.index("--koordinaten")
        m = re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*", argv[i + 1] if i + 1 < len(argv) else "")
        if not m or not (-90 <= float(m.group(1)) <= 90 and -180 <= float(m.group(2)) <= 180):
            sys.exit("--koordinaten braucht Breite und Länge in Dezimalgrad, z. B. --koordinaten 48.7412,9.3104")
        koord = (round(float(m.group(1)), 4), round(float(m.group(2)), 4))
        sys.argv = argv = argv[:i] + argv[i + 2:]
    if koord and argv[1:2] != ["neu"]:
        sys.exit('--koordinaten nur mit „neu“: orte.py neu "Name" --koordinaten 48.7412,9.3104')
    standard = lambda n: f"{n}, {LAND}"
    if len(sys.argv) > 2 and sys.argv[1] == "neu":
        name = sys.argv[2]
        alt = orte.get(name, {})
        suche = sys.argv[4] if len(sys.argv) > 4 else alt.get("suche", standard(name))
        orte[name] = dict(alt, muster=sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else alt.get("muster", standard_muster(name)),
                          suche=suche)
        if "lat" in alt and suche != alt.get("suche", standard(name)):   # andere Suche = Korrektur → neu suchen
            for k in ("lat", "lon", "osm"):
                orte[name].pop(k, None)
            print(f"neu berechnet: {name} (neue Suche „{suche}“)")
        if koord:
            orte[name].update(lat=koord[0], lon=koord[1], osm="Koordinaten von Hand eingegeben")
    achtung, neue = [], []   # Warnungen kommen erst unter die Liste, damit sie darin nicht untergehen

    def speichern():
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            json.dump(orte, f, ensure_ascii=False, indent=1)

    for name, e in orte.items():
        if "lat" not in e:
            try:
                g = geocode(e.get("suche") or standard(name))
                if not g and e.get("suche", standard(name)) == standard(name):   # Standardsuche: Nachbarländer versuchen
                    g = geocode(name, NACHBARN)
                    if g:
                        achtung.append(f"AUSSERHALB DEUTSCHLANDS: {name} → {g[2][:80]} – prüfen, ob es der richtige Ort ist")
            except (NichtErreichbar, bremse.Gestoppt) as fehler:   # fertige Orte nicht verlieren, ein verständlicher Satz
                speichern()
                grund = f" ({fehler})" if isinstance(fehler, NichtErreichbar) else ""
                sys.exit(f"Der OpenStreetMap-Geocoder antwortet gerade nicht{grund} – die bisher gefundenen Orte sind gespeichert, "
                         f"den Rest bitte später erneut versuchen (ab „{name}“). Einen kleinen Weiler gibt man auch ohne ihn ein: "
                         f'orte.py neu "{name}" --koordinaten <breite>,<länge>')
            if g:
                e["lat"], e["lon"], e["osm"] = g[:3]
                if not g[3]:
                    achtung.append(f"ACHTUNG: kein Ort – bitte prüfen: {name} → {g[2][:80]}")
                neue.append(name)
            else:
                achtung.append(f"NICHT GEFUNDEN: {name} – 'suche' anpassen oder lat/lon von Hand ergänzen")
    for name in neue:   # erst nach dem ganzen Durchlauf, damit die Reihenfolge egal ist
        n = naechster(name, orte)
        if n and n[0] > WEIT_KM:
            achtung.append(f"ACHTUNG: {name} ist {n[0]:.0f} km vom nächsten Ort ({n[1]}) entfernt – der richtige? {orte[name]['osm'][:80]}")
    speichern()
    for n, e in orte.items():
        print(f"{n:28} {str(e.get('lat', '?')):>8} {str(e.get('lon', '?')):>8}  sucht „{e.get('muster')}“  {e.get('osm', '')[:60]}")
    for a in achtung:
        print(a)


if __name__ == "__main__":
    main()
