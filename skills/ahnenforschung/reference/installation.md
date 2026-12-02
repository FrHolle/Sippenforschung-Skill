# Rechner und Projekt vorbereiten (Phase 0)

Lesen beim Anlegen eines Projekts oder wenn ein Werkzeug fehlt oder bei der Installation scheitert.

## Werkzeuge
**Zuerst** `python3 -I SKILL_DIR/tools/umgebung.py` (Windows `python -I -X utf8 …`): zeigt OK/FEHLT für Python ≥ 3.9,
Bilder (Pillow, ersatzweise ImageMagick) und git und was jeweils zu tun ist; letzte Zeile `ALLES_DA`
oder `FEHLT: …`. Fehlt viel, dem Nutzer das **Einrichtungsprogramm** aus dem README vorschlagen (Windows:
`installieren\windows.cmd` doppelklicken; Linux/macOS: `bash installieren/linux-macos.sh`) – das ist für Einsteiger
leichter als einzelne Befehle. Die Einzeiler im README sind an eine Version gebunden und prüfen die Prüfsumme des
geladenen Pakets; schlägt die Prüfung fehl, nichts umgehen (nicht von `main` laden, nicht ohne Prüfung kopieren),
sondern dem Nutzer sagen und im Repository nachsehen, ob es die Version als Release gibt.
Alte Fassungen legt das Einrichtungsprogramm in `~/.claude/skill-sicherungen/` ab. Taucht in der Skill-Liste ein
zweiter Skill `ahnenforschung.alt-…` auf (Rest eines älteren Einrichtungsprogramms), das Einrichtungsprogramm erneut
starten – es räumt ihn dorthin um.

Bilder: Die Werkzeuge nehmen **Pillow** (Python-Paket), sonst ImageMagick (`magick`; Version 6 als `convert` nur außerhalb
von Windows). Pillow muss für `python -I` sichtbar sein – also im Paketordner von Python selbst, nicht im Benutzerordner
(`pip install --user`). Test: `python3 -I SKILL_DIR/tools/bild.py`. Was fehlt, beim Installieren helfen. Systeminstallationen vom Nutzer bestätigen
lassen; interaktive Befehle gibst du ihm mit `!` davor, damit er sie selbst startet.

- **Linux (Debian/Ubuntu/Mint):** `sudo apt install python3 python3-pil git`. Fedora: `sudo dnf install python3 python3-pillow git`.
  Arch: `sudo pacman -S python python-pillow git`. (`pip install Pillow` scheitert unter
  Debian/Ubuntu an „externally-managed-environment“ – dort das Paket `python3-pil` nehmen.)
- **Windows 10/11:** winget, **immer mit allen Schaltern**, sonst bricht es an der Frage zur Quelle msstore ab:
  `winget install --id <paket> --source winget --accept-source-agreements --accept-package-agreements`
  (Pakete `Python.Python.3.12` mit `--scope user` und `Git.Git`), dann `python -m pip install Pillow`.
  Danach **Claude Code neu starten**, damit PATH die Programme kennt.
- **macOS:** Homebrew `brew install python pillow git`. (Nicht Schwerpunkt dieses Forks, sollte aber gehen.)

## Windows im Einzelnen
- **Python:** `python3` ist oft nur ein nicht funktionierender Platzhalter aus dem Microsoft Store („Python wurde nicht
  gefunden“). Prüfen mit `python --version` (oder `py -3 --version`) und in allen Befehlen des Skills statt `python3 -I`
  **`python -I -X utf8`** verwenden (geht nur der Launcher: `py -3 -I -X utf8`). `-I` ignoriert `PYTHONUTF8`; ohne
  `-X utf8` sind Ausgaben in eine Pipe oder Datei cp1252 – Umlaute und Zeichen wie „⚭“ oder „→“ gehen kaputt.
- Prüfen, **welches** Python es ist (`where python`) – es kann zu einem anderen Programm gehören (Inkscape, GIMP) und keine
  Zertifikate haben. Test: `python -I -c "import urllib.request; urllib.request.urlopen('https://data.matricula-online.eu')"`.
  Bei `CERTIFICATE_VERIFY_FAILED` normales Python installieren (winget oben) und mit vollem Pfad aufrufen
  (`%LOCALAPPDATA%\Programs\Python\Python312\python.exe`), bis Claude Code neu gestartet ist.
- **Pillow** statt ImageMagick: `python -m pip install Pillow` (mit dem Python, das die Werkzeuge benutzen). Ist Python
  für alle Benutzer unter `C:\Program Files` installiert, landet Pillow ohne Adminrechte im Benutzerordner und ist für
  `python -I` unsichtbar – dann Python per winget mit `--scope user` installieren oder ersatzweise ImageMagick
  (`ImageMagick.ImageMagick`; nach Neustart im PATH, die Werkzeuge suchen auch in `C:\Program Files\ImageMagick*`).
  **Nie `convert`** (das ist ein Windows-Systemprogramm zum Umwandeln von Laufwerken).
- **Shell:** Claude Code nutzt unter Windows Git Bash oder PowerShell. Alle Werkzeuge sind Python-Skripte und laufen
  in beiden. Längere Einmal-Skripte nicht als Heredoc (`python - <<EOF`), sondern als Datei in `arbeit/` schreiben und starten.
- **Pfade mit Leerzeichen und Umlauten** (z. B. `C:\Users\Jürgen\Dokumente\Ahnenforschung`) funktionieren; in Befehlen
  in Anführungszeichen setzen. Projekt nicht in einen Ordner legen, den OneDrive „nur online“ hält (Dateien fehlen dann
  lokal) – lieber `C:\Users\<name>\Ahnenforschung`.
- **Zeilenenden:** Das Projekt bringt `.gitattributes` mit (`eol=lf`), damit git unter Windows (core.autocrlf) die
  Datendateien nicht als komplett geändert anzeigt. Die Werkzeuge schreiben immer UTF-8 mit LF.
- Diese Regeln gleich nach dem Anlegen ins `CLAUDE.md` des Projekts schreiben und Helfern mitgeben.

## Browser
Für Archion, FamilySearch, Ancestry und MyHeritage liest **der Nutzer im eigenen Browser** und schickt dir Bildschirmfotos.
Für frei zugängliche Seiten (Matricula, GenWiki, GOV, Online-OFB, Archivportale) kannst du den eingebauten Browser oder
Claude in Chrome nutzen – Tempo wie ein Mensch (SKILL.md, Schonend mit Archiven).
Bildschirmfoto: Windows **Win+Umschalt+S** (dann in Paint/Fotos speichern oder direkt in den Chat einfügen), Linux die
Taste **Druck** bzw. das Bildschirmfoto-Werkzeug der Oberfläche; Datei nach `arbeit/` legen. Vorher im Viewer so weit
vergrößern, dass der Eintrag den Bildschirm füllt.

## Projekt anlegen
**Das eigene Projekt kommt immer zuerst** – auch wenn der Nutzer als Erstes „zeig mir die Website“ oder „wie sieht das
aus?“ schreibt. Ein Beispiel allein ist kein Anfang: Wer nur das Beispiel sieht, hat danach kein eigenes Projekt.
1. Ordner wählen: Ist der Arbeitsordner der Sitzung leer oder schon für die Ahnenforschung gedacht (z. B.
   `~/Ahnenforschung`), **dort** anlegen, ohne lange zu fragen. Sonst fragen (Vorschlag `~/Ahnenforschung`, Windows
   `C:\Users\<name>\Ahnenforschung`). Anlegen: `python3 -I SKILL_DIR/tools/neues_projekt.py <ordner>` (ohne `--beispiel`).
2. Im Projekt `git init` und erste Speicherung (git = Versionsgeschichte, falls etwas schiefgeht). Empfehlen, Claude
   künftig **aus diesem Ordner** zu starten (Claude-Desktop-App: diesen Ordner öffnen; `CLAUDE.md` sorgt dafür, dass es
   nahtlos weitergeht).
3. Will der Nutzer sehen, wie die Website am Ende aussieht, **zusätzlich** ein Beispiel daneben anlegen:
   `… neues_projekt.py ~/Ahnenforschung-Beispiel --beispiel`, dort `python3 -I tools/website.py --vorschau --port 4322`
   im Hintergrund starten und http://localhost:4322 schicken. Dazu sagen: „Das ist eine erfundene Beispielfamilie – Ihre
   eigene entsteht in <ordner>.“ Das Beispiel hat ein eigenes `CLAUDE.md`, das Weiterforschen dort verhindert, und den
   Port 4322, damit es die Vorschau des eigenen Projekts (4321) nicht blockiert. Nach dem Anschauen die Vorschau
   **beenden** (Hintergrundprozess stoppen) und **ohne erneut um Erlaubnis zu fragen** im eigenen Projekt mit dem
   nächsten Schritt weitermachen.
4. In `daten/STAND.md` „Für wen“, Herkunftsregionen, Konfessionen und Zugänge ausfüllen, in `daten/web.json` den Titel
   („Familienchronik <Familienname>“), sobald der Familienname der Ausgangsperson bekannt ist. Dann Phase 1.
   `tools/kontrolle.py` meldet in einem frischen Projekt nur „Noch keine Personen“ – das ist richtig, kein Fehler.
5. Meldet `website.py --vorschau` „Port 4321 ist belegt“, nennt es den Titel der Website, die dort läuft. Ist es eine
   andere (etwa das Beispiel), diesen Hintergrundprozess beenden – sonst zeigt localhost:4321 weiter die falsche Familie.
6. Das Projekt enthält Familiendaten: nur in ein **privates** Repository hochladen, wenn überhaupt – nicht nötig, git
   funktioniert auch rein lokal.
