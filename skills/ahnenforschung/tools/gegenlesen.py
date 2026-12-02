#!/usr/bin/env python3
"""Lesung prüfen (z. B. nach einem Helfer): Ausschnitt des Eintrags, geteilt in zwei gut lesbare Hälften à 1900 px.
Aufruf: gegenlesen.py <seite.jpg> x0,y0,x1,y1 <praefix> [v] [--kontrast]
        (v = waagerecht teilen; --kontrast = verblasster Eintrag)
"""
import glob, os, shutil, subprocess, sys
if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def magick():   # fehlt ImageMagick, sofort mit verständlicher Meldung beenden
    m = (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
         or (os.name != "nt" and shutil.which("convert")))   # IM6 ohne magick; unter Windows ist convert.exe ein anderes Programm
    if not m:
        sys.exit("ImageMagick fehlt (Befehl magick). Bitte installieren (Linux: sudo apt install imagemagick, "
                 "Windows: winget install ImageMagick.ImageMagick, danach Claude Code neu starten) und erneut ausführen.")
    return m


MAGICK = magick()
K = "--kontrast" in sys.argv
A = [a for a in sys.argv[1:] if a != "--kontrast"]
f, box, pre = A[0:3]
mode = A[3] if len(A) > 3 else "h"
W, H = map(int, subprocess.run([MAGICK, f + "[0]", "-format", "%w %h", "info:"], capture_output=True, text=True).stdout.split())
x0, y0, x1, y1 = map(float, box.split(","))
if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
    sys.exit(f"Bereich {box} muss aus Anteilen 0..1 bestehen (x0 < x1, y0 < y1), nicht aus Pixeln.")
if mode == "v":
    ym = (y0 + y1) / 2
    parts = [(x0, y0, x1, ym + 0.02), (x0, ym - 0.02, x1, y1)]
else:
    xm = (x0 + x1) / 2
    parts = [(x0, y0, xm + 0.02, y1), (xm - 0.02, y0, x1, y1)]
os.makedirs(os.path.dirname(os.path.abspath(pre)), exist_ok=True)   # Ausgabeordner (arbeit/pruefen/…) muss nicht existieren
for i, (a, b, c, d) in enumerate(parts):
    o = f"{pre}_{i}.jpg"
    subprocess.run([MAGICK, f, "-crop", "%dx%d+%d+%d" % ((c - a) * W, (d - b) * H, a * W, b * H), "+repage",
                    *(["-colorspace", "Gray", "-contrast-stretch", "2%x35%"] if K else []), "-resize", "1900x", o])
    print(o)
