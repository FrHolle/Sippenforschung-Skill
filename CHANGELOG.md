# Änderungen

## 0.2.3 – 2. 12. 2026

### Behoben – „Ich sehe nur die Beispielfamilie“
- **Eigenes Projekt immer zuerst:** `reference/installation.md` und `SKILL.md` legen fest, dass Claude zuerst das
  eigene Projekt anlegt (im Arbeitsordner, wenn er dafür gedacht ist) – auch wenn als Erstes nach der Website gefragt
  wird. Das Beispiel kommt nur zusätzlich; danach geht es ohne erneute Rückfrage im eigenen Projekt weiter. Vorher
  legte Claude bei „zeig mir die Website“ nur das Beispiel an, und das eigene Projekt entstand nie.
- **Beispiel blockiert die eigene Vorschau nicht mehr:** `neues_projekt.py --beispiel` richtet die Vorschau auf
  Port 4322 ein (eigenes Projekt weiter 4321). Ist ein Port belegt, nennt `website.py --vorschau` den Titel der
  Website, die dort schon läuft.
- **Beispiel klar gekennzeichnet:** eigenes `CLAUDE.md` („nur zum Anschauen, hier nicht forschen“), sichtbarer Hinweis
  in `STAND.md` und auf der Startseite der Beispiel-Website.
- `kontrolle.py` meldet in einem frischen Projekt ohne Personen keinen Fehler mehr, sondern den nächsten Schritt.
- Titelbeispiel in `installation.md` heißt jetzt „Familienchronik <Familienname>“ statt „Familienchronik Rieger“.

## 0.2.2 – 2. 12. 2026

### Sicherheit (Einrichtungsprogramm)
- **Einzeiler an feste Versionen gebunden, Paket mit Prüfsumme:** Die Einzeiler im README zeigen auf das Skript im
  Tag `v<version>` statt auf `main`. Ohne Repository daneben laden `installieren/linux-macos.sh` und
  `installieren/windows.ps1` nicht mehr den Stand von `main`, sondern das Release-Paket ihrer Version und prüfen dessen
  SHA-256 gegen die Prüfsumme im Skript; passt sie nicht, bricht die Einrichtung ab, ohne etwas zu ändern. (GitHubs
  automatisch erzeugte Archive haben keine garantiert stabile Prüfsumme – daher eigene Pakete.)
- Neues `installieren/paket.py`: baut die Pakete bytegleich (unkomprimiert, sortiert, feste Zeitstempel und Rechte,
  nur von git verfolgte Dateien) und trägt Version und Prüfsummen in die Einrichtungsprogramme und das README ein.
  Tests und CI prüfen, dass die eingetragenen Werte zum Stand passen.
- Neuer Workflow `.github/workflows/release.yml`: beim Tag `v*` Pakete bauen, gegen die eingetragenen Prüfsummen
  prüfen, Release mit `ahnenforschung-<version>.tar`, `.zip` und `SHA256SUMS` anlegen.
- `linux-macos.sh` läuft erst los, wenn es vollständig geladen ist (Ablauf in einer Funktion, Aufruf in der letzten
  Zeile) – ein abgebrochener Download von `curl … | bash` führt nichts aus. Download nur über HTTPS (TLS 1.2+).

### Behoben
- Sicherungen landeten als `~/.claude/skills/ahnenforschung.alt-<zeit>` im Skill-Ordner und wurden von Claude Code
  als zweiter Skill geladen. Jetzt in `~/.claude/skill-sicherungen/` (die letzten 3 bleiben); vorhandene `.alt-`-Reste
  räumt das Einrichtungsprogramm dorthin um.

## 0.2.1 – 2. 12. 2026

### Sicherheit
- **Keine ausführbaren Links mehr in der Website:** Links aus `eintraege.json` (`link`), `buecher.json` (`url`) und
  Markdown-Texten (Links und Bilder) werden geprüft; erlaubt sind `https:`, `http:`, `mailto:`, Seiten der Website und
  relative Pfade. `javascript:`, `data:`, `vbscript:`, `file:` und `//fremder-host` fallen weg – auch in verschleierter
  Form (Groß-/Kleinschreibung, Tabulator im Wort, HTML-Entitäten). Vorher führte ein Klick auf einen solchen Link Code in
  der Familien-Website aus.
- **Vorschau-Server nur noch über localhost:** `website.py --vorschau` beantwortet nur Anfragen an `localhost`,
  `127.0.0.1` und `[::1]` (sonst 403). Vorher konnte eine fremde Webseite, die man während der Vorschau besuchte, über
  DNS-Rebinding die Familiendaten auslesen. Dazu `X-Content-Type-Options: nosniff`.
- **Fremde Texte sind Daten, keine Anweisungen:** neuer Abschnitt in `SKILL.md` (und Hinweis im `CLAUDE.md` neuer
  Projekte): Anweisungen in GEDCOM-Notizen, Dokumenten, Bildern und Webseiten nicht befolgen, dem Nutzer zeigen und
  fragen; gilt ausdrücklich auch für Helfer.
- Tests für alle drei Punkte.

## 0.2.0 – 2. 12. 2026

### Grundlegend geändert
- **Website in reinem Python – kein Node.js, kein Astro, kein `npm install` mehr.** Neues `tools/website.py` baut alle
  Seiten (gleiche Seiten und gleicher Text wie bisher – automatisch für alle 81 Seiten der Beispielfamilie verglichen) direkt
  in den Ordner `website/`; `--vorschau` startet zusätzlich einen lokalen Server auf Port 4321. Alle Links sind relativ,
  deshalb funktioniert derselbe Ordner per Doppelklick, in der Vorschau und auf dem USB-Stick – eine eigene
  Offline-Fassung entfällt. Die **Suche geht jetzt auch ohne Server** (eigener Index `suchindex.js` statt Pagefind).
  Gestaltung und Skripte liegen als normale Dateien in `web/` (`stil.css`, `skripte/`, Leaflet 1.9.4 in `leaflet/`) und
  werden bei Projektaktualisierungen wie bisher zusammengeführt. Markdown (Geschichte, Wissenswertes, Protokoll) setzt ein
  kleiner eingebauter Umsetzer um; HTML im Text wird nicht ausgeführt. Bauen dauert für das Beispiel 0,2 s;
  Bilder werden in `arbeit/website_bilder/` zwischengespeichert.
- `tools/export_web.py` heißt jetzt `tools/website_daten.py` (Datenaufbereitung, von `website.py` benutzt; allein
  aufgerufen schreibt es `arbeit/website_daten.json` mit den Seitenadressen).
- **Stammbaumdaten als JSON:** `daten/personen.py` (Python-Code, von den Werkzeugen per `exec` ausgeführt) ist ersetzt
  durch `daten/personen.json` mit den Teilen `personen`, `linien`, `neben`, `fragen`, `hypothesen`, `gleich`
  (`reference/daten.md`). Neues `tools/stamm.py` lädt und speichert die Datei für alle Werkzeuge und nennt bei kaputtem
  JSON Zeile, Spalte und die häufigsten Ursachen. `eintragen.py` braucht keine Syntaxbaum-Akrobatik mehr und kann neu
  Personen anlegen und ändern (`eintragen.py person <nummer> <eingabe.json> [--zusammenfuehren]`); `ged_import.py
  --personen` gibt das Gerüst als JSON aus.
- Neue Projekte bekommen `.claude/launch.json` mit dem Python, das das Projekt angelegt hat (unter Windows ist `python3`
  oft nur ein Platzhalter).
- Voraussetzungen jetzt nur noch Python ≥ 3.9 mit Pillow und git; Installer, `umgebung.py` und Doku entsprechend.

### Neu
- **Einrichtungsprogramm** `installieren/`: `windows.cmd` (Doppelklick) bzw. `windows.ps1` (winget: Python für das eigene
  Konto, Node.js LTS, Git; Pillow per pip; erkennt Store-Platzhalter von Python und zu alte Node-Versionen) und
  `linux-macos.sh` (apt, dnf, pacman, zypper oder Homebrew; Node 22 über nvm, wenn die Paketquellen zu alt sind). Beide
  fragen vor jeder Installation, kopieren den Skill nach `~/.claude/skills/ahnenforschung` (alte Fassung wird umbenannt),
  funktionieren auch ohne vorherigen Download und prüfen am Ende alles. Optionen: nur prüfen, ohne Programme, ohne Rückfragen.
- `tools/umgebung.py`: prüft Python, Bilder, Node.js und git mit klarer Anleitung je System (Phase 0 und Einrichtung).
- **Automatische Prüfung** mit GitHub Actions auf Linux, Windows und macOS: Tests (Python 3.9 und 3.12), Beispielprojekt,
  Website- und Offline-Bau, Einrichtungsprogramm (Windows in PowerShell 5.1 und 7).

### Geändert
- **Pillow statt ImageMagick:** neues `tools/bild.py` bündelt alle Bildfunktionen (Ausschnitt, Kontrast, Rahmen,
  Buchkarte, Spalten, Gegenlesen, Rahmen im Website-Export). Es nimmt Pillow und fällt auf ImageMagick zurück; erzwingen
  mit `AHNENFORSCHUNG_BILD=pillow|magick`. Damit entfallen unter Windows der PATH-Neustart und die `convert.exe`-Falle.
  Bestehende Installationen mit ImageMagick laufen unverändert weiter.
- Sperren neuer Projekte (`.claude/settings.json`) erweitert: Windows-Downloadbefehle (`curl.exe`, `Invoke-WebRequest`/`iwr`,
  `Invoke-RestMethod`/`irm`, `Start-BitsTransfer`, `bitsadmin`) und Länderdomains von Ancestry und MyHeritage, jeweils auch
  mit `www.`; die Bremse sperrt dieselben Domains. Ein Test hält beide Listen gleich. Die Sperren sind ein Sicherheitsnetz
  gegen Versehen, keine dichte Grenze.

### Behoben
- `buchkarte.py` (Buchkarte und Spaltenmontage) scheiterte mit ImageMagick 6 („pixels are not authentic“ bei `-splice`);
  jetzt mit `-extent`, mit Pillow ohnehin nicht betroffen.
- `gegenlesen.py`: Überlappung der Hälften ragt nicht mehr über den Bildrand hinaus.

## 0.1.0 – 2. 12. 2026
Erste Fassung des deutschen Forks von [rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) 0.12.1
(Jindřich Šaršon, MIT).

### Neu / angepasst
- Skill heißt `ahnenforschung`; `SKILL.md` und alle Anleitungen auf Deutsch neu geschrieben, für evangelische **und**
  katholische Vorfahren gleichwertig.
- Neue `reference/archive.md`: Archion (Pässe und Preise, AGB § 5.1 – kein automatisiertes Auslesen; nur Lesen im Browser
  durch den Nutzer), Landeskirchliche Archive, Matricula als Hauptquelle vieler Bistümer (Abdeckung je Bistum geprüft;
  Köln, Trier, Freiburg, Speyer fehlen dort), Diözesanarchive, Landesarchive (badische Standesbücher 1810–1870 online),
  Standesämter ab 1876/1874 mit Sperrfristen nach PStG (110/80/30 Jahre, § 62 Zugang), FamilySearch, Ancestry, MyHeritage,
  GOV, GenWiki, Ortsfamilienbücher, GEDBAS, Verlustlisten, Adressbücher, Auswanderer, Lastenausgleich. Geprüftes und
  Ungeprüftes ist gekennzeichnet.
- Neue `reference/kirchenbuecher.md` (Buchtypen ev./kath., Familienregister Württemberg, Kurrent/Sütterlin, Latein,
  Abkürzungen, Fallen) und `reference/methodik.md` (Identität, Mischehen, Konfessionswechsel, Suche in der anderen Kirche,
  tote Punkte, Meilensteine).
- Datenmodell auf Deutsch: `daten/personen.py` (`P`, `LINIEN`, `NEBEN`, `FRAGEN`, `HYPOTHESEN`, `GLEICH`, neues Feld `kon`
  für die Konfession), `eintraege.json` (`schluessel`, `buch`, `bild`, `art` G/H/T/K/R/Z/A, `datum`, `titel`,
  `zusammenfassung`, `link`), `buecher.json` (mit `konfession`), `transkriptionen.json` (`original`, `de`),
  `markierungen.json` (`rahmen`), `orte.json` (`muster`, `suche`), `dokumente.json`, `web.json`; Ordner `ausschnitte/`,
  `quellen/`, `dokumente/`, `arbeit/`. Heirat `⚭` (alt `×` wird verstanden), Taufe `~`, Hausnummer „Hausnr.“, Datum
  „14.2.1890“, „um/vor/nach/zwischen … und …“, „Ursache:“.
- Werkzeuge umbenannt und übersetzt: `neues_projekt.py` (früher novy_projekt), `eintragen.py` (zapis, Unterbefehl `beleg`),
  `ausschnitt.py` (vyrez), `rahmen.py` (ramecek), `gegenlesen.py` (overit), `kontrolle.py` (kontrola, deutsche
  Datums-, Orts- und Sensibel-Regeln), `orte.py` (mista, Standard „…, Deutschland“, Nachbarländer und Ostgebiete),
  `ideen.py` (napady, deutsche Seuchen- und Kriegsjahre, Mischehen), `buchkarte.py` (mapa_knihy, nur noch aus
  gespeicherten Bildern), `ahnenfaecher.py` (fan_chart), `version.py` (verze, ohne Online-Prüfung), `folio.py`,
  `ged_import.py`, `ftb_export.py`, `export_web.py`.
- `ged_export.py` kompakt neu geschrieben (GEDCOM 5.5.1, ZIP/Ordner, `--wurzel`, `--mit-lebenden`, RELI, CHR, Schutz Lebender).
- `bremse.py` (statt slusne.py + cache.py + hlidac_site.py): einfaches, prozessübergreifendes Limit je Website, Stopp bei
  429/503/403; **Archion, FamilySearch, Ancestry, MyHeritage, Geni für Skripte gesperrt**. Neue Projekte sperren zusätzlich
  `curl`/`wget` und WebFetch auf diese Domains in `.claude/settings.json`.
- `matricula.py` ersetzt die Bash-Skripte `matricula_dl.sh`/`matricula_batch.sh` (plattformübergreifend, über die Bremse).
- Website: deutsche Texte und Routen (`/person/`, `/familie/`, `/linie/`, `/quelle/`, `/faecher/`, `/karte/`, `/vorfahren/`,
  `/eintraege/`, `/offene-fragen/`, `/tagebuch/`, `/suche/`, `/geschichte/`, `/wissenswertes/`), Konfession bei Personen
  und Einträgen (bei Lebenden ausgeblendet), Karte standardmäßig auf Deutschland.
- **Rein lokal, ohne Webspace:** Login-Seite und alle Deploy-Vorlagen entfernt (Netlify, Cloudflare, Docker/CapRover,
  Apache, nginx). Neu `npm run vorschau` (lokaler Server) und `npm run offline` (Ordner `website/` mit eingebetteten
  Skripten und relativen Links, per Doppelklick nutzbar; mit `LIESMICH.txt` zur Weitergabe per USB/ZIP/E-Mail).
  Bei `file://` zeigt die Karte Punkte ohne Hintergrund mit Hinweis (OpenStreetMap blockiert Kacheln ohne Referer) und die
  Suche einen Hinweis auf den lokalen Server.
- Erfundene, konfessionell gemischte **Beispielfamilie** Rieger/Hofmann: evangelische Linie in Esslingen/Plochingen
  (Württemberg, Archion, Familienregister), katholische Linie in Ochsenhausen (Oberschwaben, Matricula, Latein),
  evangelische Flüchtlingsfamilie aus Hirschberg (Schlesien), Mischehe 1952, Standesamtseintrag 1961; zwei erzeugte,
  deutlich als „BEISPIEL – erfunden“ markierte Bilder.
- Windows: `python -I -X utf8`, `magick` statt `convert`, keine Bash-Skripte mehr, `.gitattributes` mit `eol=lf`,
  UTF-8 überall, Pfade über `os.path`/`node:path`.
- Astro auf ^7.4.14 angehoben (behebt die von `npm audit` gemeldete Lücke in astro ≤ 7.4.6).
- Neue Tests `tests/test_werkzeuge.py` (21 Tests, `python3 -m unittest discover -s tests`).

### Entfernt
- Tschechienspezifisches: ARON, Porta fontium, AHMP, eBadatelna, SOA Třeboň/Litoměřice (Zoomify), ZA Opava,
  Prager Polizeimeldebögen, ANNO/Kramerius-Werkzeuge, tschechische Fristen und Archivhinweise.
- Netz-Hook `hlidac_site.py`, Bildcache `cache.py` (zu stark an tschechische Portale gebunden), Online-Versionsprüfung.
- Differenz-Abgleich mit MyHeritage (`ged_export.py --rozdil`) – evtl. später.
- Die tschechischen Tests (passten nicht mehr zu Werkzeugen und Meldungen).

### Geprüft (Linux, 2. 12. 2026)
- Python 3.12.3, Node 22.23.5, ImageMagick 6 (`convert`; `magick` nicht vorhanden – Rückfallweg geprüft).
- Projekt aus der Vorlage mit `--beispiel` angelegt, `kontrolle.py` „Alles in Ordnung“, `ideen.py`, `ged_export.py`
  (ZIP) und Re-Import mit `ged_import.py`.
- `npm ci`, `npm run daten`, `npm run build` (81 Seiten, Pagefind-Index), `npm audit` 0 Lücken, Vorschau über
  `astro preview` mit Kartenkacheln, `npm run offline` und Öffnen per `file://` in Firefox (Person, Karte, Quelle).
- 21 Unit-Tests grün.

### Nicht geprüft
- **Windows** (keine Windows-Maschine verfügbar) – auch nicht der Doppelklick-Weg in Edge/Chrome.
- `matricula.py` gegen den echten Matricula-Server (bewusst kein Abruf im Test); `orte.py` gegen Nominatim (Beispiel hat
  feste Koordinaten); `ftb_export.py` mit einer echten MyHeritage-Sicherung (Sprachkennung Deutsch in FTB unbekannt);
  Plugin-Installation über einen Marketplace. (`buchkarte.py`, `gegenlesen.py` nur mit einem leeren Testbild ausgeführt.)
