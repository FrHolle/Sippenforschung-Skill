# Stand des Stammbaums und Arbeitsregeln

Diese Datei ist der Einstiegspunkt. Nach jedem Neustart (neues Gespräch, gekürzter Kontext) liest Claude sie zuerst,
dann das Ende von `rechercheprotokoll.md` und den Abschnitt „In Arbeit“.

## Für wen
- Ausgangsperson: (ergänzen – Name, Geburtsjahr und -ort)
- Wer mit Claude arbeitet und wie die Verständigung sein soll: (ergänzen)
- Herkunftsregionen und Konfessionen der Familie: (ergänzen – z. B. „Vater: Württemberg, ev.; Mutter: Oberschwaben, kath.“)
- Zugänge: (ergänzen – z. B. „Archion-Pass bis 31.3.“, „MyHeritage-Konto vorhanden“)

## Wo was steht
| Datei | Inhalt |
|---|---|
| `daten/personen.json` | Direkte Vorfahren nach Kekule-Nummer + Linien, Seitenverwandte, offene Fragen, Hypothesen. |
| `daten/eintraege.json` | Jeder verwendete Eintrag aus Kirchenbuch oder Register (Schlüssel = Bildname). |
| `daten/buecher.json` | Kirchenbücher und Register (Archiv, Signatur, Konfession, Link). |
| `daten/transkriptionen.json` | Transkription und Übertragung jedes Eintrags. |
| `daten/markierungen.json` | Rahmen – welche Stelle des Ausschnitts gelesen wird. |
| `daten/rechercheprotokoll.md` | Protokoll ALLER Suchen, auch der erfolglosen. |
| `daten/angaben_familie.md` | Was die Familie erzählt hat, Familiendokumente. |
| `daten/wissenswertes.md`, `daten/geschichte.md` | Texte für die Website. |
| `daten/archivanfragen.md` | Was sich nur im Archiv, beim Pfarramt oder Standesamt klären lässt. |
| `daten/orte.json`, `daten/dokumente.json`, `daten/web.json` | Karte, Familienfotos und -dokumente, Einstellungen der Website. |
| `ausschnitte/`, `quellen/` | Ausschnitte der Einträge für die Website (1800 px) und in voller Auflösung. |
| `dokumente/` | Familiendokumente und Fotos vom Nutzer (Originale). |
| `arbeit/` | Arbeitsdateien (Bildschirmfotos, Kontrollbilder) – nicht auf die Website. |
| `web/`, `website/` | Gestaltung der Website / fertige Website. `python3 -I tools/website.py` baut `website/` (Doppelklick auf `index.html`), mit `--vorschau` zusätzlich http://localhost:4321. Weitergeben: Ordner `website/`. |

## Regeln
1. Bevor ich etwas als neu melde, durchsuche ich `personen.json`, `eintraege.json` und `rechercheprotokoll.md` (Name, Ort, Jahr).
2. Eine Angabe ist „belegt“ (doc) nur, wenn ich sie direkt auf dem Bild gelesen habe. Lesungen von Helfern prüfe ich selbst.
3. Jede Suche (auch erfolglos) kommt ins `rechercheprotokoll.md`.
4. Unsichere Lesungen markiere ich mit (?) – ich ergänze nichts aus der Vorstellung.
5. Zu jedem neuen Eintrag: Ausschnitt (`tools/ausschnitt.py`), Rahmen (`tools/rahmen.py`) sowie Transkription und Übertragung.
6. Nach Datenänderungen `python3 -I tools/kontrolle.py` ausführen.
7. Archion, FamilySearch, Ancestry, MyHeritage: nur der Nutzer liest im Browser; ich arbeite mit seinen Bildschirmfotos.

## In Arbeit (laufend aktualisieren)
- (noch nichts)
