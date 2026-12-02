# Archive und Quellen in Deutschland – wo was liegt

Stand der Recherche: **2. 12. 2026**. Was am Stichtag auf den Seiten selbst nachgelesen wurde, ist mit **[geprüft]**
markiert; alles andere ist Erfahrungswissen und mit **[ungeprüft]** gekennzeichnet – vor einer Empfehlung kurz auf der
Seite nachsehen. Preise, Bestände und Bedingungen ändern sich. Neue Erkenntnisse in `notizen_fuer_skill.md` notieren.

Lesen von Kirchenbüchern: `kirchenbuecher.md`. Verknüpfen, tote Punkte, Konfessionswechsel: `methodik.md`.

## Erst die Landkarte: Ort → Kirchspiel → Archiv
1. **Ort bestimmen** mit **GOV** – Geschichtliches Ortsverzeichnis (gov.genealogy.net): zeigt für jeden Ort das
   zuständige Kirchspiel (ev. und kath.), Standesamt, Amt/Kreis und historische Namen (auch Ostgebiete, Elsass,
   Posen). Dazu **GenWiki** (wiki.genealogy.net) mit Ortsartikeln und Hinweisen, wo die Kirchenbücher liegen.
   Beides vom Verein für Computergenealogie (CompGen). [ungeprüft – die Seiten blocken automatisierte Abrufe mit einer
   Bot-Sperre; im Browser durch den Nutzer bzw. Claude öffnen]
2. **Konfession** der Familie klären (Familie, Taufschein, Ahnenpass, Region). Gemischte Familien: beide Kirchspiele notieren.
3. **Zeit** einordnen:
   - vor Einführung der Standesämter → nur Kirchenbuch,
   - danach → Kirchenbuch **und** Standesamtsregister (Standesamt nennt oft mehr: Eltern, Geburtsorte, Unterschriften).
4. **Archiv/Portal** nach den Abschnitten unten wählen. Ergebnis in `daten/buecher.json` (mit `konfession`).

## Standesämter und Sperrfristen
- **Standesämter:** im Deutschen Reich ab **1. 1. 1876**, in **Preußen ab 1. 10. 1874**. Linksrheinisch (französisch
  besetzt) gab es **Zivilstandsregister schon ab 1798**, in Baden führten die Pfarrer 1810–1869 die Kirchenbücher
  doppelt als staatliche **Standesbücher**, Frankfurt ab 1850. [Jahre: ungeprüft, gängiges Fachwissen; je Ort in GenWiki prüfen]
- **Personenstandsgesetz (PStG)** [geprüft, gesetze-im-internet.de]:
  - § 5 Abs. 5: Fortführungsfristen – **Geburtenregister 110 Jahre, Eheregister (und Lebenspartnerschaft) 80 Jahre,
    Sterberegister 30 Jahre** (Sonderstandesamt Bad Arolsen: Sterberegister 80 Jahre).
  - § 7 Abs. 3: Nach Ablauf werden die Register den **öffentlichen Archiven** angeboten (meist Stadt-, Kreis- oder
    Landesarchiv); § 61 Abs. 2: danach gilt **Archivrecht** – Einsicht für jedermann, oft auch Digitalisate.
  - § 62 Abs. 1: **vor Ablauf** bekommen Urkunden die Personen selbst, **Ehegatten, Lebenspartner, Vorfahren und
    Abkömmlinge** ohne weitere Begründung; **Geschwister** bei Geburten- und Sterberegister mit „berechtigtem Interesse“;
    alle anderen nur mit **rechtlichem Interesse** (glaubhaft machen). Ab 16 Jahren.
  - § 62 Abs. 3: Ist der zuletzt verstorbene Beteiligte (Geburt: Eltern und Kind; Ehe: die Ehegatten) **seit 30 Jahren
    tot**, genügt auch vor Fristablauf ein **berechtigtes Interesse** – das ist die übliche Grundlage für Familienforschung.
  - Ab welchem Zeitpunkt die Frist läuft (Jahr der Beurkundung bzw. Registerjahr), sagt der Gesetzestext nicht ausdrücklich
    [ungeprüft: in der Praxis ab Jahr des Eintrags/Registerjahrgang – beim Standesamt nachfragen].
- **Anfrage beim Standesamt** (für jüngere Einträge): schriftlich, mit Verwandtschaftsnachweis (Kette von Urkunden),
  gebührenpflichtig. Entwurf für den Nutzer schreiben; er schickt ihn selbst. In `archivanfragen.md` vermerken.
- **Kirchenbücher** unterliegen nicht dem PStG, sondern dem Archivrecht der Kirchen; sie sperren meist ähnlich (Taufen
  ~100–120, Trauungen ~70–80, Bestattungen ~30–40 Jahre) [ungeprüft, je Landeskirche/Bistum verschieden]. Jüngere Einträge:
  **Pfarramt, Kirchenbuchamt oder Kirchenbuchstelle** der Landeskirche bzw. Diözesanarchiv schriftlich anfragen.

## Evangelisch

### Archion (www.archion.de) – das Kirchenbuchportal der evangelischen Kirche
- **Zugang** [geprüft, archion.de/de/zugang-kaufen]: Konto nötig, Bilder nur mit Pass: **1 Monat 19,90 €** (50 Downloads,
  10 Texterkennungen), **3 Monate 52,20 €** (150/30), **1 Jahr 178,80 €** (600/120). Ansehen beliebig oft, begrenzt sind
  Downloads und Texterkennungen; Zusatzpakete 25 Downloads 4,90 €. Pässe **verlängern sich nicht** automatisch. Auch als Gutschein.
- **Nutzungsbedingungen** [geprüft, www.archion.de/de/agb, „Stand: 20. März 2015“ – ob es eine neuere Fassung gibt,
  ließ sich nicht klären]:
  - **§ 5.1 a)** verbietet, Inhalte „systematisch oder automatisiert auszulesen“; § 5.1 b) Nutzung, die die Systeme
    überlasten kann; § 5.2 Ausschluss bei Verstoß.
  - **§ 5.1 c)** verbietet, Inhalte über die angebotenen Funktionen hinaus zu vervielfältigen, zu bearbeiten oder
    öffentlich zugänglich zu machen.
  - § 9.3.4 erlaubt den PDF-Download im vereinbarten Umfang; § 9.3.5 sagt, einzeln heruntergeladene Inhalte unterlägen
    keiner Nutzungsbeschränkung seitens des Anbieters – das steht in Spannung zu § 5.1 c), Rechte der Archive bleiben offen.
  - § 4.6: Zugangsdaten nicht weitergeben. Bildschirmfotos sind nicht ausdrücklich geregelt.
  - **Folgerung für den Skill:** keine Skripte, kein WebFetch, keine Browser-Automatisierung über Archion. Der Nutzer liest
    im eigenen Browser; für den Ausschnitt genügt sein Bildschirmfoto (privater Gebrauch). Bilder aus Archion **nicht
    öffentlich** stellen; die Familien-Website bleibt privat (lokal/USB). Die AGB vor dem ersten Pass mit dem Nutzer ansehen.
- **Viewer** [geprüft, Hilfe „Funktionen des Viewers“]: Download-Symbol erzeugt ein PDF des sichtbaren Ausschnitts und
  zählt gegen das Kontingent (dieselbe Seite innerhalb von 7 Tagen nicht erneut). Texterkennung (Handschrift) ist ein
  Zusatz – Ergebnis immer selbst am Bild prüfen.
- **Beteiligte Archive** [geprüft, archion.de/de/alle-archive, 28 Einträge]: Baden und Württemberg (Ev. Archiv Baden und
  Württemberg), Bayern (ELKB), Berlin-Brandenburg (EKBO) und **Evangelisches Zentralarchiv Berlin** (u. a. Kirchenbücher
  aus den früheren Ostgebieten [ungeprüft]), Hannover, Braunschweig, Oldenburg, ev.-ref. Gemeinde Hannover, Hessen und
  Nassau (EKHN), Kurhessen-Waldeck (EKKW), Rheinland (EKiR), Westfalen (EKvW), Lippe, Pfalz, Sachsen (ELKS), Mitteldeutschland
  (EKM, Magdeburg und Eisenach), Anhalt, Nordkirche; außerdem Mennonitische Forschungsstelle, Niedersächsisches Landesarchiv,
  Landeshauptarchiv Koblenz, Landesarchiv Speyer, Staatsarchiv Bremen, Stadtarchiv Blieskastel und **katholische**
  Bistumsarchive **Hildesheim, Speyer und Trier**. Nicht als eigener Eintrag aufgeführt: Evangelisch-reformierte Kirche
  (Leer) [ungeprüft, ob anderswo]. Ob für jede Landeskirche alle Gemeinden online sind, ist **nicht geprüft** – im Portal
  nach dem Ort suchen.

### Landeskirchliche Archive, Kirchenbuchämter, Pfarrämter
Was (noch) nicht auf Archion ist oder jünger als die Sperrfristen: beim **Landeskirchlichen Archiv** bzw. der
**Kirchenbuchstelle** der Landeskirche oder beim **Pfarramt** schriftlich anfragen (Gebühren). Viele Landeskirchen haben
Lesesäle mit Archion-Zugang. Adressen in GenWiki unter „Kirchenbuchbestände“ der Landeskirche. [ungeprüft]

### Besonderheiten nach Region (evangelisch)
- **Württemberg:** **Familienregister** ab 1808 (eine Seite je Familie mit Eltern, Kindern, Verweisen auf frühere und
  spätere Familienblätter) – erste Anlaufstelle. Kirchenbuch-Zweitschriften im Staatsarchiv Sigmaringen (evangelisch,
  Bestand Wü 110 T 1) online [geprüft, landesarchiv-bw.de Rechercheratgeber]. Viele gedruckte Ortssippenbücher.
- **Baden:** Kirchenbuchduplikate/**Standesbücher 1810–1870** komplett digitalisiert und online beim Landesarchiv BW
  (Online-Findmittel Nordbaden https://www2.landesarchiv-bw.de/ofs21/olf/startbild.php?bestand=12390, Südbaden
  …?bestand=10028) [geprüft, landesarchiv-bw.de Rechercheratgeber „Standesbücher“]; katholische Kirchenbuch-Zweitschriften
  für Württemberg im Staatsarchiv Ludwigsburg (Bestand F 901) online [geprüft, ebenda];
  das Landesarchiv BW ist auch auf Matricula vertreten (3483 Einträge) [geprüft].
- **Westfalen, Rheinland (preußisch):** Kirchenbuchduplikate ab 1815 bzw. Zivilstandsregister 1798–1875 im Landesarchiv
  NRW (Abteilungen Rheinland, Westfalen) [ungeprüft – Seite des Landesarchivs NRW war am Stichtag nicht erreichbar;
  archive.nrw.de: nur „ein kleiner Teil“ der Archivalien ist digitalisiert, geprüft]. Viele dieser Register sind auch
  bei FamilySearch/Ancestry indexiert [ungeprüft].
- **Hessen:** LAGIS Hessen (umgezogen nach lagis.hessen.de) hat ein Modul „Hessische Geburten-, Ehe-, Sterberegister“
  [geprüft, dass es existiert; Inhalt und Zeitraum nicht prüfbar]. Personenstandsregister liegen in den Staatsarchiven
  Darmstadt, Marburg, Wiesbaden (Arcinsys Hessen) [ungeprüft, ob online].
- **Niedersachsen:** Arcinsys Niedersachsen zeigt Digitalisate ohne Anmeldung [geprüft]; ob Kirchenbuchduplikate oder
  Personenstandsregister darunter sind, nicht geprüft.
- **Sachsen, Thüringen, Sachsen-Anhalt:** ev. Kirchenbücher über Archion (ELKS, EKM, Anhalt). Standesamtsregister in
  Stadt-/Kreisarchiven bzw. Staatsarchiv [ungeprüft].
- **Frühere Ostgebiete** (Ostpreußen, Westpreußen, Pommern, Schlesien, Posen, Ostbrandenburg): ev. Kirchenbücher teils
  im **Evangelischen Zentralarchiv Berlin** (Archion), teils in **polnischen Staatsarchiven** (szukajwarchiwach.gov.pl)
  oder verloren; Standesamtsregister aus diesen Gebieten teils beim **Standesamt I in Berlin**, teils in Polen; polnische
  Indexe in **Geneteka** [alles ungeprüft]. Orte über GOV mit heutigem Namen suchen (Hirschberg → Jelenia Góra).

## Katholisch

### Matricula (data.matricula-online.eu) – Hauptquelle für viele Bistümer
- Kostenlos, ohne Anmeldung. Betreiber: ICARUS (Wien); Inhalte verantworten die Archive [geprüft, Impressum].
- **Deutsche Bestände** [geprüft, /de/deutschland/, 24 Einträge, 9229 insgesamt]: Bistümer **Aachen, Augsburg, Bamberg,
  Dresden-Meißen, Eichstätt, Essen, Fulda, Hildesheim, Limburg, Magdeburg, Mainz, München und Freising, Münster, Osnabrück,
  Paderborn, Passau, Regensburg, Rottenburg-Stuttgart, Würzburg**, Offizialatsarchiv **Vechta**, Archiv des Katholischen
  **Militärbischofs** (Berlin, 1 Eintrag); außerdem **Landesarchiv Baden-Württemberg** (3483 – badische Standesbücher
  und Duplikate), Geheimes Staatsarchiv PK (1) und evangelisch nur die Archivstelle Boppard der EKiR (2).
  Die Zahl je Bistum sagt nicht, wie vollständig die Pfarreien sind – im Bistum nach der Pfarrei schauen.
- **Nicht auf Matricula** [geprüft, fehlen auf der Länderseite]: **Köln, Trier, Freiburg, Speyer, Erzbistum Berlin** u. a.
  → Trier und Speyer sind auf **Archion** (siehe oben); Köln, Freiburg und andere: Diözesanarchiv/Pfarramt anfragen,
  teils FamilySearch [ungeprüft].
- **Nutzungsbedingungen** [geprüft, /de/nutzungsbedingungen/]: Bilder unter **CC BY-NC-ND 2.0** (keine kommerzielle Nutzung,
  keine Bearbeitung); Daten nur im Rahmen von Personenstands- und Datenschutzrecht; geschützte Bücher sind gesperrt;
  wer Bilder veröffentlicht, muss das Archiv informieren (online: Link angeben). Speichern einzelner Bilder für private
  Forschung ist **nicht ausdrücklich geregelt**; die Seite rät vom Speichern großer Mengen ab; automatisiertes Abrufen
  ist nicht erwähnt [geprüft, dass nichts dazu steht]. Deshalb: nur Seiten speichern, die man wirklich liest,
  `tools/matricula.py` (über die Bremse) oder Bildschirmfoto.
- **Adressen:** `/de/deutschland/<bistum>/<pfarrei>/<signatur>/` (z. B. `/de/deutschland/passau/ludwigsthal/001/`)
  [geprüft]; Seitenparameter `?pg=N` [ungeprüft]. Bildadressen (img.data.matricula-online.eu…?csrf=…) laufen ab – frisch
  aus dem Browser holen (Dialog „Direkter Link zum Bild“). Kein Namensindex: Register im Buch nutzen.

### Diözesanarchive, Pfarrämter
- Bistümer ohne Matricula oder jüngere Bücher: **Diözesan-/Bistumsarchiv** (Lesesaal, Anfragen gegen Gebühr) oder das
  **Pfarramt** (oft Pfarrbüro; Auskünfte aus jüngeren Büchern nur an Berechtigte). Adressen: Website des Bistums, GenWiki.
- Kirchenbücher aus den Ostgebieten (z. B. Ermland, Schlesien): teils im Bischöflichen Zentralarchiv Regensburg, teils
  in Polen [ungeprüft].
- **Militär:** katholische Militärkirchenbücher beim Archiv des Katholischen Militärbischofs (auf Matricula, Berlin) [geprüft, dass vertreten];
  evangelische Militärkirchenbücher im EZA Berlin (Archion) [ungeprüft].

## Übergreifende Portale
- **FamilySearch** (www.familysearch.org) – kostenlos, Konto nötig; Betreiber ist die **Kirche Jesu Christi der Heiligen
  der Letzten Tage**. Sehr viele deutsche Kirchenbücher und Register als Mikrofilm-Digitalisate, Indexe; manche Bilder nur
  in FamilySearch-Centern oder Partnerbibliotheken sichtbar [ungeprüft]. **Nur lesen im Browser durch den Nutzer**, nichts
  hochladen (der „Family Tree“ ist öffentlich und gemeinschaftlich). Funde als `mh`/Hinweis, Bild prüfen.
- **Ancestry** (kostenpflichtig) – deutsche Sammlungen, u. a. indexierte Kirchenbücher und Hamburger Passagierlisten
  [ungeprüft, welche genau]. **MyHeritage** (kostenpflichtig) – Stammbäume, Smart Matches, Record Matches, DNA.
  Beide: nur im Browser durch den Nutzer, keine Massenabrufe (Kontosperre), Abo- und Kündigungsfristen im Blick
  behalten. Eigene Bäume dort per GEDCOM ein- und ausspielen (`daten.md`). Angaben fremder Bäume = `mh`.
- **Archivportal-D / Deutsche Digitale Bibliothek** (www.archivportal-d.de, www.deutsche-digitale-bibliothek.de):
  Findmittel vieler Archive, teils mit Digitalisaten; gut, um herauszufinden, **welches** Archiv etwas hat [ungeprüft].
- **Arcinsys** (Hessen, Niedersachsen/Bremen; Archivinformationssystem) – Findmittel und Digitalisate [Niedersachsen geprüft].
- **Landesarchive** mit eigenen Online-Findmitteln (Baden-Württemberg, Bayern, NRW, Sachsen …) – oft Personenstandsregister,
  Duplikate, Auswandererakten, Militärakten.

## Ergänzende Quellen
- **Ortsfamilienbücher (OFB) / Ortssippenbücher:** fertige Auswertungen der Kirchenbücher eines Orts. Online: Online-OFB
  bei CompGen (online-ofb.de bzw. ofb.genealogy.net); viele gedruckt (Bibliotheken, Vereine). Wie ein fremder Stammbaum:
  Hinweis, Belege am Kirchenbuch prüfen (`prob`, bis gelesen). [Existenz indirekt geprüft über des.genealogy.net]
- **GEDBAS** (gedbas.genealogy.net): kostenlose Stammbaumdatenbank von CompGen – Hinweise, Status `mh`. Nichts hochladen
  ohne Wunsch des Nutzers. [indirekt geprüft]
- **Verlustlisten Erster Weltkrieg:** von Ehrenamtlichen erfasst, durchsuchbar über CompGen (des.genealogy.net →
  „WW I Casualty List“) [geprüft, dass verlinkt]. Gibt Regiment und Herkunftsort.
- **Volksbund Deutsche Kriegsgräberfürsorge** – Gräbersuche online (Gefallene beider Weltkriege) [ungeprüft].
  **Deutsche Dienststelle (ehem. WASt)**, heute Bundesarchiv – Wehrmachtsunterlagen, Auskunft für Angehörige [ungeprüft].
  **Arolsen Archives** – NS-Verfolgung, Zwangsarbeit, Displaced Persons, Online-Archiv [ungeprüft].
- **Adressbücher** (Städte, ab 19. Jh.): Wohnort und Beruf Jahr für Jahr; viele digitalisiert (Landes- und
  Universitätsbibliotheken, CompGen-Adressbuchdatenbank) [ungeprüft].
- **Auswanderung:** Hamburger Passagierlisten 1850–1934 (Staatsarchiv Hamburg; Index bei Ancestry), Bremer Passagierlisten
  (meist verloren, Rest auf passagierlisten.de), Deutsche Auswanderer-Datenbank (Bremerhaven), Auswandererakten in
  Landesarchiven (Württemberg, Baden, Hessen – „Hessische Auswanderer“ in LAGIS, geprüft dass Modul existiert) [Rest ungeprüft].
- **Flucht und Vertreibung:** **Lastenausgleichsarchiv** im Bundesarchiv Bayreuth (Akten ab 1949: Besitz, Wohnort 1939,
  Familie), Heimatortskarteien, Vertriebenenausweise in der Familie [ungeprüft]. Der Kirchliche Suchdienst wurde 2015
  eingestellt – ältere Anleitungen, die dorthin verweisen, gelten nicht mehr.
- **Grundbücher, Steuerlisten, Lagerbücher, Kaufbücher (Württemberg), Inventuren und Teilungen:** wenn die Kirchenbücher
  schweigen (vor 1650, Lücken) – Staats-, Stadt- und Gemeindearchive [ungeprüft].
- **Zeitungen:** Familienanzeigen, Nachrufe – Deutsches Zeitungsportal (Deutsche Digitale Bibliothek) [ungeprüft].

## Was der Skill selbst abrufen darf
| Quelle | Wie |
|---|---|
| Archion, FamilySearch, Ancestry, MyHeritage, Geni | **nur der Nutzer im Browser**; du arbeitest mit Bildschirmfotos/Exporten. Gesperrt in `.claude/settings.json` und `tools/bremse.py`. |
| Matricula | Einzelseiten mit `tools/matricula.py` oder im Browser (10 s Abstand), keine ganzen Bücher |
| GOV, GenWiki, Online-OFB, GEDBAS, Archivportale | im Browser wie ein Mensch lesen (Bot-Sperren nicht umgehen) |
| OpenStreetMap Nominatim | nur über `tools/orte.py` (1 Anfrage/Sekunde) |
| Standesamt, Pfarramt, Archive | Anfrage als Entwurf für den Nutzer; **er** schickt sie ab |
