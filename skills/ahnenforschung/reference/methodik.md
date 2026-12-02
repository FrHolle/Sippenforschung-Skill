# Methodik – Einträge verknüpfen, Identität, Konfession, tote Punkte

Lesen bei Bedarf: wenn unklar ist, ob es dieselbe Person ist, wenn die Suche feststeckt (toter Punkt), wenn ein Eintrag
in der erwarteten Konfession fehlt oder die Spur ins Ausland führt. Kirchenbücher lesen: `kirchenbuecher.md`.
Quellen und Fristen: `archive.md`. Datenformat: `daten.md`.

## Generationen verknüpfen – womit
- **Hausnummer und Hof.** Johann Rieger in Haus Nr. 12 beim Tod 1866 und im Traubuch 1827 = wahrscheinlich derselbe Besitz.
  **Umnummerierungen** (nach Bränden, Neubau, Einführung von Straßennamen in Städten) kommen vor; ein Haus hat im Lauf der
  Zeit zwei Nummern. Brandversicherungsbücher, Kataster und Güterbücher helfen.
- **Hofname** (vor allem Süddeutschland, Westfalen): der Name des Hofs bleibt, auch wenn ein Schwiegersohn einheiratet und
  den Hofnamen annimmt („Schulte genannt Meier“). **Kein Familienname** im heutigen Sinn – Wechsel erklärt das Güterbuch.
- **Paten und Trauzeugen**: dieselben drei Patenpaare bei acht Taufen = eine Familie; ein Patenwechsel kann eine neue Ehe
  anzeigen. Paten stammen oft aus Verwandtschaft und Nachbarschaft, sind aber nicht zwingend verwandt.
- **Stand und Beruf**: Bauer → Ausdingbauer/Altsitzer im selben Haus = Hof übergeben. Der Altsitzer ist **nicht automatisch
  der Vater** des neuen Bauern (Schwiegervater, Stiefvater, Verkäufer möglich).
- **Güter-, Kauf- und Inventurbücher, Teilungen** (Württemberg: Inventuren und Teilungen; anderswo Übergabeverträge,
  Grundbücher): nennen Eltern, Kinder und Geschwister in einem Akt, oft genauer als das Kirchenbuch.
- **Familienregister (Württemberg)**, **Status animarum (katholisch)**: ganze Haushalte – aber Abschriften.
- **Vornamensgebung**: erster Sohn oft nach dem Großvater – allein ein schwacher Beleg.
- **Legitimation am Rand** („legitimiert durch nachfolgende Ehe am …“) bestimmt den Vater – der Vermerk kann auch in einem
  anderen Buch stehen (im Traueintrag der Eltern).

## Identität – wann ist es dieselbe Person
- **Grundregel:** zwei Personen gleichen Namens nur über **zwei unabhängige Merkmale** verbinden – Hausnummer, beide Eltern,
  Ehepartner, gleicher Patenkreis, genaues Geburtsdatum; jedes Merkmal aus einem anderen Eintrag. Ein Merkmal oder nur Name
  und Zeit = `prob` mit `note`, warum; Widerspruch in `fragen`.
- **Vettern gleichen Namens im selben Ort:** das Haus allein reicht nicht – Eltern **und** Ehefrau verlangen.
- **Wieder verheiratete Witwe:** erscheint unter zwei Ehenamen – über **Geburtsnamen und Vater** in beiden Traueinträgen verbinden.
- **Widersprüche:** Original vor Abschrift; wer hat die Angabe gemacht und wie lange nach dem Ereignis (Geburtsdatum im
  Sterbeeintrag, angezeigt vom Nachbarn, ist schwächer als der Taufeintrag).
- Vor „dieselbe Person“ die **anderen Kandidaten** gleichen Namens im Kirchspiel aufzählen und warum sie nicht passen
  (in `note` oder Protokoll) – und notieren, welcher neue Beleg die Zuordnung widerlegen würde.

## Konfession – Mischehen, Wechsel, Suche in der anderen Kirche
- **Konfession je Person** in `personen.json` als `kon` (ev, luth, ref, uniert, altluth, rk, jued, menn), je Buch in
  `buecher.json` als `konfession`. `ideen.py` findet Mischehen, die Website zeigt die Konfession.
- **Mischehen und Kinder:** Welche Konfession die Kinder bekamen, war je Staat und Zeit geregelt – **Faustregeln, regional
  verschieden** [ungeprüft, als Orientierung]: in Preußen nach der Deklaration von 1803 meist nach dem **Vater** (Rheinland
  und Westfalen ab 1825 ebenso), in Bayern nach dem Religionsedikt von 1803/1818 ohne Ehevertrag die **Söhne nach dem
  Vater, die Töchter nach der Mutter**; vielerorts entschied ein **Ehevertrag**. Die katholische Kirche verlangte für die
  Trauung zunehmend das Versprechen katholischer Kindererziehung (Kautelen, kirchenrechtlich ab 1917 Pflicht).
  → Geschwister können in **verschiedenen Konfessionen** getauft sein: **beide Taufbücher** durchsuchen.
- **Trauung:** Mischehen wurden je nach Zeit katholisch, evangelisch oder in beiden Kirchen getraut; Aufgebote auch in der
  Heimatgemeinde des anderen Teils. Fehlt die Trauung, **beide Ehebücher** und die Gemeinde der Braut prüfen.
- **Minderheiten** (Evangelische in katholischen Gegenden und umgekehrt) gingen oft in die **nächste Gemeinde ihrer
  Konfession**, manchmal über eine Landesgrenze; vor Einrichtung eigener Gemeinden trug der Pfarrer der Mehrheitskonfession
  sie manchmal ein (Stolgebühren). In der Pfalz und anderswo gab es **Simultankirchen** mit getrennten Büchern.
- **Konversion:** Übertritt im Kirchenbuch („konvertiert“, „abiuravit“, „Übertritt“), bei Juden Taufe Erwachsener mit
  neuem Namen; die frühere Identität ist dann in der anderen Religionsgemeinschaft zu suchen.
- **Militär:** Soldaten und ihre Familien stehen in **Militärkirchenbüchern** (Garnisonsgemeinden), nicht im Ortsbuch.
- **Reformiert und lutherisch** waren bis zu den Unionen (Preußen ab 1817) getrennte Gemeinden mit eigenen Büchern –
  in Orten mit beiden Gemeinden beide prüfen.

## Fehler, auf die man achten muss
- **Zwei Männer gleichen Namens zu einem verschmolzen** – erkennbar an Kindern „desselben“ Paars im Abstand von zehn Monaten.
  Traueinträge beider und Hausnummern entscheiden.
- **Vater eines unehelichen Kindes erschlossen** ohne Legitimationsvermerk – Vermerk, spätere Ehe der Mutter, Paten suchen.
- **Falsches Kirchspiel** wegen Neugründung von Pfarreien oder Umpfarrung – GOV mit Zeitangabe.
- **Alter beim Tod ohne Toleranz** genommen – Fenster erweitern; alten Menschen wurde eher Alter zugeschlagen.
- **Heiratsort = Herkunft der Braut** ist eine Regel, kein Gesetz – Aufgebotsvermerke zeigen die Herkunft.
- **Latinisierte Namen falsch übertragen** (Joachimus ≠ Joannes).
- **Pate für Verwandten, Altsitzer für Vater gehalten.**
- **Doppelt gezählt:** Duplikat bzw. Familienregister und Original sind keine zwei unabhängigen Quellen.
- **Name in den USA anglisiert** – in deutschen Büchern „nicht vorhanden“; Originalform aus Passagierlisten und Einbürgerungen.
- **Kind eines Soldaten „fehlt“** – Militärkirchenbuch.

## Tote Punkte – was in welcher Reihenfolge versuchen
- **Vor ~1650 (Dreißigjähriger Krieg):** älteste Bücher ganz lesen (nicht nur Register) → Lagerbücher, Steuerlisten
  (Türkensteuer, Musterungslisten), Güter- und Kaufbücher → Leibeigenschaftsbücher. Realistischer Boden meist um 1600–1650.
- **Buch verloren:** Duplikate, Familienregister, Abschriften im Pfarrarchiv, Ahnenpass-Auszüge (1930er-Jahre aus heute
  verlorenen Büchern!), Ortsfamilienbuch, Steuer- und Güterbücher.
- **Uneheliches Kind:** Legitimationsvermerk → spätere Heirat der Mutter → Paten → Vormundschafts- oder Alimentenakten (Amtsgericht).
- **Weggezogen in die Stadt:** Adressbücher, Bürgerbücher, Meldekarteien (Stadtarchiv), Standesamt der Stadt.
- **Ausgewandert:** Auswandererakten (Landesarchiv), Passagierlisten, US-Einbürgerungen, Kirchengemeinden in Übersee,
  Randvermerke in der Heimatgemeinde (`archive.md` → Auswanderung).
- **Soldat:** Verlustlisten 1914–18, Volksbund-Gräbersuche, Deutsche Dienststelle (Bundesarchiv), Kriegsstammrollen (Landes-/
  Kriegsarchive, z. B. Bayerisches Kriegsarchiv) [ungeprüft].
- **Flucht und Vertreibung:** Lastenausgleichsakten (Bundesarchiv Bayreuth), Heimatortskarteien, Kirchenbücher und
  Standesamtsregister der Herkunftsorte (EZA Berlin, Standesamt I Berlin, polnische Archive) [ungeprüft].
- **Eintrag jünger als die Sperrfrist:** Standesamt bzw. Pfarramt (`archive.md`), Anfrage in `archivanfragen.md`.
- **Namensformen und Sprache:** alle Schreibweisen; in den Ostgebieten polnische/litauische/russische Formen, im Elsass französische.

## Meilensteine
| Jahr | Was sich änderte | Bedeutung für die Suche |
|---|---|---|
| 1563 | Konzil von Trient: Tauf- und Ehebücher Pflicht (katholisch) | ältere katholische Bücher selten |
| um 1550–1650 | evangelische Kirchenordnungen führen Kirchenbücher ein | Beginn je Territorium verschieden |
| 1618–1648 | Dreißigjähriger Krieg | Lücken, Bevölkerungsverluste, Zuwanderung (Schweiz, Tirol, Österreich) |
| 1700 | evangelische Gebiete übernehmen den gregorianischen Kalender (meist) | Daten vorher alter Stil |
| 1798 | Zivilstandsregister links des Rheins (französisch) | staatliche Register 80 Jahre vor dem Reich |
| 1808 | Familienregister in Württemberg | eine Seite je Familie |
| 1810–1870 | Standesbücher (Kirchenbuchduplikate) in Baden | vollständig online (Landesarchiv BW) |
| 1817 | Union von Lutheranern und Reformierten in Preußen (andere Länder folgen) | Gemeinden zusammengelegt |
| 1874/1876 | Standesämter in Preußen / im Reich | Register parallel zum Kirchenbuch |
| 1914–1918 | Verlustlisten | Herkunftsort und Regiment |
| 1933–1945 | Ahnenpässe, Kirchenbuchauszüge | in Familien erhalten, oft aus verlorenen Büchern |
| 1945–1950 | Flucht und Vertreibung | Lastenausgleich, Heimatortskarteien |
