# Ahnenforschung – Skill für Claude Code

Claude begleitet Sie bei der Ahnenforschung **von den Erinnerungen der Familie über evangelische und katholische
Kirchenbücher und Standesamtsregister bis zu einer schönen Familien-Website** mit Ahnenfächer, Karte, Geschichte der
Familie und Ausschnitten der Originaleinträge samt Transkription und Übertragung.
Gedacht für Menschen, die noch nie Ahnenforschung betrieben haben und nicht programmieren – die technische Arbeit macht
Claude, Sie bringen das Wissen über die Familie mit und entscheiden.

**Die Website läuft rein lokal** – kein Webspace, kein Hosting, kein Konto bei Netlify oder Cloudflare nötig. Sie wird
auf dem eigenen Rechner (Linux oder Windows) gebaut und als Ordner per USB-Stick, ZIP oder E-Mail an die Familie
weitergegeben; ein Doppelklick auf `index.html` genügt.

**Version 0.2.3 (2. 12. 2026)** – eigenes Projekt immer zuerst, Beispiel klar getrennt. 0.2.2: Einzeiler mit fester
Version und Prüfsumme. 0.2.1: Sicherheitskorrekturen (Links, Vorschau-Server, fremde Texte). 0.2.0: Website in reinem
Python (kein Node.js mehr), Daten als JSON, Einrichtungsprogramm, Pillow statt ImageMagick, automatische Prüfung auf Linux,
Windows und macOS. Änderungen: [CHANGELOG.md](CHANGELOG.md).

## Herkunft
Dies ist ein **deutscher Fork** des Skills [rodokmen-skill](https://github.com/sarsonj/rodokmen-skill) von
**Jindřich Šaršon** (MIT-Lizenz, Version 0.12.1), der für tschechische Matriken entwickelt wurde. Übernommen wurden das
Datenmodell, die Arbeitsweise (Beleg zu jeder Angabe, Rechercheprotokoll, Statuswerte, Schutz Lebender), GEDCOM-Import
und -Export, Bildwerkzeuge, Prüfung und der Aufbau der Website (seit 0.2.0 ohne Astro, in reinem Python). Alles Tschechienspezifische (ARON, Porta fontium, AHMP,
eBadatelna, Zoomify-Archive, Polizeimeldebögen …) wurde entfernt; Texte, Dateinamen und Datenfelder sind deutsch.
Fehler dieses Forks gehen nicht auf den ursprünglichen Autor zurück – bitte Rückmeldungen zum Fork nicht an ihn schicken.
Lizenz: MIT, siehe [LICENSE](LICENSE). Mitgeliefert für die Karte: [Leaflet](https://leafletjs.com) 1.9.4
(BSD-2-Clause, `skills/ahnenforschung/template/web/leaflet/LICENSE`).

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
- Eine Familien-Website bauen – nur mit Python: als Ordner `website/` weitergeben (Doppelklick auf `index.html`, auch die
  Suche geht ohne Server) oder lokal ansehen (`tools/website.py --vorschau`).

**Kostenpflichtige Portale (Archion, Ancestry, MyHeritage) und FamilySearch liest nur der Nutzer im eigenen Browser.**
Claude ruft sie nie automatisiert ab (das verbieten die Nutzungsbedingungen, und Konten werden gesperrt); Sie schicken
Bildschirmfotos der Einträge, Claude liest, schneidet aus und trägt ein.

## Was Sie brauchen
- **Claude Code** (Desktop-App oder Kommandozeile) und ein bezahltes Claude-Abo. Ahnenforschung ist lange Arbeit – rechnen
  Sie mit mehreren Abenden und spürbarem Verbrauch; zum Ausprobieren reicht ein kleiner Tarif.
- **Linux oder Windows 10/11** (macOS sollte auch gehen, ist hier aber nicht Schwerpunkt).
- **Python ≥ 3.9** mit **Pillow** (Bilder) und **git** – sonst nichts, auch kein Node.js. Am einfachsten richtet das
  **Einrichtungsprogramm** alles ein (Variante C unten); sonst prüft Claude, was fehlt, und hilft bei der Installation.
  ImageMagick geht weiterhin statt Pillow, wird aber nicht gebraucht.
  - Linux (Debian/Ubuntu/Mint): `sudo apt install python3 python3-pil git`.
  - Windows: `winget install --id Python.Python.3.12 --scope user --source winget --accept-source-agreements --accept-package-agreements`
    (genauso `Git.Git`), dann `python -m pip install Pillow`, danach Claude Code neu starten.
    Unter Windows heißt der Python-Aufruf `python -I -X utf8` statt `python3 -I`.
- Optional: Archion-Pass (ab 19,90 € für einen Monat, Stand 2. 12. 2026), Konten bei FamilySearch, Ancestry oder MyHeritage.

## Installation

### Variante A – als Plugin (empfohlen)
In Claude Code:
```
/plugin marketplace add FrHolle/Sippenforschung-Skill
/plugin install ahnenforschung@ahnenforschung-skill
```
Danach Claude Code neu starten. Aktualisieren: `claude plugin marketplace update ahnenforschung-skill` und
`claude plugin update ahnenforschung@ahnenforschung-skill` (oder in `/plugin` automatische Aktualisierung einschalten).

### Variante B – manuell
Repository herunterladen (`git clone https://github.com/FrHolle/Sippenforschung-Skill.git` oder auf GitHub
„Code → Download ZIP“) und den Ordner `skills/ahnenforschung` nach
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

### Variante C – Einrichtungsprogramm (für Einsteiger)
Installiert, was fehlt (Python, Pillow, git – jeweils nach Rückfrage), kopiert den Skill nach
`~/.claude/skills/ahnenforschung` und prüft am Ende alles mit `tools/umgebung.py`.

Die Einzeiler unten sind an eine **feste Version** gebunden: Das Skript lädt genau das Release-Paket dieser Version
und prüft dessen SHA-256-Prüfsumme, die im Skript steht. Passt sie nicht, bricht es ab, ohne etwas zu ändern. Spätere
Änderungen am Repository erreichen Ihren Rechner also nur über eine neue Version, nicht unbemerkt.

- **Windows:** Repository als ZIP herunterladen („Code → Download ZIP“), entpacken und im Ordner `installieren` auf
  **`windows.cmd` doppelklicken**. Oder in PowerShell ohne Download:
  ```powershell
  irm https://raw.githubusercontent.com/FrHolle/Sippenforschung-Skill/v0.2.3/installieren/windows.ps1 | iex
  ```
- **Linux und macOS:** im Repository-Ordner
  ```bash
  bash installieren/linux-macos.sh
  ```
  oder ohne Download:
  ```bash
  curl -fsSL https://raw.githubusercontent.com/FrHolle/Sippenforschung-Skill/v0.2.3/installieren/linux-macos.sh | bash
  ```
  Unter Linux werden Pakete mit `sudo` über apt, dnf, pacman oder zypper installiert, unter macOS über Homebrew.

Optionen: `--nur-pruefen` / `-NurPruefen` (nichts installieren), `--ohne-programme` / `-OhneProgramme` (nur Skill
kopieren), `--ja` / `-Ja` (keine Rückfragen). Eine schon vorhandene Fassung wird nach `~/.claude/skill-sicherungen/`
verschoben (die letzten 3 bleiben), nicht gelöscht – und nicht im Skill-Ordner abgelegt, wo Claude Code sie als zweiten
Skill laden würde. Reste älterer Einrichtungsprogramme (`ahnenforschung.alt-…` im Skill-Ordner) räumt es dorthin um.
Danach Claude Code neu starten. Bitte nur **eine** Variante nutzen (Plugin **oder** Kopie), sonst gibt es den Skill doppelt.

## Schnellstart
1. Claude Code starten und schreiben:
   > Ich möchte den Stammbaum meiner Familie erforschen.

   oder direkt `/ahnenforschung`.
2. Claude prüft die Programme, legt einen Projektordner an (z. B. `~/Ahnenforschung`) und fragt nach der Familie –
   auch nach **Herkunftsregionen und Konfessionen**, damit es die richtigen Archive vorschlägt.
3. **Künftig Claude Code direkt im Projektordner öffnen** (`cd ~/Ahnenforschung && claude` bzw. in der App diesen Ordner
   wählen). Claude liest, wo Sie aufgehört haben, und macht weiter.

Erst einmal sehen, wie die Website aussieht? Sagen Sie: *„Zeig mir auch die Beispiel-Website.“* Claude legt zuerst Ihr
eigenes Projekt an und **zusätzlich** daneben ein Beispiel mit der erfundenen Familie Rieger/Hofmann (evangelisch in
Württemberg, katholisch in Oberschwaben, Flüchtlinge aus Schlesien) und startet dessen Vorschau auf Port 4322 – so
blockiert sie die Vorschau Ihres eigenen Projekts (4321) nicht. Im Beispielordner wird nicht geforscht. Von Hand:
```bash
python3 -I ~/.claude/skills/ahnenforschung/tools/neues_projekt.py ~/Ahnenforschung-Beispiel --beispiel
```
```bash
cd ~/Ahnenforschung-Beispiel && python3 -I tools/website.py --vorschau --port 4322
```
Dann http://localhost:4322 öffnen (mit Strg+C beenden). Oder ohne Server: Doppelklick auf `~/Ahnenforschung-Beispiel/website/index.html` –
dieser Ordner ist auch die Fassung zum Weitergeben.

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

## Neue Version veröffentlichen (für Betreuer)
1. Änderungen machen, `skills/ahnenforschung/VERSION` und `.claude-plugin/plugin.json` erhöhen, CHANGELOG ergänzen.
2. `python3 installieren/paket.py --eintragen` – schreibt Version und Prüfsummen in beide Einrichtungsprogramme und die
   Einzeiler oben. Vergessen geht nicht: Tests und CI (`paket.py --pruefen`) schlagen sonst fehl.
3. PR mergen, dann den Tag setzen: `git tag v<version> && git push origin v<version>`. Der Workflow
   `.github/workflows/release.yml` baut die Pakete, prüft sie gegen die eingetragenen Prüfsummen und legt das Release
   an. Erst danach funktionieren die Einzeiler der neuen Version.

## Was im Repository liegt
```
skills/ahnenforschung/
  SKILL.md        Anleitung für Claude (Phasen, Regeln)
  VERSION         Versionsnummer des Skills
  reference/      installation, archive, kirchenbuecher, methodik, daten, geschichten, website, datenschutz
  tools/          Python-Werkzeuge (Ausschnitte, Rahmen, Prüfung, Karte, GEDCOM, Matricula, Bremse, Export zur Website, Fächer)
  template/       Projektvorlage: leere Daten, Beispielfamilie, Gestaltung und Skripte der Website (web/)
installieren/     Einrichtungsprogramm (windows.cmd/.ps1, linux-macos.sh) und paket.py (Release-Pakete, Prüfsummen)
tests/            automatische Tests der Werkzeuge (python3 -m unittest)
.github/          automatische Prüfung auf Linux, Windows und macOS (GitHub Actions)
.claude-plugin/   Installation als Plugin
```

## Getestet
Bei jeder Änderung prüft GitHub Actions (`.github/workflows/pruefen.yml`) automatisch auf **Linux, Windows und macOS**:
alle Werkzeug-Tests (Bilder mit Pillow und – unter Linux – zusätzlich mit ImageMagick, Python 3.9 und 3.12; die Website
wird gebaut und jeder Link auf eine vorhandene Datei geprüft), Beispielprojekt anlegen und prüfen, Website bauen, Einrichtungsprogramm (ohne Programminstallation, unter Windows in
PowerShell 5.1 und 7). Nicht automatisch geprüft: die Installation über winget/apt/brew selbst, die Bedienung in Claude Code
unter Windows und das Öffnen der Offline-Fassung im Browser – Rückmeldungen dazu sind willkommen.
