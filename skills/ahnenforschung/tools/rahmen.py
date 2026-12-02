#!/usr/bin/env python3
"""Markierungsrahmen – welche Stelle des Ausschnitts gelesen wurde (daten/markierungen.json).

Aufruf:
  rahmen.py <schluessel> x0,y0,x1,y1 [x0,y0,x1,y1 ...] [--notiz "Notiz"]
      Koordinaten sind Anteile von Breite und Höhe des Bildes ausschnitte/<schluessel>.jpg (0..1)
      Schreibt den Rahmen und erzeugt das Kontrollbild arbeit/rahmen_<schluessel>.jpg – IMMER ansehen, ob der
      Rahmen wirklich den ganzen gelesenen Eintrag umschließt (Name, Daten, Eltern, Randvermerke).
  rahmen.py <schluessel> --vorschau      erzeugt nur das Kontrollbild neu
"""
import glob, json, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "daten", "markierungen.json")


def magick():
    """Pfad zu ImageMagick; fehlt es, sofort mit verständlicher Meldung beenden."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 ohne magick; unter Windows ist convert.exe ein anderes Programm
    if not m:
        sys.exit("ImageMagick fehlt (Befehl magick). Bitte installieren (Linux: sudo apt install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick, danach Claude Code neu starten) und erneut ausführen.")
    return m


def preview(key, boxes):
    MAGICK = magick()
    src = os.path.join(ROOT, "ausschnitte", key + ".jpg")
    out = os.path.join(ROOT, "arbeit", f"rahmen_{key}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    w, h = (int(v) for v in subprocess.run([MAGICK, src + "[0]", "-format", "%w %h", "info:"],
                                            capture_output=True, text=True, check=True).stdout.split())
    cmd = [MAGICK, src, "-fill", "none", "-stroke", "#d7302a", "-strokewidth", str(max(3, w // 400))]
    for x0, y0, x1, y1 in boxes:
        cmd += ["-draw", f"rectangle {x0 * w:.0f},{y0 * h:.0f},{x1 * w:.0f},{y1 * h:.0f}"]
    subprocess.run(cmd + [out], check=True)
    return out


def main():
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    key = sys.argv[1]
    magick()   # ohne ImageMagick abbrechen, bevor der Rahmen geschrieben wird
    if not os.path.exists(os.path.join(ROOT, "ausschnitte", key + ".jpg")):   # Rahmen wird in den Ausschnitt gezeichnet
        sys.exit(f"Ausschnitt ausschnitte/{key}.jpg fehlt – zuerst erstellen (tools/ausschnitt.py), dann den Rahmen. Nichts geschrieben.")
    data = json.load(open(PATH, encoding="utf-8-sig")) if os.path.exists(PATH) else {}
    if sys.argv[2] == "--vorschau":
        print(preview(key, data.get(key, {}).get("rahmen", [])))
        return
    args, note = sys.argv[2:], ""
    if "--notiz" in args:
        i = args.index("--notiz")
        if i + 1 >= len(args):
            sys.exit('--notiz braucht einen Text, z. B. --notiz "rechter Rand unleserlich"')
        note = args[i + 1]
        args = args[:i] + args[i + 2:]
    try:
        boxes = [[round(float(v), 3) for v in a.split(",")] for a in args]
    except ValueError:
        sys.exit(f"Rahmen müssen Zahlen x0,y0,x1,y1 sein (Anteile 0..1, Dezimalpunkt), nicht {' '.join(args)}")
    if not boxes:
        sys.exit(__doc__)
    for b in boxes:
        if len(b) != 4 or not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1):
            sys.exit(f"Falscher Rahmen {b}: muss x0,y0,x1,y1 im Bereich 0..1 sein und x0<x1, y0<y1")
    data[key] = dict(rahmen=boxes, status="ok", notiz=note)
    with open(PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("geschrieben; bitte prüfen:", preview(key, boxes))


if __name__ == "__main__":
    main()
