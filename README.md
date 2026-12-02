# Ahnenforschung – Skill für Claude Code

Claude begleitet Sie bei der Ahnenforschung **von den Erinnerungen der Familie über evangelische und katholische
Kirchenbücher und Standesamtsregister bis zu einer schönen Familien-Website** mit Ahnenfächer, Karte, Geschichte der
Familie und Ausschnitten der Originaleinträge samt Transkription und Übertragung.
Gedacht für Menschen, die noch nie Ahnenforschung betrieben haben und nicht programmieren – die technische Arbeit macht
Claude, Sie bringen das Wissen über die Familie mit und entscheiden.

**Die Website läuft rein lokal** – kein Webspace, kein Hosting, kein Konto bei Netlify oder Cloudflare nötig. Sie wird
auf dem eigenen Rechner (Linux oder Windows) gebaut und als Ordner per USB-Stick, ZIP oder E-Mail an die Familie
weitergegeben; ein Doppelklick auf `index.html` genügt.

**Version 0.1.0 (2. 12. 2026)** – erste Fassung des deutschen Forks. Änderungen: [CHANGELOG.md](CHANGELOG.md).

## Herkunft
Dies ist ein **deutscher Fork** des Skills [rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) von
**Jindřich Šaršon** (MIT-Lizenz, Version 0.12.1), der für tschechische Matriken entwickelt wurde. Übernommen wurden das
Datenmodell, die Arbeitsweise (Beleg zu jeder Angabe, Rechercheprotokoll, Statuswerte, Schutz Lebender), GEDCOM-Import
und -Export, Bildwerkzeuge, Prüfung und die Astro-Website. Alles Tschechienspezifische (ARON, Porta fontium, AHMP,
eBadatelna, Zoomify-Archive, Polizeimeldebögen …) wurde entfernt; Texte, Dateinamen und Datenfelder sind deutsch.
Fehler dieses Forks gehen nicht auf den ursprünglichen Autor zurück – bitte Rückmeldungen zum Fork nicht an ihn schicken.
Lizenz: MIT, siehe [LICENSE](LICENSE).

> **Bevor Sie anfangen – Haftungshinweis**
>
> Dieser Skill **ersetzt keine Genealogin und keinen erfahrenen Forscher**. Er ist ein Hilfsmittel, das schnell viele
> Einträge durchgehen kann. Künstliche Intelligenz macht Fehler: Sie liest einen Namen falsch, verwechselt zwei Johann
> aus demselben Dorf oder verbindet Familien, die nicht zusammengehören. Der Skill versucht das zu verhindern – zu jeder
> Angabe gibt es eine Quelle und einen Ausschnitt des Originaleintrags, Unsicheres ist markiert –, aber **für die
> Richtigkeit des Stammbaums sind Sie selbst verantwortlich**. Nutzung auf eigenes Risiko; die Software wird ohne
> Gewährleistung bereitgestellt (MIT-Lizenz). Die Hinweise zu Archiven, Fristen und Nutzungsbedingungen sind kein Rechtsrat
> und können veraltet sein (Stand 2. 12. 2026, siehe `reference/archive.md`).
>
> Wer einen verlässlichen Stammbaum braucht (Erbschaft, Veröffentlichung) oder feststeckt, wendet sich an genealogische
> Vereine (z. B. regionale Vereine im Verein für Computergenealogie, Deutsche Arbeitsgemeinschaft genealogischer Verbände)
> oder an Berufsgenealogen. Ein Stammbaum aus diesem Skill mit Quelle und Bild zu jeder Angabe ist dafür eine gute Grundlage.

## Was der Skill kann
- Gespräch mit der Familie strukturieren, Dokumente auswerten (Stammbuch, Ahnenpass, Totenzettel, Briefe).
- Vorhandene Stammbäume einlesen (GEDCOM aus MyHeritage, Ancestry, Gramps, Ahnenblatt …; MyHeritage-Sicherung `.ftb`)
  und den eigenen Stammbaum als GEDCOM exportieren (ohne Lebende, außer Sie wollen es ausdrücklich).
- Durch die Quellenlandschaft führen: **Archion** (evangelisch), **Matricula** (katholische Bistümer, badische
  Standesbücher), Landeskirchliche und Diözesanarchive, Landesarchive, Standesämter mit den Sperrfristen des PStG,
  FamilySearch, Ancestry, MyHeritage, Ortsfamilienbücher, GEDBAS, GOV, Verlustlisten, Auswanderer- und Lastenausgleichsquellen.
- Einträge in **Kurrent, Sütterlin und Latein** lesen, transkribieren und übertragen; Konfessionswechsel und Mischehen
  berücksichtigen (Suche in beiden Kirchen).
- Für jeden Eintrag Ausschnitt, Markierung, Transkription und Übertragung anlegen; alles prüft `kontrolle.py`.
- Wissenswertes und eine Geschichte der Hauptlinie schreiben.
- Eine Familien-Website bauen: lokal ansehen (`npm run vorschau`) oder als Offline-Ordner weitergeben (`npm run offline`).

**Kostenpflichtige Portale (Archion, Ancestry, MyHeritage) und FamilySearch liest nur der Nutzer im eigenen Browser.**
Claude ruft sie nie automatisiert ab (das verbieten die Nutzungsbedingungen, und Konten werden gesperrt); Sie schicken
Bildschirmfotos der Einträge, Claude liest, schneidet aus und trägt ein.

## Was Sie brauchen
- **Claude Code** (Desktop-App oder Kommandozeile) und ein bezahltes Claude-Abo. Ahnenforschung ist lange Arbeit – rechnen
  Sie mit mehreren Abenden und spürbarem Verbrauch; zum Ausprobieren reicht ein kleiner Tarif.
- **Linux oder Windows 10/11** (macOS sollte auch gehen, ist hier aber nicht Schwerpunkt).
- **Python ≥ 3.9**, **Node.js ≥ 22.12** (für Astro 7), **ImageMagick**, **git**. Claude prüft, was fehlt, und hilft bei der Installation:
  - Linux (Debian/Ubuntu/Mint): `sudo apt install python3 imagemagick git`, Node 22 LTS von nodejs.org oder über `nvm`
    (die Version aus den Paketquellen ist oft zu alt).
  - Windows: `winget install --id Python.Python.3.12 --scope user --source winget --accept-source-agreements --accept-package-agreements`
    (genauso `OpenJS.NodeJS.LTS`, `ImageMagick.ImageMagick`, `Git.Git`), danach Claude Code neu starten.
    Unter Windows heißt der Python-Aufruf `python -I -X utf8` statt `python3 -I`, ImageMagick immer `magick`, nie `convert`.
- Optional: Archion-Pass (ab 19,90 € für einen Monat, Stand 2. 12. 2026), Konten bei FamilySearch, Ancestry oder MyHeritage.

## Installation

### Variante A – manuell (empfohlen, solange der Fork nicht veröffentlicht ist)
Ordner `skills/ahnenforschung` aus diesem Repository nach
- Linux: `~/.claude/skills/ahnenforschung/`
- Windows: `C:\Users\<Name>\.claude\skills\ahnenforschung\`

kopieren, sodass dort `SKILL.md` liegt. Claude Code neu starten.

Linux:
```bash
mkdir -p ~/.claude/skills && cp -r skills/ahnenforschung ~/.claude/skills/
```
Windows (PowerShell):
```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills" | Out-Null; Copy-Item -Recurse skills\ahnenforschung "$env:USERPROFILE\.claude\skills\"
```

### Variante B – als Plugin aus einem eigenen Repository
Liegt der Fork in einem (privaten oder öffentlichen) Git-Repository `<besitzer>/ahnenforschung-skill`, in Claude Code:
```
/plugin marketplace add <besitzer>/ahnenforschung-skill
/plugin install ahnenforschung@ahnenforschung-skill
```
Danach Claude Code neu starten. Aktualisieren: `claude plugin marketplace update ahnenforschung-skill` und
`claude plugin update ahnenforschung@ahnenforschung-skill`.

## Schnellstart
1. Claude Code starten und schreiben:
   > Ich möchte den Stammbaum meiner Familie erforschen.

   oder direkt `/ahnenforschung`.
2. Claude prüft die Programme, legt einen Projektordner an (z. B. `~/Ahnenforschung`) und fragt nach der Familie –
   auch nach **Herkunftsregionen und Konfessionen**, damit es die richtigen Archive vorschlägt.
3. **Künftig Claude Code direkt im Projektordner öffnen** (`cd ~/Ahnenforschung && claude` bzw. in der App diesen Ordner
   wählen). Claude liest, wo Sie aufgehört haben, und macht weiter.

Erst einmal sehen, wie die Website aussieht? Sagen Sie: *„Zeig mir die Beispiel-Website.“* Claude legt ein Projekt mit
der erfundenen Familie Rieger/Hofmann an (evangelisch in Württemberg, katholisch in Oberschwaben, Flüchtlinge aus
Schlesien) und startet die Vorschau. Von Hand:
```bash
python3 -I ~/.claude/skills/ahnenforschung/tools/neues_projekt.py ~/Ahnenforschung-Beispiel --beispiel
```
```bash
cd ~/Ahnenforschung-Beispiel/web && npm install && npm run vorschau
```
Dann http://localhost:4321 öffnen. Offline-Fassung zum Weitergeben: `npm run offline` → Ordner `website/`.

## Ablauf
| Phase | Was Sie tun | Was Claude tut |
|---|---|---|
| 0. Vorbereitung | Programminstallation bestätigen | legt das Projekt an |
| 1. Gespräch | erzählen, Dokumente liefern, Verwandte fragen | notiert, liest Dokumente, schlägt Fragen vor |
| 2. Kirchenbücher | Archion/Ancestry/MyHeritage im Browser öffnen und Bildschirmfotos schicken, Strittiges entscheiden | findet die Bücher, liest Einträge, schneidet aus, transkribiert, führt das Rechercheprotokoll |
| 3. Geschichten | Familienerzählungen ergänzen, Texte freigeben | sammelt Wissenswertes, schreibt die „Geschichte der <Familie>“ |
| 4. Website | anschauen, Wünsche äußern, Weitergabe freigeben | baut die Website, zeigt die Vorschau, erstellt die Offline-Fassung |

Standesamtsregister (ab 1876, in Preußen ab Oktober 1874) sind nach 110 Jahren (Geburt), 80 Jahren (Ehe) und 30 Jahren (Tod)
frei im Archiv; Jüngeres bekommen Sie beim Standesamt als direkte Nachfahrin oder direkter Nachfahre (§ 62 PStG).
Claude sagt Ihnen, wann das nötig ist, und entwirft die Anfrage.

## Was im Repository liegt
```
skills/ahnenforschung/
  SKILL.md        Anleitung für Claude (Phasen, Regeln)
  VERSION         Versionsnummer des Skills
  reference/      installation, archive, kirchenbuecher, methodik, daten, geschichten, website, datenschutz
  tools/          Python-Werkzeuge (Ausschnitte, Rahmen, Prüfung, Karte, GEDCOM, Matricula, Bremse, Export zur Website, Fächer)
  template/       Projektvorlage: leere Daten, Beispielfamilie, Website (Astro)
tests/            automatische Tests der Werkzeuge (python3 -m unittest)
.claude-plugin/   Installation als Plugin
```

## Getestet
Siehe CHANGELOG, Abschnitt „Geprüft“. Kurz: unter **Linux** (Python 3.12, Node 22, ImageMagick 6) Projekt aus der Vorlage
angelegt, Beispielfamilie geprüft, Website gebaut, Offline-Fassung per Doppelklick in Firefox geöffnet, Tests grün.
**Windows ist nicht getestet** – die Werkzeuge sind darauf ausgelegt (keine Bash-Skripte, UTF-8, `magick`), Rückmeldungen
sind willkommen.
