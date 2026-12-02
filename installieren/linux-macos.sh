#!/usr/bin/env bash
# Einrichtung des Skills „ahnenforschung“ unter Linux und macOS.
#
# Aus dem heruntergeladenen Repository:   bash installieren/linux-macos.sh
# Ohne Download vorher (feste Version, siehe README):
#   curl -fsSL https://raw.githubusercontent.com/FrHolle/Sippenforschung-Skill/v<version>/installieren/linux-macos.sh | bash
#
# Optionen:  --ja             alle Fragen mit Ja beantworten
#            --nur-pruefen    nichts installieren, nur zeigen, was fehlt
#            --ohne-programme nur den Skill kopieren (Python, Pillow, git nicht anfassen)
#
# Was passiert (jeweils nach Rückfrage):
#   1. Python 3, Pillow (Bilder) und git über die Paketverwaltung (apt, dnf, pacman, zypper oder Homebrew)
#      – mehr braucht der Skill nicht, auch die Familien-Website baut er mit Python allein
#   2. Skill nach ~/.claude/skills/ahnenforschung kopieren. Ohne Repository daneben wird genau das Release-Paket
#      der unten eingetragenen Version geladen und seine SHA-256-Prüfsumme geprüft – passt sie nicht, bricht das
#      Skript ab, ohne etwas zu ändern. Eine vorhandene Fassung wird nach ~/.claude/skill-sicherungen/ verschoben
#      (die letzten 3 bleiben), nicht in den Skill-Ordner – dort würde Claude Code sie als zweiten Skill laden.
#   3. Prüfung mit tools/umgebung.py
#
# Der ganze Ablauf steht in haupt(), das erst in der letzten Zeile aufgerufen wird: bricht der Download dieses
# Skripts mittendrin ab, läuft nichts davon.
set -euo pipefail

REPO="FrHolle/Sippenforschung-Skill"
# Von installieren/paket.py --eintragen gesetzt (die CI prüft, dass sie zum Stand passen) – nicht von Hand ändern:
VERSION="0.2.3"
PAKET_SHA256="6c7a45a61c5fc75b6de39fd41381c32ff21548c744cf4b6288a638adc2c4e5e7"

SKILLS="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
ZIEL="$SKILLS/ahnenforschung"
SICHERUNG="$(dirname "$SKILLS")/skill-sicherungen"   # neben dem Skill-Ordner, nicht darin
BEHALTEN=3

blau() { printf '\n\033[1;34m%s\033[0m\n' "$*"; }
warn() { printf '\033[1;33mACHTUNG:\033[0m %s\n' "$*"; }
frage() {   # frage "Text" -> 0 = ja
  [ "$JA" = 1 ] && return 0
  local a=""
  if [ -r /dev/tty ]; then read -r -p "$1 [J/n] " a </dev/tty || a="n"; else a="n"; fi
  case "${a:-j}" in [JjYy]*) return 0 ;; *) return 1 ;; esac
}
hat() { command -v "$1" >/dev/null 2>&1; }
sha256() {   # sha256 <datei> -> Prüfsumme (Linux: sha256sum, macOS: shasum)
  if hat sha256sum; then sha256sum "$1" | cut -d' ' -f1
  elif hat shasum; then shasum -a 256 "$1" | cut -d' ' -f1
  else python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$1"; fi
}

sichern() {   # vorhandene Fassung und alte Reste (ahnenforschung.alt-*) aus dem Skill-Ordner nach $SICHERUNG
  local stempel alt n
  stempel="$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$SICHERUNG"
  if [ -e "$ZIEL" ]; then
    mv "$ZIEL" "$SICHERUNG/ahnenforschung-$stempel"
    echo "Vorhandene Fassung gesichert: $SICHERUNG/ahnenforschung-$stempel"
  fi
  for alt in "$SKILLS"/ahnenforschung.alt-*; do   # Reste älterer Einrichtungsprogramme (wurden als 2. Skill geladen)
    [ -e "$alt" ] || continue
    mv "$alt" "$SICHERUNG/ahnenforschung-${alt##*.alt-}"
    echo "Alte Sicherung aus dem Skill-Ordner verschoben: $SICHERUNG/ahnenforschung-${alt##*.alt-}"
  done
  local liste=( "$SICHERUNG"/ahnenforschung-* )   # Glob ist sortiert, Zeitstempel sortieren chronologisch
  n=${#liste[@]}
  if [ -e "${liste[0]}" ] && [ "$n" -gt "$BEHALTEN" ]; then
    for alt in "${liste[@]:0:$((n - BEHALTEN))}"; do rm -rf "$alt"; done
  fi
}

lade_paket() {   # lädt das Release-Paket, prüft die Prüfsumme, gibt den entpackten Skill-Ordner aus
  local tmp datei url summe
  tmp="$(mktemp -d)"
  datei="$tmp/ahnenforschung-$VERSION.tar"
  if [ -n "${AHNEN_PAKET:-}" ]; then   # nur für Tests: lokale Datei statt Download
    cp "$AHNEN_PAKET" "$datei"
  else
    url="https://github.com/$REPO/releases/download/v$VERSION/ahnenforschung-$VERSION.tar"
    echo "Lade Version $VERSION: $url" >&2
    curl -fsSL --proto '=https' --tlsv1.2 -o "$datei" "$url" || { warn "Download fehlgeschlagen." >&2; rm -rf "$tmp"; exit 1; }
  fi
  summe="$(sha256 "$datei")"
  if [ "$summe" != "$PAKET_SHA256" ]; then
    warn "Prüfsumme passt nicht – das Paket ist nicht das erwartete. Nichts installiert." >&2
    echo "  erwartet: $PAKET_SHA256" >&2
    echo "  erhalten: $summe" >&2
    rm -rf "$tmp"
    exit 1
  fi
  echo "Prüfsumme in Ordnung (SHA-256 ${summe:0:16}…)." >&2
  tar -xf "$datei" -C "$tmp"
  [ -f "$tmp/ahnenforschung/SKILL.md" ] || { warn "Paket enthält keinen Skill." >&2; rm -rf "$tmp"; exit 1; }
  echo "$tmp"
}

haupt() {
  JA=0; NUR_PRUEFEN=0; OHNE_PROGRAMME=0
  local a
  for a in "$@"; do
    case "$a" in
      --ja) JA=1 ;;
      --nur-pruefen) NUR_PRUEFEN=1 ;;
      --ohne-programme) OHNE_PROGRAMME=1 ;;
      -h|--help) sed -n '2,23p' "$0" 2>/dev/null || true; exit 0 ;;
      *) echo "Unbekannte Option: $a" >&2; exit 2 ;;
    esac
  done

  # ---------------------------------------------------------- Quelle des Skills
  local QUELLE="" SKRIPT_ORDNER TMP=""
  SKRIPT_ORDNER="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
  if [ -n "$SKRIPT_ORDNER" ] && [ -f "$SKRIPT_ORDNER/../skills/ahnenforschung/SKILL.md" ]; then
    QUELLE="$(cd "$SKRIPT_ORDNER/../skills/ahnenforschung" && pwd)"
  fi

  blau "Ahnenforschung – Einrichtung"
  echo "Skill-Ziel: $ZIEL"

  # ---------------------------------------------------------- 1. Programme
  if [ "$NUR_PRUEFEN" = 0 ] && [ "$OHNE_PROGRAMME" = 0 ]; then
    local PAKETE="" INSTALL=""
    if [ "$(uname -s)" = "Darwin" ]; then
      if ! hat brew; then
        warn "Homebrew fehlt. Bitte zuerst von https://brew.sh installieren und dieses Skript erneut starten."
        exit 1
      fi
      INSTALL="brew install"; PAKETE="python pillow git"
    elif hat apt-get; then
      INSTALL="sudo apt-get install -y"; PAKETE="python3 python3-pil git"
    elif hat dnf; then
      INSTALL="sudo dnf install -y"; PAKETE="python3 python3-pillow git"
    elif hat pacman; then
      INSTALL="sudo pacman -S --needed --noconfirm"; PAKETE="python python-pillow git"
    elif hat zypper; then
      INSTALL="sudo zypper install -y"; PAKETE="python3 python3-Pillow git"
    else
      warn "Keine bekannte Paketverwaltung gefunden. Bitte Python 3, Pillow und git selbst installieren."
    fi
    if [ -n "$INSTALL" ]; then
      blau "1. Python, Pillow und git"
      echo "Befehl: $INSTALL $PAKETE"
      if frage "Jetzt installieren? (fragt evtl. nach Ihrem Passwort)"; then
        [ "${INSTALL%% *}" = "sudo" ] && hat apt-get && sudo apt-get update -qq || true
        $INSTALL $PAKETE || warn "Installation nicht vollständig – siehe Meldungen oben."
      fi
    fi
  fi

  # ---------------------------------------------------------- 2. Skill kopieren
  if [ "$NUR_PRUEFEN" = 0 ]; then
    blau "2. Skill nach $ZIEL kopieren"
    if [ -z "$QUELLE" ]; then
      TMP="$(lade_paket)"
      QUELLE="$TMP/ahnenforschung"
    else
      echo "Quelle: $QUELLE (Repository neben diesem Skript)"
    fi
    mkdir -p "$SKILLS"
    sichern
    cp -R "$QUELLE" "$ZIEL"
    if [ -n "$TMP" ]; then rm -rf "$TMP"; fi
    echo "Skill kopiert (Version $(cat "$ZIEL/VERSION" 2>/dev/null || echo ?))."
    if [ -d "$HOME/.claude/plugins" ] && grep -rqs '"ahnenforschung' "$HOME/.claude/plugins" 2>/dev/null; then
      warn "Der Skill ist zusätzlich als Plugin installiert. Eine Fassung genügt – das Plugin in Claude Code mit /plugin entfernen oder diesen Ordner löschen."
    fi
  fi

  # ---------------------------------------------------------- 3. Prüfen
  blau "3. Prüfung"
  local PRUEF="$ZIEL/tools/umgebung.py"
  [ -f "$PRUEF" ] || PRUEF="${QUELLE:-.}/tools/umgebung.py"
  if hat python3 && [ -f "$PRUEF" ]; then
    if python3 -I "$PRUEF"; then
      blau "Fertig."
      echo "Claude Code (neu) starten und schreiben: „Ich möchte den Stammbaum meiner Familie erforschen.“"
    else
      warn "Noch fehlt etwas (siehe oben). Claude hilft in Phase 0 weiter."
      exit 1
    fi
  else
    warn "Python 3 fehlt – bitte installieren und das Skript erneut starten."
    exit 1
  fi
}

haupt "$@"
