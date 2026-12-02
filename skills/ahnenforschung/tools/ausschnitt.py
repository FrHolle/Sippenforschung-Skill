#!/usr/bin/env python3
"""Ausschnitt eines Eintrags aus einem gespeicherten Seitenbild (aus beliebiger Quelle: Archion-Bildschirmfoto,
Matricula, FamilySearch, Foto aus dem Archiv, Scan eines Familiendokuments).

Aufruf:
  ausschnitt.py <seite.jpg> <schluessel> [x0,y0,x1,y1] [--kontrast]
      x0..y1 = Bereich des Eintrags als Anteile von Breite und Höhe der Seite (0..1); ohne Angabe die ganze Seite.
      Speichert quellen/<schluessel>.jpg (volle Auflösung) und ausschnitte/<schluessel>.jpg (max. 1800 px für die Website).
      --kontrast = verblasster Eintrag: Graustufen, Papier aufhellen, Schrift abdunkeln (in quellen/ und ausschnitte/).

Großzügig ausschneiden: den ganzen Eintrag samt Spaltenköpfen, Randvermerken und Unterschriften.
Braucht ImageMagick (Befehl `magick`).
"""
import glob, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Verblasste Bilder: hellste 35 % der Pixel (Papier) nach Weiß, dunkelste 2 % nach Schwarz. Richtet sich nach der
# Helligkeitsverteilung und wirkt deshalb auch neben dunklen vorgedruckten Linien.
KONTRAST = ["-colorspace", "Gray", "-contrast-stretch", "2%x35%"]


def magick():
    """Pfad zu ImageMagick; fehlt es, sofort mit verständlicher Meldung beenden."""
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # ImageMagick 6 ohne magick; unter Windows ist convert.exe ein anderes Programm
    if not m:
        sys.exit("ImageMagick fehlt (Befehl magick). Bitte installieren (Linux: sudo apt install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick, danach Claude Code neu starten) und erneut ausführen.")
    return m


def main():
    kontrast = "--kontrast" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--kontrast"]
    if len(args) < 2 or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    src, key = args[0], args[1]
    MAGICK = magick()
    full = os.path.join(ROOT, "quellen", key + ".jpg")
    small = os.path.join(ROOT, "ausschnitte", key + ".jpg")
    if os.path.abspath(src) in (os.path.abspath(full), os.path.abspath(small)):   # sonst würde die Eingabe überschrieben
        sys.exit(f"Eingabe {src} ist zugleich die Ausgabe – das Werkzeug würde sie überschreiben und eine spätere Korrektur "
                 "schnitte ein schon beschnittenes Bild. Den Ausschnitt aus dem Bild der ganzen Seite machen (arbeit/…); "
                 "gibt es nur diese Datei, zuerst nach arbeit/ kopieren und aus der Kopie ausschneiden.")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    os.makedirs(os.path.dirname(small), exist_ok=True)
    cmd = [MAGICK, src, "-auto-orient"]   # Handyfotos nach EXIF drehen (EXIF samt GPS löscht danach +profile, ICC-Profil bleibt)
    if len(args) > 2:
        x0, y0, x1, y1 = (float(v) for v in args[2].split(","))
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):   # bei Pixeln würde ImageMagick nur warnen und die ganze Seite speichern
            sys.exit(f"Bereich {args[2]} muss aus Anteilen 0..1 bestehen (x0 < x1, y0 < y1), nicht aus Pixeln – "
                     "z. B. 0.1,0.25,0.9,0.6 = von 10 % bis 90 % der Breite und von 25 % bis 60 % der Höhe.")
        w, h = (int(v) for v in subprocess.run([MAGICK, src + "[0]", "-auto-orient", "-format", "%w %h", "info:"],
                                                capture_output=True, text=True, check=True).stdout.split())
        cmd += ["-crop", f"{round((x1 - x0) * w)}x{round((y1 - y0) * h)}+{round(x0 * w)}+{round(y0 * h)}", "+repage"]
    if kontrast:
        cmd += KONTRAST
    subprocess.run(cmd + ["+profile", "!icc,*", "+set", "comment", "-quality", "90", full], check=True)
    subprocess.run([MAGICK, full, "-resize", "1800x1800>", "-quality", "85", small], check=True)
    print("gespeichert:", full, "und", small, "(Kontrast erhöht – in der Transkription vermerken)" if kontrast else "")


if __name__ == "__main__":
    main()
