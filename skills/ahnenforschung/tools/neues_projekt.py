#!/usr/bin/env python3
"""Legt ein neues Ahnenforschungs-Projekt aus der Vorlage des Skills an (oder aktualisiert ein bestehendes).

Aufruf: python3 <skill>/tools/neues_projekt.py <zielordner> [--beispiel]
  --beispiel     kopiert auch die erfundenen Beispieldaten (Familie Rieger/Hofmann, evangelisch und katholisch),
                 damit die Website sofort ausprobiert werden kann. Nur zum Anschauen, nie als eigenes Projekt:
                 eigenes CLAUDE.md („Beispiel – hier nicht forschen“) und Vorschau auf Port 4322 statt 4321,
                 damit sie die Vorschau des eigenen Projekts nicht blockiert
       python3 <skill>/tools/neues_projekt.py <projektordner> --erledigt <datei> [--erledigt <datei> …]
  --erledigt     nach manueller Übernahme von Vorlagenänderungen (Datei „zur Prüfung“, z. B. web/stil.css)
                 die neue Vorlagenversion als Grundlage speichern; die Datei im Projekt bleibt unverändert und wird
                 bei weiteren Aktualisierungen nicht mehr gemeldet

Erzeugt: daten/ (leere Gerüste oder Beispiel), web/ (Gestaltung und Skripte der Website), tools/ (Kopie der Werkzeuge),
ausschnitte/, quellen/, dokumente/, arbeit/, CLAUDE.md, .gitignore, .gitattributes (Zeilenenden LF auch unter Windows)
und .claude/launch.json (Vorschau in Claude Desktop, mit dem Python, das dieses Skript ausführt). In .claude/settings.json ergänzt es Sperren: kein direktes
curl/wget (Downloads laufen über die Bremse tools/bremse.py) und kein WebFetch auf Archion, FamilySearch, Ancestry,
MyHeritage (deren Bedingungen verbieten automatisiertes Abrufen); übrige Einstellungen bleiben unverändert.
Vorhandene Daten werden nie überschrieben.
In .skill_vorlage/ speichert es eine Kopie von web/ und tools/ aus der Vorlage (gehört mit ins git des Projekts).
Aktualisierung eines älteren Projekts (erneut auf denselben Ordner ausführen) entscheidet für jede Datei in web/
und tools/ anhand dreier Versionen (gespeicherte Vorlage, Projekt, neue Vorlage): unveränderte Dateien werden
überschrieben, eigene Änderungen bleiben, wenn sich die Vorlage nicht geändert hat, sonst wird zeilenweise
zusammengeführt (git merge-file). Bei Konflikt, ohne git, bei Dateien, die Projekt und Vorlage beide neu haben, und
bei im Projekt gelöschten, aber in der Vorlage geänderten Dateien bleibt die Datei, und die neue Version landet in
arbeit/sicherung_<datum>/neue_vorlage/ (bei Konflikt mit git auch ein Vorschlag mit Konfliktmarken) und in
.skill_vorlage/offen.json; sie wird gemeldet, bis sie erledigt ist (--erledigt speichert genau diesen Vorschlag).
Dateien, die die Vorlage nicht mehr hat, werden nicht gelöscht, nur gemeldet. Verweise (Symlink, Junction) aus dem
Projekt hinaus, Ordner statt Datei und Pfade, die sich nur in Groß-/Kleinschreibung unterscheiden, werden gemeldet
und übersprungen.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def copy(src, out):
    if os.path.islink(out):   # nicht über einen Symlink aus dem Projekt hinaus schreiben
        os.remove(out)
    shutil.copy2(src, out)


SKIP = ("node_modules", "__pycache__")
VORLAGE = ".skill_vorlage"   # Kopie der Vorlage, aus der das Projekt entstand (Grundlage der Drei-Wege-Aktualisierung)
OFFEN = "offen.json"         # in .skill_vorlage/: Vorschläge aus Konflikten, die auf --erledigt warten
IMMER_VORLAGE = set()   # Dateien, die nie zusammengeführt, sondern immer neu aus der Vorlage genommen werden
PORT, PORT_BEISPIEL = 4321, 4322   # Vorschau eigenes Projekt / Beispiel (verschieden, damit sich beide nicht blockieren)
OHNE_GROSSKLEIN = os.name == "nt" or sys.platform == "darwin"   # Dateisystem unterscheidet meist keine Groß-/Kleinschreibung


def copy_tree(src, dst):
    """Kopiert fehlende Dateien."""
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP]
        rel = os.path.relpath(base, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            new, out = os.path.join(base, f), os.path.join(dst, rel, f)
            if not os.path.lexists(out):
                copy(new, out)


def dateien(src):
    """Relative Pfade der Vorlagendateien (ohne Abhängigkeiten und Build)."""
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            yield os.path.relpath(os.path.join(base, f), src)


def lies(p):
    with open(p, "rb") as f:
        return f.read()


def schreib(p, data, mode_von=None):
    if os.path.islink(p):   # nicht über einen Symlink aus dem Projekt hinaus schreiben
        os.remove(p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)
    if mode_von:
        shutil.copymode(mode_von, p)


def lf(data):
    """Zeilenenden LF – CRLF aus git unter Windows zählt nicht als Änderung (Binärdateien unverändert)."""
    return data if b"\0" in data else data.replace(b"\r\n", b"\n")


def zusammenfuehren(unsere, basis, neu):
    """Zeilenweise über `git merge-file`. Ergebnis (inhalt, ohne_konflikt); ohne git oder bei Fehler (None, False)."""
    git = shutil.which("git")
    if not git:
        return None, False
    d = tempfile.mkdtemp(prefix="zusammen_")
    try:
        pfade = [os.path.join(d, n) for n in ("projekt", "alte_vorlage", "neue_vorlage")]
        for p, data in zip(pfade, (unsere, basis, neu)):
            schreib(p, data)
        r = subprocess.run([git, "merge-file", "-p", "-L", "projekt", "-L", "alte_vorlage", "-L", "neue_vorlage",
                            *pfade], capture_output=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    if not 0 <= r.returncode <= 127:   # Fehler (z. B. Binärdatei); 1–127 = Anzahl Konflikte
        return None, False
    return r.stdout, r.returncode == 0


def ausserhalb(dst, *pfade):
    """Führt ein Pfad über einen Verweis (Symlink, Junction) aus dem Projekt hinaus? Das letzte Glied zählt nicht –
    einen Symlink an Stelle einer Datei ersetzt schreib(). Solche Pfade melden; der Aufrufer überspringt sie."""
    wurzel = os.path.normcase(os.path.realpath(dst)) + os.sep
    for p in pfade:
        real = os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p))
        if not os.path.normcase(real).startswith(wurzel):
            print(f"ACHTUNG: {p} führt aus dem Projekt hinaus (Verweis) – übersprungen.")
            return True
    return False


def sichere(dst, p, data=None, von=None):
    """Schreibt Daten oder eine Kopie von `von` in die Sicherung. Nicht über Verweis/Ordner und nicht außerhalb des Projekts."""
    if os.path.islink(p) or os.path.isdir(p):
        print(f"ACHTUNG: an der Stelle der Sicherung {p} ist ein Verweis oder Ordner – Sicherung nicht geschrieben.")
        return False
    if ausserhalb(dst, os.path.realpath(p)):
        return False
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if von:
        shutil.copy2(von, p)
    else:
        schreib(p, data)
    return True


def kollision(dst, p):
    """Steht an Stelle der Datei ein Ordner, oder ist ein übergeordneter Ordner im Projekt eine Datei?"""
    if os.path.isdir(p) and not os.path.islink(p):
        return True
    d = os.path.dirname(p)
    while len(d) > len(dst):
        if os.path.lexists(d) and not os.path.isdir(d):
            return True
        d = os.path.dirname(d)
    return False


def lade_offen(dst):
    """Konflikte, die auf --erledigt warten: Pfad → Prüfsumme (sha256) und Sicherung des Vorschlags."""
    try:
        with open(os.path.join(dst, VORLAGE, OFFEN), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def speichere_offen(dst, offen):
    p = os.path.join(dst, VORLAGE, OFFEN)
    if ausserhalb(dst, p):
        return
    if offen:
        schreib(p, (json.dumps(offen, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    elif os.path.isfile(p):
        os.remove(p)


def vorschlag(dst, offen, name, neu_sich, neu):
    """Konflikt: neue Version in die Sicherung legen und für --erledigt merken."""
    if sichere(dst, neu_sich, neu):
        offen[name] = {"sha256": hashlib.sha256(neu).hexdigest(),
                       "sicherung": os.path.relpath(neu_sich, dst).replace(os.sep, "/")}


def aktualisiere(src, dst, teil, namen, sicherung, erg, alt_projekt, offen):
    """Aktualisiert dst/teil nach drei Versionen: alte Vorlage (dst/.skill_vorlage/teil), Projekt und neue Vorlage
    (Dateien `namen` aus src). Dateien, die die neue Vorlage nicht mehr hat, nur melden. Die gespeicherte Vorlage nur
    dort nachziehen, wo die neue Version ins Projekt kam; Konfliktvorschläge in offen. alt_projekt=True: Projekt ohne
    .skill_vorlage/. Ergebnis in erg[kategorie]."""
    alte = os.path.join(dst, VORLAGE, teil)
    if ausserhalb(dst, os.path.join(alte, "x"), os.path.join(dst, teil, "x")):   # ganzer Ordner ist ein Verweis nach außen
        return
    gruppen = {}
    for rel in sorted(set(namen) | set(dateien(alte) if os.path.isdir(alte) else ())):
        gruppen.setdefault(rel.lower() if OHNE_GROSSKLEIN else rel, []).append(rel)
    for varianten in gruppen.values():
        if len(varianten) > 1:   # unterscheiden sich nur in Groß-/Kleinschreibung – hier eine Datei: nichts schreiben
            erg["konflikt"].append(", ".join(teil + "/" + v.replace(os.sep, "/") for v in varianten)
                                   + " (nur Groß-/Kleinschreibung verschieden)")
            continue
        rel = varianten[0]
        new, out, alt = os.path.join(src, rel), os.path.join(dst, teil, rel), os.path.join(alte, rel)
        neu_sich = os.path.join(sicherung, "neue_vorlage", teil, rel)   # bei Konflikt hierher die neue Version, Projekt bleibt
        alt_sich = os.path.join(sicherung, "original", teil, rel)
        name = teil + "/" + rel.replace(os.sep, "/")
        if ausserhalb(dst, out, alt, neu_sich, alt_sich):
            continue
        neu = lies(new) if rel in namen else None
        if kollision(dst, out) or kollision(dst, alt):
            print(f"ACHTUNG: {name} – im Projekt ist ein Ordner statt einer Datei (oder umgekehrt), übersprungen.")
            erg["konflikt" if neu is not None else "entfernt"].append(name + " (Ordner statt Datei)")
            continue
        offen.pop(name, None)
        unsere = lf(lies(out)) if os.path.isfile(out) and not os.path.islink(out) else None
        basis = lf(lies(alt)) if os.path.isfile(alt) else None
        if (name in IMMER_VORLAGE and neu is not None and unsere is not None and basis is not None
                and unsere not in (basis, lf(neu)) and basis != lf(neu)):   # von npm und Vorlage geändert
            if not sichere(dst, alt_sich, von=out):   # ohne Sicherung nicht überschreiben
                erg["konflikt"].append(name + " (Sicherung nicht möglich, Datei blieb)")
                continue
            schreib(out, neu, new)
            schreib(alt, neu, new)
            erg["ueberschrieben"].append(name + " (von npm erzeugt, alte Fassung in der Sicherung original/)")
            continue
        if neu is None:   # Vorlage hat die Datei entfernt: nichts löschen, melden, bis --erledigt sie übernimmt
            if os.path.lexists(out):
                erg["entfernt"].append(name)
            continue
        if os.path.islink(out) or (unsere is None and basis is None):   # Symlink nur ersetzen; neue Datei ergänzen
            if os.path.lexists(out):
                erg["ueberschrieben"].append(name)
            schreib(out, neu, new)
        elif unsere is None:   # im Projekt gelöscht
            if basis == lf(neu):
                erg["geloescht"].append(name)
                continue
            vorschlag(dst, offen, name, neu_sich, neu)
            erg["konflikt"].append(name + " (im Projekt gelöscht)")
            continue
        elif unsere == lf(neu):
            pass
        elif unsere == basis:   # ohne eigene Änderungen
            erg["ueberschrieben"].append(name)
            schreib(out, neu, new)
        elif basis == lf(neu):   # Vorlage unverändert
            erg["belassen"].append(name)
            continue
        elif basis is None and alt_projekt:   # Projekt ohne gespeicherte Vorlage: überschreiben, alte Fassung sichern
            if not sichere(dst, alt_sich, von=out):
                erg["konflikt"].append(name + " (Sicherung nicht möglich, Datei blieb)")
                continue
            schreib(out, neu, new)
            erg["gesichert"].append(name)
        elif basis is None:   # Projekt und neue Vorlage haben die Datei beide neu
            vorschlag(dst, offen, name, neu_sich, neu)
            erg["konflikt"].append(name + " (neu in Vorlage und Projekt)")
            continue
        else:
            zus, ok = zusammenfuehren(unsere, basis, lf(neu))
            if not ok:
                vorschlag(dst, offen, name, neu_sich, neu)
                if zus is not None:
                    sichere(dst, neu_sich + ".konflikt", zus)   # mit git auch ein Vorschlag mit Konfliktmarken
                erg["konflikt"].append(name)
                continue
            schreib(out, zus)
            erg["zusammengefuehrt"].append(name)
        if basis != lf(neu) or not os.path.isfile(alt):   # neue Version ist im Projekt: gespeicherte Vorlage nachziehen
            schreib(alt, neu, new)


def erledige(dst, pfad):
    """--erledigt: speichert als Grundlage den Vorlagenvorschlag, den der Nutzer beim Konflikt bekam (Eintrag in
    offen.json), ohne Eintrag die aktuelle Vorlage; die Datei im Projekt bleibt. Hat die Vorlage die Datei nicht mehr,
    wird die Grundlage gelöscht und die Datei gehört nur dem Projekt. False, wenn nichts zu erledigen ist."""
    if not os.path.isdir(os.path.join(dst, VORLAGE)):
        print(f"ACHTUNG: Projekt hat kein {VORLAGE}/ – zuerst aktualisieren (Skript ohne --erledigt ausführen).")
        return False
    rel = os.path.normpath(os.path.relpath(pfad, dst) if os.path.isabs(pfad) else pfad).replace(os.sep, "/")
    teil, _, rest = rel.partition("/")
    src = {"web": os.path.join(SKILL, "template", "web"), "tools": os.path.join(SKILL, "tools")}.get(teil)
    if not src or not rest:
        print(f"ACHTUNG: {pfad} – einen Pfad in web/ oder tools/ des Projekts angeben (z. B. web/stil.css).")
        return False
    new, alt = os.path.join(src, rest), os.path.join(dst, VORLAGE, teil, rest)
    if ausserhalb(dst, alt) or kollision(dst, alt):
        print(f"ACHTUNG: {rel} – Grundlage lässt sich nicht schreiben (Verweis nach außen oder Ordner statt Datei).")
        return False
    if teil == "web":
        in_vorlage = os.path.isfile(new) and not set(rest.split("/")) & set(SKIP)
    else:
        in_vorlage = os.path.isfile(new) and "/" not in rest and rest.endswith(".py") and rest != "neues_projekt.py"
    offen = lade_offen(dst)
    eintrag = offen.get(rel)
    if isinstance(eintrag, dict):
        z = os.path.join(dst, str(eintrag.get("sicherung", "")))
        data = lies(z) if os.path.isfile(z) and not ausserhalb(dst, os.path.realpath(z)) else None
        if data is None or hashlib.sha256(data).hexdigest() != eintrag.get("sha256"):
            print(f"ACHTUNG: {rel} – gespeicherter Vorschlag {eintrag.get('sicherung')} fehlt oder wurde geändert; nicht erledigt."
                  " Aktualisierung erneut ausführen (speichert einen neuen Vorschlag), dann --erledigt.")
            return False
        schreib(alt, data)
        del offen[rel]
        speichere_offen(dst, offen)
        print(f"Erledigt: {rel} – als Grundlage gilt der Vorschlag {eintrag['sicherung']}, die Datei im Projekt blieb unverändert.")
    elif in_vorlage:
        schreib(alt, lies(new), new)
        print(f"Erledigt: {rel} – kein Konfliktvorschlag vermerkt, als Grundlage gilt die aktuelle Vorlage;"
              " die Datei im Projekt blieb unverändert.")
    elif os.path.isfile(alt):
        os.remove(alt)
        print(f"Erledigt: {rel} – die Vorlage hat sie nicht mehr, die Datei im Projekt bleibt und gehört nur dem Projekt.")
    else:
        print(f"ACHTUNG: {rel} steht weder in der Vorlage noch in {VORLAGE}/ – nichts zu erledigen.")
        return False
    return True


# Portale, die automatisiertes Abrufen verbieten (gleiche Liste wie GESPERRT in tools/bremse.py)
PORTALE = ["archion.de", "familysearch.org", "ancestry.com", "ancestry.de", "ancestry.co.uk", "ancestry.ca",
           "ancestry.com.au", "ancestry.fr", "ancestry.it", "ancestry.se", "myheritage.com", "myheritage.de",
           "myheritage.at", "myheritage.ch", "myheritage.nl", "geni.com"]
# Downloads nur über tools/bremse.py – auch die Windows-Befehle (Git Bash bringt curl.exe mit, PowerShell eigene).
# Das ist ein Sicherheitsnetz gegen Versehen, keine dichte Sperre; die eigentliche Regel steht in SKILL.md.
SPERREN = (["Bash(curl:*)", "Bash(curl.exe:*)", "Bash(wget:*)", "Bash(wget.exe:*)",
            "Bash(Invoke-WebRequest:*)", "Bash(iwr:*)", "Bash(Invoke-RestMethod:*)", "Bash(irm:*)",
            "Bash(Start-BitsTransfer:*)", "Bash(bitsadmin:*)"]
           + [f"WebFetch(domain:{w}{d})" for d in PORTALE for w in ("", "www.")])


def einstellungen(dst):
    """Ergänzt in .claude/settings.json die Sperren (SPERREN); übrige Einstellungen bleiben."""
    path = os.path.join(dst, ".claude", "settings.json")
    if ausserhalb(dst, path) or kollision(dst, path):
        print("ACHTUNG: .claude/settings.json lässt sich nicht sicher schreiben – Sperren nicht ergänzt.")
        return
    data = {}
    if os.path.exists(path) and not os.path.islink(path):
        try:
            data = json.load(open(path, encoding="utf-8-sig"))
        except ValueError:
            print(f"ACHTUNG: {path} ist kein gültiges JSON – Sperren nicht ergänzt. Bitte reparieren und erneut ausführen.")
            return
    vorher = json.dumps(data, sort_keys=True)
    deny = data.setdefault("permissions", {}).setdefault("deny", [])
    deny += [r for r in SPERREN if r not in deny]
    if json.dumps(data, sort_keys=True) != vorher or os.path.islink(path):
        schreib(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def _version(text):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (text or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def pruefe_version(dst):
    """Ein Projekt aus einem neueren Skill nicht mit einer älteren Skill-Kopie aktualisieren – es würde zurückgestuft."""
    try:
        with open(os.path.join(dst, ".skill_version"), encoding="utf-8") as f:
            projekt = f.read().strip()
        with open(os.path.join(SKILL, "VERSION"), encoding="utf-8") as f:
            skill = f.read().strip()
    except OSError:
        return
    p, s = _version(projekt), _version(skill)
    if p and s and p > s:
        sys.exit(f"FEHLER: Das Projekt stammt aus Skill-Version {projekt}, dieser Skill ist älter ({skill}). Eine Aktualisierung\n"
                 "würde das Projekt zurückstufen, deshalb ändere ich nichts. Zuerst den Skill aktualisieren (README, Installation).")


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    dst = os.path.abspath(os.path.expanduser(sys.argv[1]))
    if "--erledigt" in sys.argv:   # nur von Hand erledigte Dateien markieren, sonst nichts
        pfade = [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == "--erledigt"]
        if not pfade:
            sys.exit(__doc__)
        sys.exit(0 if all([erledige(dst, p) for p in pfade]) else 1)
    pruefe_version(dst)
    beispiel = "--beispiel" in sys.argv
    os.makedirs(dst, exist_ok=True)
    copy_tree(os.path.join(SKILL, "template", "beispiel" if beispiel else "daten"), os.path.join(dst, "daten"))
    if beispiel:
        for sub in ("ausschnitte", "quellen"):
            src = os.path.join(SKILL, "template", "beispiel_" + sub)
            if os.path.isdir(src):
                copy_tree(src, os.path.join(dst, sub))
    sicherung = os.path.join(dst, "arbeit", "sicherung_" + time.strftime("%Y%m%d-%H%M%S"))
    erg = {k: [] for k in ("ueberschrieben", "gesichert", "zusammengefuehrt", "belassen", "geloescht", "entfernt", "konflikt")}
    alt_projekt = not os.path.isdir(os.path.join(dst, VORLAGE))   # Projekt aus älterer Version (oder neu)
    offen = lade_offen(dst)
    web_vorlage = os.path.join(SKILL, "template", "web")
    aktualisiere(web_vorlage, dst, "web", sorted(dateien(web_vorlage)), sicherung, erg, alt_projekt, offen)
    tools = os.path.join(dst, "tools")
    os.makedirs(tools, exist_ok=True)
    werkzeuge = sorted(f for f in os.listdir(os.path.join(SKILL, "tools"))
                       if f.endswith(".py") and f != "neues_projekt.py")
    aktualisiere(os.path.join(SKILL, "tools"), dst, "tools", werkzeuge, sicherung, erg, alt_projekt, offen)
    speichere_offen(dst, offen)
    for d in ("ausschnitte", "quellen", "dokumente", "arbeit"):
        os.makedirs(os.path.join(dst, d), exist_ok=True)
    os.makedirs(os.path.join(dst, ".claude"), exist_ok=True)
    launch = os.path.join(dst, ".claude", "launch.json")
    if not os.path.lexists(launch) and not ausserhalb(dst, launch) and not kollision(dst, launch):
        # Vorschau in Claude Desktop: dasselbe Python wie hier (unter Windows ist „python3“ oft nur ein Platzhalter)
        schreib(launch, (json.dumps({"version": "0.0.1", "configurations": [{
            "name": "website", "runtimeExecutable": sys.executable,
            "runtimeArgs": ["-I", "-X", "utf8", "tools/website.py", "--vorschau"]
            + (["--port", str(PORT_BEISPIEL)] if beispiel else []),
            "port": PORT_BEISPIEL if beispiel else PORT}]},
            ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    for name in ("CLAUDE.md", ".gitignore", ".gitattributes", "notizen_fuer_skill.md"):
        out = os.path.join(dst, name)
        if not os.path.lexists(out) and not ausserhalb(dst, out) and not kollision(dst, out):
            copy(os.path.join(SKILL, "template", "CLAUDE_beispiel.md" if beispiel and name == "CLAUDE.md" else name), out)
    einstellungen(dst)
    if not kollision(dst, os.path.join(dst, ".skill_version")):   # SKILL.md bietet danach die Aktualisierung an
        schreib(os.path.join(dst, ".skill_version"), lies(os.path.join(SKILL, "VERSION")))
    print("Projekt bereit:", dst)
    for k, text in (("ueberschrieben", "Mit neuer Version überschrieben (ohne eigene Änderungen)"),
                    ("gesichert", "Überschrieben, die alte Fassung liegt in " + os.path.join(sicherung, "original")
                     + " (Projekt hatte keine gespeicherte Vorlage – eigene Änderungen aus der Sicherung übernehmen)"),
                    ("zusammengefuehrt", "Zusammengeführt (eigene Änderungen und Vorlagenänderungen)"),
                    ("belassen", "Belassen (eigene Änderungen, Vorlage unverändert)"),
                    ("geloescht", "Im Projekt gelöscht und gelöscht gelassen (Vorlage unverändert)"),
                    ("entfernt", "Nicht mehr in der Vorlage – prüfen, ggf. von Hand löschen und --erledigt ausführen"),
                    ("konflikt", "Zur Prüfung (Datei blieb unverändert, neue Version liegt in "
                     + os.path.join(sicherung, "neue_vorlage") + "; bei Konflikt mit git daneben auch ein Vorschlag mit"
                     " Konfliktmarken als .konflikt)")):
        if erg[k]:
            print(f"{text}, {len(erg[k])}:")
            for f in erg[k]:
                print("  " + f)
    if erg["konflikt"] or erg["entfernt"]:
        print("Wird bei jeder Aktualisierung gemeldet, bis es erledigt ist. Nach manueller Übernahme ausführen:\n"
              f"  python3 -I {os.path.abspath(__file__)} {dst} --erledigt <datei> [--erledigt <datei> …]")
    if beispiel:
        print(f"Das ist das BEISPIEL (erfundene Familie) – nur zum Anschauen. Vorschau: python3 -I tools/website.py --vorschau"
              f" --port {PORT_BEISPIEL}  →  http://localhost:{PORT_BEISPIEL}/ (danach beenden). Geforscht wird im eigenen Projekt.")
    if any(f.startswith("web/") for k in ("ueberschrieben", "gesichert", "zusammengefuehrt") for f in erg[k]):
        print("Danach die Website neu bauen: python3 -I tools/website.py")


if __name__ == "__main__":
    main()
