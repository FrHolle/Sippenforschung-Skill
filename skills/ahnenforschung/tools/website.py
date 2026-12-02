#!/usr/bin/env python3
"""Familien-Website bauen – reines Python, ohne Node.js, ohne Internet, ohne Server.

Aufruf (aus dem Projektordner):
  website.py                    baut den Ordner website/ (Doppelklick auf website/index.html genügt)
  website.py --vorschau         baut und zeigt die Website unter http://localhost:4321 (läuft, bis man es beendet;
                                in Claude Code im Hintergrund starten). Mit Server erscheint auch der Kartenhintergrund.
  website.py --vorschau --port 8000   anderer Port

Liest die Daten über tools/website_daten.py, Gestaltung und Skripte aus web/ (stil.css, skripte/, leaflet/ – dort
darf man anpassen). Alle Links sind relativ, deshalb funktioniert derselbe Ordner per Doppelklick, über die Vorschau
und auf einem USB-Stick. Die Suche läuft ohne Server (Index in suchindex.js).
Weitergeben: den Ordner website/ kopieren oder als ZIP verschicken – er enthält Familiendaten (reference/datenschutz.md).
"""
import html, json, os, re, shutil, sys

for _s in (sys.stdout, sys.stderr):   # UTF-8-Ausgabe auch unter Windows ohne -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import website_daten as wd  # noqa: E402

AUSGABE = os.path.join(ROOT, "website")
VORLAGE = os.path.join(ROOT, "web")
CACHE = os.path.join(ROOT, "arbeit", "website_bilder")
MARKE = ".familienchronik"   # kennzeichnet website/ als von diesem Werkzeug erzeugt
PORT = 4321


def e(v):
    return html.escape("" if v is None else str(v), quote=True)


# ------------------------------------------------------------------ Markdown (das Nötige für Geschichte, Notizen, Protokoll)

SICHERE_SCHEMATA = ("http:", "https:", "mailto:")


def sichere_url(url):
    """Nur Links, die keinen Code ausführen: http(s), mailto, Seiten der Website (/…, #…) und relative Pfade.
    javascript:, data:, vbscript:, file: usw. → "" (Link entfällt). Prüft das, was der Browser sieht: Entitäten
    aufgelöst, Steuerzeichen und Leerraum entfernt (Browser ignorieren sie in „java\tscript:“)."""
    u = html.unescape(str(url or "")).strip()
    roh = re.sub(r"[\x00-\x20\x7f]", "", u).lower()
    if not roh:
        return ""
    if roh.startswith("/"):
        return "" if roh.startswith("//") or roh.startswith("/\\") else u   # //host = fremder Rechner
    if roh.startswith("#"):
        return u
    schema = re.match(r"^([a-z][a-z0-9+.\-]*):", roh)
    if schema:
        return u if schema.group(0) in SICHERE_SCHEMATA else ""
    return "" if "\\" in roh else u   # relativer Pfad ohne Schema


def _inline(t):
    t = e(t)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)

    def bild(m):
        u = sichere_url(m.group(2))
        return f'<img src="{e(u)}" alt="{m.group(1)}">' if u else m.group(1)

    def link(m):
        u = sichere_url(m.group(2))
        return f'<a href="{e(u)}">{m.group(1)}</a>' if u else m.group(1)
    t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", bild, t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"<em>\1</em>", t)
    t = re.sub(r" {2,}\n", "<br>\n", t)
    return t


def _zellen(zeile):
    z = zeile.strip()
    z = z[1:] if z.startswith("|") else z
    z = z[:-1] if z.endswith("|") else z
    return [c.strip() for c in z.split("|")]


def markdown(text):
    """Kleines Markdown: Überschriften, Absätze, Listen, Tabellen, Zitate, Trennlinien, fett/kursiv, Links, Bilder.
    HTML im Text wird als Text gezeigt (nicht ausgeführt)."""
    zeilen, out, i = text.replace("\r\n", "\n").split("\n"), [], 0
    absatz = []

    def fertig():
        if absatz:
            out.append("<p>" + _inline("\n".join(absatz)) + "</p>")
            absatz.clear()

    while i < len(zeilen):
        z = zeilen[i]
        s = z.strip()
        if not s:
            fertig()
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", s)
        if m:
            fertig()
            n = len(m.group(1))
            out.append(f"<h{n}>{_inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if re.match(r"^([-*_])(\s*\1){2,}$", s):
            fertig()
            out.append("<hr>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(zeilen) and re.match(r"^\|?\s*:?-{2,}", zeilen[i + 1].strip()):
            fertig()
            kopf = _zellen(s)
            i += 2
            rows = []
            while i < len(zeilen) and zeilen[i].strip().startswith("|"):
                rows.append(_zellen(zeilen[i]))
                i += 1
            out.append("<table><thead><tr>" + "".join(f"<th>{_inline(c)}</th>" for c in kopf) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows)
                       + "</tbody></table>")
            continue
        if s.startswith(">"):
            fertig()
            teil = []
            while i < len(zeilen) and zeilen[i].strip().startswith(">"):
                teil.append(zeilen[i].strip()[1:].lstrip())
                i += 1
            out.append("<blockquote>" + markdown("\n".join(teil)) + "</blockquote>")
            continue
        lm = re.match(r"^([-*+]|\d+[.)])\s+(.*)$", s)
        if lm:
            fertig()
            geordnet = lm.group(1)[0].isdigit()
            items = []
            while i < len(zeilen):
                s2 = zeilen[i].strip()
                m2 = re.match(r"^([-*+]|\d+[.)])\s+(.*)$", s2)
                if m2:
                    items.append([m2.group(2)])
                elif s2 and items and zeilen[i][:1] in (" ", "\t"):
                    items[-1].append(s2)   # Fortsetzungszeile
                else:
                    break
                i += 1
            tag = "ol" if geordnet else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(chr(10).join(x))}</li>" for x in items) + f"</{tag}>")
            continue
        absatz.append(s)
        i += 1
    fertig()
    return "\n".join(out)


def frontmatter(text):
    """--- title: … lead: … --- am Anfang → (dict, Rest)."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    werte = {}
    for z in m.group(1).split("\n"):
        if ":" in z:
            k, v = z.split(":", 1)
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            werte[k.strip()] = v
    return werte, text[m.end():]


# ------------------------------------------------------------------ Hilfen wie in der früheren data.js

GEN_NAMEN = ["Ausgangsperson", "Eltern", "Großeltern", "Urgroßeltern"]
LINIEN_WORT = ["Keine Linie", "Eine Linie", "Zwei Linien", "Drei Linien", "Vier Linien", "Fünf Linien", "Sechs Linien",
               "Sieben Linien", "Acht Linien"]


def gen_name(g):
    return GEN_NAMEN[g] if g < len(GEN_NAMEN) else f"{g}. Generation ({g - 2}× Urgroßeltern)"


def linien_titel(n):
    return LINIEN_WORT[n] if n < len(LINIEN_WORT) else f"{n} Linien"


def status_klasse(st):
    return {"doc": "st-doc", "prob": "st-prob", "fam": "st-fam", "mh": "st-mh"}.get(st, "st-unk")


def date_key(d):
    y = (re.search(r"\d{4}", d or "") or [None])
    y = y.group(0) if y else "9999"
    parts = re.findall(r"\d+", (d or "").replace(y, "", 1))
    dd, mm = (parts[0], parts[1]) if len(parts) >= 2 else (0, parts[0] if parts else 0)
    return int(y) * 10000 + int(mm) * 100 + int(dd)


class Site:
    def __init__(self, site, texte, fan):
        self.s = site
        self.people, self.families, self.lines = site["people"], site["families"], site["lines"]
        self.records = {r["key"]: r for r in site["records"]}
        self.cfg = site["config"]
        self.by_k = {p["k"]: p for p in self.people.values()}
        for k, slug in (site.get("aliases") or {}).items():
            self.by_k[int(k)] = self.people[slug]
        self.line_by_k = {l["k"]: l for l in self.lines.values()}
        self.texte, self.fan = texte, fan
        self.geschichte_fm, self.geschichte_md = frontmatter(texte.get("geschichte", ""))
        self.seiten = {}      # pfad → html
        self.index = []       # Suchindex [(titel, url, art, text)]

    # --- Bausteine
    def person_link(self, slug, jahre=True):
        p = self.people.get(slug) if slug else None
        if not p:
            return '<span class="muted">unbekannt</span>'
        y = f'<span class="yrs">{e(p["years"])}</span>' if jahre and p["years"] else ""
        return f'<a class="person-link {e(p["st"])}" href="/person/{e(p["slug"])}/"><span class="nm">{e(p["name"])}</span>{y}</a>'

    def links(self, slugs, jahre=True):
        return ", ".join(self.person_link(s, jahre) for s in slugs)

    def hl(self, r):
        return "".join(f'<span class="hl" style="left:{x0 * 100:g}%;top:{y0 * 100:g}%;width:{(x1 - x0) * 100:g}%;'
                       f'height:{(y1 - y0) * 100:g}%"></span>' for x0, y0, x1, y1 in r["boxes"])

    def transkript(self, r, offen=False, h="h4"):
        if not r["orig"]:
            return ""
        return (f'<details class="transcript"{" open" if offen else ""}><summary>Originaltext und Übertragung</summary>'
                f'<div class="tr-grid"><div><{h}>Transkription</{h}><p class="tr-orig">{e(r["orig"])}</p></div>'
                f'<div><{h}>Übertragung und Erläuterung</{h}><p class="tr-cs">{e(r["tr"])}</p></div></div></details>')

    def record(self, key, show_people=False, exclude=None, offen=False):
        r = self.records.get(key)
        if not r:
            return ""
        meta = (f'<span class="kind">{e(r["kindName"])}</span>{e(r["date"])} · '
                f'{e(r["volume"] if r["archive"] and r["volume"] else r["vdesc"])}'
                + (f' · Bild {e(r["scan"])}' if r["scan"] else "") + (f' · {e(r["confession"])}' if r["confession"] else ""))
        andere = [s for s in r["people"] if s != exclude]
        betrifft = f'<div class="small muted">Betrifft: {self.links(andere)}</div>' if show_people and andere else ""
        scan = ""
        if r["img"]:
            ziel = f'/quellen/{e(r["key"])}.jpg' if r["full"] else f'/img/{e(r["key"])}.jpg'
            scan = (f'<a class="scan" href="{ziel}" target="_blank" rel="noopener"><span class="hl-wrap">'
                    f'<img src="/img/{e(r["key"])}.jpg" alt="Ausschnitt des Eintrags: {e(r["title"])}" loading="lazy">'
                    f'{self.hl(r)}</span></a>')
        links = (f'<a href="/quellen/{e(r["key"])}.jpg" target="_blank" rel="noopener">Volle Auflösung</a>' if r["full"] else "") + \
                (f'<a href="{e(sichere_url(r["url"]))}" target="_blank" rel="noopener">Bild bei {e(r["portal"])}</a>' if sichere_url(r["url"]) else "")
        return (f'<article class="rec"><div><div class="meta">{meta}</div>'
                f'<div class="title"><a href="/quelle/{e(r["key"])}/">{e(r["title"])}</a></div>'
                f'<div class="small">{e(r["summary"])}</div>{betrifft}</div>{scan}{self.transkript(r, offen)}'
                f'<div class="links">{links}</div></article>')

    def tiefe(self, kk):
        return 1 + max(self.tiefe(2 * kk), self.tiefe(2 * kk + 1)) if (2 * kk in self.by_k or 2 * kk + 1 in self.by_k) else 0

    def bekannt(self, kk):
        return 1 + self.bekannt(2 * kk) + self.bekannt(2 * kk + 1) if kk in self.by_k else 0

    @staticmethod
    def gen_wort(n):
        return "Generation" if n == 1 else "Generationen"

    def pedigree(self, k):
        out = ['<div class="pedigree" role="list" aria-label="Ahnentafel über drei Generationen">']
        for c in range(4):
            n = 2 ** c
            for i in range(n):
                kk, span, row = k * n + i, 8 // n, 1 + i * (8 // n)
                style = f"grid-column:{c + 1};grid-row:{row} / span {span}"
                p = self.by_k.get(kk)
                if not p:
                    out.append(f'<span role="listitem" class="box empty" style="{style}">?</span>')
                    continue
                more = self.tiefe(kk) if c == 3 else 0
                title = f' title="Der Stammbaum geht weiter: {self.bekannt(kk) - 1} weitere Vorfahren"' if more else ""
                out.append(f'<a role="listitem" class="box {"self" if c == 0 else ""} {"has-more" if more else ""}" style="{style}" '
                           f'href="/person/{e(p["slug"])}/"{title}>{e(p["name"])}<span class="y">{e(p["years"] or " ")}</span>'
                           + (f'<span class="more">und {more} weitere {self.gen_wort(more)} →</span>' if more else "") + "</a>")
        return "".join(out) + "</div>"

    def mobile_tree(self, k):
        out = ['<div class="mtree">']
        for li, (label, n) in enumerate((("Eltern", 2), ("Großeltern", 4), ("Urgroßeltern", 8))):
            out.append(f'<section><h3>{label}</h3><div class="mtree-grid">')
            for i in range(n):
                kk = k * n + i
                p = self.by_k.get(kk)
                if not p:
                    out.append('<span class="mbox empty">?</span>')
                    continue
                line = self.line_by_k.get(p["line"]) if p["line"] else None
                more = self.tiefe(kk) if li == 2 else 0
                style = f' style="border-left-color:{e(line["color"])}"' if line else ""
                out.append(f'<a class="mbox" href="/person/{e(p["slug"])}/"{style}><strong>{e(p["name"])}</strong>'
                           f'<span>{e(p["years"])}</span>'
                           + (f'<span class="more">und {more} weitere {self.gen_wort(more)} →</span>' if more else "") + "</a>")
            out.append("</div></section>")
        return "".join(out) + "</div>"

    def karte(self, hoehe, kompakt=False):
        root_color = "#8a6d52"
        lines = {str(l["k"]): {"name": l["name"], "color": l["color"], "slug": l["slug"], "href": f'linie/{l["slug"]}/index.html'}
                 for l in self.line_by_k.values()}
        lines["0"] = {"name": "Eltern und Großeltern", "color": root_color, "slug": None}
        names = {}
        for pl in self.s["places"]:
            for l in pl["lines"]:
                for s in l["people"]:
                    p = self.people[s]
                    names[s] = [p["name"], p["years"], f"person/{s}/index.html"]
        payload = json.dumps({"places": self.s["places"], "lines": lines, "names": names, "compact": kompakt}, ensure_ascii=False)
        out = f'<div class="fmap" style="height:{hoehe}" data-map="{e(payload)}"></div>'
        if not kompakt:
            out += '<div class="fmap-legend">' + "".join(
                f'<label><input type="checkbox" data-line="{k}" checked><span class="dot" style="background:{e(l["color"])}"></span>{e(l["name"])}</label>'
                for k, l in lines.items() if k != "0") + \
                f'<label><input type="checkbox" data-line="0" checked><span class="dot" style="background:{root_color}"></span>Eltern und Großeltern</label></div>'
        return out

    # --- Rahmen jeder Seite
    def seite(self, pfad, titel, inhalt, breite="", beschreibung=None, skripte=(), karte=False, art=None, suchtext=None):
        site_name = self.cfg.get("titel") or "Familienchronik"
        beschr = beschreibung or self.cfg.get("beschreibung") or site_name
        gruppen = [[("/", "Start")] + ([("/geschichte/", (self.cfg.get("geschichte") or {}).get("menu") or "Geschichte der Familie")]
                                       if self.cfg.get("hatGeschichte") else []) + [("/wissenswertes/", "Wissenswertes")],
                   [("/linien/", "Linien"), ("/karte/", "Karte"), ("/faecher/", "Fächer"), ("/vorfahren/", "Vorfahren"),
                    ("/eintraege/", "Einträge"), ("/offene-fragen/", "Offene Fragen")],
                   [("/suche/", "Suche")]]

        def aktuell(u):
            return ' aria-current="page"' if (pfad == "/" if u == "/" else pfad.startswith(u)) else ""
        nav = "".join(f'<div class="nav-group nav-group-{i + 1}">' + "".join(f'<a href="{u}"{aktuell(u)}>{e(t)}</a>' for u, t in g)
                      + "</div>" for i, g in enumerate(gruppen))
        tiefe = pfad.strip("/").count("/") + 1 if pfad.strip("/") and pfad.endswith("/") else 0
        kopf = '<link rel="stylesheet" href="/leaflet/leaflet.css">' if karte else ""
        js = (['/leaflet/leaflet.js', '/skripte/karte.js'] if karte else []) + list(skripte)
        fuss = "" if breite == "full" else (f'<footer class="site-footer">{e(self.cfg.get("fusszeile") or "Erforscht in Kirchenbüchern und Archiven")}'
                                           ' · private Familien-Website, nicht öffentlich</footer>')
        wurzel = "../" * tiefe
        voller_titel = f"{titel} · {site_name}" if titel else site_name
        skript_tags = "".join(f'<script src="{s}"></script>' for s in js)
        doc = f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="{e(beschr)}">
<title>{e(voller_titel)}</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='15' fill='%235B4A3A'/%3E%3Cpath d='M16 8v16M9 14l7-6 7 6' stroke='%23FBF8F2' stroke-width='2.5' fill='none'/%3E%3C/svg%3E">
<link rel="stylesheet" href="/stil.css">{kopf}
</head>
<body data-wurzel="{wurzel}">
<header class="site-header">
<a class="brand" href="/">{e(site_name)}</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menü</button>
<nav id="site-nav">{nav}</nav>
</header>
<main class="{breite}">
{inhalt}
</main>
{fuss}
<script src="/skripte/menue.js"></script>
{skript_tags}
</body>
</html>
"""
        self.seiten[pfad] = relativ(doc, tiefe)
        if art:
            text = suchtext if suchtext is not None else re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", inhalt))).strip()
            url = pfad.lstrip("/") + ("index.html" if pfad.endswith("/") else "")
            self.index.append([titel or site_name, url, art, text[:3000]])

    # --- Seiten
    def baue(self):
        self.start()
        self.einfache()
        for slug in self.people:
            self.person(slug)
        for fid in self.families:
            self.familie(fid)
        for slug in self.lines:
            self.linie(slug)
        for r in self.s["records"]:
            self.quelle(r["key"])
        self.seiten_404()

    def start(self):
        c, st = self.cfg, self.s["stats"]
        start = c.get("startseite") or {}
        g = self.geschichte_fm
        o = [f'<h1>{e(c.get("titel") or "Familienchronik")}</h1>']
        absaetze = start.get("absaetze") or []
        if start.get("ueberschrift") or absaetze:
            o.append('<section class="teaser"><div>' + (f'<h2>{e(start["ueberschrift"])}</h2>' if start.get("ueberschrift") else "")
                     + "".join(f"<p>{e(t)}</p>" for t in absaetze)
                     + (f'<a class="btn" href="/geschichte/">{e((c.get("geschichte") or {}).get("schaltflaeche") or "Lesen: " + g.get("title", "Geschichte"))} →</a>'
                        if c.get("hatGeschichte") else "") + "</div>"
                     + (f'<a href="{"/geschichte/" if c.get("hatGeschichte") else "/img/" + e(start["foto"]) + ".jpg"}"><img src="/img/{e(start["foto"])}.jpg" alt="{e(start.get("foto_beschreibung") or "")}"></a>'
                        if start.get("foto") else "") + "</section>")
        elif c.get("hatGeschichte"):
            o.append(f'<section class="teaser"><div><h2>{e(g.get("title", "Geschichte"))}</h2>'
                     + (f'<p>{e(g["lead"])}</p>' if g.get("lead") else "")
                     + f'<a class="btn" href="/geschichte/">{e((c.get("geschichte") or {}).get("schaltflaeche") or "Geschichte lesen")} →</a></div></section>')
        o.append(f'<div class="stats"><div><strong>{st["ancestors"]}</strong>bekannte Vorfahren</div>'
                 f'<div><strong>{st["documented"]}</strong>im Kirchenbuch belegt</div>'
                 f'<div><strong>{st["generations"]}</strong>Generationen</div><div><strong>{st["records"]}</strong>Einträge</div></div>')
        karten = c.get("wissenswertes_auf_startseite") or []
        if karten:
            o.append('<h2>Wissenswertes</h2><div class="grid2">' + "".join(
                f'<a class="card card-link" href="/wissenswertes/"><h3>{e(k.get("titel"))}</h3><p class="small muted">{e(k.get("text"))}</p></a>'
                for k in karten) + '</div><p><a href="/wissenswertes/">Alles Wissenswerte →</a></p>')
        if self.s["places"]:
            o.append('<h2>Wo unsere Vorfahren lebten</h2>' + self.karte("420px", True)
                     + '<p><a href="/karte/">Ganze Karte mit Namen und Linienfilter →</a></p>')
        linien = sorted(self.lines.values(), key=lambda l: l["k"])
        if linien:
            o.append(f'<h2>{linien_titel(len(linien))}</h2><div class="grid2">' + "".join(
                f'<a class="card line-card card-link" style="--c:{e(l["color"])}" href="/linie/{e(l["slug"])}/"><h3>{e(l["name"])}</h3>'
                f'<p class="small muted">{e(l["desc"])}</p></a>' for l in linien) + "</div>")
        o.append('<h2>Stammbaum</h2><div class="fan-preview"><a class="cover" href="/faecher/" aria-label="Ahnenfächer bildschirmfüllend öffnen"></a>'
                 + self.fan + '</div><p><a class="btn" href="/faecher/">Ahnenfächer bildschirmfüllend öffnen →</a> '
                 '<a href="/vorfahren/" style="margin-left:1rem">oder Liste aller Vorfahren</a></p>')
        self.seite("/", "", "\n".join(o), "wide", karte=bool(self.s["places"]))

    def einfache(self):
        c = self.cfg
        # Geschichte
        if c.get("hatGeschichte"):
            g = self.geschichte_fm
            line = self.line_by_k.get((c.get("geschichte") or {}).get("linie", 8))
            docs = self.s["docs"]
            o = ['<p class="crumbs">' + (f'<a href="/linie/{e(line["slug"])}/">Linie {e(line["name"])}</a> · ' if line else "")
                 + '<a href="/wissenswertes/">mehr Wissenswertes</a></p>', f'<h1>{e(g.get("title", "Geschichte"))}</h1>']
            if g.get("lead"):
                o.append(f'<p class="lead">{e(g["lead"])}</p>')
            o.append(f'<div class="prose">{markdown(self.geschichte_md)}</div>')
            o.append('<div class="next-step"><p><strong>Mehr?</strong> Weitere Entdeckungen aus dem Stammbaum stehen unter Wissenswertes.</p>'
                     '<a class="btn" href="/wissenswertes/">Wissenswertes →</a></div>')
            if docs:
                o.append('<h2>Familiendokumente und Fotos</h2><div class="docs">' + "".join(
                    f'<figure><a href="/img/{e(d["img"])}.jpg" target="_blank" rel="noopener"><img src="/img/{e(d["img"])}.jpg" '
                    f'alt="{e(d["caption"])}" loading="lazy"></a><figcaption>{e(d["caption"])}</figcaption></figure>' for d in docs) + "</div>")
            self.seite("/geschichte/", g.get("title", "Geschichte"), "\n".join(o), art="Geschichte")
        # Wissenswertes
        self.seite("/wissenswertes/", "Wissenswertes",
                   '<h1>Wissenswertes aus der Familiengeschichte</h1><p class="lead">Was uns bei der Suche am meisten überrascht hat – '
                   'der älteste Vorfahr, verbundene Zweige, Berufe und Schicksale.</p>'
                   f'<div class="prose">{markdown(self.texte["wissenswertes"])}</div>'
                   '<div class="next-step"><p><strong>Tiefer eintauchen:</strong> die einzelnen Linien durchsehen, auf der Karte schauen, '
                   'wo die Vorfahren lebten, oder jemanden im Ahnenfächer finden.</p>'
                   f'<p><a class="btn" href="/linien/">{linien_titel(len(self.lines))} →</a> <a class="btn" href="/karte/">Karte →</a> '
                   '<a class="btn" href="/faecher/">Ahnenfächer →</a></p></div>', art="Seite")
        # Linien
        lst = sorted(self.lines.values(), key=lambda l: l["k"])

        def karten(teil):
            return '<div class="grid2">' + "".join(
                f'<a class="card line-card card-link" style="--c:{e(l["color"])}" href="/linie/{e(l["slug"])}/"><h3>{e(l["name"])}</h3>'
                f'<p class="small">{e(l["desc"])}</p><p class="small muted">{len(l["people"])} Vorfahren · beginnt bei '
                f'{e(self.people[l["root"]]["name"])}</p></a>' for l in teil) + "</div>"
        self.seite("/linien/", "Linien",
                   f'<h1>{linien_titel(len(lst))}</h1><p class="lead">Der Stammbaum verzweigt sich nach den acht Urgroßeltern – den Eltern '
                   'der Großeltern. Jede Linie ist einer dieser Zweige mit allen seinen Vorfahren.</p>'
                   + ('<p>Die Linien erscheinen, sobald die Urgroßeltern im Stammbaum bekannt sind.</p>' if not lst else "")
                   + '<h2>Väterlicherseits</h2>' + karten([l for l in lst if l["k"] < 12])
                   + '<h2>Mütterlicherseits</h2>' + karten([l for l in lst if l["k"] >= 12]))
        # Karte
        self.seite("/karte/", "Karte",
                   '<h1>Wo unsere Vorfahren lebten</h1><p class="lead">Jeder Punkt ist ein Ort und eine Linie – Farbe nach Linie, Größe nach '
                   'Zahl der Vorfahren. Klick auf einen Punkt zeigt die Namen; Linien lassen sich in der Legende ausblenden.</p>'
                   + self.karte("calc(100vh - 230px)") +
                   '<p class="small muted">Lage der Orte aus OpenStreetMap (Mitte des heutigen Orts); die Kartenkacheln brauchen eine '
                   'Internetverbindung. Ein durchscheinender Punkt mit gestricheltem Rand ist nur eine Hypothese.</p>', "wider", karte=True)
        # Fächer
        namen = sorted({p["name"] for p in self.people.values() if p["k"] > 1}, key=lambda n: n.lower())
        self.seite("/faecher/", "Ahnenfächer",
                   '<div class="fan-bar"><strong>Ahnenfächer</strong><form class="fan-search" autocomplete="off">'
                   '<input list="fan-names" placeholder="Vorfahren finden…" aria-label="Vorfahren finden">'
                   '<datalist id="fan-names">' + "".join(f'<option value="{e(n)}">' for n in namen) + '</datalist>'
                   '<button type="submit">Finden</button></form><span class="fan-btns">'
                   '<button type="button" data-z="1.5" aria-label="Vergrößern">+</button>'
                   '<button type="button" data-z="0.667" aria-label="Verkleinern">−</button>'
                   '<button type="button" data-z="0">Ganz</button></span>'
                   '<span class="small muted fan-hint">Mit dem Mausrad zoomen, durch Ziehen verschieben, Klick auf einen Namen öffnet die Seite.</span></div>'
                   f'<div class="fan-stage">{self.fan}</div>', "full", skripte=["/skripte/faecher.js"])
        # Vorfahren
        lst = sorted(self.people.values(), key=lambda p: p["k"])
        o = ['<h1>Alle Vorfahren</h1><p class="lead">Nach Generationen, geordnet nach Kekule-Nummer (der Vater hat die Nummer 2n, die '
             'Mutter 2n + 1). Bei jeder Generation sehen Sie, wie viele der möglichen Vorfahren wir schon kennen – die übrigen suchen '
             'wir noch. Schauen Sie, <a href="/offene-fragen/">was wir noch suchen</a> – vielleicht wissen Sie mehr.</p>']
        for g in dict.fromkeys(p["gen"] for p in lst):
            gp = [p for p in lst if p["gen"] == g]
            o.append(f'<h2>{e(gen_name(g))} <span class="muted small">({len(gp)} von {2 ** g})</span></h2><div class="table-box"><table>'
                     '<thead><tr><th>#</th><th>Name</th><th>Beziehung</th><th>Linie</th><th>Konfession</th><th>Stand</th></tr></thead><tbody>')
            for p in gp:
                l = self.line_by_k.get(p["line"]) if p["line"] else None
                lz = (f'<span class="dot" style="display:inline-block;width:.6rem;height:.6rem;border-radius:50%;background:{e(l["color"])};'
                      f'margin-right:.3rem"></span>{e(l["name"])}') if l else ""
                o.append(f'<tr><td class="small muted">{p["k"]}</td><td>{self.person_link(p["slug"])}</td><td class="small">{e(p["rel"])}</td>'
                         f'<td class="small">{lz}</td><td class="small">{e(p["confession"])}</td>'
                         f'<td><span class="chip {status_klasse(p["st"])}">{e(p["status"])}</span></td></tr>')
            o.append("</tbody></table></div>")
        self.seite("/vorfahren/", "Vorfahren", "".join(o))
        # Einträge
        lst = sorted(self.s["records"], key=lambda r: date_key(r["date"]))
        arten = list(dict.fromkeys(r["kindName"] for r in lst))
        o = [f'<h1>Einträge aus Kirchenbüchern und Registern</h1><p class="lead">Alle {len(lst)} Einträge, auf denen der Stammbaum beruht – '
             'chronologisch. Zu jedem gibt es einen Bildausschnitt mit markierter Stelle, die volle Auflösung und einen Verweis auf die '
             'Quelle. Was noch fehlt oder sich widerspricht, steht bei den <a href="/offene-fragen/">offenen Fragen</a>.</p>',
             '<p class="chips"><button class="chip" data-k="" type="button">alle</button>'
             + "".join(f'<button class="chip" data-k="{e(k)}" type="button">{e(k)}</button>' for k in arten) + "</p>",
             '<div class="table-box"><table><thead><tr><th>Datum</th><th>Art</th><th>Eintrag</th><th>Betrifft</th></tr></thead><tbody>']
        for r in lst:
            o.append(f'<tr data-kind="{e(r["kindName"])}"><td class="small" style="white-space:nowrap">{e(r["date"])}</td>'
                     f'<td class="small">{e(r["kindName"])}</td><td><a href="/quelle/{e(r["key"])}/">{e(r["title"])}</a>'
                     f'<div class="small muted">{e(r["volume"] or r["vdesc"])}</div>{self.transkript(r)}</td>'
                     f'<td class="small">{self.links(r["people"], False)}</td></tr>')
        o.append("</tbody></table></div>")
        self.seite("/eintraege/", "Einträge", "".join(o), skripte=["/skripte/eintraege.js"])
        # Offene Fragen
        kontakt = (c.get("kontakt") or {}).get("email")
        offen = [i for i in self.s["issues"] if not i["text"].startswith("Gelöst")]
        o = ['<h1>Was wir noch suchen</h1><p class="lead">Offene Fragen und Hypothesen. Wenn Sie aus der Familienerinnerung oder aus '
             'Dokumenten etwas dazu wissen, melden Sie sich'
             + (f' unter <a href="mailto:{e(kontakt)}">{e(kontakt)}</a>' if kontakt else " bei der Person, die diese Chronik führt") + ".</p>",
             '<h2>Offene Fragen</h2><div class="grid2">']
        for i in offen:
            t = i["text"]
            kl = "st-prob" if t.startswith("Hypothese") else "st-unk"
            o.append(f'<div class="card"><h3>{e(i["title"])}</h3><p class="small"><span class="chip {kl}">{e(t.split(":")[0])}</span> '
                     f'{e(t[t.find(":") + 1:] if ":" in t else t)}</p></div>')
        o.append('</div><h2>Quellen außerhalb der Online-Kirchenbücher</h2>'
                 f'<div class="prose small">{markdown(self.texte["anfragen"])}</div>'
                 '<p><a href="/tagebuch/">Rechercheprotokoll – alle Suchen, auch die erfolglosen →</a></p>')
        self.seite("/offene-fragen/", "Offene Fragen", "".join(o), art="Seite")
        # Protokoll
        self.seite("/tagebuch/", "Rechercheprotokoll",
                   '<h1>Rechercheprotokoll</h1><p class="lead">Jede Suche in Kirchenbüchern und Archiven – wo, was, mit welchem Ergebnis. '
                   'Auch erfolglose Suchen sind wichtig: Sie zeigen, wo wir nicht mehr suchen müssen.</p>'
                   f'<div class="table-box small">{markdown(self.texte["protokoll"])}</div>', "wide", art="Seite")

    def person(self, slug):
        p, people = self.people[slug], self.people
        line = self.line_by_k.get(p["line"]) if p["line"] else None
        # Reihenfolge der Daten beibehalten, nur nach Datum stabil sortieren (gleiche Daten: wie in personen.json)
        recs = sorted((r for r in dict.fromkeys(p["records"]) if r in self.records), key=lambda r: date_key(self.records[r]["date"]))
        pfad = [s for s in reversed(p["path"]) if s]
        crumbs = []
        for i, s in enumerate(pfad):
            if i:
                crumbs.append("<span>→</span>")
            crumbs.append(f"<span>{e(people[s]['name'])}</span>" if s == slug else
                          f'<a href="/person/{e(s)}/">{e(people[s]["name"].split(" ")[0])} {e(people[s]["years"])}</a>')
        o = [f'<div class="crumbs">{"".join(crumbs)}</div><h1>{e(p["name"])}</h1><div class="chips">'
             + (f'<span class="chip">{e(p["years"])}</span>' if p["years"] else "") + f'<span class="chip">{e(p["rel"])}</span>'
             + (f'<a class="chip" href="/linie/{e(line["slug"])}/"><span class="dot" style="background:{e(line["color"])}"></span>Linie {e(line["name"])}</a>' if line else "")
             + (f'<span class="chip">{e(p["confession"])}</span>' if p["confession"] else "")
             + f'<span class="chip {status_klasse(p["st"])}">{e(p["status"])}</span></div>']
        if p["also"]:
            o.append('<p class="note">Zweimal im Stammbaum (Ahnenschwund): Vorfahr über '
                     + " und über ".join(self.person_link(c) for c in p["children"])
                     + ". Ein zweites Mal als " + e(", ".join(a["rel"] for a in p["also"])) + ".</p>")
        if p["facts"]:
            o.append('<ul class="facts">' + "".join(f"<li>{e(f)}</li>" for f in p["facts"]) + "</ul>")
        if p["note"]:
            o.append(f'<p class="note">{e(p["note"])}</p>')
        vater = self.person_link(p["father"]) if p["father"] else \
            f'<span class="muted">{"nicht genannt (uneheliches Kind)" if p["fatherUnknown"] else "noch unbekannt"}</span>'
        mutter = self.person_link(p["mother"]) if p["mother"] else '<span class="muted">noch unbekannt</span>'
        o.append('<h2>Familie</h2><div class="grid2"><div class="card"><h3>Eltern</h3>'
                 f'<p>Vater: {vater}<br>Mutter: {mutter}</p>'
                 + (f'<p class="small"><a href="/familie/{e(p["family"])}/">Familie, aus der er/sie stammt →</a></p>' if p["family"] else "") + "</div>")
        if p["child"]:
            kind = people.get(p["child"]) or {}
            partner = self.person_link(p["spouse"]) if p["spouse"] else \
                f'<span class="muted">{"Vater des Kindes nicht genannt" if p["sex"] == "F" and kind.get("fatherUnknown") else "Partner unbekannt"}</span>'
            o.append(f'<div class="card"><h3>{"Ehefrau" if p["sex"] == "M" else "Ehemann"} und Kind in der Linie</h3>'
                     f'<p>{partner}<br>{"Kinder" if len(p["children"]) > 1 else "Kind"}: {self.links(p["children"])}</p>'
                     + (f'<p class="small"><a href="/familie/{e(p["ownFamily"])}/">Ihre Familie →</a></p>' if p["ownFamily"] else "") + "</div>")
        o.append("</div>")
        if p["side"]:
            o.append('<h2>Verwandte außerhalb der direkten Linie</h2><div class="grid2">')
            for s in p["side"]:
                rr = [r for r in s["records"] if r in self.records]
                o.append(f'<div class="card"><h3>{e(s["name"])}</h3><p class="small">{e(s["text"])}</p>'
                         + (f'<p class="small">Einträge: ' + " · ".join(f'<a href="/quelle/{e(r)}/">{e(self.records[r]["date"])}</a>' for r in rr) + "</p>" if rr else "")
                         + "</div>")
            o.append("</div>")
        o.append(f'<h2>Vorfahren</h2><div class="only-desktop">{self.pedigree(p["k"])}</div>'
                 f'<div class="only-mobile">{self.mobile_tree(p["k"])}</div>')
        if p["docs"]:
            o.append('<h2>Familiendokumente</h2><div class="docs">' + "".join(
                f'<figure><a href="/img/{e(d["img"])}.jpg" target="_blank" rel="noopener"><img src="/img/{e(d["img"])}.jpg" alt="{e(d["caption"])}" '
                f'loading="lazy"></a><figcaption>{e(d["caption"])}</figcaption></figure>' for d in p["docs"]) + "</div>")
        o.append("<h2>Einträge</h2>")
        if recs:
            o.append('<div class="recs">' + "".join(self.record(r, True, slug) for r in recs) + "</div>")
        else:
            o.append('<p class="muted">Zu dieser Person gibt es noch keinen eigenen Eintrag – die Angaben stammen aus den Einträgen ihrer Kinder'
                     + (" oder von der Familie" if p["st"] == "fam" else "") + ".</p>")
        such = " ".join([p["name"], p["years"], p["rel"], " ".join(p["facts"]), p["note"]])
        self.seite(f"/person/{slug}/", p["name"], "".join(o), beschreibung=f'{p["name"]} {p["years"]} – {p["rel"]}',
                   art="Person", suchtext=such)

    def familie(self, fid):
        f, people = self.families[fid], self.people
        vater, mutter = people.get(f["father"]) if f["father"] else None, people.get(f["mother"]) if f["mother"] else None
        line = self.line_by_k.get(f["line"]) if f["line"] else None
        titel = " und ".join([vater["name"] if vater else ("Vater nicht genannt" if f["fatherUnknown"] else "unbekannter Vater"),
                              mutter["name"] if mutter else "unbekannte Mutter"])
        o = ['<p class="crumbs">Familie' + (f' · <a href="/linie/{e(line["slug"])}/">Linie {e(line["name"])}</a>' if line else "") + "</p>",
             f"<h1>{e(titel)}</h1>", '<div class="grid2">']
        for i, p in enumerate((vater, mutter)):
            o.append(f'<div class="card"><h3>{"Vater" if i == 0 else "Mutter"}</h3>')
            if p:
                o.append(f'<p>{self.person_link(p["slug"])}<br><span class="small muted">{e(p["rel"])}</span></p>'
                         + ('<ul class="facts small">' + "".join(f"<li>{e(x)}</li>" for x in p["facts"]) + "</ul>" if p["facts"] else "")
                         + (f'<p class="small"><a href="/familie/{e(p["family"])}/">Familie, aus der er/sie stammt →</a></p>' if p["family"] else ""))
            else:
                o.append('<p class="muted">' + ("In den Einträgen nicht genannt – das Kind wurde unehelich geboren."
                                                 if i == 0 and f["fatherUnknown"] else "Noch unbekannt.") + "</p>")
            o.append("</div>")
        o.append("</div>")
        if f["marriage"]:
            heirat = [re.sub(r"^[⚭×]\s*", "", m) for m in f["marriage"]]
            o.append('<h2>Heirat</h2><ul class="facts">' + "".join(f"<li>{e(m)}</li>" for m in heirat) + "</ul>")
        o.append('<h2>Kinder</h2><ul class="facts">' + "".join(
            f'<li>{self.person_link(c)} – direkter Vorfahr ({e(people[c]["rel"])})</li>' for c in f["children"]) + "</ul>")
        if f["side"]:
            o.append('<div class="grid2">' + "".join(f'<div class="card"><h3>{e(s["name"])}</h3><p class="small">{e(s["text"])}</p></div>'
                                                      for s in f["side"]) + "</div>")
        o.append('<p class="small muted">Weitere Geschwister suchen wir nicht systematisch – hier stehen nur die, auf die wir gestoßen sind.</p>')
        rr = [r for r in f["records"] if r in self.records]
        if rr:
            o.append('<h2>Einträge</h2><div class="recs">' + "".join(self.record(r) for r in rr) + "</div>")
        self.seite(f"/familie/{fid}/", f"Familie: {titel}", "".join(o), art="Familie")

    def linie(self, slug):
        l, people = self.lines[slug], self.people
        mitglieder = [dict(people[s], gen=l["gens"][s]) for s in l["people"]]
        partner = self.line_by_k.get(l["k"] ^ 1)
        root = people[l["root"]]
        o = ['<p class="crumbs"><a href="/linien/">Linien</a></p>',
             f'<h1><span style="display:inline-block;width:.8em;height:.8em;border-radius:50%;background:{e(l["color"])};margin-right:.3em"></span>{e(l["name"])}</h1>',
             f'<p class="lead">{e(l["desc"])}</p>',
             f'<p>Die Linie beginnt bei {self.person_link(l["root"])} ({e(root["rel"])}).'
             + ((" Seine Ehefrau " if root["sex"] == "M" else " Ihr Ehemann ") + self.person_link(root["spouse"])
                + f' ist Ausgangsperson der Nachbarlinie <a href="/linie/{e(partner["slug"])}/">{e(partner["name"])}</a>; '
                f'ihr gemeinsames Kind ist {self.person_link(root["child"])}.' if partner and root.get("spouse") else "") + "</p>",
             '<p class="small muted">Der Stammbaum ist nach den acht Urgroßeltern in acht Linien geteilt – jedes Ehepaar gehört deshalb zu '
             'zwei benachbarten Linien.</p>']
        for g in sorted({m["gen"] for m in mitglieder}):
            o.append(f'<h2>{e(gen_name(g))}</h2><div class="table-box"><table><thead><tr><th>Name</th><th>Leben</th><th>Angaben</th>'
                     '<th>Stand</th></tr></thead><tbody>')
            for p in (m for m in mitglieder if m["gen"] == g):
                o.append(f'<tr><td>{self.person_link(p["slug"], False)}</td><td class="small">{e(p["years"])}</td>'
                         f'<td class="small">{e(" · ".join(p["facts"][:2]))}</td>'
                         f'<td><span class="chip {status_klasse(p["st"])}">{e(p["status"])}</span></td></tr>')
            o.append("</tbody></table></div>")
        for h in (h for h in self.s["hypotheses"] if h["line"] == l["k"]):
            o.append(f'<h2>{e(h["title"])}</h2>' + (f'<p class="prose">{e(h["text"])}</p>' if h["text"] else "")
                     + ('<ul class="facts">' + "".join(f'<li><strong>{e(x["name"])}</strong> – {e(x["text"])}</li>' for x in h["items"]) + "</ul>"
                        if h["items"] else "")
                     + '<div class="recs">' + "".join(self.record(r) for r in h["records"]) + "</div>")
        self.seite(f"/linie/{slug}/", f'Linie {l["name"]}', "".join(o), art="Linie")

    def quelle(self, key):
        r = self.records[key]
        o = [f'<p class="crumbs"><a href="/eintraege/">Einträge</a> · <span class="kind">{e(r["kindName"])}</span></p>',
             f'<h1>{e(r["title"])}</h1><p class="lead">{e(r["summary"])}</p>',
             '<div class="table-box"><table><tbody>'
             f'<tr><th>Datum</th><td>{e(r["date"])}</td></tr><tr><th>Archiv</th><td>{e(r["archive"])}</td></tr>'
             f'<tr><th>Buch</th><td>{e(r["volume"])}</td></tr>'
             + (f'<tr><th>Konfession</th><td>{e(r["confession"])}</td></tr>' if r["confession"] else "")
             + f'<tr><th>Bild</th><td>{e(r["scan"])}'
             + (f' – <a href="{e(sichere_url(r["url"]))}" target="_blank" rel="noopener">bei {e(r["portal"])} öffnen</a>' if sichere_url(r["url"]) else "") + "</td></tr>"
             + (f'<tr><th>Betrifft</th><td>{self.links(r["people"])}</td></tr>' if r["people"] else "")
             + "</tbody></table></div>"]
        if r["img"]:
            ziel = f'/quellen/{e(key)}.jpg' if r["full"] else f'/img/{e(key)}.jpg'
            o.append(f'<p style="margin-top:1rem"><a href="{ziel}" target="_blank" rel="noopener"><span class="hl-wrap" '
                     'style="border:1px solid var(--line);border-radius:8px">'
                     f'<img src="/img/{e(key)}.jpg" alt="Ausschnitt des Eintrags: {e(r["title"])}">{self.hl(r)}</span></a><br>'
                     '<span class="small muted">' + ("Rot markiert ist die Stelle, die wir lesen. " if r["boxes"] else "")
                     + ("Klick öffnet den Ausschnitt in voller Auflösung." if r["full"] else "") + "</span></p>")
        if r["orig"]:
            o.append('<div class="transcript"><div class="tr-grid">'
                     f'<div><h2>Transkription</h2><p class="tr-orig">{e(r["orig"])}</p></div>'
                     f'<div><h2>Übertragung und Erläuterung</h2><p class="tr-cs">{e(r["tr"])}</p></div></div>'
                     '<p class="small muted">Unsichere Lesungen sind mit (?) markiert, unleserliche Stellen mit […]. Die Transkription lässt '
                     'sich am Ausschnitt oben nachprüfen.</p></div>')
        self.seite(f"/quelle/{key}/", r["title"], "".join(o), "wide", art="Eintrag",
                   suchtext=" ".join([r["title"], r["date"], r["summary"], r["volume"], r["archive"], r["orig"], r["tr"]]))

    def seiten_404(self):
        self.seite("/suche/", "Suche",
                   '<h1>Suche</h1><p class="lead">Namen, Orte, Hausnummern, Berufe – gesucht wird in allen Seiten der Website.</p>'
                   '<input class="suche-feld" type="search" placeholder="Name, Ort suchen …" aria-label="Suchbegriff">'
                   '<p class="suche-info small muted"></p><ul class="treffer"></ul>',
                   skripte=["/suchindex.js", "/skripte/suche.js"])
        self.seite("/404.html", "Nicht gefunden",
                   '<h1>Diese Seite gibt es in der Familienchronik nicht</h1><p><a href="/">Zurück zum Start</a> oder <a href="/suche/">suchen</a>.</p>')


def relativ(doc, tiefe):
    """Absolute Links (/person/x/) → relative (../../person/x/index.html), damit die Seiten auch per Doppelklick gehen."""
    pre = "../" * tiefe

    def fix(m):
        url = m.group(3)
        if url.startswith("//"):
            return m.group(0)
        teile = re.split(r"(?=[?#])", url[1:], maxsplit=1)
        pfad, rest = teile[0], (teile[1] if len(teile) > 1 else "")
        if pfad == "" or pfad.endswith("/"):
            pfad += "index.html"
        return f"{m.group(1)}{m.group(2)}{pre}{pfad}{rest}{m.group(2)}"
    return re.sub(r"((?:\s|:)(?:href|src)=)([\"'])(/[^\"']*)\2", fix, doc)


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def leere_ausgabe():
    """website/ leeren – nur, wenn es von diesem Werkzeug stammt (Marke), sonst abbrechen."""
    if os.path.isdir(AUSGABE):
        inhalt = [f for f in os.listdir(AUSGABE) if f != MARKE]
        if inhalt and not os.path.exists(os.path.join(AUSGABE, MARKE)):
            sys.exit(f"FEHLER: {AUSGABE} enthält Dateien, die nicht von hier stammen ({', '.join(inhalt[:5])}) – nichts überschrieben. "
                     "Ordner umbenennen oder leeren und erneut ausführen.")
        for f in inhalt:
            p = os.path.join(AUSGABE, f)
            shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
    os.makedirs(AUSGABE, exist_ok=True)
    open(os.path.join(AUSGABE, MARKE), "w").close()


def baue():
    if not os.path.isdir(VORLAGE) or not os.path.exists(os.path.join(VORLAGE, "stil.css")):
        sys.exit("FEHLER: Ordner web/ mit stil.css fehlt – Projekt mit tools/neues_projekt.py aktualisieren.")
    site, texte, fan = wd.sammle()
    neu = wd.bilder(site, CACHE)
    s = Site(site, texte, fan)
    s.baue()
    leere_ausgabe()
    for name in os.listdir(VORLAGE):   # stil.css, skripte/, leaflet/ und was der Nutzer dazulegt
        q, z = os.path.join(VORLAGE, name), os.path.join(AUSGABE, name)
        shutil.copytree(q, z) if os.path.isdir(q) else shutil.copy2(q, z)
    for sub in ("img", "quellen"):
        q = os.path.join(CACHE, sub)
        if os.path.isdir(q):
            shutil.copytree(q, os.path.join(AUSGABE, sub))
    for pfad, doc in s.seiten.items():
        ziel = pfad.lstrip("/") + ("index.html" if pfad.endswith("/") else "")
        schreibe(os.path.join(AUSGABE, *ziel.split("/")), doc)
    schreibe(os.path.join(AUSGABE, "suchindex.js"),
             "window.SUCHINDEX = " + json.dumps(s.index, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with open(os.path.join(AUSGABE, "LIESMICH.txt"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("Familienchronik – zum Weitergeben\n\n"
                "Öffnen: Doppelklick auf index.html (Firefox, Chrome, Edge, Safari). Alles funktioniert ohne Internet,\n"
                "auch die Suche. Nur der Kartenhintergrund (OpenStreetMap) braucht Internet und einen kleinen lokalen Server,\n"
                "z. B. mit Python im Ordner:  python -m http.server 8000   und dann http://localhost:8000 öffnen.\n"
                "Weitergeben: den ganzen Ordner kopieren (USB-Stick) oder als ZIP verschicken.\n"
                "Enthält Familiendaten – nur an Familie weitergeben.\n")
    wd.write(os.path.join(ROOT, "arbeit", "website_daten.json"), json.dumps(site, ensure_ascii=False, indent=1))
    print(f"{len(site['people'])} Personen, {len(site['families'])} Familien, {len(site['records'])} Einträge, {len(site['lines'])} Linien, "
          f"{len(site['places'])} Orte; {neu} Bilder neu aufbereitet")
    for f, link in wd.tote_links(site, texte):
        print(f"ACHTUNG: toter Link {link}/ in {f} – bitte korrigieren (Seitenadressen stehen in arbeit/website_daten.json)")
    print(f"Website: {AUSGABE} ({len(s.seiten)} Seiten) – Doppelklick auf index.html")
    return s


def belegt_von(port):
    """Titel der Website, die schon auf dem Port läuft (z. B. die Vorschau des Beispiels) – als Text für die Meldung."""
    import urllib.request
    try:
        ohne_proxy = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with ohne_proxy.open(f"http://127.0.0.1:{port}/", timeout=2) as r:
            m = re.search(rb"<title>(.*?)</title>", r.read(200000), re.S | re.I)
    except Exception:   # kein Webserver, keine Antwort – dann ohne Titel melden
        return ""
    if not m:
        return ""
    titel = html.unescape(m.group(1).decode("utf-8", "replace")).strip()
    return f" Dort läuft schon eine Website: „{titel}“ (vielleicht die Vorschau eines anderen Projekts, z. B. des Beispiels)."


def vorschau(port):
    import functools, http.server, socket

    class Leise(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def host_erlaubt(self):
            """Nur Anfragen an localhost/127.0.0.1 beantworten. Sonst könnte eine fremde Webseite, die man während der
            Vorschau besucht, über DNS-Rebinding (ihr Name zeigt plötzlich auf 127.0.0.1) die Familiendaten lesen."""
            host = (self.headers.get("Host") or "").strip().lower()
            name = host.rsplit(":", 1)[0] if not host.endswith("]") else host
            if name in ("localhost", "127.0.0.1", "[::1]"):
                return True
            self.send_response(403)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write("Nur über http://localhost erreichbar.\n".encode("utf-8"))
            return False

        def do_GET(self):
            if self.host_erlaubt():
                super().do_GET()

        def do_HEAD(self):
            if self.host_erlaubt():
                super().do_HEAD()

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")   # keinen Referrer-Schutz: OSM-Kacheln brauchen den Referer
            super().end_headers()

        def send_error(self, code, message=None, explain=None):
            if code == 404 and os.path.exists(os.path.join(AUSGABE, "404.html")):
                self.send_response(404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                with open(os.path.join(AUSGABE, "404.html"), "rb") as f:
                    self.wfile.write(f.read())
                return
            super().send_error(code, message, explain)

    class Server(http.server.ThreadingHTTPServer):
        # Linux/macOS: SO_REUSEADDR, damit ein Neustart gleich nach dem Beenden geht (TIME_WAIT). Unter Windows
        # bedeutet SO_REUSEADDR dagegen, dass ein zweiter Server denselben Port belegen darf – zwei Vorschauen liefen
        # dann unbemerkt nebeneinander. Dort deshalb exklusiv belegen; ein belegter Port führt zur Meldung unten.
        allow_reuse_address = os.name != "nt"

        def server_bind(self):
            if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            super().server_bind()

    handler = functools.partial(Leise, directory=AUSGABE)
    try:
        server = Server(("127.0.0.1", port), handler)
    except OSError as e:
        sys.exit(f"FEHLER: Port {port} ist belegt ({e}).{belegt_von(port)} Diese Vorschau zuerst beenden "
                 f"(oder: --port 8000) – sonst zeigt http://localhost:{port}/ weiter die andere Website.")
    print(f"Vorschau: http://localhost:{port}/  (beenden mit Strg+C; nach Datenänderungen website.py erneut ausführen, "
          "die Vorschau zeigt dann den neuen Stand)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    a = sys.argv[1:]
    if a[:1] in (["-h"], ["--help"]):
        sys.exit(__doc__.strip())
    port = PORT
    if "--port" in a:
        try:
            port = int(a[a.index("--port") + 1])
        except (IndexError, ValueError):
            sys.exit("--port braucht eine Zahl, z. B. --port 8000")
    baue()
    if "--vorschau" in a:
        vorschau(port)


if __name__ == "__main__":
    main()
