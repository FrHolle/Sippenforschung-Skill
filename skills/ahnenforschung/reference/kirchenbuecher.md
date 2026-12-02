# Kirchenbücher und Register lesen – evangelisch und katholisch

Lesen, bevor du ein Buch zum ersten Mal öffnest, und wenn eine Lesung unsicher ist. Wo die Bücher liegen: `archive.md`.
Verknüpfen und Konfessionswechsel: `methodik.md`. Alle Fachbegriffe beim ersten Mal dem Nutzer erklären.

## Buchtypen
**Evangelisch** (seit der Reformation, viele Bücher beginnen 1550–1650, Lücken im Dreißigjährigen Krieg 1618–48):
- **Taufbuch** (Taufregister): Datum von Geburt und Taufe, Kind, Eltern (Stand, Wohnort), **Paten** (oft Verwandte –
  wertvoll!), später Randvermerke (Konfirmation, Trauung, Tod, Legitimation).
- **Ehebuch / Traubuch / Kopulationsbuch**: Aufgebot (Proklamation, oft in beiden Heimatgemeinden), Trauung, Brautleute
  mit Alter, Stand, Eltern, Herkunft; Trauzeugen.
- **Totenbuch / Beerdigungsbuch / Sterbebuch**: Tod und Begräbnis, Alter (oft in Jahren, Monaten, Tagen), Todesursache, Hinterbliebene.
- **Konfirmandenregister** (Konfirmation mit ~14 Jahren, nennt oft Geburtsdatum und Eltern), **Kommunikantenregister**.
- **Familienregister** (vor allem **Württemberg ab 1808**, auch Teile Badens und Hessens): eine Seite je Ehepaar mit
  allen Kindern und Verweisen („s. Fam.-Reg. Bd. III S. 112“) – erste Anlaufstelle, aber Abschrift: Angaben am Tauf-/Trau-/
  Totenbuch prüfen, wenn es um `doc` geht.
- **Seelenregister / Status animarum** (gelegentlich), **Kirchenbuchduplikate / Zweitschriften** (Abschriften für den Staat,
  etwa Baden 1810–1870, Westfalen ab 1815): bei Verlust des Originals Gold wert, aber nicht unabhängig vom Original.

**Katholisch** (Pflicht seit dem **Konzil von Trient 1563**, praktisch oft erst ab ~1600–1650; lange **lateinisch**,
im 19. Jh. zunehmend deutsch, Vordrucke mit Spalten):
- **Liber baptizatorum** (Taufen), **Liber copulatorum / matrimoniorum** (Trauungen), **Liber defunctorum** (Tote),
  **Liber confirmatorum** (Firmungen – Firmung meist mit 7–14 Jahren, oft nur Namen), **Status animarum** (Seelenbeschreibung,
  Haushalt für Haushalt) und **Familienbücher** (vor allem 19./20. Jh., in manchen Bistümern).
- **Dispensen** bei Verwandtschaft (Blutsverwandtschaft „consanguinitas in 3° gradu“, Schwägerschaft „affinitas“),
  bei Aufgebotsbefreiung oder Trauung in geschlossenen Zeiten (Advent, Fastenzeit) – Hinweis auf **Ahnenschwund** (`gleich`).
- **Patenschaft:** „Patrini/Levantes: …“; bei Mädchen oft Patin gleichen Vornamens.

**Standesamtsregister** (ab 1876, Preußen ab Oktober 1874): **Geburtsregister, Heiratsregister, Sterberegister** auf
Vordrucken; Anzeigender unterschreibt; **Randvermerke** (Heirat, Tod, Namensänderung, Legitimation) sind spät eingetragen
und sehr ergiebig. Heiratseinträge nennen Geburtsdatum und -ort beider Brautleute und die Eltern.

## Schrift
- **Deutsche Kurrentschrift** (bis ins 20. Jh.), **Sütterlin** (Schulschrift etwa 1915–1941) – Buchstaben anders als heute:
  e sieht aus wie n, h hat eine Schlinge nach unten, das lange s (ſ) ist kein f, u trägt einen Bogen (ŭ) zur Unterscheidung
  von n, Doppelbuchstaben werden oft mit Strich (m̄, n̄) gekürzt. Großbuchstaben sind verziert (V/B, C/E, S/L verwechselbar).
- **Lateinische Schrift** für Latein und Fremdwörter, oft mitten im Eintrag (Namen, „copulirt“, Ortsnamen).
- Vorgehen: zuerst bekannte Wörter (Vornamen, Monat, Ort) als Schlüssel für die Buchstabenformen des Schreibers nutzen;
  im selben Buch andere Einträge vergleichen; Ausschnitt mit `--kontrast` bei verblasster Tinte; mit `gegenlesen.py`
  in zwei Hälften vergrößern. Unsicheres mit „(?)“, Unleserliches „[…]“ – nie raten.
- **Fraktur** (Druckschrift) in gedruckten Quellen (Ortsfamilienbücher, Zeitungen, Adressbücher): ſ, ʒ, ß beachten.

## Abkürzungen und Wörter (Auswahl)
| Abkürzung / Wort | Bedeutung |
|---|---|
| cop., copul., copulirt, getr. | getraut |
| bapt., get., getft. | getauft |
| sep., sepult., begr., beerd. | begraben |
| † , obiit, defunctus/-a | gestorben |
| p. m. (post meridiem), a. m. | nachmittags, vormittags |
| ehel. / legit. (legitimus) | ehelich |
| unehel. / illeg. (illegitimus), spurius | unehelich |
| p. p. (parentes), filius/filia | Eltern, Sohn/Tochter |
| relicta, vidua / viduus | Witwe / Witwer |
| Jgfr., virgo / Jgl., juvenis, adolescens | Jungfrau / Junggeselle (ledig) |
| sel., seel., p. m. (piae memoriae) | selig = verstorben |
| Bgr. / civis, incola | Bürger / Einwohner |
| Bauer, Söldner, Häusler, Köbler, Seldner, Taglöhner, Inwohner, Beisasse | Besitz- und Standesgruppen (vom großen Hof bis ohne Hausbesitz) |
| Weingärtner, Leineweber, Schultheiß, Amtmann, Schulmeister, Mesner, Kantor | Berufe/Ämter |
| 7bris, 8bris, 9bris, Xbris (7ber …) | September, Oktober, November, Dezember (nicht Juli!) |
| Dom. (Dominica), Trinit., Estomihi, Invocavit … | Sonntage des Kirchenjahrs – Datum umrechnen (Kirchenjahreskalender) |
| ss. (Sanctorum), festum S. … | Heiligenfest als Datum |
| Proklamiert / ter proclamati | Aufgebot (dreimal verkündet) |
| Hausnr., Nr., No., Haus Nr. | Hausnummer – in `f` immer als „Hausnr. 12“ schreiben |

**Latein:** Vornamen werden latinisiert (Joannes/Johannes, Georgius, Jacobus, Josephus, Maria Anna, Catharina, Barbara,
Ursula, Walburga) und dekliniert (Joannis = des Johann, Mariae = der Maria). In der Übertragung (`de`) den heute
üblichen Namen nennen, im `original` buchstabengetreu bleiben. Monate: Januarius … December; Zahlen oft als römische Ziffern.

## Typische Fallen
- **Datum der Taufe ≠ Geburt.** Früher Taufe meist am Tag nach der Geburt; als Geburtsdatum nur übernehmen, was dasteht.
  Steht nur die Taufe da, den Fakt mit „~“ schreiben: `~ 16.2.1890 Esslingen` (der GEDCOM-Export macht daraus eine Taufe, CHR).
- **Alter beim Tod** ist oft geschätzt; das daraus errechnete Geburtsjahr nur „um“.
- **Gregorianischer Kalender:** katholische Gebiete ab 1582/83, evangelische meist erst **1700** – Daten um diese
  Zeit nicht vermischen [Jahre je Territorium verschieden].
- **Doppelseiten und Register:** Register (Index) oft nach Vornamen oder nur nach dem Anfangsbuchstaben des Familiennamens
  sortiert; nach Orten geführte Bücher (Filialorte) haben eigene Abschnitte → `buchkarte.py`; Folio → Bildnummer: `folio.py`.
- **Filialen:** Kleine Orte gehörten zu einem Kirchspiel in einem Nachbarort; Grenzen änderten sich (GOV mit Zeitangabe).
- **Nachträge und Abschriften:** Familienregister, Duplikate, Ahnenpässe sind Abschriften – Abschreibfehler möglich.
- **Namensformen:** Schmid/Schmidt/Schmied, Maier/Meyer/Mayr, Kienzle/Künzle – alle Formen suchen; in den Fakten die
  Form des jeweiligen Eintrags verwenden, Hauptname in `n` nach der häufigsten oder heutigen Form.
- **Paten ≠ Verwandte** zwingend – aber oft. Als Hinweis nutzen, nicht als Beleg.

## Was ins Projekt kommt
- Ausschnitt und Rahmen jedes verwendeten Eintrags (`ausschnitt.py`, `rahmen.py`).
- `transkriptionen.json`: `original` Spalte für Spalte (`[Name des Kindes] Friedrich`), Abkürzungen stehen lassen;
  `de` ganze Sätze, Latein übersetzt, Begriffe erklärt („Söldner = Kleinbauer mit wenig Land“).
- In `buecher.json` die Konfession (`ev`, `rk`, …), Archiv, Portal, Signatur, Link.
