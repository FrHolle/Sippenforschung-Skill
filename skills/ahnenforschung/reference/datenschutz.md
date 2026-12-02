# Datenschutz, Ethik und fremde Dienste

Kein Rechtsrat – der Skill gibt Orientierung. Bei Zweifeln (z. B. Veröffentlichung in einem Buch) Fachleute fragen.

## Lebende Menschen
- Auf der Website nur Name und Geburtsjahr (`note="Lebend – nur Grunddaten."`). Keine Adressen, Telefonnummern,
  Gesundheitsdaten, Scheidungen, unehelichen Kinder bei Lebenden oder kürzlich Verstorbenen ohne Zustimmung der Familie.
  Die Konfession ist nach der DSGVO eine besondere Kategorie – bei Lebenden nur mit Zustimmung angeben (`kon` weglassen).
- Sensibles aus jüngerer Vergangenheit (Suizid, Haft, Krankheit, NS-Belastung oder -Verfolgung, Euthanasie) – den Nutzer
  fragen, ob und wie es erwähnt wird.
- Alte Kirchenbuchangaben sind frei zugänglich, aber auch für sie gilt Rücksicht (niemanden bloßstellen).

## Bevor die Website weitergegeben wird
`python3 -I tools/kontrolle.py` meldet `SENSIBEL` bei Texten aus den letzten ~100 Jahren (Suizid, Krankheit, Scheidung,
Schulden, uneheliches Kind, NSDAP, Todesursache …), die auf die Website kommen – in Notizen und Fakten, bei „Offene Fragen“
(`fragen`), bei Seitenverwandten, in Wissenswertes und Geschichte. Was der Nutzer freigibt, als Textstück in
`web.json` → `sensibel_freigegeben`. Angaben aus Stammbäumen und von der Familie sind oft genau solche – für die Forschung ja,
auf die Website nur mit Zustimmung. Mit dem Nutzer durchgehen:
1. Liste der Lebenden auf der Website und was dort über sie steht.
2. Familienfotos und Dokumente – einverstanden sind die Abgebildeten (oder ihre Familie)?
3. Kontakt auf der Website – will der Nutzer seine E-Mail-Adresse dort haben?
4. **Wer bekommt den Ordner?** Die Offline-Website hat keinen Zugangsschutz. Nur an Familie; nicht öffentlich ins Netz stellen.
Erst dann `python3 -I tools/website.py` und den Ordner `website/` weitergeben (`website.md`).

## Bilder aus Archiven
- **Archion:** AGB § 5.1 c) verbietet, Inhalte über die angebotenen Funktionen hinaus zu vervielfältigen oder öffentlich
  zugänglich zu machen (`archive.md`). Ausschnitte nur für die private Familien-Website, die nicht öffentlich ist.
- **Matricula:** CC BY-NC-ND 2.0; bei Veröffentlichung das Archiv informieren und verlinken.
- **FamilySearch, Ancestry, MyHeritage:** eigene Bedingungen; Bilder nicht öffentlich weiterverbreiten.
- Im Zweifel auf der Website nur Transkription und Quellenangabe statt Bild – dafür `ausschnitte/<schluessel>.jpg` weglassen.

## Kostenpflichtige und fremde Dienste (Archion, Ancestry, MyHeritage, FamilySearch, Geni)
- Anmeldung, Zahlung und Abos erledigt **nur der Nutzer**. Probeabos verlängern sich oft kostenpflichtig – daran erinnern,
  wann sie enden und wo man kündigt. Archion-Pässe enden von selbst.
- **Keine Massenabrufe, keine Downloads per Skript.** Automatisches Durchgehen führt zu Kontosperren (beim tschechischen
  Original: Sperre eines MyHeritage-Kontos nach ~180 automatisch abgerufenen Datensätzen, mitten im bezahlten Probezeitraum).
  Nur einzelne, benötigte Einträge im Tempo eines Menschen; lieber den Nutzer um einen GEDCOM-Export oder Bildschirmfotos bitten.
- Angaben von dort haben Status `mh` und werden immer im Kirchenbuch geprüft.
- **Nichts hochladen** (FamilySearch Family Tree, MyHeritage, Ancestry, GEDBAS) ohne ausdrücklichen Wunsch – und dann ohne
  Lebende (`ged_export.py` ohne `--mit-lebenden`).

## Archivportale allgemein
Kostenlos und öffentlich, aber Server mit begrenzter Kraft: nur Bilder holen, die gelesen werden, keine ganzen Bücher,
keine parallelen Abrufe. Quellenangabe immer bis zur Bildnummer (nachprüfbar).

## Daten in git und Weitergabe
Das Projekt enthält personenbezogene Daten der Familie. git lokal genügt. Wenn GitHub o. Ä., dann **nur privat**.
Cloud-Ordner (Nextcloud, OneDrive, Dropbox) sind möglich, dann liegt aber alles auch dort.
