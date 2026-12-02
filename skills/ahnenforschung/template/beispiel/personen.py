# BEISPIELDATEN – erfundene Familie Rieger/Hofmann (alle Namen, Daten und Einträge sind ausgedacht). Zum Ausprobieren
# der Website; konfessionell gemischt: Vaterseite evangelisch (Württemberg), Mutterseite katholisch (Oberschwaben),
# dazu eine evangelische Flüchtlingsfamilie aus Schlesien. Format siehe template/daten/personen.py.
P = {
 1: dict(n="Lena Rieger", y="* 1985", st="fam", f=["* 1985 Esslingen am Neckar"], kon="ev", sex="F", note="Lebend – nur Grunddaten."),
 2: dict(n="Thomas Rieger", y="* 1956", st="fam", f=["* 1956 Esslingen am Neckar"], kon="ev", note="Lebend – nur Grunddaten."),
 3: dict(n="Monika Hofmann", y="* 1959", st="fam", f=["* 1959 Biberach an der Riß", "verh. Rieger"], kon="rk", note="Lebend – nur Grunddaten."),
 4: dict(n="Karl Rieger", y="1924–1998", st="fam", f=["* 3.5.1924 Esslingen Hausnr. 12", "Werkzeugmacher, lernte noch in der Schmiede seines Vaters", "⚭ 1950 Esslingen, Hildegard Bauer", "† 1998 Esslingen"], kon="ev"),
 5: dict(n="Hildegard Bauer", y="1927–2012", st="fam", f=["* 1927 Plochingen", "Schneiderin", "⚭ 1950 Esslingen, Karl Rieger", "† 2012 Esslingen"], kon="ev"),
 6: dict(n="Josef Hofmann", y="1925–2001", st="fam", f=["* 1925 Ochsenhausen Hausnr. 31", "Landwirt", "⚭ 1952 Ochsenhausen, Erika Wagner", "† 2001 Biberach"], kon="rk"),
 7: dict(n="Erika Wagner", y="1929–2016", st="fam", f=["* 1929 Hirschberg", "1946 mit der Mutter aus Schlesien nach Oberschwaben gekommen", "⚭ 1952 Ochsenhausen, Josef Hofmann", "† 2016 Biberach"], kon="ev",
         note="Evangelisch, heiratete einen Katholiken – die Kinder wurden katholisch getauft (Erzählung der Tochter)."),
 8: dict(n="Friedrich Rieger", y="1890–1944", st="doc", f=["* 14.2.1890 Esslingen Hausnr. 12", "Schmied", "⚭ 20.6.1919 Esslingen, Luise Kienzle", "† 1944 Esslingen"], kon="ev",
         r=["beispiel_taufe_friedrich_rieger_1890", "beispiel_trauung_friedrich_rieger_luise_kienzle_1919"]),
 9: dict(n="Luise Kienzle", y="1895–1972", st="doc", f=["* 1895 Plochingen Hausnr. 7", "⚭ 20.6.1919 Esslingen, Friedrich Rieger", "† 1972 Esslingen"], kon="ev",
         r=["beispiel_trauung_friedrich_rieger_luise_kienzle_1919"]),
 10: dict(n="Gottlieb Bauer", y="1893–1961", st="doc", f=["* 1893 Plochingen", "Weingärtner", "⚭ 8.11.1924 Plochingen, Pauline Haug", "† 1961 Plochingen"], kon="ev",
          r=["plochingen_trauung_gottlieb_bauer_pauline_haug_1924", "plochingen_tod_gottlieb_bauer_1961"]),
 11: dict(n="Pauline Haug", y="1898–1980", st="doc", f=["* 1898 Deizisau", "⚭ 8.11.1924 Plochingen, Gottlieb Bauer", "† 1980 Plochingen"], kon="ev",
          r=["plochingen_trauung_gottlieb_bauer_pauline_haug_1924"]),
 12: dict(n="Anton Hofmann", y="1899–1968", st="doc", f=["* 2.6.1899 Ochsenhausen Hausnr. 31", "Bauer", "⚭ 1924 Ochsenhausen, Kreszentia Maier", "† 1968 Ochsenhausen"], kon="rk",
          r=["ochsenhausen_taufe_anton_hofmann_1899", "ochsenhausen_trauung_anton_hofmann_kreszentia_maier_1924"]),
 13: dict(n="Kreszentia Maier", y="1902–1985", st="doc", f=["* 11.1.1902 Reinstetten", "⚭ 1924 Ochsenhausen, Anton Hofmann", "† 1985 Ochsenhausen"], kon="rk",
          r=["reinstetten_taufe_kreszentia_maier_1902", "ochsenhausen_trauung_anton_hofmann_kreszentia_maier_1924"]),
 14: dict(n="Wilhelm Wagner", y="1898–1945", st="fam", f=["* 1898 Hirschberg", "Buchbinder", "⚭ 1926 Hirschberg, Martha Kühn", "† 1945 (seit April 1945 vermisst)"], kon="ev",
          note="Kirchenbücher von Hirschberg (Schlesien) noch nicht gesucht – Bestände teils im Evangelischen Zentralarchiv Berlin."),
 15: dict(n="Martha Kühn", y="1902–1990", st="fam", f=["* 1902 Hirschberg", "⚭ 1926 Hirschberg, Wilhelm Wagner", "† 1990 Biberach"], kon="ev"),
 16: dict(n="Johann Georg Rieger", y="1858–1921", st="doc", f=["* 1858 Esslingen Hausnr. 12", "Schmiedmeister", "⚭ 1884 Esslingen, Christiane Schäfer", "† 1921 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_georg_rieger_christiane_schaefer_1884"]),
 17: dict(n="Christiane Schäfer", y="1861–1930", st="doc", f=["* 1861 Esslingen", "⚭ 1884 Esslingen, Johann Georg Rieger", "† 1930 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_georg_rieger_christiane_schaefer_1884"]),
 18: dict(n="Jakob Kienzle", y="1866–1936", st="doc", f=["* 1866 Plochingen Hausnr. 7", "Weingärtner", "⚭ 1893 Plochingen, Rosine Mack", "† 1936 Plochingen"], kon="ev",
          r=["plochingen_trauung_jakob_kienzle_rosine_mack_1893"]),
 19: dict(n="Rosine Mack", y="1870–1940", st="doc", f=["* 1870 Deizisau", "⚭ 1893 Plochingen, Jakob Kienzle", "† 1940 Plochingen"], kon="ev",
          r=["plochingen_trauung_jakob_kienzle_rosine_mack_1893"]),
 24: dict(n="Michael Hofmann", y="1870–1931", st="doc", f=["* 1870 Ochsenhausen Hausnr. 31", "Bauer", "⚭ 1897 Ochsenhausen, Maria Anna Bucher", "† 1931 Ochsenhausen"], kon="rk",
          r=["ochsenhausen_trauung_michael_hofmann_maria_anna_bucher_1897"]),
 25: dict(n="Maria Anna Bucher", y="1874–1950", st="doc", f=["* 1874 Erlenmoos", "⚭ 1897 Ochsenhausen, Michael Hofmann", "† 1950 Ochsenhausen"], kon="rk",
          r=["ochsenhausen_trauung_michael_hofmann_maria_anna_bucher_1897"]),
 26: dict(n="Johann Maier", y="um 1868–1930", st="prob", f=["* um 1868 Reinstetten", "Söldner", "⚭ 1899 Reinstetten, Theresia Rief"], kon="rk",
          note="Name und Ort aus dem Taufeintrag der Tochter 1902; eigener Taufeintrag noch nicht gefunden."),
 27: dict(n="Theresia Rief", y="um 1872", st="prob", f=["* um 1872", "⚭ 1899 Reinstetten, Johann Maier"], kon="rk",
          note="Aus dem Taufeintrag der Tochter 1902."),
 32: dict(n="Johann Georg Rieger", y="1830–1895", st="doc", f=["* 1830 Esslingen Hausnr. 12", "Schmied", "⚭ 1856 Esslingen, Katharina Barbara Wörner", "† 1895 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_georg_rieger_katharina_woerner_1856", "esslingen_familienregister_rieger_1856"]),
 33: dict(n="Katharina Barbara Wörner", y="1833–1899", st="doc", f=["* 1833 Esslingen", "⚭ 1856 Esslingen, Johann Georg Rieger", "† 1899 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_georg_rieger_katharina_woerner_1856"]),
 48: dict(n="Joseph Hofmann", y="1838–1904", st="doc", f=["* 1838 Ochsenhausen Hausnr. 31", "Bauer", "⚭ 1866 Ochsenhausen, Walburga Gerster", "† 1904 Ochsenhausen"], kon="rk",
          r=["ochsenhausen_trauung_joseph_hofmann_walburga_gerster_1866"]),
 49: dict(n="Walburga Gerster", y="1842–1911", st="doc", f=["* 1842 Ochsenhausen", "⚭ 1866 Ochsenhausen, Joseph Hofmann", "† 1911 Ochsenhausen"], kon="rk",
          r=["ochsenhausen_trauung_joseph_hofmann_walburga_gerster_1866"]),
 64: dict(n="Johann Jakob Rieger", y="1801–1866", st="doc", f=["* 1801 Esslingen Hausnr. 12", "Schmied", "⚭ 1827 Esslingen, Anna Maria Haller", "† 1866 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_jakob_rieger_anna_maria_haller_1827"]),
 65: dict(n="Anna Maria Haller", y="1805–1870", st="doc", f=["* 1805 Esslingen", "⚭ 1827 Esslingen, Johann Jakob Rieger", "† 1870 Esslingen"], kon="ev",
          r=["esslingen_trauung_johann_jakob_rieger_anna_maria_haller_1827"]),
 128: dict(n="Johann Friedrich Rieger", y="um 1770–1834", st="doc", f=["* um 1770 Mettingen", "Schmied, kaufte 1798 das Haus Nr. 12 in Esslingen", "⚭ 1798 Esslingen, Regina Dorothea Kurz", "† 1834 Esslingen"], kon="ev",
           r=["esslingen_trauung_johann_friedrich_rieger_regina_kurz_1798"]),
 129: dict(n="Regina Dorothea Kurz", y="1776–1840", st="doc", f=["* 1776 Esslingen", "⚭ 1798 Esslingen, Johann Friedrich Rieger", "† 1840 Esslingen"], kon="ev",
           r=["esslingen_trauung_johann_friedrich_rieger_regina_kurz_1798"]),
}

LINIEN = {
 8: ("Rieger", "Schmiede in Esslingen am Neckar, fünf Generationen im Haus Nr. 12."),
 9: ("Kienzle", "Weingärtner in Plochingen am Neckar."),
 10: ("Bauer", "Weingärtner in Plochingen."),
 11: ("Haug", "Aus Deizisau bei Plochingen."),
 12: ("Hofmann", "Katholische Bauern in Ochsenhausen (Oberschwaben)."),
 13: ("Maier", "Katholische Söldner aus Reinstetten."),
 14: ("Wagner", "Evangelische Handwerker aus Hirschberg in Schlesien, 1946 nach Oberschwaben geflüchtet."),
 15: ("Kühn", "Aus Hirschberg in Schlesien."),
}

NEBEN = [
 dict(k=16, n="Gottlob Rieger (1862–1917)", t="Bruder von Johann Georg; wanderte 1883 nach Philadelphia aus (Erzählung, noch nicht belegt).", r=[]),
]

FRAGEN = [
 ("Woher kam Johann Friedrich Rieger?", "Offen: Laut Trauung 1798 „von Mettingen“; die Taufe dort ist noch nicht gesucht."),
 ("Wann kam die Familie Wagner aus Hirschberg?", "Gelöst: Februar 1946, laut Flüchtlingsausweis von Martha Kühn (bei der Familie)."),
 ("In welcher Kirche heirateten Josef Hofmann und Erika Wagner 1952?", "Hypothese: katholisch in Ochsenhausen, weil die Kinder katholisch getauft wurden; Traubuch noch nicht eingesehen."),
]

HYPOTHESEN = [
 dict(linie=8, titel="Hypothese: Die Rieger kamen aus Mettingen",
      text="Die Trauung von 1798 nennt den Bräutigam „von Mettingen“. In Mettingen gab es um 1770 mehrere Familien Rieger.",
      punkte=[("Johann Friedrich Rieger", "laut Trauung 1798 aus Mettingen, etwa 28 Jahre alt")],
      eintraege=["esslingen_trauung_johann_friedrich_rieger_regina_kurz_1798"]),
]

GLEICH = {}
