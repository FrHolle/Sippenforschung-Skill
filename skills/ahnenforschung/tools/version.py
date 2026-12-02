#!/usr/bin/env python3
"""Versionsprüfung zu Beginn eines Gesprächs: installierter Skill × Projekt. Ohne Netz (der deutsche Fork hat keine
Online-Prüfung; eine neue Version installiert der Nutzer selbst, siehe README).

Aufruf: python3 -I <skill>/tools/version.py [<projektordner>]

Die letzte Zeile beginnt mit „→“ und einem Schlüsselwort für Claude:
  PROJEKT_AKTUALISIEREN  installierter Skill ist neuer als das Projekt – neues_projekt.py anbieten
  PROJEKT_NEUER          Projekt stammt von einem neueren Skill als dem installierten (alte Kopie) – Projekt nicht ändern
  SKILL_NICHT_GEFUNDEN   aus der Kopie im Projekt gestartet und kein installierter Skill gefunden – nicht geprüft
  AKTUELL                alles passt
Die Kopie in tools/ des Projekts sucht den installierten Skill selbst (Plugin-Register von Claude Code,
~/.claude/skills/ahnenforschung). Rückgabewert immer 0 (die Prüfung darf die Arbeit nicht aufhalten).
"""
import json, os, re, sys
if sys.argv[1:2] in (["-h"], ["--help"]):
    print(__doc__.strip())
    sys.exit(0)
if len(sys.argv) > 1 and (sys.argv[1].startswith("-") or not os.path.isdir(sys.argv[1])):
    print(f"version.py: „{sys.argv[1]}“ ist kein Projektordner – Pfad zum Projektordner angeben (oder nichts).")
    sys.exit(0)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "ahnenforschung"


def nummer(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (v or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def installiert(projekt_dir):
    """(Version, Pfad) des installierten Skills: Plugin aus dem Register von Claude Code oder ~/.claude/skills/ahnenforschung."""
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    projekt = os.path.realpath(projekt_dir) if projekt_dir else None
    try:
        with open(os.path.join(cfg, "plugins", "installed_plugins.json"), encoding="utf-8") as f:
            eintraege = json.load(f).get("plugins", {}).get(f"{NAME}@{NAME}-skill", [])
    except (OSError, ValueError, AttributeError):
        eintraege = []
    reihe = []
    for z in eintraege if isinstance(eintraege, list) else []:
        pp = z.get("projectPath")
        if pp and projekt and os.path.realpath(pp) == projekt:
            reihe.insert(0, z)
        elif z.get("scope") == "user":
            reihe.append(z)
    for z in reihe:
        pfad = os.path.join(z.get("installPath", ""), "skills", NAME)
        v = lies(os.path.join(pfad, "VERSION")) or z.get("version")
        if nummer(v):
            return v, pfad
    hand = os.path.join(cfg, "skills", NAME)
    v = lies(os.path.join(hand, "VERSION"))
    return (v, hand) if nummer(v) else (None, None)


def main():
    global SKILL
    skill = lies(os.path.join(SKILL, "VERSION"))
    projekt_dir = sys.argv[1] if len(sys.argv) > 1 else None
    if skill is None:   # aus der Kopie in tools/ des Projekts gestartet
        skill, gefunden = installiert(projekt_dir or os.path.dirname(SKILL))
        if gefunden:
            SKILL = gefunden
    projekt = lies(os.path.join(projekt_dir, ".skill_version")) if projekt_dir else None
    print(f"Skill (installiert): {skill}")
    if projekt_dir:
        print(f"Projekt: {projekt or 'ohne .skill_version'}")
    s, p = nummer(skill), nummer(projekt)
    if projekt_dir and p and s and p > s:
        print(f"→ PROJEKT_NEUER: Projekt stammt aus Version {projekt}, der installierte Skill ist älter ({skill}). Projekt nicht\n"
              "  aktualisieren (es würde zurückgestuft); der Nutzer soll den Skill aktualisieren (README, Installation).")
    elif projekt_dir and s and (not p or s > p):
        print(f"→ PROJEKT_AKTUALISIEREN: Skill {skill} ist neuer als das Projekt. Aktualisierung anbieten:\n"
              f"  python3 -I {os.path.join(SKILL, 'tools', 'neues_projekt.py')} <projektordner>")
    elif not s:
        print("→ SKILL_NICHT_GEFUNDEN: installierten Skill nicht gefunden, Version nicht verglichen. Prüfung aus dem\n"
              "  Skill-Ordner starten: python3 -I SKILL_DIR/tools/version.py <projektordner>")
    else:
        print("→ AKTUELL")


if __name__ == "__main__":
    main()
