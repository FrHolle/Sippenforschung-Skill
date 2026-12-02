# Wissenswertes und die Geschichte der Hauptlinie

Deshalb liest die Familie die Website. Eine Tabelle mit Namen und Daten fesselt niemanden, „der Ururgroßvater kam
267 Tage nach der Hochzeit zur Welt“ oder „fünf Generationen im selben Haus“ schon. Nicht bis zum Schluss warten.

## Wissenswertes – laufend sammeln
Fällt beim Lesen etwas Ungewöhnliches auf, **sofort** als kurzen Absatz in `daten/wissenswertes.md` schreiben und dem
Nutzer als Geschichte erzählen. Nach jeder größeren Runde `python3 -I tools/ideen.py` – das Werkzeug geht die Daten durch
und listet Anregungen (Hochzeit kurz vor der Geburt, Familie im selben Haus, Ahnenschwund, hohes Alter, Seuchen- und
Kriegsjahre, Mischehen, Konfessionswechsel …). Jede Anregung am Eintrag prüfen, bevor du sie schreibst.

| Art | Beispiel |
|---|---|
| Hochzeit in letzter Minute | Tabelle Hochzeit – Kind – nach wie vielen Tagen (genau rechnen); „Punktlandung“ 267 Tage nach der Hochzeit |
| Uneheliche Kinder, Legitimation | „Der Name überlebte dank einer ledigen Mutter“; Legitimationsvermerk am Rand |
| Ein Haus über Generationen | gleiche Hausnummer über 3–5 Generationen, wer darin geboren wurde und starb |
| Ahnenschwund | Großeltern waren entfernt verwandt (`gleich`), Dispens im katholischen Traubuch |
| Mischehe, Konfessionswechsel | evangelische Braut, katholischer Bräutigam: wo getraut, wie die Kinder getauft |
| Besondere Paten und Zeugen | Schultheiß, Pfarrer, Amtmann bei der Hochzeit eines Handwerkers |
| Berufe in den Linien | Weingärtner, Leineweber, Schmiede, Müller – ein Absatz über alle Linien |
| Frauenschicksale | zweimal verwitwet in zehn Jahren; Magd, die einen 25 Jahre älteren Witwer heiratete |
| Seuchen und Kriege | Dreißigjähriger Krieg, Hungerjahr 1817, Cholera 1831/1849/1866, Spanische Grippe 1918 (Ursache im Eintrag!) |
| Auswanderung, Flucht | Bruder nach Amerika 1883, Flucht aus Schlesien 1946 |
| Erzählung gegen Kirchenbuch | „die Familie sagte Maria, tatsächlich Anna“; bestätigte Familienlegende |
| Verlorener Anfang | wo die Linie endet und warum (verbrannte Bücher, uneheliches Kind ohne Vater) |
| Zeitungen | Nachruf, Jubiläum, Auszeichnung – Bild in `dokumente.json` |

Stil: Überschrift `## Kurz und neugierig`, 2–5 Sätze, konkrete Daten und Orte, Links `[Name](/person/<slug>/)`.
Die besten 2–4 auch auf die Startseite (`web.json` → `wissenswertes_auf_startseite`).
Sensibles aus dem 20. Jahrhundert (Suizid, Krankheit, Scheidung, uneheliche Kinder bei kürzlich Lebenden, NS-Zeit) nur mit
Zustimmung des Nutzers (`datenschutz.md`); `kontrolle.py` meldet es.

## Die Geschichte der Hauptlinie
**Hauptlinie** ist die Linie der Ausgangsperson (Geburtsname, meist Linie 8 in `linien`). Möchte der Nutzer eine andere,
`web.json` → `geschichte.linie` setzen. Titel **„Geschichte der <Familie>“** („Geschichte der Rieger“). Eigener Menüpunkt,
Hauptsache der Startseite.

**Wann:** sobald die Hauptlinie etwa 5 im Kirchenbuch belegte Generationen hat. Nicht warten, bis „alles fertig“ ist –
die Geschichte lässt sich ergänzen. `kontrolle.py` erinnert daran. Auch anbieten, wenn der Nutzer früher „später“ sagte.

**Vorgehen:**
1. Material sammeln: Fakten und Notizen der Hauptlinie, `neben`, Wissenswertes, `angaben_familie.md`, Dokumente, Zeitungen.
2. **Entwurf in den Chat** und freigeben lassen (Länge, Ton, was ja/nein). Darunter: was aus Kirchenbüchern stammt, was von
   der Familie, was du als sensibel weggelassen hast. Erst nach Freigabe speichern.
3. Speichern in `daten/geschichte.md`:
   ```markdown
   ---
   title: Geschichte der Rieger
   lead: Ein Satz, der neugierig macht – von wem zu wem die Geschichte führt.
   ---

   ## Der Geselle aus Mettingen (um 1770–1834)
   …
   ```
4. `web.json` → `"geschichte": {"menu": "Geschichte der Rieger", "linie": 8, "schaltflaeche": "Geschichte der Rieger lesen"}`
   und Startseite (`startseite.ueberschrift`, 2–3 Absätze, Foto). Ohne Startseitentext erscheinen Titel und `lead`.

**Wie sie aussehen soll** (bewährt, etwa 800–1500 Wörter):
- Kapitel nach Generationen, vom ältesten Vorfahren bis heute. Überschrift = Mensch oder Rolle + Jahre („Weingärtner in
  Plochingen (1866–1936)“, „Die Magd, die den Namen rettete“).
- Je Kapitel 1–3 kurze Absätze: wo, wovon gelebt, Heirat, Kinder, etwas Menschliches (Eintrag, Zeuge, Unglück, Umzug).
- Konkret: Daten, Orte, Hausnummern, Zitate aus dem Eintrag in Anführungszeichen. Links `[Name](/person/<slug>/)`.
- Ortsnamen: Archiv und OpenStreetMap schreiben vielleicht „Eßlingen“, die Familie „Esslingen“ – fragen und einheitlich bleiben.
- Ehrlich: Unbekanntes als Frage oder Vermutung („wahrscheinlich“, „laut Familie“). Nichts erfinden für den Lesefluss.
- Am Ende ein Kapitel über heute: nur Namen und Beziehungen der Lebenden, keine Details.
- Die anderen Linien bekommen ihren Platz auf ihren Linienseiten (`linien`, `hypothesen`) und im Wissenswerten.
