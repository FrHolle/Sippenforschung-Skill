#!/usr/bin/env python3
"""Bremse gegen Sperrungen: gemeinsames Anfrage-Limit pro Website für alle Prozesse auf diesem Rechner.

Archive und Dienste sperren Rechner, die zu schnell oder automatisiert abrufen. Die Werkzeuge in tools/ laden die
Bremse selbst (`import bremse`, `bremse.oeffne(...)`). Eigene Skripte und Einzel-Downloads laufen über:

  python3 -I tools/bremse.py hole <url> <zieldatei> [--referer URL] [--cookie "name=wert"]
                                                         -> eine Datei laden (Bild, Seite) mit Limit
  python3 -I tools/bremse.py skript arbeit/mein_skript.py [argumente]
                                                         -> Python-Skript, dessen urllib-Aufrufe gebremst werden
  python3 -I tools/bremse.py stand                       -> Limits und gestoppte Websites
  python3 -I tools/bremse.py stopp <website|adresse> [grund]
                                                         -> Stopp von Hand eintragen (z. B. Archiv lehnte den Browser
                                                            ab: 403/429/503) – hält auch Skripte und Werkzeuge an
  python3 -I tools/bremse.py freigeben [website]         -> Stopp aufheben (nur wenn der Grund klar ist, z. B. Tippfehler in der Adresse)

Regeln (je Website, gemeinsam für alle Prozesse und Projekte auf dem Rechner – sie haben eine IP-Adresse):
  - Seiten und Suchanfragen höchstens 1 alle 3 s, Bilder höchstens 1 pro Sekunde; Nominatim (OpenStreetMap) 1 pro 1,1 s.
  - Nach Antwort 429/503 (bei Seiten auch 403) oder 3 fehlgeschlagenen Verbindungen hintereinander wird die Website für
    alle Prozesse gestoppt und das Werkzeug endet sofort (Code 3). Nichts wird wiederholt, nichts umgangen.
    Der Stopp dauert 30 Minuten, beim zweiten Mal innerhalb von 24 h 2 Stunden, danach jeweils 8 Stunden.
  - GESPERRT für Skripte (nur Lesen im Browser durch den Nutzer): Archion (archion.de – AGB § 5.1 verbieten
    automatisiertes Auslesen), FamilySearch, Ancestry, MyHeritage, Geni. Die Bremse lehnt solche Adressen ab.
  - localhost, GitHub und npm werden nicht gebremst. Im Browser (Claude in Chrome, eingebauter Browser) gilt die Bremse nicht –
    dort mindestens 10 s zwischen Seiten, keine parallelen Abrufe, keine Schleifen über ganze Bücher (SKILL.md).
Zustand liegt in ~/.cache/ahnenforschung_bremse/ (Windows: %LOCALAPPDATA%\\ahnenforschung_bremse), nur kleine JSON-Dateien.
"""
import json, os, runpy, sys, time, urllib.error, urllib.request
from urllib.parse import urlsplit

SEITE, BILD = 3.0, 1.0                     # Standardabstand in Sekunden
LIMITS = {                                 # Ende des Hostnamens: (Seite, Bild)
    "nominatim.openstreetmap.org": (1.1, 1.1),   # Nominatim-Nutzungsregeln: höchstens 1 Anfrage pro Sekunde
    "matricula-online.eu": (4.0, 2.0),           # Matricula: Einzelbilder, keine Massenabrufe
}
GESPERRT = {                               # Ende des Hostnamens: Meldung
    "archion.de": "Archion erlaubt kein automatisiertes Auslesen (AGB § 5.1). Nur der Nutzer liest im Browser; einen "
                  "Ausschnitt per Bildschirmfoto nach arbeit/ speichern und mit tools/ausschnitt.py ausschneiden (reference/archive.md).",
    "familysearch.org": "FamilySearch nur im Browser lesen (Anmeldung des Nutzers); keine Skripte (reference/archive.md).",
    "ancestry.com": "Ancestry nur im Browser lesen; keine Skripte (Kontosperre).",
    "ancestry.de": "Ancestry nur im Browser lesen; keine Skripte (Kontosperre).",
    "myheritage.com": "MyHeritage nur im Browser lesen; keine Skripte (Kontosperre).",
    "myheritage.de": "MyHeritage nur im Browser lesen; keine Skripte (Kontosperre).",
    **{d: "Ancestry nur im Browser lesen; keine Skripte (Kontosperre)."
       for d in ("ancestry.co.uk", "ancestry.ca", "ancestry.com.au", "ancestry.fr", "ancestry.it", "ancestry.se")},
    **{d: "MyHeritage nur im Browser lesen; keine Skripte (Kontosperre)."
       for d in ("myheritage.at", "myheritage.ch", "myheritage.nl")},
    "geni.com": "Geni nur im Browser lesen; keine Skripte (Kontosperre).",
}
FREI = ("localhost", "127.0.0.1", "::1", "github.com", "githubusercontent.com", "npmjs.org", "npmjs.com")
UA = "Mozilla/5.0 (ahnenforschung-skill; private Familienforschung)"
STOPPS = (30 * 60, 2 * 3600, 8 * 3600)
FENSTER = 24 * 3600
KODE = 3
ZUSTAND = os.environ.get("BREMSE_ZUSTAND") or os.path.join(
    os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".cache"), "ahnenforschung_bremse")


class Gestoppt(Exception):
    """Website ist gestoppt oder für Skripte gesperrt – nicht wiederholen, nicht umgehen."""


def _host(url):
    return (urlsplit(url).hostname or "").lower()


def _passt(host, ende):
    return host == ende or host.endswith("." + ende)


def gesperrt(host):
    return next((m for e, m in GESPERRT.items() if _passt(host, e)), None)


def frei(host):
    return any(_passt(host, e) for e in FREI)


def _schluessel(host):
    for e in list(LIMITS) + list(GESPERRT):
        if _passt(host, e):
            return e
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _datei(name):
    os.makedirs(ZUSTAND, exist_ok=True)
    return os.path.join(ZUSTAND, name)


class _Sperre:
    """Prozessübergreifende Sperre über ein Verzeichnis (os.mkdir ist atomar – auf Linux und Windows)."""
    def __enter__(self):
        p = _datei("sperre")
        start = time.time()
        while True:
            try:
                os.mkdir(p)
                return self
            except FileExistsError:
                if time.time() - start > 30:   # verwaiste Sperre (abgestürzter Prozess)
                    try:
                        os.rmdir(p)
                    except OSError:
                        pass
                    start = time.time()
                time.sleep(0.05)

    def __exit__(self, *a):
        try:
            os.rmdir(_datei("sperre"))
        except OSError:
            pass


def _lies():
    try:
        with open(_datei("zustand.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _schreib(z):
    tmp = _datei("zustand.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(z, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _datei("zustand.json"))


def _pruefe_stopp(z, s):
    w = z.get(s, {})
    bis = w.get("stopp_bis", 0)
    if bis > time.time():
        raise Gestoppt(f"bremse: {s} ist gestoppt bis {time.strftime('%H:%M', time.localtime(bis))} "
                       f"({w.get('grund', '')}). Nicht erneut versuchen, nicht umgehen – andere Arbeit machen.")


def warte(url, bild=False):
    """Wartet, bis eine Anfrage an diese Website erlaubt ist. Wirft Gestoppt bei Stopp oder Sperre."""
    host = _host(url)
    if not host or frei(host):
        return
    m = gesperrt(host)
    if m:
        raise Gestoppt(f"bremse: {host} ist für Skripte gesperrt. {m}")
    s = _schluessel(host)
    abstand = LIMITS.get(s, (SEITE, BILD))[1 if bild else 0]
    while True:
        with _Sperre():
            z = _lies()
            _pruefe_stopp(z, s)
            w = z.setdefault(s, {})
            jetzt = time.time()
            frei_ab = w.get("letzte", 0) + abstand
            if jetzt >= frei_ab:
                w["letzte"] = jetzt
                _schreib(z)
                return
        time.sleep(min(frei_ab - jetzt, 5))


def stopp(website, grund):
    s = _schluessel(_host(website) if "://" in website else website.lower())
    with _Sperre():
        z = _lies()
        w = z.setdefault(s, {})
        jetzt = time.time()
        frueher = [t for t in w.get("stopps", []) if jetzt - t < FENSTER]
        dauer = STOPPS[min(len(frueher), len(STOPPS) - 1)]
        w.update(stopp_bis=jetzt + dauer, grund=grund, stopps=frueher + [jetzt], fehler=0)
        _schreib(z)
    return s, dauer


def _fehler(url, grund):
    """Fehlgeschlagene Verbindung zählen; beim dritten Mal in Folge stoppen."""
    s = _schluessel(_host(url))
    with _Sperre():
        z = _lies()
        w = z.setdefault(s, {})
        w["fehler"] = w.get("fehler", 0) + 1
        n = w["fehler"]
        _schreib(z)
    if n >= 3:
        stopp(url, f"3 fehlgeschlagene Verbindungen ({grund})")
        raise Gestoppt(f"bremse: {s} antwortet nicht (3× hintereinander) – gestoppt. Andere Arbeit machen.")


def _ok(url):
    s = _schluessel(_host(url))
    with _Sperre():
        z = _lies()
        if z.get(s, {}).get("fehler"):
            z[s]["fehler"] = 0
            _schreib(z)


def _ist_bild(url):
    return bool(__import__("re").search(r"\.(jpe?g|png|gif|webp|tiff?|jp2)(\?|$)|/image|/img", url, __import__("re").I))


_urlopen = urllib.request.urlopen


def oeffne(req, timeout=60, bild=None):
    """Wie urllib.request.urlopen, aber mit Limit, Stopp bei 429/503/403 und Zählung von Verbindungsfehlern."""
    url = req.full_url if isinstance(req, urllib.request.Request) else str(req)
    if isinstance(req, str):
        req = urllib.request.Request(req, headers={"User-Agent": UA})
    elif not req.has_header("User-agent"):
        req.add_header("User-Agent", UA)
    bild = _ist_bild(url) if bild is None else bild
    warte(url, bild)
    if frei(_host(url)):
        return _urlopen(req, timeout=timeout)
    try:
        r = _urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        if e.code in (429, 503) or (e.code == 403 and not bild):
            s, dauer = stopp(url, f"HTTP {e.code}")
            raise Gestoppt(f"bremse: {s} antwortete HTTP {e.code} – gestoppt für {dauer // 60} min. "
                           "Nicht erneut versuchen, nicht umgehen; dem Nutzer sagen und andere Arbeit machen.") from None
        raise
    except (urllib.error.URLError, OSError) as e:
        _fehler(url, type(e).__name__)
        raise
    _ok(url)
    return r


def hole(url, ziel, referer=None, cookie=None, nur_bild=False):
    """Lädt eine Adresse in eine Datei. nur_bild=True: Datei muss JPEG/PNG sein, sonst wird nichts gespeichert."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    if referer:
        req.add_header("Referer", referer)
    if cookie:
        req.add_header("Cookie", cookie)
    with oeffne(req, bild=nur_bild or None) as r:
        daten = r.read()
    if nur_bild and not (daten[:3] == b"\xff\xd8\xff" or daten[:8] == b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Antwort ist kein Bild (abgelaufener Link? Fehlerseite?) – nichts gespeichert")
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    with open(ziel, "wb") as f:
        f.write(daten)
    return len(daten)


def _stand():
    z = _lies()
    print("Limits: Seiten 1 je %.0f s, Bilder 1 je %.0f s (Standard); " % (SEITE, BILD)
          + ", ".join(f"{k}: {v[0]}/{v[1]} s" for k, v in LIMITS.items()))
    print("Für Skripte gesperrt: " + ", ".join(GESPERRT))
    jetzt, irgendwas = time.time(), False
    for s, w in sorted(z.items()):
        if w.get("stopp_bis", 0) > jetzt:
            irgendwas = True
            print(f"GESTOPPT: {s} bis {time.strftime('%d.%m. %H:%M', time.localtime(w['stopp_bis']))} – {w.get('grund', '')}")
    if not irgendwas:
        print("Keine Website gestoppt.")


def main(a):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    try:
        if a[0] == "stand":
            return _stand()
        if a[0] == "stopp" and len(a) >= 2:
            s, dauer = stopp(a[1], " ".join(a[2:]) or "von Hand gestoppt")
            return print(f"{s} gestoppt für {dauer // 60} min.")
        if a[0] == "freigeben":
            with _Sperre():
                z = _lies()
                for s in ([_schluessel(_host(a[1]) if "://" in a[1] else a[1].lower())] if len(a) > 1 else list(z)):
                    if s in z:
                        z[s].pop("stopp_bis", None)
                        z[s]["fehler"] = 0
                _schreib(z)
            return print("freigegeben.")
        if a[0] == "hole" and len(a) >= 3:
            ref = a[a.index("--referer") + 1] if "--referer" in a else None
            cookie = a[a.index("--cookie") + 1] if "--cookie" in a else None
            n = hole(a[1], a[2], ref, cookie)
            return print(f"gespeichert: {a[2]} ({n // 1024} KB)")
        if a[0] == "skript" and len(a) >= 2:
            urllib.request.urlopen = lambda req, *x, timeout=60, **k: oeffne(req, timeout=timeout)
            sys.argv = a[1:]
            runpy.run_path(a[1], run_name="__main__")
            return
    except Gestoppt as e:
        print(e, file=sys.stderr)
        sys.exit(KODE)
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    main(sys.argv[1:])
