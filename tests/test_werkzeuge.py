"""Tests der Werkzeuge des Skills ahnenforschung.

Aufruf aus dem Repository-Ordner:  python3 -m unittest discover -s tests -v
(Windows: python -X utf8 -m unittest discover -s tests -v)
Jeder Test arbeitet in einem frisch angelegten Beispielprojekt in einem temporären Ordner; nichts geht ins Netz.
"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest, warnings, zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "skills", "ahnenforschung")
TOOLS = os.path.join(SKILL, "tools")
PY = [sys.executable, "-I", "-X", "utf8"]
warnings.simplefilter("ignore", ResourceWarning)   # kurze open().read() in Tests
MAGICK = shutil.which("magick") or (os.name != "nt" and shutil.which("convert"))
try:
    import PIL  # noqa: F401
    PILLOW = True
except ImportError:
    PILLOW = False


def run(*args, cwd=None, env=None, check=True):
    r = subprocess.run(PY + list(args), cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=env)
    if check and r.returncode != 0:
        raise AssertionError(f"{args} → {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


def personen(p):
    return json.load(open(os.path.join(p, "daten", "personen.json"), encoding="utf-8"))


def personen_schreiben(p, roh):
    with open(os.path.join(p, "daten", "personen.json"), "w", encoding="utf-8") as f:
        json.dump(roh, f, ensure_ascii=False, indent=1)


class Projekt(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ahnen_test_")
        self.p = os.path.join(self.tmp, "projekt")
        run(os.path.join(TOOLS, "neues_projekt.py"), self.p, "--beispiel")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def tool(self, name, *args, check=True, env=None):
        return run(os.path.join(self.p, "tools", name), *args, cwd=self.p, check=check, env=env)


class TestNeuesProjekt(Projekt):
    def test_struktur_und_sperren(self):
        for d in ("daten", "ausschnitte", "quellen", "dokumente", "arbeit", "web", "tools", ".skill_vorlage"):
            self.assertTrue(os.path.isdir(os.path.join(self.p, d)), d)
        deny = json.load(open(os.path.join(self.p, ".claude", "settings.json"), encoding="utf-8"))["permissions"]["deny"]
        self.assertIn("WebFetch(domain:archion.de)", deny)
        self.assertIn("Bash(curl:*)", deny)
        self.assertIn("Bash(Invoke-WebRequest:*)", deny)
        self.assertIn("WebFetch(domain:www.ancestry.co.uk)", deny)
        self.assertFalse(os.path.exists(os.path.join(self.p, "tools", "neues_projekt.py")))

    def test_aktualisierung_behaelt_eigene_aenderung(self):
        f = os.path.join(self.p, "web", "stil.css")
        with open(f, "a", encoding="utf-8") as fh:
            fh.write("\n/* eigene Änderung */\n")
        r = run(os.path.join(TOOLS, "neues_projekt.py"), self.p)
        self.assertIn("Projekt bereit", r.stdout)
        self.assertIn("eigene Änderung", open(f, encoding="utf-8").read())
        # Daten bleiben unverändert
        self.assertEqual(personen(self.p)["personen"]["8"]["n"], "Friedrich Rieger")
        launch = json.load(open(os.path.join(self.p, ".claude", "launch.json"), encoding="utf-8"))
        self.assertEqual(launch["configurations"][0]["runtimeExecutable"], sys.executable)


class TestKontrolle(Projekt):
    def test_beispiel_ist_sauber(self):
        r = self.tool("kontrolle.py")
        self.assertIn("Alles in Ordnung", r.stdout)

    def test_fehler_wird_gemeldet(self):
        roh = personen(self.p)
        roh["personen"]["8"]["r"][0] = "gibt_es_nicht"
        personen_schreiben(self.p, roh)
        r = self.tool("kontrolle.py", check=False)
        self.assertEqual(r.returncode, 1)
        self.assertIn("gibt_es_nicht", r.stdout)

    def test_sensibles_wird_gemeldet(self):
        f = os.path.join(self.p, "daten", "wissenswertes.md")
        with open(f, "a", encoding="utf-8") as fh:
            fh.write("\n## Test\nEr wurde 1960 geschieden.\n")
        r = self.tool("kontrolle.py")
        self.assertIn("SENSIBEL", r.stdout)

    def test_heirat_ohne_komma(self):
        f = os.path.join(self.p, "daten", "personen.json")
        t = open(f, encoding="utf-8").read().replace('"⚭ 1893 Plochingen, Rosine Mack"', '"⚭ 1893 Plochingen Rosine Mack"')
        open(f, "w", encoding="utf-8").write(t)
        r = self.tool("kontrolle.py")
        self.assertIn("ohne Komma", r.stdout)

    def test_kaputtes_json_wird_verstaendlich_gemeldet(self):
        f = os.path.join(self.p, "daten", "personen.json")
        t = open(f, encoding="utf-8").read().replace('"n": "Karl Rieger",', '"n": "Karl Rieger"', 1)
        open(f, "w", encoding="utf-8").write(t)
        r = self.tool("kontrolle.py", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Zeile", r.stderr)
        self.assertIn("Komma", r.stderr)


class TestEigenesProjektUndBeispiel(Projekt):
    """Eigenes Projekt und Beispiel dürfen sich nicht in die Quere kommen (Port, CLAUDE.md, Kontrolle)."""
    def setUp(self):
        super().setUp()   # self.p = Beispiel
        self.eigen = os.path.join(self.tmp, "eigen")
        run(os.path.join(TOOLS, "neues_projekt.py"), self.eigen)

    def launch(self, p):
        return json.load(open(os.path.join(p, ".claude", "launch.json"), encoding="utf-8"))["configurations"][0]

    def test_ports_und_claude_md(self):
        self.assertEqual(self.launch(self.eigen)["port"], 4321)
        self.assertNotIn("--port", self.launch(self.eigen)["runtimeArgs"])
        b = self.launch(self.p)
        self.assertEqual(b["port"], 4322)
        self.assertEqual(b["runtimeArgs"][-2:], ["--port", "4322"])
        self.assertIn("nur zum Anschauen", open(os.path.join(self.p, "CLAUDE.md"), encoding="utf-8").read())
        eigen = open(os.path.join(self.eigen, "CLAUDE.md"), encoding="utf-8").read()
        self.assertIn("Dort weitermachen, wo aufgehört wurde", eigen)
        self.assertNotIn("Beispiel", eigen)
        self.assertIn("Beispiel", json.load(open(os.path.join(self.p, "daten", "web.json"), encoding="utf-8"))
                      ["startseite"]["absaetze"][0])

    def test_frisches_projekt_ohne_fehler(self):
        r = run(os.path.join(self.eigen, "tools", "kontrolle.py"), cwd=self.eigen)
        self.assertIn("Noch keine Personen", r.stdout)
        self.assertNotIn("FEHLER", r.stdout)

    def test_belegter_port_nennt_die_andere_website(self):
        import socket, time, urllib.request
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        proc = subprocess.Popen(PY + [os.path.join(self.p, "tools", "website.py"), "--vorschau", "--port", str(port)],
                                cwd=self.p, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5)
                    break
                except OSError:
                    time.sleep(0.25)
            # zweite Vorschau, gleicher Port – mit Zeitlimit: startet sie doch (Windows: SO_REUSEADDR), soll der Test
            # scheitern statt ewig zu warten
            try:
                r = subprocess.run(PY + [os.path.join(self.p, "tools", "website.py"), "--vorschau", "--port", str(port)],
                                   cwd=self.p, capture_output=True, text=True, encoding="utf-8", timeout=60)
            except subprocess.TimeoutExpired:
                self.fail("zweite Vorschau auf belegtem Port ist gestartet statt abzubrechen")
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("ist belegt", r.stderr)
            self.assertIn("Rieger", r.stderr)   # Titel der Beispiel-Website
        finally:
            proc.terminate()
            proc.wait(10)


class TestEintragen(Projekt):
    def test_neuer_eintrag_und_beleg(self):
        e = os.path.join(self.p, "arbeit", "e.json")
        with open(e, "w", encoding="utf-8") as fh:
            json.dump({"buch": "ev_esslingen_ehen_alt", "bild": 5, "art": "T", "datum": "1944",
                       "titel": "Tod von Friedrich Rieger", "zusammenfassung": "Friedrich Rieger, Schmied, gestorben 1944."}, fh)
        r = self.tool("eintragen.py", "eintraege", "esslingen_tod_friedrich_rieger_1944", e)
        self.assertIn("hinzugefügt", r.stdout)
        r = self.tool("eintragen.py", "beleg", "8", "esslingen_tod_friedrich_rieger_1944")
        self.assertIn("hinzugefügt", r.stdout)
        self.assertIn("esslingen_tod_friedrich_rieger_1944", personen(self.p)["personen"]["8"]["r"])
        r = self.tool("eintragen.py", "beleg", "Gottlob", "esslingen_tod_friedrich_rieger_1944")
        self.assertIn("Seitenverwandter", r.stdout)
        daten = open(os.path.join(self.p, "daten", "eintraege.json"), encoding="utf-8").read()
        self.assertIn("Tod von Friedrich Rieger", daten)
        self.assertNotIn("\r\n", daten)

    def test_ersatz_ohne_felder_wird_abgelehnt(self):
        e = os.path.join(self.p, "arbeit", "e.json")
        with open(e, "w", encoding="utf-8") as fh:
            json.dump({"archiv": "x"}, fh)
        r = self.tool("eintragen.py", "buecher", "ev_esslingen_ehen_alt", e, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--zusammenfuehren", r.stderr)
        self.tool("eintragen.py", "buecher", "ev_esslingen_ehen_alt", e, "--zusammenfuehren")

    def test_person_anlegen_und_aendern(self):
        e = os.path.join(self.p, "arbeit", "p.json")
        with open(e, "w", encoding="utf-8") as fh:
            json.dump({"n": "Christian Wörner", "y": "um 1800", "st": "prob", "f": ["* um 1800 Esslingen"]}, fh)
        r = self.tool("eintragen.py", "person", "66", e)
        self.assertIn("hinzugefügt", r.stdout)
        with open(e, "w", encoding="utf-8") as fh:
            json.dump({"note": "aus dem Traueintrag der Tochter"}, fh)
        r = self.tool("eintragen.py", "person", "66", e, check=False)
        self.assertNotEqual(r.returncode, 0)   # Felder würden verloren gehen
        self.tool("eintragen.py", "person", "66", e, "--zusammenfuehren")
        p66 = personen(self.p)["personen"]["66"]
        self.assertEqual((p66["n"], p66["note"]), ("Christian Wörner", "aus dem Traueintrag der Tochter"))
        self.assertIn("Alles in Ordnung", self.tool("kontrolle.py").stdout)

    def test_unbekannter_beleg(self):
        r = self.tool("eintragen.py", "beleg", "8", "gibt_es_nicht", check=False)
        self.assertNotEqual(r.returncode, 0)


class TestGedcom(Projekt):
    def test_export_und_reimport(self):
        self.tool("ged_export.py")
        z = os.path.join(self.p, "arbeit", "stammbaum.zip")
        with zipfile.ZipFile(z) as zf:
            ged = zf.read("stammbaum.ged").decode("utf-8")
            self.assertTrue(any(n.startswith("medien/") for n in zf.namelist()))
        self.assertIn("1 NAME Friedrich /Rieger/", ged)
        self.assertIn("2 DATE 14 FEB 1890", ged)
        self.assertIn("1 RELI römisch-katholisch", ged)
        self.assertIn("Lebende /Person/", ged)
        self.assertNotIn("Lena", ged)          # Lebende ohne Namen
        self.assertNotIn("Erika", ged)         # vor < 30 Jahren verstorben
        g = os.path.join(self.tmp, "x.ged")
        open(g, "w", encoding="utf-8").write(ged)
        sys.path.insert(0, TOOLS)
        try:
            import ged_import
        finally:
            sys.path.pop(0)
        recs = ged_import.read(g)
        self.assertEqual(sum(r["_type"] == "INDI" for r in recs.values()), 31)
        tree = ged_import.ancestors(recs, recs["@I1@"])
        self.assertEqual(ged_import.name(tree[8]), "Friedrich Rieger")
        self.assertEqual(ged_import.name(tree[128]), "Johann Friedrich Rieger")

    def test_vorhandene_ausgabe_wird_nicht_ueberschrieben(self):
        self.tool("ged_export.py", "--ohne-bilder")
        r = self.tool("ged_export.py", "--ohne-bilder", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.tool("ged_export.py", "--ohne-bilder", "--ueberschreiben")

    def test_mit_lebenden(self):
        self.tool("ged_export.py", "--ohne-bilder", "--mit-lebenden")
        ged = open(os.path.join(self.p, "arbeit", "stammbaum.ged"), encoding="utf-8").read()
        self.assertIn("Lena", ged)


class TestDatumUndImport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, TOOLS)
        import ged_export, ged_import  # noqa: E401
        cls.ex, cls.im = ged_export, ged_import
        sys.path.pop(0)

    def test_ged_date(self):
        f = self.ex.ged_date
        self.assertEqual(f("14.2.1890"), ("14 FEB 1890", True))
        self.assertEqual(f("14. 2. 1890"), ("14 FEB 1890", True))
        self.assertEqual(f("um 1850"), ("ABT 1850", True))
        self.assertEqual(f("vor 1785"), ("BEF 1785", True))
        self.assertEqual(f("nach 3/1867"), ("AFT MAR 1867", True))
        self.assertEqual(f("zwischen 1850 und 1855"), ("BET 1850 AND 1855", True))
        self.assertEqual(f("14. Februar 1890"), ("14 FEB 1890", True))
        self.assertEqual(f("31.2.1890")[1], False)

    def test_de_date(self):
        self.assertEqual(self.im.de_date("14 FEB 1890"), "14.2.1890")
        self.assertEqual(self.im.de_date("ABT 1850"), "um 1850")
        self.assertEqual(self.im.de_date("BET 1850 AND 1855"), "zwischen 1850 und 1855")

    def test_same_name(self):
        self.assertTrue(self.im.same_name("Johann Schmid", "Johannes Georg Schmidt"))
        self.assertFalse(self.im.same_name("Maria Bauer", "Martha Bauer"))


class TestFolio(unittest.TestCase):
    def test_schaetzung(self):
        r = run(os.path.join(TOOLS, "folio.py"), "14=5r", "31=13v", "9v")
        self.assertIn("Folio 9v → Bild ≈ 23", r.stdout)

    def test_fehler(self):
        r = run(os.path.join(TOOLS, "folio.py"), "x=y", "3", check=False)
        self.assertNotEqual(r.returncode, 0)


class TestBremse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bremse_")
        self.env = dict(os.environ, BREMSE_ZUSTAND=self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_archion_gesperrt(self):
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(TOOLS, "bremse.py"), "hole",
                            "https://www.archion.de/de/viewer/", os.path.join(self.tmp, "x.html")],
                           capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertEqual(r.returncode, 3)
        self.assertIn("AGB", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "x.html")))

    def test_portallisten_gleich(self):
        """Sperrliste der Bremse und WebFetch-Sperren neuer Projekte müssen dieselben Portale nennen."""
        sys.path.insert(0, TOOLS)
        try:
            import bremse, neues_projekt
        finally:
            sys.path.pop(0)
        self.assertEqual(set(bremse.GESPERRT), set(neues_projekt.PORTALE))
        self.assertTrue(bremse.gesperrt("www.ancestry.co.uk"))

    def test_stopp_und_freigabe(self):
        b = [sys.executable, "-X", "utf8", os.path.join(TOOLS, "bremse.py")]
        kw = dict(capture_output=True, text=True, encoding="utf-8", env=self.env)
        self.assertIn("gestoppt", subprocess.run(b + ["stopp", "data.matricula-online.eu", "Test"], **kw).stdout)
        self.assertIn("GESTOPPT", subprocess.run(b + ["stand"], **kw).stdout)
        r = subprocess.run(b + ["hole", "https://data.matricula-online.eu/x.jpg", os.path.join(self.tmp, "y")], **kw)
        self.assertEqual(r.returncode, 3)
        subprocess.run(b + ["freigeben"], **kw)
        self.assertIn("Keine Website gestoppt", subprocess.run(b + ["stand"], **kw).stdout)


def seite_erzeugen(pfad):
    """Testseite 1000x600 mit grauem Text-Block (für beide Backends gleich)."""
    if PILLOW:
        from PIL import Image, ImageDraw
        img = Image.new("RGB", (1000, 600), "white")
        ImageDraw.Draw(img).rectangle([150, 100, 550, 280], fill="#777777")
        img.save(pfad, quality=90)
    else:
        subprocess.run([MAGICK, "-size", "1000x600", "xc:white", "-fill", "#777777",
                        "-draw", "rectangle 150,100,550,280", pfad], check=True)


class _Bilder:
    """Bildwerkzeuge; BACKEND wird in den Unterklassen gesetzt (AHNENFORSCHUNG_BILD)."""
    BACKEND = None

    def env(self):
        return dict(os.environ, AHNENFORSCHUNG_BILD=self.BACKEND)

    def bt(self, name, *args, check=True):
        return self.tool(name, *args, check=check, env=self.env())

    def test_ausschnitt_und_rahmen(self):
        seite = os.path.join(self.p, "arbeit", "seite.jpg")
        seite_erzeugen(seite)
        self.bt("ausschnitt.py", seite, "test_eintrag", "0.1,0.1,0.6,0.5")
        self.assertTrue(os.path.exists(os.path.join(self.p, "ausschnitte", "test_eintrag.jpg")))
        self.assertTrue(os.path.exists(os.path.join(self.p, "quellen", "test_eintrag.jpg")))
        self.bt("rahmen.py", "test_eintrag", "0.1,0.1,0.9,0.9")
        self.assertTrue(os.path.exists(os.path.join(self.p, "arbeit", "rahmen_test_eintrag.jpg")))
        m = json.load(open(os.path.join(self.p, "daten", "markierungen.json"), encoding="utf-8"))
        self.assertEqual(m["test_eintrag"]["rahmen"], [[0.1, 0.1, 0.9, 0.9]])
        r = self.bt("ausschnitt.py", seite, "x", "10,10,500,300", check=False)
        self.assertNotEqual(r.returncode, 0)   # Pixel statt Anteile
        self.bt("ausschnitt.py", seite, "kontrast", "0,0,1,1", "--kontrast")
        if PILLOW:
            from PIL import Image
            q = Image.open(os.path.join(self.p, "quellen", "test_eintrag.jpg"))
            self.assertEqual(q.size, (500, 240))

    def test_gegenlesen_und_buchkarte(self):
        seiten = []
        for n in (12, 13):
            s = os.path.join(self.p, "arbeit", f"bild_{n}.jpg")
            seite_erzeugen(s)
            seiten.append(s)
        r = self.bt("gegenlesen.py", seiten[0], "0.1,0.1,0.9,0.9", os.path.join(self.p, "arbeit", "pruefen", "x"))
        self.assertTrue(os.path.exists(os.path.join(self.p, "arbeit", "pruefen", "x_1.jpg")), r.stdout + r.stderr)
        r = self.bt("buchkarte.py", *seiten)
        self.assertIn("Bilder 12, 13", r.stdout)
        r = self.bt("buchkarte.py", *seiten, "--nebeneinander", "--ausschnitt", "0,0,0.5,0.5")
        self.assertIn("Bilder 12, 13", r.stdout)
        r = self.bt("buchkarte.py", seiten[0], "--spalten", "3")
        self.assertIn("Spalte 3/3", r.stdout)


@unittest.skipUnless(PILLOW, "Pillow fehlt")
class TestBilderPillow(_Bilder, Projekt):
    BACKEND = "pillow"


@unittest.skipUnless(MAGICK, "ImageMagick fehlt")
class TestBilderImageMagick(_Bilder, Projekt):
    BACKEND = "magick"


class TestWeb(Projekt):
    def test_website_und_ideen(self):
        r = self.tool("website.py")
        self.assertIn("31 Personen", r.stdout)
        self.assertNotIn("toter Link", r.stdout)
        site = json.load(open(os.path.join(self.p, "arbeit", "website_daten.json"), encoding="utf-8"))
        self.assertEqual(site["people"]["friedrich-rieger-1890"]["rel"], "Urgroßvater")
        self.assertEqual(site["people"]["lena-rieger-1985"]["confession"], "")   # Lebende ohne Konfession
        self.assertEqual(site["people"]["anton-hofmann-1899"]["confession"], "römisch-katholisch")
        w = os.path.join(self.p, "website")
        seiten = [os.path.join(d, f) for d, _, fs in os.walk(w) for f in fs if f.endswith(".html")]
        self.assertEqual(len(seiten), 81)
        # Doppelklick (file://): jeder Link relativ und vorhanden, keine Modul-Skripte
        fehlend = []
        for s in seiten:
            t = open(s, encoding="utf-8").read()
            self.assertNotIn('type="module"', t)
            for u in re.findall(r'(?:\s|:)(?:href|src)=["\']([^"\']*)["\']', t):
                if re.match(r"^(https?:|mailto:|data:|#|$)", u):
                    continue
                self.assertFalse(u.startswith("/"), f"absoluter Link {u} in {s}")
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(s), re.split(r"[?#]", u)[0]))):
                    fehlend.append((s, u))
        self.assertEqual(fehlend, [])
        person = open(os.path.join(w, "person", "friedrich-rieger-1890", "index.html"), encoding="utf-8").read()
        self.assertIn("Schmied", person)
        self.assertIn('href="../../quelle/beispiel_taufe_friedrich_rieger_1890/index.html"', person)
        index = open(os.path.join(w, "suchindex.js"), encoding="utf-8").read()
        self.assertIn("Kienzle", index)
        self.assertTrue(os.path.exists(os.path.join(w, "leaflet", "leaflet.js")))
        self.assertTrue(os.path.exists(os.path.join(w, "img", "beispiel_taufe_friedrich_rieger_1890.jpg")))
        # zweiter Lauf ersetzt die eigene Ausgabe; fremder Ordner wird nicht überschrieben
        self.tool("website.py")
        os.remove(os.path.join(w, ".familienchronik"))
        r = self.tool("website.py", check=False)
        self.assertNotEqual(r.returncode, 0)
        r = self.tool("ideen.py")
        self.assertIn("Eine Familie im selben Haus", r.stdout)
        self.assertIn("Mischehe", r.stdout)


class TestMarkdown(unittest.TestCase):
    def test_elemente(self):
        sys.path.insert(0, TOOLS)
        try:
            import website
        finally:
            sys.path.pop(0)
        h = website.markdown("## Titel\nText mit **fett**, *kursiv* und [Link](/person/x/).\n\n- eins\n- zwei\n\n"
                             "| a | b |\n|---|---|\n| 1 | 2 |\n\n<script>x</script>")
        for teil in ("<h2>Titel</h2>", "<strong>fett</strong>", "<em>kursiv</em>", '<a href="/person/x/">Link</a>',
                     "<ul><li>eins</li><li>zwei</li></ul>", "<th>a</th>", "<td>2</td>", "&lt;script&gt;"):
            self.assertIn(teil, h)
        self.assertEqual(website.frontmatter("---\ntitle: T\nlead: 'L'\n---\nRest")[0], {"title": "T", "lead": "L"})
        self.assertEqual(website.relativ('<a href="/person/x/">', 2), '<a href="../../person/x/index.html">')

    def test_keine_gefaehrlichen_links(self):
        sys.path.insert(0, TOOLS)
        try:
            import website
        finally:
            sys.path.pop(0)
        for boese in ("javascript:alert(1)", " JaVa\tScript:x", "jav&#x61;script:x", "data:text/html,x", "vbscript:x",
                      "file:///etc/passwd", "//fremd.example/x", ""):
            self.assertEqual(website.sichere_url(boese), "", boese)
        for gut in ("https://www.archion.de/x", "http://a.de", "mailto:a@b.de", "/person/x/", "#oben", "bild.jpg"):
            self.assertEqual(website.sichere_url(gut), gut)
        h = website.markdown("[Klick](javascript:x) und ![Bild](data:image/png,x) und [gut](/person/x/)")
        self.assertNotIn("javascript:", h)
        self.assertNotIn("data:", h)
        self.assertIn('<a href="/person/x/">gut</a>', h)


class TestWebsiteSicherheit(Projekt):
    def test_link_aus_eintrag_und_vorschau_nur_localhost(self):
        e = os.path.join(self.p, "daten", "eintraege.json")
        daten = json.load(open(e, encoding="utf-8"))
        daten[0]["link"] = "javascript:alert(1)"
        json.dump(daten, open(e, "w", encoding="utf-8"), ensure_ascii=False)
        self.tool("website.py")
        for d, _, fs in os.walk(os.path.join(self.p, "website")):
            for f in fs:
                if f.endswith(".html"):
                    self.assertNotIn("javascript:", open(os.path.join(d, f), encoding="utf-8").read(), f)
        import socket, time, urllib.request, urllib.error
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        proc = subprocess.Popen(PY + [os.path.join(self.p, "tools", "website.py"), "--vorschau", "--port", str(port)],
                                cwd=self.p, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            def hole(host):
                req = urllib.request.Request(f"http://127.0.0.1:{port}/index.html", headers={"Host": host})
                try:
                    return urllib.request.urlopen(req, timeout=5).status
                except urllib.error.HTTPError as ex:
                    return ex.code
            for _ in range(60):
                try:
                    if hole(f"localhost:{port}") == 200:
                        break
                except OSError:
                    time.sleep(0.25)
            self.assertEqual(hole(f"localhost:{port}"), 200)
            self.assertEqual(hole(f"127.0.0.1:{port}"), 200)
            self.assertEqual(hole(f"angreifer.example:{port}"), 403)   # DNS-Rebinding
            self.assertEqual(hole("localhost.angreifer.example"), 403)
        finally:
            proc.terminate()
            proc.wait(10)


@unittest.skipIf(os.name == "nt" or not shutil.which("git") or not os.path.isdir(os.path.join(REPO, ".git")),
                 "nur in einem git-Checkout unter Linux/macOS")
class TestPaket(unittest.TestCase):
    def test_pruefsummen_der_einrichtungsprogramme(self):
        """Ändert sich der Skill, müssen Version und Prüfsummen neu eingetragen werden (installieren/paket.py --eintragen)."""
        r = subprocess.run([sys.executable, "-I", os.path.join(REPO, "installieren", "paket.py"), "--pruefen"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_paket_ist_reproduzierbar(self):
        d = tempfile.mkdtemp(prefix="ahnen_paket_")
        try:
            for z in ("a", "b"):
                subprocess.run([sys.executable, "-I", os.path.join(REPO, "installieren", "paket.py"), "--ziel",
                                os.path.join(d, z)], check=True, capture_output=True)
            a, b = (open(os.path.join(d, z, "SHA256SUMS"), encoding="utf-8").read() for z in ("a", "b"))
            self.assertEqual(a, b)
            with zipfile.ZipFile(next(os.path.join(d, "a", f) for f in os.listdir(os.path.join(d, "a")) if f.endswith(".zip"))) as zf:
                self.assertIn("ahnenforschung/SKILL.md", zf.namelist())
                self.assertFalse(any("__pycache__" in n for n in zf.namelist()))
        finally:
            shutil.rmtree(d, ignore_errors=True)

if __name__ == "__main__":
    unittest.main()
