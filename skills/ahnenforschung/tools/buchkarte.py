#!/usr/bin/env python3
"""Buchkarte und Spaltenmontage – schneller Überblick über ein Kirchenbuch aus Bildern, die schon auf der Platte liegen
(Matricula-Bilder, Fotos aus dem Archiv, Bildschirmfotos aus Archion). Lädt nichts aus dem Netz.
(reference/kirchenbuecher.md, Register und nach Orten geführte Bücher)

Aufruf (aus dem Projektordner):
  buchkarte.py <bild> [<bild> …] [Optionen]

Optionen:
  --ausschnitt x0,y0,x1,y1  Teil des Bildes (Anteile 0–1); Standard 0,0,1,0.15 = oberer Streifen mit Ort und Jahr
  --nebeneinander           Ausschnitte nebeneinander (Namensspalte aus mehreren Bildern), sonst untereinander (Buchkarte)
  --spalten N               Register spaltenweise: jedes Bild (oder sein --ausschnitt, z. B. eine Seite einer
                            Doppelseite) in voller Auflösung in N gleich breite senkrechte Streifen schneiden; statt N
                            gehen auch Grenzen „0.3,0.55,0.8“ (Anteile der Ausschnittbreite, z. B. Name – Jahr – Folio).
                            Streifen über 1500 px Höhe werden mit Überlappung geteilt, damit keine Zeile verloren geht.
                            Höchstens 4 Bilder.
  -o <ausgabe.jpg>          Standard arbeit/buchkarte_<erstes bild>.jpg

Jeder Ausschnitt trägt seine Bildnummer (die letzte Zahl im Dateinamen). Buchkarte: Jahr und Ort in der Kopfzeile zeigen
die Abschnitte und die Reihenfolge der Jahre; dann nur den Abschnitt des gesuchten Orts in voller Auflösung lesen.
Spaltenmontage: --nebeneinander, Ausschnitt der Namensspalte (mindestens 35 % der Seitenbreite), 4–8 Bilder.
Spalten: jeden Streifen einzeln lesen, von oben nach unten, Zeile für Zeile – auf ein negatives Ergebnis („steht nicht
im Register“) aus der ganzen Doppelseite nicht verlassen. Verzierte Großbuchstaben in Kurrent (S/St, C/K, V/F/W) ordnen
Namen anders ein als erwartet.
Große Karten werden auf mehrere Bilder verteilt (15 Ausschnitte untereinander, 6 nebeneinander).
"""
import os, re, shutil, sys, tempfile
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
TEILHOEHE = 1500   # Spalten: größte Höhe eines Streifenteils in px (mehr verkleinert Claude, kleine Schrift geht verloren)
UEBERLAPPUNG = 80  # Spalten: Überlappung der Teile und Streifen in px
JE_BILD = 15       # Ausschnitte untereinander pro Ausgabebild (mehr liest Claude nicht mehr)
NEBEN = 6          # Ausschnitte nebeneinander pro Ausgabebild


sys.path.insert(0, TOOLS)
import bild  # noqa: E402 – Pillow oder ImageMagick


def beschrifte(src, n, ausschnitt, nebeneinander, out):
    """Schneidet aus und schreibt die Bildnummer dazu: untereinander links, nebeneinander oben."""
    return bild.beschrifte(src, out, ausschnitt, f"Bild {n}", "oben" if nebeneinander else "links")


def spaltengrenzen(text):
    """„4“ -> 4 gleiche Streifen; „0.3,0.55,0.8“ -> innere Grenzen (Anteile 0–1). Gibt Grenzen inkl. 0 und 1 zurück."""
    try:
        if "," not in text and "." not in text:
            n = int(text)
            if not 2 <= n <= 12:
                raise ValueError
            return [k / n for k in range(n + 1)]
        h = [float(v) for v in text.split(",")]
    except ValueError:
        sys.exit(f"--spalten „{text}“: Anzahl Streifen 2–12 oder Grenzen als Anteile 0–1 („0.3,0.55,0.8“)")
    if not all(0 < x < 1 for x in h) or h != sorted(set(h)):
        sys.exit(f"--spalten „{text}“: Grenzen müssen aufsteigende Anteile zwischen 0 und 1 sein")
    return [0.0] + h + [1.0]


def zerschneide(src, n, ausschnitt, grenzen, wurzel):
    """Schneidet das Bild (vorher ggf. den Ausschnitt) in senkrechte Streifen in voller Auflösung, lange Streifen in
    überlappende Teile. Gibt [(datei, beschriftung)] zurück."""
    try:
        W, H = bild.groesse(src)
    except Exception:
        print(f"  {src}: kein Bild", file=sys.stderr)
        return []
    x0, y0, x1, y1 = ausschnitt or (0, 0, 1, 1)
    ox, oy, w, h = round(x0 * W), round(y0 * H), round((x1 - x0) * W), round((y1 - y0) * H)
    anzahl = max(1, -(-(h - UEBERLAPPUNG) // (TEILHOEHE - UEBERLAPPUNG)))
    hoehe = -(-(h + (anzahl - 1) * UEBERLAPPUNG) // anzahl)
    ergebnis = []
    for k in range(len(grenzen) - 1):
        a = max(0, round(grenzen[k] * w) - (UEBERLAPPUNG // 2 if k else 0))
        b = min(w, round(grenzen[k + 1] * w) + (UEBERLAPPUNG // 2 if k < len(grenzen) - 2 else 0))
        for d in range(anzahl):
            top = min(d * (hoehe - UEBERLAPPUNG), max(0, h - hoehe))
            text = f"Bild {n} · Spalte {k + 1}/{len(grenzen) - 1}" + (f" · Teil {d + 1}/{anzahl}" if anzahl > 1 else "")
            ziel = f"{wurzel}_b{n}_s{k + 1}" + (f"_{d + 1}" if anzahl > 1 else "") + ".jpg"
            if bild.streifen(src, ziel, (ox + a, oy + top, b - a, min(hoehe, h)), text):
                ergebnis.append((ziel, text))
    return ergebnis


def nummer(f, j):
    return (re.findall(r"\d+", os.path.basename(f)) or [str(j + 1)])[-1]


def main(a):
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    ausschnitt, nebeneinander, out, bilder, spalten = None, "--nebeneinander" in a, None, [], None
    i = 0
    while i < len(a):
        if a[i] == "--ausschnitt" and i + 1 < len(a):
            try:
                ausschnitt = tuple(float(v) for v in a[i + 1].split(","))
            except ValueError:
                ausschnitt = ()
            if len(ausschnitt) != 4 or not (0 <= ausschnitt[0] < ausschnitt[2] <= 1 and 0 <= ausschnitt[1] < ausschnitt[3] <= 1):
                sys.exit(f"--ausschnitt „{a[i + 1]}“ als x0,y0,x1,y1 angeben (Anteile 0–1, x0 < x1, y0 < y1), nicht in Pixeln")
            i += 2
        elif a[i] == "--spalten" and i + 1 < len(a):
            spalten, i = spaltengrenzen(a[i + 1]), i + 2
        elif a[i] == "-o" and i + 1 < len(a):
            out, i = a[i + 1], i + 2
        elif a[i] == "--nebeneinander":
            i += 1
        else:
            bilder.append(a[i])
            i += 1
    if not bilder:
        sys.exit(__doc__)
    bild.brauche()
    name = re.sub(r"[^A-Za-z0-9-]", "", os.path.splitext(os.path.basename(bilder[0]))[0])[:30] or "bilder"
    if spalten:
        if len(bilder) > 4:
            sys.exit(f"--spalten: {len(bilder)} Bilder sind zu viele – höchstens 4 (jedes ergibt mehrere Bilder in voller Auflösung)")
        out = out or os.path.join(ROOT, "arbeit", f"spalten_{name}.jpg")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        alle = []
        for j, f in enumerate(bilder):
            alle += zerschneide(f, nummer(f, j), ausschnitt, spalten, os.path.splitext(out)[0])
        if not alle:
            sys.exit("kein Streifen entstanden")
        for ziel, text in alle:
            print(ziel, "–", text)
        print("Jeden Streifen einzeln lesen, Zeile für Zeile; „steht nicht im Register“ erst nach allen Streifen.", file=sys.stderr)
        return
    tmp = tempfile.mkdtemp(prefix="buchkarte_")
    try:
        teile, nummern = [], []
        ausschnitt = ausschnitt or (0, 0, 1, 0.15)
        for j, f in enumerate(bilder):
            n = nummer(f, j)
            p = os.path.join(tmp, f"t{j:04d}.png")
            if beschrifte(f, n, ausschnitt, nebeneinander, p):
                teile.append(p)
                nummern.append(n)
        if not teile:
            sys.exit("kein Ausschnitt entstanden")
        out = out or os.path.join(ROOT, "arbeit", f"buchkarte_{name}.jpg")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        je = NEBEN if nebeneinander else JE_BILD
        gruppen = [(teile[k:k + je], nummern[k:k + je]) for k in range(0, len(teile), je)]
        wurzel, endung = os.path.splitext(out)
        for k, (g, ns) in enumerate(gruppen):
            ziel = out if len(gruppen) == 1 else f"{wurzel}_{k + 1}{endung or '.jpg'}"
            bild.zusammensetzen(g, ziel, nebeneinander)
            print(ziel, "– Bilder", ", ".join(map(str, ns)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main(sys.argv[1:])
