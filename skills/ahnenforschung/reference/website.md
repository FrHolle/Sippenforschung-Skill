# Familien-Website – rein lokal, ohne Webspace

Die Website ist eine statische Astro-Website in `web/`. Sie wird **auf dem eigenen Rechner** gebaut und angesehen und
als Ordner weitergegeben (USB-Stick, ZIP, E-Mail). Es gibt bewusst **kein Deployment** (keine Vorlagen für Netlify,
Cloudflare, Docker, Apache oder nginx) und keinen Login – wer den Ordner hat, kann alles sehen. Läuft unter Linux und Windows.

## Seiten
Start (Einleitung, Zahlen, Wissenswertes, Karte, Linien, Ahnenfächer) · Geschichte · Wissenswertes · Linien und je Linie
eine Seite · Karte (Leaflet/OpenStreetMap) · Ahnenfächer (zoombar, Suche) · Vorfahren (nach Generationen, mit Konfession) ·
Personen (Fakten, Familie, Ahnentafel, Einträge mit Ausschnitt, Transkription und Übertragung) · Familien · Einträge (filterbar)
· Quelle je Eintrag · Offene Fragen (+ Archivanfragen) · Rechercheprotokoll · Suche (Pagefind).

## Befehle (im Ordner `web/`)
| Befehl | Was |
|---|---|
| `npm install` | einmalig (und nach Aktualisierung des Projekts) – lädt Astro, Leaflet, Pagefind |
| `npm run daten` | Daten aus `daten/` übernehmen (`tools/export_web.py`), Bilder kopieren, tote Links melden |
| `npm run build` | Website nach `web/dist/` bauen, Suchindex erzeugen |
| `npm run vorschau` | `daten` + `build` + lokaler Server → http://localhost:4321 (im Hintergrund starten; beenden mit Strg+C bzw. Prozess stoppen) |
| `npm run dev` | Entwicklungsserver mit sofortiger Aktualisierung (zum Gestalten) |
| `npm run offline` | `daten` + eigener Build mit eingebetteten Skripten → Ordner **`website/`** im Projekt, per Doppelklick nutzbar |

Nach jeder Datenänderung: `npm run daten && npm run build` (oder `npm run vorschau`). `ACHTUNG: toter Link` sofort beheben.
In Claude Desktop startet `.claude/launch.json` die Vorschau.

## Weitergeben ohne Webspace
1. Vorher `reference/datenschutz.md` mit dem Nutzer durchgehen.
2. `npm run offline` → `website/` (enthält `LIESMICH.txt`).
3. **Öffnen:** Doppelklick auf `website/index.html` (Firefox, Chrome, Edge, Safari; Linux und Windows).
   - Alles funktioniert ohne Server: Menü, Personen, Ahnenfächer, Einträge, Bilder, Karte mit Punkten und Namen.
   - **Nicht** ohne Server: die **Volltextsuche** (Browser sperren sie bei `file://`) und der **Kartenhintergrund**
     (OpenStreetMap liefert Kacheln nur mit Referer – geprüft: bei `file://` antwortet der Server mit „Access blocked“).
     Die Website zeigt dazu einen Hinweis.
   - Mit kleinem lokalem Server geht alles: im Ordner `website/` `python -m http.server 8000` (Windows: `py -m http.server 8000`),
     dann http://localhost:8000 öffnen. Oder `npm run vorschau` im Projekt. (Kartenkacheln brauchen Internet.)
4. **Teilen:** Ordner `website/` als ZIP packen (Windows: Rechtsklick → „Senden an → ZIP-komprimierter Ordner“, Linux:
   Dateimanager → „Komprimieren“) und per USB-Stick, E-Mail oder Cloud-Link der Familie schicken. Größe prüfen – E-Mail-Anhänge
   sind meist auf 20–25 MB begrenzt; bei vielen Bildern lieber USB-Stick. **Nur an Familie** – die Seiten enthalten
   Familiendaten und Ausschnitte aus Kirchenbüchern (Rechte der Archive; `datenschutz.md`). Versand macht der Nutzer selbst.
5. Aktualisieren: erneut `npm run offline` (ersetzt `website/`; fremde Dateien darin werden nicht überschrieben) und neu verteilen.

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

## Ahnenfächer als Poster
`python3 -I tools/ahnenfaecher.py arbeit/poster` → SVG und HTML (zum Drucken als PDF im Browser) und, wenn Chrome oder Edge
vorhanden ist, PNG. Unter Linux mit Firefox: HTML öffnen und „Drucken → als PDF speichern“.

## Gestalten
Farben und Schriften in `web/src/styles/global.css`, Seiten in `web/src/pages/`. Eigene Änderungen bleiben bei einer
Projektaktualisierung erhalten (Drei-Wege-Zusammenführung, siehe unten).

## Projekt aktualisieren (neue Skill-Version)
`python3 -I SKILL_DIR/tools/neues_projekt.py <projektordner>` – Daten bleiben unberührt; `web/` und `tools/` werden mit der
neuen Vorlage abgeglichen (unverändert → ersetzt, eigene Änderung und Vorlage gleich → belassen, sonst zeilenweise
zusammengeführt mit `git merge-file`). Konflikte bleiben unverändert und landen als Vorschlag in `arbeit/sicherung_<datum>/`;
nach manueller Übernahme `--erledigt <datei>`. Danach in `web/` `npm install` und `npm run daten`.

## Probleme
- `npm run daten` meldet „Node 22.12 oder neuer“ → Node aktualisieren (`installation.md`).
- „Kein Python 3.9+ gefunden“ (Windows) → Python installieren, Claude Code neu starten.
- Bilder fehlen → `kontrolle.py` (fehlende Ausschnitte), `npm run daten` erneut.
- Suche leer in der Vorschau → `npm run build` (Pagefind läuft nach dem Astro-Build).
