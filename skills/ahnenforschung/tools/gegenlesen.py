#!/usr/bin/env python3
"""Lesung prüfen (z. B. nach einem Helfer): Ausschnitt des Eintrags, geteilt in zwei gut lesbare Hälften à 1900 px.
Aufruf: gegenlesen.py <seite.jpg> x0,y0,x1,y1 <praefix> [v] [--kontrast]
        (v = waagerecht teilen; --kontrast = verblasster Eintrag)
"""
import os, sys
if len(sys.argv) < 4 or sys.argv[1] in ("-h", "--help"):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild  # noqa: E402 – Pillow oder ImageMagick

bild.brauche()
K = "--kontrast" in sys.argv
A = [a for a in sys.argv[1:] if a != "--kontrast"]
f, box, pre = A[0:3]
mode = A[3] if len(A) > 3 else "h"
x0, y0, x1, y1 = map(float, box.split(","))
if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
    sys.exit(f"Bereich {box} muss aus Anteilen 0..1 bestehen (x0 < x1, y0 < y1), nicht aus Pixeln.")
if mode == "v":
    ym = (y0 + y1) / 2
    parts = [(x0, y0, x1, ym + 0.02), (x0, ym - 0.02, x1, y1)]
else:
    xm = (x0 + x1) / 2
    parts = [(x0, y0, xm + 0.02, y1), (xm - 0.02, y0, x1, y1)]
parts = [tuple(min(1.0, max(0.0, v)) for v in t) for t in parts]   # Überlappung nicht über den Bildrand
os.makedirs(os.path.dirname(os.path.abspath(pre)), exist_ok=True)   # Ausgabeordner (arbeit/pruefen/…) muss nicht existieren
for i, (a, b, c, d) in enumerate(parts):
    o = f"{pre}_{i}.jpg"
    bild.ausschnitt(f, o, (a, b, c, d), kontrast=K, breite=1900)
    print(o)
