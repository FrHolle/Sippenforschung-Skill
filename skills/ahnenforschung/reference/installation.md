# Rechner und Projekt vorbereiten (Phase 0)

Lesen beim Anlegen eines Projekts oder wenn ein Werkzeug fehlt oder bei der Installation scheitert.

## Werkzeuge
Prüfen: `python3 --version` (≥ 3.9; Windows `python --version`), `node --version` (≥ 22.12, wegen Astro 7),
`magick -version` (ImageMagick 7; ist nur Version 6 mit dem Befehl `convert` vorhanden, nehmen die Werkzeuge sie außerhalb
von Windows selbst), `git --version`. Was fehlt, beim Installieren helfen. Systeminstallationen vom Nutzer bestätigen
lassen; interaktive Befehle gibst du ihm mit `!` davor, damit er sie selbst startet.

- **Linux (Debian/Ubuntu/Mint):** `sudo apt install python3 imagemagick git` – Node aus den Paketquellen ist oft zu alt:
  Node 22 LTS über nodejs.org (Binärarchiv) oder NodeSource bzw. `nvm`. Fedora: `sudo dnf install python3 ImageMagick git nodejs`
  (Version prüfen). Arch: `sudo pacman -S python imagemagick git nodejs npm`.
- **Windows 10/11:** winget, **immer mit allen Schaltern**, sonst bricht es an der Frage zur Quelle msstore ab:
  `winget install --id <paket> --source winget --accept-source-agreements --accept-package-agreements`
  (Pakete `Python.Python.3.12` mit `--scope user`, `OpenJS.NodeJS.LTS`, `ImageMagick.ImageMagick`, `Git.Git`).
  Danach **Claude Code neu starten**, damit PATH die Programme kennt.
- **macOS:** Homebrew `brew install python node imagemagick git`. (Nicht Schwerpunkt dieses Forks, sollte aber gehen.)

## Windows im Einzelnen
- **Python:** `python3` ist oft nur ein nicht funktionierender Platzhalter aus dem Microsoft Store („Python wurde nicht
  gefunden“). Prüfen mit `python --version` (oder `py -3 --version`) und in allen Befehlen des Skills statt `python3 -I`
  **`python -I -X utf8`** verwenden (geht nur der Launcher: `py -3 -I -X utf8`). `-I` ignoriert `PYTHONUTF8`; ohne
  `-X utf8` sind Ausgaben in eine Pipe oder Datei cp1252 – Umlaute und Zeichen wie „⚭“ oder „→“ gehen kaputt.
- Prüfen, **welches** Python es ist (`where python`) – es kann zu einem anderen Programm gehören (Inkscape, GIMP) und keine
  Zertifikate haben. Test: `python -I -c "import urllib.request; urllib.request.urlopen('https://data.matricula-online.eu')"`.
  Bei `CERTIFICATE_VERIFY_FAILED` normales Python installieren (winget oben) und mit vollem Pfad aufrufen
  (`%LOCALAPPDATA%\Programs\Python\Python312\python.exe`), bis Claude Code neu gestartet ist.
- **ImageMagick:** nach der Installation erst nach Neustart im PATH; die Werkzeuge suchen zusätzlich in
  `C:\Program Files\ImageMagick*`. **Nie `convert`** (das ist ein Windows-Systemprogramm zum Umwandeln von Laufwerken),
  immer `magick`.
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
1. Fragen, wo das Projekt liegen soll (Vorschlag `~/Ahnenforschung`, Windows `C:\Users\<name>\Ahnenforschung`), und anlegen:
   `python3 -I SKILL_DIR/tools/neues_projekt.py <ordner>`.
   Will der Nutzer zuerst sehen, wie die Website aussieht, daneben ein Beispiel anlegen:
   `… neues_projekt.py ~/Ahnenforschung-Beispiel --beispiel`, dann `cd web && npm install && npm run vorschau`
   (im Hintergrund) und den Link http://localhost:4321 schicken.
2. Im Projekt `git init` und erste Speicherung (git = Versionsgeschichte, falls etwas schiefgeht). Empfehlen, Claude Code
   künftig **aus diesem Ordner** zu starten (`CLAUDE.md` sorgt dafür, dass es nahtlos weitergeht).
3. In `daten/STAND.md` „Für wen“, Herkunftsregionen, Konfessionen und Zugänge ausfüllen, in `daten/web.json` den Titel
   („Familienchronik Rieger“), sobald der Familienname der Ausgangsperson bekannt ist.
4. Das Projekt enthält Familiendaten: nur in ein **privates** Repository hochladen, wenn überhaupt – nicht nötig, git
   funktioniert auch rein lokal.
