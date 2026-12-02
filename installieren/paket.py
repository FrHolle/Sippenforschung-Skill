#!/usr/bin/env python3
"""Reproduzierbares Paket des Skills für die Einrichtungsprogramme – immer bytegleich aus demselben Stand.

Aufruf (aus dem Repository-Ordner, unter Linux oder macOS):
  python3 installieren/paket.py                 Pakete nach dist/ bauen und SHA-256 zeigen
  python3 installieren/paket.py --eintragen     Version und Prüfsummen in installieren/linux-macos.sh,
                                                installieren/windows.ps1 und die Einzeiler im README.md schreiben
  python3 installieren/paket.py --pruefen       Code 1, wenn die eingetragenen Werte nicht zum Stand passen
                                                (läuft in der CI – so kann es niemand vergessen)
  python3 installieren/paket.py --ziel <ordner> Pakete in einen anderen Ordner bauen

Pakete: ahnenforschung-<version>.tar (Linux/macOS) und ahnenforschung-<version>.zip (Windows), beide unkomprimiert –
Kompression hinge von der zlib-Version ab und machte die Prüfsumme unvorhersehbar. Inhalt: alle von git verfolgten
Dateien in skills/ahnenforschung/ unter dem Ordnernamen ahnenforschung/, sortiert, Zeitstempel 0 bzw. 1. 1. 1980,
feste Rechte, keine Benutzernamen. Unter Windows nicht ausführen: git setzt dort die Zeilenenden anders.

Release: nach dem Merge Tag v<version> pushen; .github/workflows/release.yml baut dieselben Pakete, prüft die
Prüfsummen und legt das Release mit den Paketen und SHA256SUMS an.
"""
import hashlib, io, os, re, subprocess, sys, tarfile, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "skills", "ahnenforschung")
SH = os.path.join(REPO, "installieren", "linux-macos.sh")
PS = os.path.join(REPO, "installieren", "windows.ps1")
README = os.path.join(REPO, "README.md")
GITHUB = "FrHolle/Sippenforschung-Skill"


def version():
    with open(os.path.join(SKILL, "VERSION"), encoding="utf-8") as f:
        v = f.read().strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        sys.exit(f"VERSION „{v}“ ist keine Version der Form 1.2.3")
    return v


def dateien():
    """Relative Pfade (mit /) aller Dateien des Skills, sortiert – nur von git verfolgte, damit lokale Reste fehlen."""
    try:
        out = subprocess.run(["git", "-C", REPO, "ls-files", "-z", "--", "skills/ahnenforschung"],
                             capture_output=True, check=True).stdout.decode("utf-8")
        namen = [n[len("skills/ahnenforschung/"):] for n in out.split("\0") if n]
    except (OSError, subprocess.CalledProcessError):
        sys.exit("git fehlt oder dies ist kein git-Checkout – das Paket wird nur aus einem Checkout gebaut.")
    namen = [n for n in namen if os.path.isfile(os.path.join(SKILL, *n.split("/")))]
    if not namen:
        sys.exit("Keine Dateien in skills/ahnenforschung/ gefunden.")
    return sorted(namen)


def ordner(namen):
    d = set()
    for n in namen:
        teile = n.split("/")[:-1]
        for i in range(1, len(teile) + 1):
            d.add("/".join(teile[:i]))
    return sorted(d)


def lies(n):
    with open(os.path.join(SKILL, *n.split("/")), "rb") as f:
        return f.read()


def baue_tar(namen):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as t:
        eintraege = [("ahnenforschung", None)] + [("ahnenforschung/" + d, None) for d in ordner(namen)] \
            + [("ahnenforschung/" + n, n) for n in namen]
        for name, quelle in sorted(eintraege):
            ti = tarfile.TarInfo(name)
            ti.mtime, ti.uid, ti.gid, ti.uname, ti.gname = 0, 0, 0, "", ""
            if quelle is None:
                ti.type, ti.mode = tarfile.DIRTYPE, 0o755
                t.addfile(ti)
            else:
                data = lies(quelle)
                ti.size, ti.mode = len(data), 0o644
                t.addfile(ti, io.BytesIO(data))
    return buf.getvalue()


def baue_zip(namen):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        eintraege = [("ahnenforschung/", None)] + [("ahnenforschung/" + d + "/", None) for d in ordner(namen)] \
            + [("ahnenforschung/" + n, n) for n in namen]
        for name, quelle in sorted(eintraege):
            zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            zi.create_system = 3   # Unix – sonst hinge der Kopf davon ab, wo gebaut wird
            zi.compress_type = zipfile.ZIP_STORED
            zi.external_attr = ((0o40755 if quelle is None else 0o100644) << 16) | (0x10 if quelle is None else 0)
            z.writestr(zi, b"" if quelle is None else lies(quelle))
    return buf.getvalue()


def pakete():
    namen = dateien()
    v = version()
    tar, zp = baue_tar(namen), baue_zip(namen)
    return v, {f"ahnenforschung-{v}.tar": tar, f"ahnenforschung-{v}.zip": zp}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def text(p):
    with open(p, encoding="utf-8-sig") as f:
        return f.read()


def schreib(p, t, bom=False, crlf=False):
    with open(p, "w", encoding="utf-8-sig" if bom else "utf-8", newline="\r\n" if crlf else "\n") as f:
        f.write(t)


# Muster der eingetragenen Werte
SH_MUSTER = {"VERSION": r'(?m)^VERSION="([^"]*)"', "SHA": r'(?m)^PAKET_SHA256="([^"]*)"'}
PS_MUSTER = {"VERSION": r'(?m)^\$Version = "([^"]*)"', "SHA": r'(?m)^\$PaketSha256 = "([^"]*)"'}
README_MUSTER = r"raw\.githubusercontent\.com/" + re.escape(GITHUB) + r"/(v[\d.]+|main)/installieren/"


def soll(v, h):
    return {"sh": {"VERSION": v, "SHA": h[f"ahnenforschung-{v}.tar"]},
            "ps": {"VERSION": v, "SHA": h[f"ahnenforschung-{v}.zip"]}}


def ist():
    sh, ps = text(SH), text(PS)
    lies_ = lambda t, m: {k: (re.search(p, t).group(1) if re.search(p, t) else None) for k, p in m.items()}
    return {"sh": lies_(sh, SH_MUSTER), "ps": lies_(ps, PS_MUSTER)}, sorted(set(re.findall(README_MUSTER, text(README))))


def main():
    a = sys.argv[1:]
    if a[:1] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    if os.name == "nt":
        sys.exit("Bitte unter Linux oder macOS ausführen (unter Windows setzt git andere Zeilenenden).")
    v, pk = pakete()
    h = {n: sha(b) for n, b in pk.items()}
    if "--pruefen" in a:
        werte, links = ist()
        s = soll(v, h)
        fehler = [f"{datei}: {k} ist {werte[datei][k]!r}, soll {s[datei][k]!r}" for datei in s for k in s[datei]
                  if werte[datei][k] != s[datei][k]]
        if links != [f"v{v}"]:
            fehler.append(f"README.md: Einzeiler zeigen auf {links or 'nichts'}, sollen auf v{v} zeigen")
        if fehler:
            print("Prüfsummen oder Version der Einrichtungsprogramme passen nicht zum Stand des Skills:")
            for f in fehler:
                print("  " + f)
            print("Beheben: python3 installieren/paket.py --eintragen   (danach die Änderung mit committen)")
            sys.exit(1)
        print(f"Einrichtungsprogramme passen zu Version {v}: tar {h[f'ahnenforschung-{v}.tar'][:12]}…, "
              f"zip {h[f'ahnenforschung-{v}.zip'][:12]}…")
        return
    if "--eintragen" in a:
        s = soll(v, h)
        t = text(SH)
        for k, p in SH_MUSTER.items():
            if not re.search(p, t):
                sys.exit(f"In {SH} fehlt die Zeile für {k}")
            t = re.sub(p, lambda m, k=k: m.group(0).replace(f'"{m.group(1)}"', f'"{s["sh"][k]}"'), t, count=1)
        schreib(SH, t)
        t = text(PS)
        for k, p in PS_MUSTER.items():
            if not re.search(p, t):
                sys.exit(f"In {PS} fehlt die Zeile für {k}")
            t = re.sub(p, lambda m, k=k: m.group(0).replace(f'"{m.group(1)}"', f'"{s["ps"][k]}"'), t, count=1)
        schreib(PS, t, bom=True, crlf=True)   # Windows PowerShell 5.1 braucht die BOM für Umlaute
        schreib(README, re.sub(README_MUSTER, lambda m: m.group(0).replace(m.group(1), f"v{v}"), text(README)))
        print(f"Eingetragen: Version {v}, tar {s['sh']['SHA']}, zip {s['ps']['SHA']}")
        return
    ziel = a[a.index("--ziel") + 1] if "--ziel" in a else os.path.join(REPO, "dist")
    os.makedirs(ziel, exist_ok=True)
    zeilen = []
    for n, b in pk.items():
        with open(os.path.join(ziel, n), "wb") as f:
            f.write(b)
        zeilen.append(f"{h[n]}  {n}")
        print(f"{n}: {len(b) // 1024} KB, SHA-256 {h[n]}")
    schreib(os.path.join(ziel, "SHA256SUMS"), "\n".join(zeilen) + "\n")


if __name__ == "__main__":
    main()
