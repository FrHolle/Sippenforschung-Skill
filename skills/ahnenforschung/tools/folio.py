#!/usr/bin/env python3
"""Folio oder Seite → Bildnummer: Schätzung aus einigen Paaren, die du im Buch schon gesehen hast.

Aufruf:
  folio.py <bild>=<folio> [<bild>=<folio> …] <gesuchtes folio> [<gesuchtes folio> …] [--pagina]
      folio: 12 oder 12r = Vorderseite (recto) von Blatt 12, 12v = Rückseite (verso); mit --pagina sind es
      Seitenzahlen (Paginierung), keine Blattzahlen.
      Beispiel: folio.py 14=5r 31=13v 52=24r 9v 20r  → geschätzte Bildnummer für Blatt 9v und 20r

Öffne 2–3 Bilder in verschiedenen Teilen des Buchs (bei Büchern, die nach Orten geführt sind, im Abschnitt dieses Orts),
notiere die Paare bild=folio, und das Werkzeug rechnet die Bildnummer linear zwischen den nächsten bekannten Punkten aus –
ein Versatz, der sich im Buch ändert (eingeklebte Blätter, fehlende Aufnahmen, Ortsabschnitte), stört so nicht, solange
es ein Paar vor und nach der gesuchten Stelle gibt. Außerhalb der bekannten Punkte verlängert es den nächsten Abschnitt
und warnt. Das Ergebnis ist eine Schätzung: die Blattnummer immer auf dem Bild prüfen.
Paare aus Abschnitten mit eigener Zählung nicht mischen – jeden Abschnitt getrennt rechnen.
Ohne Netz, schreibt nichts.
"""
import re, sys

FOLIO = re.compile(r"(\d+)\s*([rv]?)", re.I)


def reihenfolge(text, pagina=False):
    """Position der Seite im Buch: Folio n r = 2n, n v = 2n + 1; Seite (Pagina) p = p."""
    m = FOLIO.fullmatch(text.strip())
    if not m or (pagina and m.group(2)):
        raise ValueError(text)
    n = int(m.group(1))
    return n if pagina else 2 * n + (m.group(2).lower() == "v")


def schaetzung(paare, ziel):
    """(Bild, Hinweis) für Position ziel aus Paaren [(Position, Bild)], nach Position sortiert."""
    if len(paare) == 1:   # nur ein Punkt: Doppelseite = 2 Seiten pro Bild (häufigster Fall bei Buchscans)
        p, s = paare[0]
        return s + (ziel - p) / 2, "nur ein Paar – rechne mit 2 Seiten pro Bild (Doppelseite); bitte ein zweites ergänzen"
    for (p0, s0), (p1, s1) in zip(paare, paare[1:]):
        if p0 <= ziel <= p1:
            return s0 + (s1 - s0) * (ziel - p0) / (p1 - p0), ""
    (p0, s0), (p1, s1) = paare[:2] if ziel < paare[0][0] else paare[-2:]
    rand = paare[0][0] if ziel < paare[0][0] else paare[-1][0]
    return s0 + (s1 - s0) * (ziel - p0) / (p1 - p0), f"außerhalb der bekannten Punkte (um {abs(ziel - rand)} Seiten) – ein näheres Paar ergänzen"


def main(argv):
    for s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    pagina = "--pagina" in argv
    argv = [a for a in argv if a != "--pagina"]
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    bekannt, gesucht = [], []
    try:
        for a in argv:
            if "=" in a:
                s, f = a.split("=", 1)
                bekannt.append((reihenfolge(f, pagina), int(s), f.strip()))
            else:
                gesucht.append((reihenfolge(a, pagina), a))
    except ValueError as e:
        sys.exit(f"verstehe „{e}“ nicht – Paare als bild=folio schreiben (14=5r, 31=13v), gesuchtes Folio als 30r"
                 + (" (mit --pagina nur Seitenzahlen, ohne r/v)" if pagina else ""))
    if not bekannt or not gesucht:
        sys.exit("brauche mindestens ein Paar bild=folio und mindestens ein gesuchtes Folio (folio.py -h)")
    bekannt.sort()
    for (p0, s0, f0), (p1, s1, f1) in zip(bekannt, bekannt[1:]):
        if p0 == p1 and s0 != s1:
            sys.exit(f"Folio {f0} steht bei zwei Bildern ({s0} und {s1}) – Paare korrigieren")
        if s1 < s0:
            print(f"ACHTUNG: Bild {s1} ({f1}) liegt vor Bild {s0} ({f0}) – anderer Abschnitt mit eigener Zählung "
                  "oder Tippfehler? Abschnitte getrennt rechnen.")
    punkte = [(p, s) for p, s, _ in bekannt]
    for p, text in gesucht:
        s, hinweis = schaetzung(punkte, p)
        n = round(s)
        spanne = "" if abs(s - n) < 0.25 else f" (zwischen {int(s)} und {int(s) + 1})"
        print(f"{'Seite' if pagina else 'Folio'} {text} → Bild ≈ {n}{spanne}" + (f"  – {hinweis}" if hinweis else ""))
    print("Schätzung – die Blattnummer auf dem Bild prüfen; passt sie nicht, dieses Paar ergänzen und neu rechnen.")


if __name__ == "__main__":
    main(sys.argv[1:])
