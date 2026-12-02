# Datenformat des Projekts

Alle Daten liegen in `daten/`, alle als JSON oder Markdown. Die Website wird daraus erzeugt (`python3 -I tools/website.py`);
`website/` und `arbeit/website_daten.json` nie von Hand ändern. Nach Änderungen `python3 -I tools/kontrolle.py`. Ausgefüllte Beispieldaten: `SKILL_DIR/template/beispiel/`.
JSON-Einträge immer über `python3 -I tools/eintragen.py` anlegen und ändern (Format bleibt erhalten, siehe SKILL.md).

## `personen.json` – Vorfahren, Linien, Seitenverwandte, Fragen
Kekule-Nummern: 1 = Ausgangsperson, Vater von n = 2n, Mutter = 2n+1.
| Nummer | wer |
|---|---|
| 1 | Ausgangsperson (bei einer Frau `"sex": "F"`) |
| 2, 3 | Vater, Mutter |
| 4–7 | Großeltern (4, 5 Eltern des Vaters; 6, 7 Eltern der Mutter) |
| 8–15 | Urgroßeltern = **8 Linien** (`linien`) |
| 16–31, 32–63 … | jede Generation doppelt so viele |

Vater von Vorfahr 22 ist 44, Mutter 45; Kind von 45 ist 22 (45 // 2). Männer haben gerade Nummern.

```json
{
 "personen": {
  "8": {"n": "Friedrich Rieger", "y": "1890–1944", "st": "doc", "kon": "ev",
        "f": ["* 14.2.1890 Esslingen Hausnr. 12", "Schmied", "⚭ 20.6.1919 Esslingen, Luise Kienzle", "† 1944 Esslingen"],
        "r": ["esslingen_taufe_friedrich_rieger_1890", "esslingen_trauung_friedrich_rieger_luise_kienzle_1919"],
        "note": "Warum unsicher / Widerspruch / woher die Angabe"},
  "9": {"n": "Luise Kienzle", "y": "* 1895", "st": "doc", "f": ["…"], "r": ["…"]},
  "33": {"n": "Vater nicht genannt", "st": "unk", "f": [], "note": "Unehelicher Sohn; Vater steht nicht im Taufbuch."}
 },
 "linien": {"8": {"name": "Rieger", "text": "Schmiede in Esslingen …"}},
 "neben": [{"k": 16, "n": "Gottlob Rieger (1862–1917)", "t": "Bruder von Johann Georg …", "r": []}],
 "fragen": [{"frage": "Woher kam Johann Friedrich Rieger?", "antwort": "Offen: …"}],
 "hypothesen": [{"linie": 8, "titel": "Hypothese: …", "text": "…", "punkte": [{"name": "…", "text": "…"}], "eintraege": []}],
 "gleich": {}
}
```
**Schreiben:** neue Person oder Felder ändern mit `python3 -I tools/eintragen.py person <nummer> arbeit/p.json
[--zusammenfuehren]`, Belege mit `eintragen.py beleg …`. Kleine Änderungen (Fakt ergänzen, Notiz, Linie, Frage) gehen auch
mit dem Bearbeitungswerkzeug – danach immer `python3 -I tools/kontrolle.py` (oder `tools/stamm.py`), das nennt bei
kaputtem JSON Zeile und Spalte. JSON-Regeln: Text in geraden Anführungszeichen `"…"` (typografische „…“ nur *im* Text),
Komma zwischen Einträgen, keins nach dem letzten, keine Kommentare (Notizen gehören in `note`). Schlüssel von `personen`,
`linien` und `gleich` sind Nummern in Anführungszeichen (`"8"`). Teile mit `_` am Anfang (z. B. `_hinweis`) sind Notizen.
- `n` Name (Frauen mit Geburtsnamen), `y` Jahre für Übersichten (`"* 1895"`, `"1890–1944"`, `"um 1720–1785"`,
  `"1680 – vor 1740"`, `"† 1940"` wenn nur der Tod bekannt ist; nichts bekannt → `""`).
- `f` Fakten: beginnen mit `*` (Geburt), `~` (nur Taufe bekannt), `⚭` (Heirat; `×` wird auch verstanden), `†` (Tod/Begräbnis)
  oder sind freier Text (Beruf, Wohnort, „verh. Müller“, „1946 aus Schlesien geflüchtet“).
  Form: **`Zeichen Datum Ort [Hausnr. N], Zusatz (Notiz)`** – Zusatz immer **nach einem Komma**: bei der Heirat der Partner
  (`⚭ 1919 Esslingen am Neckar, Luise Kienzle`, ohne Ort `⚭ 1919 Luise Kienzle`), beim Tod die Ursache **immer mit
  „Ursache:“** (`† 1850 Plochingen, Ursache: Cholera` – nur so landet sie im GEDCOM als Todesursache), bei der Geburt z. B.
  `* 1890 Esslingen, unehelich`. Quellenhinweis in Klammern. Datum `14.2.1890` (Leerzeichen erlaubt), `um 1850`, `vor 1785`,
  `nach 1921`, `zwischen 1850 und 1855`, `3/1867`.
  Ortsnamen in den Fakten nutzt die Karte (`orte.json` → `muster`). `kontrolle.py` meldet Heiraten ohne Komma, Heiraten,
  die den Partner auf der Nachbarnummer nicht nennen, und bei `doc` eine **Hausnr.**, die in keinem zitierten Eintrag steht;
  eine anderswo übernommene Nummer mit Quelle kennzeichnen: `* 1862 Plochingen Hausnr. 7 (laut Stammbaum)`.
- `kon` Konfession: `ev`, `luth`, `ref`, `uniert`, `altluth`, `rk`, `jued`, `menn` (optional, erscheint auf der Website und im GEDCOM als RELI).
- `ged`, `uid` – ID der Person im ursprünglichen Baum (GEDCOM aus MyHeritage, Ancestry …) und deren `_UID`; setzt
  `ged_import.py` (`--personen`, `--ged-id`) oder `eintragen.py ged`, nicht von Hand ändern.
- `r` Schlüssel der Einträge aus `eintraege.json`; anfügen mit `python3 -I tools/eintragen.py beleg <nummer> <schlüssel> [...]`
  (bei `neben` statt Nummer ein Namensteil). `st`: `doc` im Kirchenbuch/Register gelesen, `prob` wahrscheinlich, `fam` von
  der Familie (auch ein Baum, den die Familie selbst führt), `mh` fremder Baum aus dem Internet, `unk`.
- `linien` – `{"8": {"name": "Rieger", "text": "Schmiede in Esslingen…"}, …}` – nur Nummern 8–15; Name = Familienname.
  Ausfüllen, sobald die Urgroßeltern bekannt sind – ohne Linien zeigt die Website keine Linien und es kommt kein Hinweis zur Geschichte.
- `neben` – Geschwister und andere Verwandte: `{"k": <nummer des Vorfahren>, "n": "Gottlob Rieger (1862–1917)", "t": "Text", "r": [schlüssel]}`.
- `fragen` – `{"frage": "…", "antwort": "Gelöst: … / Hypothese: … / Offen: …"}` → Seite „Offene Fragen“ (Gelöstes wird ausgeblendet).
  Steht auf der Website – nichts Sensibles (Todesursachen, Familienstreit) ohne Zustimmung.
- `hypothesen` – `{"linie": 8, "titel": "…", "text": "…", "punkte": [{"name": "…", "text": "…"}], "eintraege": [schlüssel]}` → Seite der Linie.
- `gleich` – `{"350": 140}` – Ahnenschwund: Vorfahr kommt zweimal vor (Alias → Hauptnummer; der Alias in `personen` darf
  `"f": ["DIESELBE PERSON wie 140"]` haben).

## `eintraege.json` – Einträge
```json
[{"schluessel": "esslingen_taufe_friedrich_rieger_1890", "buch": "ev_esslingen_taufen_1885", "bild": 57, "art": "G",
  "datum": "14.2.1890", "titel": "Taufe von Friedrich Rieger",
  "zusammenfassung": "Friedrich, Sohn des Johann Georg Rieger, Schmiedmeisters in Esslingen Hausnr. 12, und der Christiane geb. Schäfer.",
  "link": "https://www.archion.de/p/…"}]
```
- `schluessel`: klein, ohne Umlaute (ae, oe, ue, ss), `ort_art_wer_jahr` (art: taufe, trauung, tod, register, liste …). Zugleich Bildname.
- `art`: `G` Taufe/Geburt, `H` Trauung/Heirat, `T` Tod/Begräbnis, `K` Konfirmation/Firmung, `R` Register/Familienregister,
  `Z` Liste/Zählung, `A` andere Quelle.
- `datum` deutsch („14.2.1890“, „3/1867“, „1797“) – die Website sortiert danach.
- `link`: Adresse der Seite im Portal (Archion-Permalink, Matricula-Seite), damit es nachprüfbar ist.
- `"beispiel": true` nur in den erfundenen Beispieldaten (keine Bild- und Transkriptionsprüfung).

## `buecher.json`
`{"ev_esslingen_taufen_1885": {"archiv": "Landeskirchliches Archiv Stuttgart", "portal": "Archion", "bezeichnung":
"Esslingen, Stadtkirche: Taufbuch 1885–1895, Signatur …", "beschreibung": "Orte, Besonderheiten", "url": "Link zum Buch",
"konfession": "ev"}}` – für Standesamtsregister `konfession` weglassen.

## `transkriptionen.json`
`{"<schluessel>": {"original": "[Name des Kindes] Friedrich\n[Geboren] den 14. Febr. …", "de": "Verständliche Übertragung …"}}`
- `original` buchstabengetreu, Spalte für Spalte mit `[Spaltenname]`, unsicher „(?)“, unleserlich „[…]“, Abkürzungen stehen lassen.
- `de` ganze Sätze für die Familie; Latein übersetzt, alte Begriffe erklärt (Söldner, Häusler, copuliert).

## `markierungen.json`
`{"<schluessel>": {"rahmen": [[x0, y0, x1, y1]], "status": "ok", "notiz": ""}}` – Anteile von Breite/Höhe des Bildes
`ausschnitte/<schluessel>.jpg`. Schreibt `rahmen.py`. Der Rahmen umschließt den ganzen gelesenen Eintrag.

## `orte.json`
`{"Esslingen am Neckar": {"muster": "Esslingen|Eßlingen", "suche": "Esslingen am Neckar, Deutschland", "lat": 48.74, "lon": 9.31}}`
– `muster` ist ein regulärer Ausdruck, der in den Fakten gesucht wird (Schreibvarianten mit `|`). Achtung bei Kollisionen
(Neustadt, Hausen): Zusätze aufnehmen (`Neustadt an der Weinstraße`) oder `\b` nutzen. Hypothese: `"hypothese": true, "linie": 8`.
Findet OpenStreetMap einen Weiler nicht: `orte.py neu "Weiler" "" "Weiler, Gemeinde X, Landkreis Y"` oder
`orte.py neu "Weiler" --koordinaten 48.71,9.42`. **Mehrdeutige Namen:** in der Ausgabe den Landkreis prüfen; Orte mehr als
80 km von allen anderen werden gemeldet. Ostgebiete: alter Name als Schlüssel, heutiger als Suche („Hirschberg (Schlesien)“ /
„Jelenia Góra, Polen“). Ortskenntnis hat die Familie – im Zweifel fragen.

## `dokumente.json` – Fotos und Dokumente der Familie auf der Website
`[{"bild": "foto_hochzeit_1919", "beschreibung": "Hochzeit von Friedrich und Luise, Esslingen 1919.", "personen": [8, 9]}]`
Bild übernehmen mit `ausschnitt.py dokumente/<scan>.jpg foto_hochzeit_1919` (legt `ausschnitte/` und `quellen/` an).
Ein Dokument mit „portraet“ im Namen und genau einer Person wird im GEDCOM zum Hauptfoto der Person.

## `web.json` – siehe `website.md`.

## Markdown-Notizen
- `rechercheprotokoll.md` – Tabelle `| # | Datum | Quelle | Umfang | gesucht | Ergebnis | Beleg |`, neue Zeilen ans Ende,
  auch negative. Die Website zeigt sie als „Rechercheprotokoll“.
- `wissenswertes.md` – `## Überschrift` + Text, Links `[Name](/person/<slug>/)`.
- `geschichte.md` – „Geschichte der <Hauptlinie>“: Frontmatter `title`, `lead` + Kapitel `##`; fehlt die Datei, verschwindet
  der Menüpunkt. Wie schreiben: `geschichten.md`.
- Notizen für Claude im Markdown als `<!-- … -->` – kommen nicht auf die Website.
- `archivanfragen.md`, `angaben_familie.md` – freier Text.

## Links auf Personen (Slug)
Slug = Name ohne Umlaute (ä → ae, ß → ss) + erstes Jahr, z. B. `friedrich-rieger-1890`; bei Kollision mit Nummer.
Genaue Slugs nach `website.py` in `arbeit/website_daten.json` (`people`). Umbenennen ändert den Slug – Links in Texten anpassen
(`website.py` meldet tote Links).

## Stammbaum importieren (Phase 1)
- **GEDCOM** (`.ged`, Export aus MyHeritage, Ancestry, Gramps, Ahnenblatt, GES-2000, FamilySearch …):
  `python3 -I tools/ged_import.py dokumente/baum.ged "Vorname Nachname"` listet die Vorfahren mit Nummern, alle Ereignisse
  und Notizen und eine **Suchliste** (jüngstes bekanntes Ereignis je Vorfahr und ob es schon im Archiv frei ist).
  `--personen` gibt ein Gerüst (JSON, Teil `personen`) für `personen.json` aus (mit `ged`, `uid` und `kon` aus RELI). Notizen in Bäumen stecken
  voller Familiengeschichten – lesen und in `angaben_familie.md` übernehmen.
  - **Ancestry:** Baum → Baumeinstellungen → „Stammbaum exportieren“ (GEDCOM) [ungeprüft, Menünamen ändern sich].
  - **MyHeritage:** Stammbaum → Verwalten → „Als GEDCOM exportieren“ [ungeprüft]; oder Family Tree Builder.
- **Verknüpfung mit dem ursprünglichen Baum** (für späteren Abgleich): Gerüst aus `--personen` hat `"ged": "@I…@"` und `uid` –
  **nicht löschen**. Projekt ohne `ged`: `ged_import.py dokumente/baum.ged "Ausgangsperson" --ged-id` (gleiche Nummer = gleiche
  Person, prüft Name und Geburtsjahr ±1), Treffer mit `--schreiben` eintragen, Abweichungen mit dem Nutzer klären und mit
  `eintragen.py ged <nummer> <@I…@> [<uid>]` setzen.
- **MyHeritage-Sicherung** (ZIP mit `<baum>.ftb` und `Photos/`, eine SQLite-Datenbank): in einen eigenen Ordner unter
  `dokumente/` entpacken (groß – in `.gitignore`), dann
  `python3 -I tools/ftb_export.py <baum.ftb> dokumente/baum.ged "Vorname Nachname" <geburtsjahr> arbeit/direkte_linie.md <Photos-Ordner>`.
  Ergibt GEDCOM für `ged_import.py` (ohne Adressen, E-Mails, Telefonnummern) und eine Übersicht der direkten Linie mit der
  **Herkunft** jeder Angabe (aus welchen fremden Bäumen über Smart Match). Ohne fremdes Zitat = `fam`, nur aus fremden Bäumen = `mh`.
- Angaben aus Bäumen sind nur Wegweiser – Datum und Haus führen zur Seite, **Namen immer im Eintrag prüfen**.

## Export nach GEDCOM
**Vorher** `kontrolle.py` und Hinweise zur Form der Fakten beheben (Heiraten ohne Komma, Orte außerhalb von `orte.json`).
`python3 -I tools/ged_export.py` → `arbeit/stammbaum.zip` (`stammbaum.ged` GEDCOM 5.5.1 UTF-8 + `medien/`). Varianten:
`--ordner` (entpackt, absolute Bildpfade – direkt in Gramps oder Family Tree Builder importieren), `--ohne-bilder`,
`--wurzel 3` (nur Mutterseite), `--ausgabe`, `--ueberschreiben`.
- Familien aus den Nummern (Vater 2k, Mutter 2k+1), `gleich` = eine Person, Platzhalter („Vater nicht genannt“) werden nicht
  exportiert. Fakten → Ereignisse (`*` BIRT, `~` CHR, `⚭` MARR in der Familie, `†` DEAT), Datum nach GEDCOM (`um` → ABT,
  `vor` → BEF, `nach` → AFT, `zwischen … und …` → BET), Ort aus `orte.json` (Name aus OpenStreetMap, Koordinaten),
  `Hausnr.` → ADDR, Klammern → Notiz, `Ursache:` → CAUS, `kon` → RELI. Übrige Fakten → Beruf (OCCU) oder Notiz.
- Quellen: Buch = `SOUR` (Archiv als `REPO`), Eintrag = Zitat mit Seite/Bild, Zusammenfassung, Transkription und Ausschnitt.
  Beim Ereignis nur bei passender Art und passendem Jahr, sonst bei der Person.
- **Datenschutz:** Lebende (Notiz beginnt mit „Lebend“, ohne Tod und vor weniger als 100 Jahren geboren) und vor weniger als
  30 Jahren Verstorbene bleiben nur als „Lebende/Geschützte Person“ (Verbindungen ohne Angaben, Fotos, Einträge).
- **Vor dem Export immer fragen, ob Lebende mit hinein sollen** (und wohin die Datei geht). Ohne: Platzhalter; mit
  (`--mit-lebenden`): Namen, Daten, Orte, Notizen, Fotos. Wer die Datei bei MyHeritage, Ancestry oder GEDBAS hochlädt, gibt
  die Daten an diesen Dienst. Standard ist „nein“; `--mit-lebenden` nur auf ausdrückliches „ja“ und mit dem Hinweis auf die
  Zustimmung der Betroffenen (`datenschutz.md`). Nie ins Web. Liegt das Projekt in einem Cloud-Ordner (Nextcloud, OneDrive,
  Dropbox), landet die Datei auch dort – nach dem Hochladen löschen anbieten.
- Hochladen einer GEDCOM-Datei bei MyHeritage/Ancestry legt meist einen **neuen** Baum an (kein Zusammenführen mit dem
  vorhandenen) – vorher mit dem Nutzer klären. Der frühere Differenz-Abgleich mit MyHeritage („--rozdil“ im tschechischen
  Original) ist in diesem Fork nicht enthalten.
