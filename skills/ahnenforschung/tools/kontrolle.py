#!/usr/bin/env python3
"""Konsistenzprüfung der Stammbaumdaten. Nach jeder größeren Änderung und vor dem Bau der Website ausführen.

Aufruf: kontrolle.py
Gibt FEHLER aus (zerstören die Website oder sind sachlich falsch) und HINWEISE (etwas fehlt, ergänzen).
Rückgabewert 1, wenn es Fehler gibt.
"""
import datetime, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stamm  # noqa: E402 – daten/personen.json
if sys.argv[1:2] in (["-h"], ["--help"]):   # Hilfe statt Absturz
    sys.exit(__doc__.strip())
for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEN = os.path.join(ROOT, "daten")
PLATZHALTER = ("Vater unbekannt", "Mutter unbekannt", "Vater nicht genannt", "Mutter nicht genannt")
KONFESSIONEN = {"ev", "luth", "ref", "uniert", "altluth", "rk", "kath", "jued", "menn"}
HEIRAT = ("⚭", "×")


def jload(name, default):
    p = os.path.join(DATEN, name)
    return json.load(open(p, encoding="utf-8-sig")) if os.path.exists(p) else default


MONATE = (r"januar|jänner|februar|feber|märz|maerz|april|mai|juni|juli|august|september|oktober|november|dezember|"
          r"jan|feb|mär|apr|jun|jul|aug|sep|sept|okt|nov|dez")
DATUM_TOKEN = re.compile(rf"^(?:um|ca\.?|≈\S*|etwa|vor|nach|zwischen|und|bis|von|ab|[\d./–?-]+,?|(?:{MONATE})\.?,?)$", re.I)
PRAEPOSITIONEN = {"an", "am", "der", "die", "dem", "den", "bei", "im", "in", "ob", "zu", "zum", "zur", "auf", "unter",
                  "vor", "über", "ueber", "b.", "a.", "i.", "v.", "d."}
_WORT = "[A-ZÄÖÜ][a-zäöüß]+"
ORT_RE = re.compile(rf"(?:\b(?:in|zu|aus|bei|von|nach)\s+|[*†⚭×]\s*[\d.\s]*\d\s+)((?:Bad\s+|Sankt\s+|St\.\s+)?{_WORT}(?:-{_WORT})?)")
HAUSNR = r"(?<!\w)(?:Hausnr\.|Haus\s?Nr\.|Hs\.?-?Nr\.|Nr\.)\s*\d+[\w/]*"


def ortswoerter(fakten):
    """Wörter aus den Fakten, die wie ein Ort aussehen (nach „in/aus/zu“ oder nach dem Datum bei */†/⚭)."""
    return list(dict.fromkeys(ORT_RE.findall(" ".join(fakten))))[:4]


def main():
    err, warn, info = [], [], []
    ns = stamm.lade_oder_ende(DATEN)
    P, NEBEN, LINIEN, GLEICH = ns["P"], ns["NEBEN"], ns["LINIEN"], ns["GLEICH"]
    eintr = jload("eintraege.json", [])
    buecher, trans, mk = jload("buecher.json", {}), jload("transkriptionen.json", {}), jload("markierungen.json", {})
    keys = [z.get("schluessel") for z in eintr]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        err.append(f"Einträge mit gleichem Schlüssel: {sorted(dup)}")
    keys = set(keys)

    if not P:   # frisch angelegtes Projekt: kein Fehler, sondern der nächste Schritt
        print("Noch keine Personen – frisches Projekt. Als Nächstes Phase 1: Gespräch mit der Familie, dann die "
              "Ausgangsperson als Person 1 eintragen (tools/eintragen.py).")
        sys.exit(0)
    if 1 not in P:
        err.append("Person 1 fehlt (Ausgangsperson des Stammbaums)")
    for k, p in P.items():
        if not isinstance(k, int) or k < 1:
            err.append(f"Person {k!r}: Nummer muss eine positive ganze Zahl sein")
            continue
        if k > 1 and k // 2 not in P and k not in GLEICH:
            warn.append(f"Person {k} ({p.get('n')}): ihr Kind {k // 2} fehlt im Stammbaum – stimmt die Nummer?")
        st = p.get("st", "unk")
        if st not in ("doc", "prob", "fam", "mh", "unk"):
            err.append(f"Person {k}: unbekannter Status '{st}'")
        if p.get("kon") and p["kon"] not in KONFESSIONEN:
            warn.append(f"Person {k}: unbekannte Konfession '{p['kon']}' (erlaubt: {', '.join(sorted(KONFESSIONEN))})")
        for r in p.get("r", []):
            if r not in keys:
                err.append(f"Person {k} ({p.get('n')}) zitiert den nicht vorhandenen Eintrag '{r}'")
        if st == "doc" and not p.get("r"):
            warn.append(f"Person {k} ({p.get('n')}) ist 'doc' (belegt), zitiert aber keinen Eintrag")
    for s in NEBEN:
        if s.get("k") not in P:
            err.append(f"Seitenverwandter '{s.get('n')}' gehört zur nicht vorhandenen Person {s.get('k')}")
        for r in s.get("r", []):
            if r not in keys:
                err.append(f"Seitenverwandter '{s.get('n')}' zitiert den nicht vorhandenen Eintrag '{r}'")
        if not (s.get("t") or "").strip():
            warn.append(f"Seitenverwandter '{s.get('n')}' hat keinen Text (t) – auf der Website steht nur der Name")
    for a, c in GLEICH.items():
        if c not in P:
            err.append(f"gleich: {a} -> {c}, aber Person {c} existiert nicht")
        elif not P[c].get("n") or P[c]["n"] in ("?",) or P[c]["n"].startswith(PLATZHALTER):
            err.append(f"gleich: {a} -> {c}, aber Person {c} ist ein Platzhalter (ohne Namen) – der Alias muss auf eine echte Person zeigen")
    for k in LINIEN:
        if k not in range(8, 16):
            err.append(f"linien: Linie {k} – Linien haben die Nummern 8 bis 15 (Urgroßeltern)")
    namen = {}
    for k, v in sorted(LINIEN.items()):
        namen.setdefault(str(v[0]).strip().lower(), []).append(k)
    for n, ks in namen.items():
        if len(ks) > 1:
            err.append(f"linien: Linien {', '.join(map(str, ks))} heißen gleich „{LINIEN[ks[0]][0]}“ – unterscheiden "
                       "(z. B. „Müller aus Esslingen“ und „Müller aus Plauen“), sonst kann die Website sie nicht trennen")
    for d in jload("dokumente.json", []):
        if isinstance(d, dict) and not (d.get("beschreibung") or "").strip():
            warn.append(f"Dokument {d.get('bild')} hat keine Beschreibung – auf der Website ohne Bildunterschrift")
        if isinstance(d, dict) and d.get("bild") and not os.path.exists(os.path.join(ROOT, "ausschnitte", d["bild"] + ".jpg")):
            warn.append(f"Dokument {d.get('bild')}: ausschnitte/{d['bild']}.jpg fehlt – erscheint nicht auf der Website "
                        "(Original aus dokumente/ mit tools/ausschnitt.py übernehmen, reference/daten.md)")
    for i, x in enumerate(ns.get("FRAGEN", [])):
        if not (isinstance(x, str) or (isinstance(x, (tuple, list)) and len(x) == 2
                                       and all(isinstance(y, str) for y in x))):
            err.append(f"fragen[{i + 1}]: soll {{\"frage\": …, \"antwort\": …}} sein, nicht {type(x).__name__} "
                       f"{str(x)[:60]} – der Website-Export würde daran scheitern")
    for i, h in enumerate(ns.get("HYPOTHESEN", [])):
        if not isinstance(h, dict):
            err.append(f"hypothesen[{i + 1}]: soll {{\"linie\": …, \"titel\": …, \"text\": …, \"punkte\": […], \"eintraege\": […]}} sein, nicht "
                       f"{type(h).__name__} {str(h)[:60]} – erschiene nicht auf der Website (reference/daten.md)")
        elif any(not (isinstance(x, (tuple, list)) and len(x) == 2) for x in h.get("punkte", [])):
            err.append(f"hypothesen[{i + 1}]: jeder Punkt in „punkte“ soll {{\"name\": …, \"text\": …}} sein – der Export würde scheitern")
    for k, t in trans.items():
        if not isinstance(t, dict):
            err.append(f"transkriptionen.json „{k}“: soll {{\"original\": …, \"de\": …}} sein")
            continue
        fremd = sorted(set(t) - {"original", "de"})
        if fremd:
            warn.append(f"transkriptionen.json „{k}“: unbekannter Schlüssel {', '.join(fremd)} – die Website liest nur "
                        "„original“ (Transkription) und „de“ (Übersetzung/Erläuterung), der Text erscheint nicht")
        elif not (t.get("de") or "").strip():
            warn.append(f"transkriptionen.json „{k}“: Übersetzung/Erläuterung („de“) fehlt")

    cited = ({r for p in P.values() for r in p.get("r", [])} | {r for s in NEBEN for r in s.get("r", [])}
             | {r for h in ns.get("HYPOTHESEN", []) if isinstance(h, dict) for r in h.get("eintraege", [])})
    for z in eintr:
        k = z.get("schluessel", "?")
        for f in ("schluessel", "art", "datum", "titel", "zusammenfassung"):
            if not z.get(f):
                err.append(f"Eintrag {k}: Feld '{f}' fehlt")
        if z.get("art") and z["art"] not in ("G", "H", "T", "K", "R", "Z", "A"):
            err.append(f"Eintrag {k}: unbekannte Art '{z['art']}' (G Taufe/Geburt, H Trauung, T Tod/Begräbnis, "
                       "K Konfirmation/Firmung, R Register, Z Liste/Zählung, A andere)")
        if z.get("buch") and z["buch"] not in buecher:
            err.append(f"Eintrag {k}: Buch '{z['buch']}' steht nicht in daten/buecher.json")
        if z.get("beispiel"):   # erfundener Eintrag der Beispielfamilie – ohne Bild und Transkription
            continue
        if not z.get("link") and not buecher.get(z.get("buch", ""), {}).get("url"):
            warn.append(f"Eintrag {k}: Link zum Bild/Buch fehlt (Feld 'link')")
        if not os.path.exists(os.path.join(ROOT, "ausschnitte", k + ".jpg")):
            warn.append(f"Eintrag {k}: Ausschnitt ausschnitte/{k}.jpg fehlt")
        elif k not in mk:
            warn.append(f"Eintrag {k}: Rahmen fehlt (tools/rahmen.py)")
        if k not in trans:
            warn.append(f"Eintrag {k}: Transkription und Übersetzung in daten/transkriptionen.json fehlen")
        if k not in cited:
            warn.append(f"Eintrag {k}: von keiner Person zitiert (bei einer Person oder einem Seitenverwandten in 'r' ergänzen)")

    bekannt = [k for k in range(8, 16) if P.get(k, {}).get("st") in ("doc", "prob")]
    fehlt = [f"{k} ({P[k].get('n', '?')})" for k in bekannt if k not in LINIEN]
    if fehlt:   # ohne LINIEN zeigt die Website keine Linien und keine Farben im Fächer
        warn.append(f"linien: Linie fehlt für {', '.join(fehlt)}"
                    " – sobald die Urgroßeltern (8–15) bekannt sind, „linien“ in daten/personen.json ausfüllen (reference/daten.md)")

    orte = jload("orte.json", {})
    muster = []
    for n, e in orte.items():
        try:
            muster += [re.compile(e.get("muster") or re.escape(n))] if "lat" in e else []
        except re.error:   # falschen Ausdruck meldet die Ortsprüfung weiter unten
            pass
    ohne_ort = [k for k, p in sorted(P.items()) if isinstance(k, int) and p.get("st") == "doc" and p.get("f")
                and not any(rx.search(" ".join(p["f"])) for rx in muster)]
    if ohne_ort:   # die Karte zeigt nur Orte aus daten/orte.json
        beispiel = ", ".join(f"{k} {P[k].get('n', '?')}" + (f" [{', '.join(s)}]" if (s := ortswoerter(P[k]["f"])) else "")
                             for k in ohne_ort[:3])
        warn.append(f"Karte: {len(ohne_ort)} belegte Vorfahren haben in den Fakten keinen Ort aus daten/orte.json (z. B. {beispiel})"
                    " – Orte ergänzen: tools/orte.py neu \"Ort\", dann tools/orte.py")

    def staemme(s):   # erste 4 Buchstaben der Wörter ohne Diakritika; Text in Klammern zählt nicht
        s = s.replace("ß", "ss")
        s = "".join(c for c in unicodedata.normalize("NFD", re.sub(r"\(.*?\)", "", s).lower())
                    if not unicodedata.combining(c))
        return {w[:4] for w in re.findall(r"[a-z]{3,}", s)}

    alle_orte = []   # alle gültigen Ortsausdrücke, auch ohne Koordinaten
    for n, e in orte.items():
        try:
            alle_orte.append(re.compile(e.get("muster") or re.escape(n)))
        except re.error:
            pass

    def ohne_ortname(f):   # „⚭ 1850 Esslingen Karl Bauer“ → ohne den Ort direkt nach dem Datum, der Name bleibt
        i = re.match(r"[⚭×][\s\d.,?/–-]*", f).end()
        for rx in alle_orte:
            m = rx.match(f, i)
            if m and m.end() > i:
                return f[:i] + " " + f[re.compile(r"\w*").match(f, m.end()).end():]
        return f

    def unbekannt(p):   # wie placeholder() in website_daten.py
        return p.get("n", "").startswith(PLATZHALTER) or p.get("n", "") in ("", "?")

    # Verknüpfung mit dem ursprünglichen Stammbaum (ged/uid aus ged_import.py) – für den Abgleich (ged_export.py --differenz)
    geds = {}
    for k, p in P.items():
        g = p.get("ged")
        if g is None:
            continue
        if not isinstance(g, str) or not re.fullmatch(r"@[^@\s]+@", g):
            err.append(f"Person {k}: ged {g!r} ist keine Personen-ID aus GEDCOM (Form @I123@)")
            continue
        geds.setdefault(g, []).append(k)
    for g, ks in geds.items():
        haupt = {GLEICH.get(k, k) for k in ks}
        if len(haupt) > 1:
            warn.append(f"Personen {', '.join(map(str, sorted(ks)))} haben dasselbe ged {g} – dieselbe Person (dann „gleich“) "
                        "oder eine falsche ID?")
    if geds:
        ohne = sorted(k for k, p in P.items() if isinstance(k, int) and k not in GLEICH and not unbekannt(p) and not p.get("ged"))
        if ohne:
            info.append(f"{len(ohne)} Personen ohne Verknüpfung zum ursprünglichen Stammbaum (ged) – neu gefunden, beim "
                        f"Abgleich neue Personen: {', '.join(map(str, ohne[:20]))}{' …' if len(ohne) > 20 else ''}")
    ohne_komma, ohne_ortsliste = [], []
    for k, p in P.items():   # die Heirat „⚭ Name“ soll den Partner mit der Nachbarnummer nennen (k ^ 1, GLEICH beachten)
        heiraten = [staemme(ohne_ortname(f)) for f in p.get("f", []) if isinstance(f, str) and f.startswith(HEIRAT)]
        heiraten = [s for s in heiraten if s]
        if not isinstance(k, int) or not heiraten:
            continue
        kandidaten = {k ^ 1} | {a ^ 1 for a, c in GLEICH.items() if c == k and isinstance(a, int)}
        partner = {sp for sp in {GLEICH.get(sp, sp) for sp in kandidaten} if sp in P and not unbekannt(P[sp])}
        if partner and not any(staemme(P[sp].get("n", "")) & s for sp in partner for s in heiraten):
            sp = min(partner)
            warn.append(f"Person {k} ({p.get('n')}): keine Heirat (⚭) nennt den Partner {sp} ({P[sp].get('n')})"
                        " – gehört die Heirat zu dieser Person, stimmt die Nummer?")
        namen_p = set().union(*(staemme(P[sp].get("n", "")) for sp in partner)) if partner else set()
        for f in p.get("f", []):   # „⚭ 1850 Esslingen am Neckar Karl Bauer“ → Komma zwischen Ort und Partner
            if not (isinstance(f, str) and f.startswith(HEIRAT)):
                continue
            teil = re.sub(r"\(.*?\)", "", f[re.match(r"[⚭×][\s\d.,?/–-]*", f).end():]).split(",")[0].split(";")[0]
            teil = re.sub(HAUSNR, " ", teil)
            woerter = teil.split()
            i = next((j for j, w in enumerate(woerter) if staemme(w) & namen_p), None)
            if i:
                ohne_komma.append(f"{k}: „{f}“ → „… {' '.join(woerter[:i])}, {' '.join(woerter[i:])}“")
            ort = " ".join(woerter[:i] if i is not None else woerter)
            # Heiratsort, den der Export nicht in orte.json findet: Ort ergänzen, oder im „Ort“ steht ein Name
            if ort and ort[:1].isupper() and not any(rx.search(ort) for rx in alle_orte):
                ohne_ortsliste.append(f"{k}: „{f}“ (Ort „{ort}“)")
    if ohne_komma:
        warn.append(f"{len(ohne_komma)} Heiraten ohne Komma zwischen Ort und Partner (im GEDCOM-Export könnte der Name "
                    "im Ort landen) – in daten/personen.json zu „⚭ Datum Ort, Partner“ ändern: " + "; ".join(ohne_komma[:5])
                    + (" …" if len(ohne_komma) > 5 else ""))
    if ohne_ortsliste:
        warn.append(f"{len(ohne_ortsliste)} Heiraten mit einem Ort, der nicht in orte.json steht – der GEDCOM-Export erkennt "
                    "ihn nicht (ohne Komma lässt er den Ort weg, mit Komma nimmt er den Text, wie er ist). Ist es ein Ort, "
                    "ergänzen (orte.py neu); steht dort ein Name oder anderer Text, den Fakt zu „⚭ Datum Ort, Partner“ "
                    "umschreiben (Unklares beim Nutzer erfragen): " + "; ".join(ohne_ortsliste[:8]) + (" …" if len(ohne_ortsliste) > 8 else ""))
    zusaetze = []   # „† 1944 Plauen Tuberkulose“ → „† 1944 Plauen, Ursache: Tuberkulose“ (Zusatz hinter dem Ort immer nach Komma)
    for k, p in P.items():
        for f in p.get("f", []):
            if not (isinstance(f, str) and f[:1] in "*†~"):
                continue
            tokens = f[1:].split()
            i = 0
            while i < len(tokens) and DATUM_TOKEN.match(tokens[i]):
                i += 1
            if i and tokens[i - 1].endswith(","):
                continue                                   # „* 1890, unehelich“ – ohne Ort
            teil = re.split(r",|;|\s[–—]\s(?=[a-zäöüß])", re.sub(r"\(.*?\)", " ", " ".join(tokens[i:])))[0]
            teil = re.sub(HAUSNR, " ", teil)
            woerter = teil.split()
            if len(woerter) < 2:
                continue
            # Zusatz = erstes kleingeschriebenes Wort hinter dem Ortsnamen, das keine Präposition ist („Plauen Tuberkulose“
            # wird nicht erkannt, da Substantive groß sind – deshalb nur Kleinwörter wie „ertrunken“, „unehelich“)
            c = next((j for j, w in enumerate(woerter) if w[:1].isupper()), None)
            def ortsteil(j):   # „an der Riß“, „am Neckar“: Präpositionen vor einem großgeschriebenen Wort gehören zum Ortsnamen
                k = j
                while k < len(woerter) and woerter[k].lower() in PRAEPOSITIONEN:
                    k += 1
                return k > j and k < len(woerter) and woerter[k][:1].isupper()
            j = next((j for j, w in enumerate(woerter) if c is not None and j > c and w[:1].islower()
                      and not ortsteil(j)), None)
            if j is None:
                continue
            ort, rest = " ".join(woerter[:j]), woerter[j:]
            if rest and not all(w.isdigit() for w in rest):
                zusaetze.append(f"{k}: „{f}“ → „… {ort}, {' '.join(rest)}“")
    if zusaetze:
        warn.append(f"{len(zusaetze)} Fakten (*, †) mit Zusatz hinter dem Ort ohne Komma (im GEDCOM-Export landete er bei "
                    "einem Ort außerhalb von orte.json im Ort) – in daten/personen.json zu „* Datum Ort, Zusatz“ ändern: "
                    + "; ".join(zusaetze[:5]) + (" …" if len(zusaetze) > 5 else ""))

    # Hausnummer im Eintrag: hinter „Hausnr.“, „Haus Nr.“, „Nr.“, „No“, „N°“, „Haus“, im Feld „[Haus] …“ oder direkt
    # hinter einem Ort aus orte.json („aus Brettach 23“). Datum („5. 1. 1767“, „23. Februar“, „9bris“), Alter, Jahr
    # oder Eintrags-, Seiten-, Bildnummer („Eintrag Nr. 23“) belegen kein Haus.
    monat = (rf"{MONATE}|januarii|februarii|martii|aprilis|maii|junii|julii|augusti|septembris|octobris|"
             r"novembris|decembris|[7-9x]bris|10bris|dec|oct")
    kein_datum = rf"(?!\d|\.\s*(?:\d|(?:{monat})(?![^\W\d_])))"
    zahl = r"(\d+)" + kein_datum
    mit_praefix = re.compile(r"(?<![^\W\d_])(?:hausnr|haus\s?nr|hs\.?-?nr|nro|nr|no|n°|n|haus|domus)\.?\s*" + zahl, re.I)
    hausfeld = re.compile(r"\[[^\]\n]*(?:haus|hausnummer|wohnort)[^\]\n]*\]([^\n|\[]*)", re.I)
    nach_ort = re.compile(r"\w*,?\s+(\d{1,3})" + kein_datum, re.I)   # Zahl direkt hinter dem Ort, kein Jahr
    kein_haus = re.compile(r"(?<![^\W\d_])(?:eintrag\w*|seite\w*|s|blatt\w*|fol|folio|bild\w*|pag|lfd)\.?\s*(?:nr\.?)?\s*$", re.I)

    def hausnummern(t):   # jedes Feld getrennt, damit das Feld „[Haus]“ nicht in den nächsten Text überläuft
        nummern = {m.group(1) for m in mit_praefix.finditer(t) if not kein_haus.search(t[max(0, m.start() - 12):m.start()])}
        nummern |= {c for v in hausfeld.findall(t) for c in re.findall(r"(?<!\d)" + zahl, v, re.I)}
        for rx in alle_orte:
            for m in rx.finditer(t):
                c = nach_ort.match(t, m.end())
                if c and m.end() > m.start():
                    nummern.add(c.group(1))
        return nummern
    nummern_eintr = {z.get("schluessel"): hausnummern(str(z.get("zusammenfassung", ""))) | hausnummern(str(z.get("titel", ""))) for z in eintr}
    beispiel_eintr = {z.get("schluessel") for z in eintr if z.get("beispiel")}
    eintraege_person = {}   # Ahnenschwund (GLEICH): Einträge der Hauptperson und aller Aliase
    for k, p in P.items():
        eintraege_person.setdefault(GLEICH.get(k, k), set()).update(p.get("r", []))
    for k, p in P.items():   # Hausnummer aus den Fakten soll im zitierten Eintrag stehen
        belege = eintraege_person.get(GLEICH.get(k, k), set())
        if p.get("st") != "doc" or not belege - beispiel_eintr:   # erfundene Beispieleinträge haben keine Transkription
            continue
        belegt = set().union(*(nummern_eintr.get(r, set()) | hausnummern(str(trans.get(r, {}).get("original", "")))
                               | hausnummern(str(trans.get(r, {}).get("de", ""))) for r in belege))
        fakten = [f for f in p.get("f", []) if isinstance(f, str)   # „(laut Stammbaum)“, „(Erzählung)“ = Quelle markiert
                  and not re.search(r"\([^)]*\b(?:stammbaum|erzähl|familie)", f, re.I)]
        for c in sorted(set(re.findall(r"(?:Hausnr\.|Haus\s?Nr\.|Hs\.?-?Nr\.)\s*(\d+)", " ".join(fakten))) - belegt, key=int):
            warn.append(f"Person {k} ({p.get('n')}): Hausnr. {c} steht in keinem zitierten Eintrag – prüfen "
                        "oder die Quelle kennzeichnen (Stammbaum, Erzählung)")

    for name, e in orte.items():
        if "lat" not in e:
            warn.append(f"Ort {name}: hat keine Koordinaten (tools/orte.py ausführen)")
        try:
            re.compile(e.get("muster") or "")
        except re.error as ex:
            err.append(f"Ort {name}: falscher Ausdruck '{e.get('muster')}': {ex}")

    cfg = jload("web.json", {})
    beispiel = ("Familie Rieger und Hofmann (Beispiel", "erfundene Familie", "(Beispiel)")
    if any(u in json.dumps(cfg, ensure_ascii=False) for u in beispiel) and "Rieger" not in P.get(1, {}).get("n", ""):
        warn.append("web.json: enthält noch Beispieltexte (Familie Rieger) – Titel, Geschichte und Kontakt anpassen")

    # Sensibles, das auf die Website kommt: FRAGEN („Offene Fragen“), Notizen und Fakten der Personen, Seitenverwandte, Texte.
    sensibel = re.compile(r"selbstmord|suizid|freitod|hat sich (?:das leben genommen|erhängt|erschossen)|erhängt|"
                          r"alkohol|trunksucht|gefängnis|zuchthaus|haftstrafe|vorbestraft|scheidung|geschieden|"
                          r"psychiatr|heilanstalt|irrenanstalt|nervenheil|geisteskrank|euthanasie|krebs|unehelich|"
                          r"illegitim|ehebruch|schulden|konkurs|pfändung|abtreibung|nsdap|\bss-|gestapo|"
                          r"ursache:", re.I)   # „† 1990 Plauen, Ursache: …“ – Gesundheitsangabe

    grenze = datetime.date.today().year - 100   # letzte ~100 Jahre; alte Kirchenbuchangaben (uneheliches Kind im 18. Jh.) sind unkritisch

    def neu(text):   # Datum in Klammern („Nachtrag (3. 11. 2026)“) ist das Datum der Notiz, nicht des Ereignisses
        text = re.sub(r"\(\s*\d{1,2}\.\s*\d{1,2}\.\s*\d{4}\s*\)", "", text)
        return any(int(y) >= grenze for y in re.findall(r"\b(19\d\d|20\d\d)\b", text))

    def verneint(text, m):   # „keine Schulden“, „ohne Schulden“, „nicht geschieden“ – das Wort ist verneint
        return re.search(r"(?:^|\s)(?:ohne|kein\w*|nicht|nie)\s+(?:\w+\s+)?$",
                         text[max(0, m.start() - 30):m.start()], re.I)
    freigegeben = [s for s in (cfg.get("sensibel_freigegeben") if isinstance(cfg.get("sensibel_freigegeben"), list) else [])
                   if isinstance(s, str) and len(s.strip()) >= 3]

    def ist_freigegeben(text, m):   # der Nutzer hat es freigegeben: in web.json „sensibel_freigegeben“ steht ein Textstück mit dem Wort
        for s in freigegeben:
            i = text.find(s)
            while i >= 0:
                if i <= m.start() and m.end() <= i + len(s):
                    return True
                i = text.find(s, i + 1)
        return False
    texte = [("FRAGEN", i if isinstance(i, str) else " ".join(map(str, i.values() if isinstance(i, dict) else i)))
             for i in ns.get("FRAGEN", []) if isinstance(i, (str, tuple, list, dict))]
    for k, p in P.items():
        text = " ".join(p.get("f", [])) + " " + p.get("note", "")
        jahre = [int(y) for y in re.findall(r"\b1[5-9]\d\d|20\d\d\b", p.get("y", "") + " " + text)]
        texte.append((f"Person {k}", text + (f" {grenze}" if jahre and min(jahre) >= 1870 or k < 8 else "")))
    texte += [(f"Seitenverwandter {s.get('n')}", s.get("n", "") + " " + s.get("t", "")) for s in NEBEN]
    for f in ("wissenswertes.md", "geschichte.md"):
        if os.path.exists(os.path.join(DATEN, f)):
            inhalt = open(os.path.join(DATEN, f), encoding="utf-8-sig").read()
            texte += [(f, abs_) for abs_ in re.split(r"\n\s*\n|\n(?=#)", inhalt)]   # Absätze und Abschnitte „## …“
    for wo, text in texte:
        if not neu(text):
            continue
        m = next((m for m in sensibel.finditer(text) if not ist_freigegeben(text, m) and not verneint(text, m)), None)
        if m:
            warn.append(f"SENSIBEL ({wo}): „…{text[max(0, m.start() - 40):m.end() + 40].strip()}…“ – kommt auf die Website; "
                        f"den Nutzer fragen, ob das dort stehen darf (reference/datenschutz.md); wenn ja, "
                        f"ein Textstück mit diesem Wort in web.json „sensibel_freigegeben“ eintragen")

    if not os.path.exists(os.path.join(DATEN, "geschichte.md")):
        haupt = min(LINIEN) if LINIEN else 8   # ohne LINIEN die Mannesstamm-Linie (Vater des Vaters des Vaters)
        name = (LINIEN[haupt][0] if LINIEN else
                (P.get(8) or P.get(1) or {}).get("n", "").split()[-1:] or ["im Mannesstamm"])
        name = name if isinstance(name, str) else name[0]
        n = max((k.bit_length() for k in P if isinstance(k, int) and k >= 8 and k >> (k.bit_length() - 4) == haupt),
                default=0)
        if n >= 6:
            warn.append(f"die Linie {name} hat schon {n} Generationen – Zeit, ihre Geschichte zu schreiben "
                        f"(daten/geschichte.md, reference/geschichten.md); den Entwurf zuerst im Chat zeigen")

    log = os.path.join(DATEN, "rechercheprotokoll.md")
    rows = sum(1 for l in open(log, encoding="utf-8-sig") if re.match(r"^\| \d+ \|", l)) if os.path.exists(log) else 0
    print(f"{len(P)} Personen, {len(eintr)} Einträge, {len(buecher)} Bücher, {rows} Zeilen im Rechercheprotokoll")
    for e in err:
        print("FEHLER:", e)
    for w in warn:
        print("Hinweis:", w)
    for i in info:
        print("Info:", i)
    if not err and not warn:
        print("Alles in Ordnung.")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
