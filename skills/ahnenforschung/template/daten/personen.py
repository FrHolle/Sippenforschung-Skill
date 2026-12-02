# Direkte Vorfahren nach Kekule-Nummern: 1 = Ausgangsperson (für die der Stammbaum gemacht wird),
# der Vater von Person n hat die Nummer 2n, die Mutter 2n+1. Also 2 = Vater, 3 = Mutter, 4–7 Großeltern, 8–15 Urgroßeltern …
#
# Jede Person:  nummer: dict(n="Vorname Nachname", y="1850–1910", st="doc", f=[...], r=[...], kon="ev", note="...")
#   n    Name; Frauen mit Geburtsnamen („Anna Maria Bauer“), bei unsicherer Lesung ein Fragezeichen („Rosina Haug (?)“)
#   y    Lebensjahre für Übersichten: "* 1931" (lebt / Tod unbekannt), "1850–1910", "um 1720–1785", "1680 – vor 1740"
#   st   Belegstand:  doc  = im Kirchenbuch/Register belegt (direkt vom Bild gelesen)
#                     prob = wahrscheinlich (Angaben passen, aber kein direkter Beleg)
#                     fam  = Angabe der Familie / aus einem Familiendokument
#                     mh   = nur aus einem fremden Stammbaum im Internet (MyHeritage, Ancestry, Geni …) – ungeprüft
#                     unk  = unbekannt (nur ein Platz im Stammbaum)
#   f    Fakten als kurze Sätze: "* 12.3.1873 Esslingen Hausnr. 4", "Weingärtner", "⚭ 28.1.1897 Plochingen, Anna Bauer", "† 14.5.1902"
#        (* Geburt/Taufe, ⚭ Heirat, † Tod/Begräbnis – daran erkennt die Website Heiraten und Orte für die Karte;
#        Zusatz hinter dem Ort immer nach einem Komma: "⚭ Datum Ort, Partner", "† Datum Ort, Ursache: Cholera")
#   r    Schlüssel der Einträge aus daten/eintraege.json, die die Person belegen
#   kon  Konfession (optional): ev, luth, ref, uniert, altluth, rk, jued, menn – hilft bei der Wahl des Archivs
#   note Notiz: warum unsicher, Widersprüche, woher die Angabe stammt
#   sex  nur bei Person 1: "M" oder "F" (bei den übrigen ergibt es sich aus der Nummer)
# Lebende: nur Name und Geburtsjahr (Datenschutz), note="Lebend – nur Grunddaten."
# Unbekannter Vater eines unehelichen Kindes: dict(n="Vater nicht genannt", st="unk", f=[], note="…")

P = {
}

# Linien = acht Zweige nach den Urgroßeltern (Nummern 8–15). Ausfüllen, sobald sie bekannt sind:
# 8: ("Rieger", "Ein Satz, wer sie waren und woher – erscheint auf der Website bei der Linie."),
LINIEN = {
}

# Verwandte außerhalb der direkten Linie (Geschwister, Onkel …): k = Nummer des Vorfahren, zu dem sie gehören.
# dict(k=16, n="Gottlob Rieger (1865–1920)", t="Bruder von Johann Georg. Schmied in …", r=["schluessel"])
NEBEN = [
]

# Widersprüche und offene Fragen (Website: „Offene Fragen“) als Paare (Frage, Antwort). Antwort beginnt mit
# „Gelöst: …“ (wird ausgeblendet), „Hypothese: …“ oder „Offen: …“. Steht auf der Website – nichts Sensibles.
# ("Wann wurde Johann Rieger geboren?", "Offen: Familie sagt 1850, in Esslingen 1848–1852 nicht gefunden.")
FRAGEN = [
]

# Hypothesen zur Herkunft einer Linie über die belegte Linie hinaus (erscheinen auf der Seite der Linie):
# dict(linie=8, titel="Hypothese: Rieger aus Mettingen", text="…", punkte=[("Johann Rieger", "Pate 1781…")], eintraege=["schluessel"])
HYPOTHESEN = [
]

# Ahnenschwund – Vorfahr mehrfach im Stammbaum (verwandte Eltern): {Alias: Hauptnummer}, z. B. {350: 140}
GLEICH = {}
