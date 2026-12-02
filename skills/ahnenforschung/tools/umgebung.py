#!/usr/bin/env python3
"""Prüft, ob der Rechner alles hat, was der Skill braucht (Phase 0 und Einrichtungsprogramm).

Aufruf:  umgebung.py            -> Liste mit OK / FEHLT und was zu tun ist; Code 0 = alles da, 1 = etwas fehlt
         umgebung.py --kurz     -> nur die letzte Zeile (ALLES_DA oder FEHLT: …)

Geprüft: Python ≥ 3.9, Pillow oder ImageMagick (Bilder), Node.js ≥ 22.12 und npm (Website), git (Sicherung).
"""
import os, re, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild  # noqa: E402

NODE_MIN = (22, 12, 0)
WIN = os.name == "nt"


def version(cmd):
    """Erste Versionsnummer aus `<cmd> --version` als Tupel, None wenn nicht vorhanden."""
    pfad = shutil.which(cmd)
    if not pfad:
        return None
    try:
        out = subprocess.run([pfad, "--version"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", out)
    return tuple(int(x or 0) for x in m.groups()) if m else None


def hinweis(was):
    if WIN:
        paket = {"node": "OpenJS.NodeJS.LTS", "git": "Git.Git", "bilder": None}[was]
        if paket is None:
            return "python -m pip install Pillow"
        return (f"winget install --id {paket} --source winget --accept-source-agreements "
                "--accept-package-agreements, danach Claude Code neu starten")
    if sys.platform == "darwin":
        return {"node": "brew install node", "git": "xcode-select --install", "bilder": "brew install pillow"}[was]
    return {"node": "Node 22 LTS von nodejs.org oder über nvm (Paketquellen sind oft zu alt)",
            "git": "sudo apt install git (Fedora: dnf, Arch: pacman)",
            "bilder": "sudo apt install python3-pil (Fedora: python3-pillow, Arch: python-pillow)"}[was]


def main():
    kurz = "--kurz" in sys.argv
    zeilen, fehlt = [], []

    py = sys.version_info[:3]
    zeilen.append(("Python", ".".join(map(str, py)), py >= (3, 9), "Python 3.9 oder neuer installieren"))

    b = bild.backend()
    if b == "pillow":
        import PIL
        zeilen.append(("Bilder", f"Pillow {PIL.__version__}", True, ""))
    elif b == "magick":
        zeilen.append(("Bilder", "ImageMagick", True, ""))
    else:
        zeilen.append(("Bilder", "–", False, hinweis("bilder")))

    node = version("node")
    npm = shutil.which("npm") or (WIN and shutil.which("npm.cmd"))
    ok = bool(node and node >= NODE_MIN and npm)
    text = ".".join(map(str, node)) if node else "–"
    if node and not npm:
        text += " (npm fehlt)"
    elif node and node < NODE_MIN:
        text += f" (zu alt, mindestens {'.'.join(map(str, NODE_MIN))})"
    zeilen.append(("Node.js", text, ok, hinweis("node")))

    g = version("git")
    zeilen.append(("git", ".".join(map(str, g)) if g else "–", bool(g), hinweis("git")))

    for name, ist, gut, tun in zeilen:
        if not gut:
            fehlt.append(name)
        if not kurz:
            print(f"{'OK   ' if gut else 'FEHLT'}  {name:8} {ist}" + ("" if gut else f"\n         → {tun}"))
    print("ALLES_DA" if not fehlt else "FEHLT: " + ", ".join(fehlt))
    return 0 if not fehlt else 1


if __name__ == "__main__":
    sys.exit(main())
