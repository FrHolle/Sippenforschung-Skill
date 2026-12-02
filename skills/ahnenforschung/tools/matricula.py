#!/usr/bin/env python3
"""Einzelne Kirchenbuchseiten von Matricula (data.matricula-online.eu) speichern – für Linux, macOS und Windows.
Ersetzt die früheren Bash-Skripte matricula_dl.sh / matricula_batch.sh.

Matricula zeigt vor allem katholische Kirchenbücher deutscher Bistümer (Passau, Münster, Paderborn, Regensburg,
Augsburg, Rottenburg-Stuttgart, Hildesheim, Limburg …) und die badischen Kirchenbuchduplikate des Landesarchivs
Baden-Württemberg (Übersicht in reference/archive.md). Die Bilder stehen unter CC BY-NC-ND; Matricula rät vom
Speichern großer Mengen ab – deshalb nur die Seiten speichern, die du wirklich liest.

Aufruf:
  matricula.py bild <bild-url> <zieldatei.jpg>
      Die Bildadresse (img.data.matricula-online.eu/…?csrf=…&ctrl=…) holst du aus dem Browser: Seite im Viewer
      öffnen, „Direkter Link zum Bild“ bzw. die Netzwerkanfragen des Browsers. Die Adresse läuft nach kurzer Zeit ab.
  matricula.py stapel <urldatei> <praefix>
      urldatei: Zeilen „<seitennummer> <bild-url>“ (aus dem Browser kopiert). Speichert <praefix>_<n>.jpg und eine
      Verkleinerung <praefix>_<n>_s.jpg (1900 px breit, braucht ImageMagick). Bereits vorhandene Dateien werden übersprungen.

Alles läuft über die Bremse (tools/bremse.py): höchstens 1 Bild alle 2 s; bei 403/429/503 oder Fehlerseite Ende.
Bei „kein Bild“ ist die Adresse meist abgelaufen – frische Adressen aus dem Browser holen.
"""
import glob, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bremse  # noqa: E402
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

REFERER = "https://data.matricula-online.eu/"


def magick():
    return (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
            or (os.name != "nt" and shutil.which("convert")))   # unter Windows ist convert.exe ein anderes Programm


def bild(url, ziel):
    if "matricula-online.eu" not in (bremse._host(url) or ""):
        sys.exit(f"Keine Matricula-Adresse: {url}")
    m = re.search(r"[?&]csrf=([^&]+)", url)
    cookie = f"shared_csrftoken={m.group(1)}" if m else None
    try:
        n = bremse.hole(url, ziel, referer=REFERER, cookie=cookie, nur_bild=True)
    except bremse.Gestoppt as e:
        print(e, file=sys.stderr)
        sys.exit(bremse.KODE)
    except Exception as e:  # noqa: BLE001 – HTTP-Fehler, kein Bild, Netz
        if os.path.exists(ziel) and os.path.getsize(ziel) == 0:
            os.remove(ziel)
        sys.exit(f"Matricula hat das Bild abgelehnt oder kein Bild geliefert ({e}) – frische Adresse aus dem Browser holen: {ziel}")
    print(f"gespeichert: {ziel} ({n // 1024} KB)")


def stapel(urldatei, praefix):
    zeilen = open(urldatei, encoding="utf-8-sig").read().replace('"', "").replace("\\n", "\n").splitlines()
    paare = [z.split(None, 1) for z in zeilen if re.match(r"^\d+\s+https", z.strip())]
    if not paare:
        sys.exit(f"In {urldatei} keine Zeilen „<seitennummer> <bild-url>“ gefunden.")
    m = magick()
    for n, url in paare:
        ziel = f"{praefix}_{n}.jpg"
        if not (os.path.exists(ziel) and os.path.getsize(ziel) > 0):
            try:
                bild(url.strip(), ziel)
            except SystemExit as e:
                if e.code not in (0, None):
                    print(f"Stapel endet bei Seite {n}.", file=sys.stderr)
                raise
        if m:
            subprocess.run([m, ziel, "-resize", "1900x", f"{praefix}_{n}_s.jpg"], check=True)
        else:
            print("ImageMagick fehlt – keine Verkleinerung erzeugt.")


def main(a):
    if len(a) == 3 and a[0] == "bild":
        return bild(a[1], a[2])
    if len(a) == 3 and a[0] == "stapel":
        return stapel(a[1], a[2])
    sys.exit(__doc__.strip())


if __name__ == "__main__":
    main(sys.argv[1:])
