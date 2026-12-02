#!/usr/bin/env python3
"""Anregungen für „Wissenswertes“: geht daten/personen.json durch und listet Dinge, aus denen oft schöne Geschichten werden.

Aufruf (aus dem Projektordner): python3 -I tools/ideen.py [projektordner]

Sucht: Hochzeiten kurz vor der Geburt (und „Punktlandungen“ neun Monate nach der Hochzeit), Kinder vor der Hochzeit,
großen Altersunterschied der Eheleute, sehr junge und späte Heiraten, mehrfache Ehen, hohes Alter, Tod der Mutter kurz
nach der Geburt, Tod in Jahren von Seuchen und Kriegen, eine Familie über Generationen im selben Haus, Ahnenschwund,
die ältesten Vorfahren, Berufe in den Linien, Geburt an Weihnachten, Konfessionswechsel und Mischehen.

Das sind nur ANREGUNGEN aus den Daten – jede im Eintrag prüfen (Daten sind oft unsicher) und erst dann als kurze
Geschichte in daten/wissenswertes.md schreiben (siehe reference/geschichten.md).
"""
import datetime, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stamm  # noqa: E402 – daten/personen.json
if sys.argv[1:2] in (["-h"], ["--help"]):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
from collections import defaultdict
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})"
EREIGNISSE = {1634: "Pest / Dreißigjähriger Krieg", 1635: "Pest / Dreißigjähriger Krieg", 1680: "Pest",
              1709: "Hungerwinter", 1771: "Hungersnot", 1772: "Hungersnot und Fleckfieber", 1813: "Befreiungskriege / Fleckfieber",
              1814: "Fleckfieber", 1817: "Hungerjahr nach dem „Jahr ohne Sommer“", 1831: "Cholera", 1832: "Cholera",
              1849: "Cholera", 1855: "Cholera", 1866: "Cholera und Deutscher Krieg", 1870: "Deutsch-Französischer Krieg",
              1871: "Pocken und Deutsch-Französischer Krieg", 1873: "Cholera", 1892: "Cholera (Hamburg)",
              1914: "Erster Weltkrieg", 1915: "Erster Weltkrieg", 1916: "Erster Weltkrieg", 1917: "Erster Weltkrieg",
              1918: "Spanische Grippe / Erster Weltkrieg", 1919: "Spanische Grippe",
              1939: "Zweiter Weltkrieg", 1940: "Zweiter Weltkrieg", 1941: "Zweiter Weltkrieg", 1942: "Zweiter Weltkrieg",
              1943: "Zweiter Weltkrieg", 1944: "Zweiter Weltkrieg", 1945: "Kriegsende / Flucht und Vertreibung",
              1946: "Flucht und Vertreibung", 1947: "Hungerwinter"}
HEIRAT = ("⚭", "×")


def load():
    ns = stamm.lade_oder_ende(os.path.join(ROOT, "daten"))
    return ns["P"], ns["LINIEN"], ns["GLEICH"]


UNGENAU = re.compile(r"^\S\s*(?:\S+\s+)?(?:vor|nach|zwischen|um|ca\.?|etwa|spätestens|frühestens)\b", re.I)


def event(p, sym):
    """Alle Daten eines Ereignisses (* ⚭ †) aus den Fakten; „† vor 6/1919“, „um 1850“ usw. sind kein genaues Datum."""
    syms = HEIRAT if sym in HEIRAT else (sym,)
    out = []
    for f in p.get("f", []):
        if f.strip().startswith(syms) and not UNGENAU.match(f.strip()):
            m = re.search(DATE, re.sub(r"\([^)]*\)", "", f))   # nicht das Datum einer Quelle in Klammern
            if m:
                try:
                    out.append((datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1))), f))
                except ValueError:
                    pass
    return out


def year_of(p, sym):
    syms = HEIRAT if sym in HEIRAT else (sym,)
    for f in p.get("f", []):
        if f.strip().startswith(syms) and not UNGENAU.match(f.strip()):
            m = re.search(r"\d{4}", f)
            if m:
                return int(m.group())
    return None


def line_of(k):
    while k > 15:
        k //= 2
    return k if k >= 8 else None


def main():
    P, LINIEN, GLEICH = load()
    real = {k: p for k, p in P.items() if k not in GLEICH}
    name = lambda k: f"{P[k]['n']} ({k})"
    ideas = defaultdict(list)

    for k, p in real.items():
        births, marr, deaths = event(p, "*"), event(p, "⚭"), event(p, "†")
        b = births[0][0] if births else None
        # Hochzeit × Geburt des Kindes in direkter Linie (Kind von k ist k // 2)
        if k >= 2 and k % 2 == 0 and marr and (k // 2) in P:
            cb = event(P[k // 2], "*")
            wife = P.get(k + 1, {}).get("n", "").split()
            mine = [m for m in marr if wife and wife[-1][:5] in m[1]] or (marr if len(marr) == 1 else [])
            if cb:
                for md, _ in mine:
                    days = (cb[0][0] - md).days
                    if -3650 < days < 0:
                        ideas["Kind vor der Hochzeit geboren"].append(f"{name(k // 2)} kam {-days} Tage VOR der Hochzeit der Eltern {name(k)} und {name(k + 1)} zur Welt – Legitimation?")
                    elif 0 <= days < 245:
                        ideas["Hochzeit in letzter Minute"].append(f"{name(k // 2)} kam {days} Tage nach der Hochzeit der Eltern {name(k)} ⚭ {name(k + 1)} zur Welt")
                    elif 255 <= days <= 280:
                        ideas["Punktlandung (≈ 9 Monate nach der Hochzeit)"].append(f"{name(k // 2)} kam {days} Tage nach der Hochzeit der Eltern zur Welt")
        # Heiratsalter, Altersunterschied
        if b and marr:
            for md, f in marr:
                age = (md - b).days / 365.25
                if age < 19:
                    ideas["Sehr junge Heirat"].append(f"{name(k)} heiratete mit {age:.0f} Jahren ({f})")
                elif age > 45:
                    ideas["Späte Heirat"].append(f"{name(k)} heiratete mit {age:.0f} Jahren ({f})")
        if k % 2 == 0 and (k + 1) in real and b:
            wb = event(real[k + 1], "*")
            if wb:
                diff = (wb[0][0] - b).days / 365.25
                if abs(diff) >= 12:
                    older = name(k) if diff > 0 else name(k + 1)
                    ideas["Großer Altersunterschied der Eheleute"].append(f"{name(k)} ⚭ {name(k + 1)}: {abs(diff):.0f} Jahre Unterschied (älter: {older})")
        txt = " | ".join(p.get("f", []) + [p.get("note", "")])
        m = re.search(r"[^|]{0,60}\b(Witwe|Witwer|verw\.|zweite Ehe|dritte Ehe|in zweiter Ehe)[^|]{0,80}", txt)
        if len([f for f in p.get("f", []) if f.strip().startswith(HEIRAT)]) >= 2 or m:
            ideas["Mehrere Ehen / Verwitwung"].append(f"{name(k)}: " + ("; ".join(f for f in p.get("f", []) if f.strip().startswith(HEIRAT)) if not m else m.group(0).strip())[:200])
        # hohes Alter, Tod nach Geburt, Seuchen und Kriege
        if b and deaths:
            age = (deaths[0][0] - b).days / 365.25
            if age >= 85:
                ideas["Hohes Alter"].append(f"{name(k)} wurde {age:.0f} Jahre alt")
        if k % 2 == 1 and k >= 3 and deaths and (k // 2) in P:
            cb = event(P[k // 2], "*")
            if cb and 0 <= (deaths[0][0] - cb[0][0]).days <= 60:
                ideas["Mutter starb kurz nach der Geburt"].append(f"{name(k)} starb {(deaths[0][0] - cb[0][0]).days} Tage nach der Geburt von {name(k // 2)}")
        dy = year_of(p, "†")
        if dy in EREIGNISSE:
            ideas["Tod in einem Seuchen- oder Kriegsjahr"].append(f"{name(k)} † {dy} – {EREIGNISSE[dy]}? (Todesursache im Eintrag prüfen)")
        if b and b.month == 12 and b.day in (24, 25, 26):
            ideas["Geboren an Weihnachten"].append(f"{name(k)} * {b.day}.12.{b.year}")
        # Konfession: Mischehe und Wechsel
        if k % 2 == 0 and (k + 1) in real and p.get("kon") and real[k + 1].get("kon"):
            a, c = p["kon"], real[k + 1]["kon"]
            ev, rk = {"ev", "luth", "ref", "uniert", "altluth"}, {"rk", "kath"}
            if (a in ev and c in rk) or (a in rk and c in ev):
                ideas["Konfessionsverschiedene Ehe (Mischehe)"].append(f"{name(k)} ({a}) ⚭ {name(k + 1)} ({c}) – in welcher Kirche wurde getraut, wie wurden die Kinder getauft?")
        if re.search(r"konvert|übertritt|übergetreten|konfessionswechsel", txt, re.I):
            ideas["Konfessionswechsel"].append(f"{name(k)}: {re.search(r'[^|]{0,60}(konvert|übertritt|übergetreten|konfessionswechsel)[^|]{0,60}', txt, re.I).group(0).strip()}")

    # Familie im selben Haus: gleicher Ort und gleiche Hausnummer über Generationen in der Vaterlinie
    shown = {}
    for k in sorted(real):
        if k % 2 == 1 or (k // 2 in real and k // 2 >= 2 and (k // 2) % 2 == 0):
            continue   # beim jüngsten Mann der Kette beginnen
        chain, kk = [], k
        while kk in real:
            houses = re.findall(r"([A-ZÄÖÜ][\wäöüß]+(?:[ -][\wäöüß]+)?) (?:Hausnr\.|Haus\s?Nr\.|Hs\.?-?Nr\.|Nr\.|No\.?)\s*(\d+)", " ".join(real[kk].get("f", [])))
            keys = {}
            for o, n in houses:
                keys.setdefault(" ".join(w[:4] for w in o.split()) + f" {n}", f"{o} Hausnr. {n}")
            shown.update({kk2: v for kk2, v in keys.items() if kk2 not in shown})
            chain.append((kk, set(keys)))
            kk *= 2
        for i in range(len(chain)):
            for h in chain[i][1]:
                run = [c[0] for c in chain[i:] if h in c[1]]
                j = i
                while j < len(chain) and h in chain[j][1]:
                    j += 1
                if j - i >= 3 and (i == 0 or h not in chain[i - 1][1]):
                    ideas["Eine Familie im selben Haus"].append(f"{shown[h]}: {j - i} Generationen ({', '.join(name(c) for c in run[: j - i])})")

    for alias, main_k in GLEICH.items():
        ideas["Ahnenschwund (Vorfahr mehrfach im Stammbaum, Verwandtenehe)"].append(f"{name(main_k)} ist zugleich Vorfahr Nr. {alias}")
    oldest = sorted((y, k) for k, p in real.items() if p.get("st") == "doc" for y in [year_of(p, "*") or year_of(p, "⚭")] if y)[:3]
    for y, k in oldest:
        ideas["Älteste belegte Vorfahren"].append(f"{name(k)} – {y}")
    trades = defaultdict(set)
    nicht_beruf = re.compile(r"^(Sohn|Tochter|Witwe|Witwer|wohnhaft|Einwohner|später|geb\.|verh\.|verw\.|aus|in|von|"
                             r"unehelich|ledig|evangelisch|katholisch|ev\.|kath\.|luth\.|ref\.|getauft|konfirmiert|"
                             r"gefirmt|Taufpate|Pate|Patin|DIESELBE|laut|Angabe|nicht|keine|Konfession)(?:\b|(?<=\.))", re.I)
    for k, p in real.items():
        for f in p.get("f", []):
            if re.match(r"\s*[*⚭×†~]", f) or re.search(r"\d{4}", f):
                continue
            t = re.split(r"[;,(]", f)[0].strip()
            t = re.sub(r"\s+(in|zu|aus|bei|auf|von)\s.*$", "", t)
            if t and not nicht_beruf.match(t) and len(t) < 40 and not re.search(r"Hausnr|Nr\.|Stammbaum|unleserlich", t):
                trades[LINIEN.get(line_of(k), ("?",))[0] if line_of(k) else "Ausgangsfamilie"].add(t)
    for line, t in sorted(trades.items()):
        ideas["Berufe und Stand in den Linien"].append(f"{line}: {', '.join(sorted(t))[:300]}")

    if not ideas:
        print("Noch nichts – bei den Personen Geburts-, Heirats- und Todesdaten ergänzen (Fakten mit *, ⚭, †).")
    for title, items in ideas.items():
        print(f"\n## {title}")
        for i in items[:12]:
            print(" -", i)
    print("\nDas sind nur Anregungen aus den Daten. Jede im Eintrag prüfen, dann als kurze Geschichte in daten/wissenswertes.md schreiben.")


if __name__ == "__main__":
    main()
