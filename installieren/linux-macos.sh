#!/usr/bin/env bash
# Einrichtung des Skills „ahnenforschung“ unter Linux und macOS.
#
# Aus dem heruntergeladenen Repository:   bash installieren/linux-macos.sh
# Ohne Download vorher:                   curl -fsSL https://raw.githubusercontent.com/FrHolle/Sippenforschung-Skill/main/installieren/linux-macos.sh | bash
#
# Optionen:  --ja             alle Fragen mit Ja beantworten
#            --nur-pruefen    nichts installieren, nur zeigen, was fehlt
#            --ohne-programme nur den Skill kopieren (Python, Node … nicht anfassen)
#
# Was passiert (jeweils nach Rückfrage):
#   1. Python 3, Pillow (Bilder) und git über die Paketverwaltung (apt, dnf, pacman, zypper oder Homebrew)
#   2. Node.js 22 – aus der Paketverwaltung, wenn sie neu genug ist, sonst über nvm (nur im eigenen Benutzerkonto)
#   3. Skill nach ~/.claude/skills/ahnenforschung kopieren (eine vorhandene Fassung wird vorher umbenannt)
#   4. Prüfung mit tools/umgebung.py
set -euo pipefail

REPO="FrHolle/Sippenforschung-Skill"
ZWEIG="main"
NVM_VERSION="v0.40.3"
ZIEL="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/ahnenforschung"

JA=0; NUR_PRUEFEN=0; OHNE_PROGRAMME=0
for a in "$@"; do
  case "$a" in
    --ja) JA=1 ;;
    --nur-pruefen) NUR_PRUEFEN=1 ;;
    --ohne-programme) OHNE_PROGRAMME=1 ;;
    -h|--help) sed -n '2,17p' "$0" 2>/dev/null || true; exit 0 ;;
    *) echo "Unbekannte Option: $a" >&2; exit 2 ;;
  esac
done

blau() { printf '\n\033[1;34m%s\033[0m\n' "$*"; }
warn() { printf '\033[1;33mACHTUNG:\033[0m %s\n' "$*"; }
frage() {   # frage "Text" -> 0 = ja
  [ "$JA" = 1 ] && return 0
  local a=""
  if [ -r /dev/tty ]; then read -r -p "$1 [J/n] " a </dev/tty || a="n"; else a="n"; fi
  case "${a:-j}" in [JjYy]*) return 0 ;; *) return 1 ;; esac
}
hat() { command -v "$1" >/dev/null 2>&1; }

node_ok() {
  hat node && hat npm && node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=12)?0:1)' 2>/dev/null
}

# ------------------------------------------------------------ Quelle des Skills
QUELLE=""
SKRIPT_ORDNER="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
if [ -n "$SKRIPT_ORDNER" ] && [ -f "$SKRIPT_ORDNER/../skills/ahnenforschung/SKILL.md" ]; then
  QUELLE="$(cd "$SKRIPT_ORDNER/../skills/ahnenforschung" && pwd)"
fi

blau "Ahnenforschung – Einrichtung"
echo "Skill-Ziel: $ZIEL"

# ------------------------------------------------------------ 1. Programme
if [ "$NUR_PRUEFEN" = 0 ] && [ "$OHNE_PROGRAMME" = 0 ]; then
  PAKETE=""; INSTALL=""
  if [ "$(uname -s)" = "Darwin" ]; then
    if ! hat brew; then
      warn "Homebrew fehlt. Bitte zuerst von https://brew.sh installieren und dieses Skript erneut starten."
      exit 1
    fi
    INSTALL="brew install"; PAKETE="python pillow node git"
  elif hat apt-get; then
    INSTALL="sudo apt-get install -y"; PAKETE="python3 python3-pil git"
  elif hat dnf; then
    INSTALL="sudo dnf install -y"; PAKETE="python3 python3-pillow git nodejs npm"
  elif hat pacman; then
    INSTALL="sudo pacman -S --needed --noconfirm"; PAKETE="python python-pillow git nodejs npm"
  elif hat zypper; then
    INSTALL="sudo zypper install -y"; PAKETE="python3 python3-Pillow git"
  else
    warn "Keine bekannte Paketverwaltung gefunden. Bitte Python 3, Pillow, git und Node.js 22 selbst installieren."
  fi
  if [ -n "$INSTALL" ]; then
    blau "1. Python, Pillow und git"
    echo "Befehl: $INSTALL $PAKETE"
    if frage "Jetzt installieren? (fragt evtl. nach Ihrem Passwort)"; then
      [ "${INSTALL%% *}" = "sudo" ] && hat apt-get && sudo apt-get update -qq || true
      $INSTALL $PAKETE || warn "Installation nicht vollständig – siehe Meldungen oben."
    fi
  fi

  blau "2. Node.js (für die Familien-Website)"
  if node_ok; then
    echo "Node.js $(node --version) ist da."
  else
    if hat node; then echo "Node.js $(node --version) ist zu alt (mindestens 22.12)."; else echo "Node.js fehlt."; fi
    echo "Vorschlag: Node.js 22 über nvm installieren – nur in Ihrem Benutzerkonto, ohne Systemänderung."
    if frage "nvm $NVM_VERSION und Node.js 22 installieren?"; then
      curl -fsSL "https://raw.githubusercontent.com/nvm-sh/nvm/$NVM_VERSION/install.sh" | bash
      export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
      # shellcheck disable=SC1091
      . "$NVM_DIR/nvm.sh"
      nvm install 22
      nvm alias default 22
    fi
  fi
fi

# ------------------------------------------------------------ 2. Skill kopieren
if [ "$NUR_PRUEFEN" = 0 ]; then
  blau "3. Skill nach $ZIEL kopieren"
  TMP=""
  if [ -z "$QUELLE" ]; then
    echo "Lade den Skill von github.com/$REPO …"
    TMP="$(mktemp -d)"
    curl -fsSL "https://github.com/$REPO/archive/refs/heads/$ZWEIG.tar.gz" | tar -xz -C "$TMP"
    QUELLE="$(find "$TMP" -maxdepth 3 -type d -path '*/skills/ahnenforschung' | head -n 1)"
    [ -n "$QUELLE" ] || { warn "Download enthielt keinen Skill."; exit 1; }
  fi
  mkdir -p "$(dirname "$ZIEL")"
  if [ -e "$ZIEL" ]; then
    ALT="$ZIEL.alt-$(date +%Y%m%d-%H%M%S)"
    mv "$ZIEL" "$ALT"
    echo "Vorhandene Fassung umbenannt in: $ALT (kann gelöscht werden, wenn alles läuft)"
  fi
  cp -R "$QUELLE" "$ZIEL"
  if [ -n "$TMP" ]; then rm -rf "$TMP"; fi
  echo "Skill kopiert (Version $(cat "$ZIEL/VERSION" 2>/dev/null || echo ?))."
  if [ -d "$HOME/.claude/plugins" ] && grep -rqs '"ahnenforschung' "$HOME/.claude/plugins" 2>/dev/null; then
    warn "Der Skill ist zusätzlich als Plugin installiert. Eine Fassung genügt – das Plugin in Claude Code mit /plugin entfernen oder diesen Ordner löschen."
  fi
fi

# ------------------------------------------------------------ 3. Prüfen
blau "4. Prüfung"
PRUEF="$ZIEL/tools/umgebung.py"
[ -f "$PRUEF" ] || PRUEF="${QUELLE:-.}/tools/umgebung.py"
if hat python3 && [ -f "$PRUEF" ]; then
  if python3 -I "$PRUEF"; then
    blau "Fertig."
    echo "Claude Code (neu) starten und schreiben: „Ich möchte den Stammbaum meiner Familie erforschen.“"
    echo "Wurde Node.js gerade über nvm installiert, vorher ein neues Terminal öffnen."
  else
    warn "Noch fehlt etwas (siehe oben). Claude hilft in Phase 0 weiter."
    exit 1
  fi
else
  warn "Python 3 fehlt – bitte installieren und das Skript erneut starten."
  exit 1
fi
