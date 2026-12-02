# Familien-Website – rein lokal, ohne Webspace

Die Website ist ein Ordner statischer HTML-Seiten, gebaut von `tools/website.py` – **nur mit Python**, ohne Node.js,
ohne Internet und ohne Server. Sie wird **auf dem eigenen Rechner** gebaut und angesehen und als Ordner weitergegeben
(USB-Stick, ZIP, E-Mail). Es gibt bewusst **kein Deployment** (keine Vorlagen für Netlify, Cloudflare, Docker, Apache
oder nginx) und keinen Login – wer den Ordner hat, kann alles sehen. Läuft unter Linux, Windows und macOS.

## Seiten
Start (Einleitung, Zahlen, Wissenswertes, Karte, Linien, Ahnenfächer) · Geschichte · Wissenswertes · Linien und je Linie
eine Seite · Karte (Leaflet/OpenStreetMap) · Ahnenfächer (zoombar, Suche) · Vorfahren (nach Generationen, mit Konfession) ·
Personen (Fakten, Familie, Ahnentafel, Einträge mit Ausschnitt, Transkription und Übertragung) · Familien · Einträge (filterbar)
· Quelle je Eintrag · Offene Fragen (+ Archivanfragen) · Rechercheprotokoll · Suche (über alle Seiten, ohne Server).

## Befehle (im Projektordner)
| Befehl | Was |
|---|---|
| `python3 -I tools/website.py` | Daten aus `daten/` lesen, Bilder aufbereiten, alle Seiten nach **`website/`** schreiben, tote Links melden |
| `python3 -I tools/website.py --vorschau` | dasselbe und danach Vorschau unter http://localhost:4321 (**im Hintergrund** starten; läuft, bis man es beendet) |
| `python3 -I tools/website_daten.py` | nur die aufbereiteten Daten nach `arbeit/website_daten.json` (Seitenadressen, zum Nachsehen) |

Windows: `python -I -X utf8 tools/website.py …`. Nach jeder Datenänderung `website.py` erneut ausführen – eine laufende
Vorschau zeigt dann nach dem Neuladen im Browser den neuen Stand. `ACHTUNG: toter Link` sofort beheben.
In Claude Desktop startet `.claude/launch.json` die Vorschau (mit dem Python, mit dem das Projekt angelegt wurde).

Bauen dauert auch bei Hunderten Personen nur Sekunden; Bilder (Ausschnitte, Rahmen in voller Auflösung) werden in
`arbeit/website_bilder/` zwischengespeichert und nur bei Änderungen neu erzeugt.

## Weitergeben ohne Webspace
1. Vorher `reference/datenschutz.md` mit dem Nutzer durchgehen.
2. `python3 -I tools/website.py` → `website/` (enthält `LIESMICH.txt`).
3. **Öffnen:** Doppelklick auf `website/index.html` (Firefox, Chrome, Edge, Safari; Linux, Windows, macOS).
   - Alles funktioniert ohne Server und ohne Internet: Menü, Personen, Ahnenfächer, Einträge, Bilder, **Suche**,
     Karte mit Punkten und Namen. (Alle Links sind relativ, Skripte sind normale `<script>`-Dateien ohne Module.)
   - **Nur der Kartenhintergrund** braucht Internet und einen kleinen Server (OpenStreetMap liefert Kacheln nur mit
     Referer – bei `file://` antwortet der Server mit „Access blocked“). Die Website zeigt dazu einen Hinweis.
     Mit Server: im Ordner `website/` `python -m http.server 8000` (Windows: `py -m http.server 8000`), dann
     http://localhost:8000 öffnen – oder `website.py --vorschau` im Projekt.
4. **Teilen:** Ordner `website/` als ZIP packen (Windows: Rechtsklick → „Senden an → ZIP-komprimierter Ordner“, Linux:
   Dateimanager → „Komprimieren“) und per USB-Stick, E-Mail oder Cloud-Link der Familie schicken. Größe prüfen – E-Mail-Anhänge
   sind meist auf 20–25 MB begrenzt; bei vielen Bildern lieber USB-Stick. **Nur an Familie** – die Seiten enthalten
   Familiendaten und Ausschnitte aus Kirchenbüchern (Rechte der Archive; `datenschutz.md`). Versand macht der Nutzer selbst.
5. Aktualisieren: erneut `website.py` (ersetzt den Inhalt von `website/`; einen Ordner, der nicht von `website.py` stammt –
   erkennbar an der Datei `.familienchronik` –, überschreibt es nicht) und neu verteilen.

## `daten/web.json`
```json
{
 "titel": "Familienchronik Rieger",
 "beschreibung": "Ein Satz für Vorschau und Suchmaschinen (die Seiten sind ohnehin noindex).",
 "fusszeile": "Erforscht in Kirchenbüchern und Standesamtsregistern",
 "kontakt": {"name": "Lena", "email": ""},
 "startseite": {"ueberschrift": "…", "absaetze": ["…", "…"], "foto": "foto_hochzeit_1919", "foto_beschreibung": "…"},
 "geschichte": {"menu": "Geschichte der Rieger", "linie": 8, "schaltflaeche": "Geschichte lesen"},
 "wissenswertes_auf_startseite": [{"titel": "…", "text": "…"}],
 "sensibel_freigegeben": ["Textstück, das der Nutzer ausdrücklich freigegeben hat"]
}
```
- `kontakt.email` erscheint auf „Offene Fragen“ – nur, wenn der Nutzer das will.
- `startseite.foto` = Schlüssel eines Bildes in `ausschnitte/` (über `ausschnitt.py` aus `dokumente/` übernehmen).
- Texte veralten nach größeren Runden – Startseite und Wissenswertes dann prüfen.

## Texte in Markdown
`geschichte.md`, `wissenswertes.md`, `rechercheprotokoll.md` und `archivanfragen.md` werden mit einem kleinen eingebauten
Markdown umgesetzt: Überschriften `##`, Absätze, Listen `-`/`1.`, Tabellen `| a | b |`, Zitate `>`, `**fett**`, `*kursiv*`,
Links `[Text](/person/slug/)`, Bilder `![Text](/img/schluessel.jpg)`. HTML im Text wird nicht ausgeführt, sondern als Text
gezeigt. Links auf Seiten der Website immer mit `/…/` schreiben – `website.py` macht sie relativ.

## Ahnenfächer als Poster
`python3 -I tools/ahnenfaecher.py arbeit/poster` → SVG und HTML (zum Drucken als PDF im Browser) und, wenn Chrome oder Edge
vorhanden ist, PNG. Unter Linux mit Firefox: HTML öffnen und „Drucken → als PDF speichern“.

## Gestalten
- Farben, Schriften, Abstände: `web/stil.css`.
- Verhalten (Karte, Fächer, Suche, Menü, Filter): `web/skripte/*.js`; Kartenbibliothek: `web/leaflet/` (Leaflet 1.9.4, BSD-Lizenz).
- Aufbau der Seiten: in `tools/website.py` (Python, eine Methode je Seitentyp).
Alles in `web/` und `tools/` wird bei einer Projektaktualisierung mit der neuen Vorlage zusammengeführt (siehe unten);
eigene Dateien, die man in `web/` dazulegt (z. B. ein Foto für die Startseite), kopiert `website.py` mit in die Website.

## Projekt aktualisieren (neue Skill-Version)
`python3 -I SKILL_DIR/tools/neues_projekt.py <projektordner>` – Daten bleiben unberührt; `web/` und `tools/` werden mit der
neuen Vorlage abgeglichen (unverändert → ersetzt, eigene Änderung und Vorlage gleich → belassen, sonst zeilenweise
zusammengeführt mit `git merge-file`). Konflikte bleiben unverändert und landen als Vorschlag in `arbeit/sicherung_<datum>/`;
nach manueller Übernahme `--erledigt <datei>`. Danach `python3 -I tools/website.py`.

## Probleme
- „Ordner web/ mit stil.css fehlt“ → Projekt mit `neues_projekt.py` aktualisieren.
- „website/ enthält Dateien, die nicht von hier stammen“ → Ordner umbenennen oder leeren (vorher fragen, was darin ist).
- „Port 4321 ist belegt“ → die Meldung nennt den Titel der Website, die dort läuft. Ist es dieses Projekt: Browser neu
  laden. Ist es ein anderes (etwa das Beispiel): jene Vorschau beenden, sonst zeigt localhost:4321 die falsche Familie;
  notfalls `--vorschau --port 8000`.
- Bilder fehlen → `kontrolle.py` (fehlende Ausschnitte), `website.py` erneut.
- Fehler in `daten/personen.json` → `python3 -I tools/stamm.py` nennt Zeile und Spalte (`daten.md`).
