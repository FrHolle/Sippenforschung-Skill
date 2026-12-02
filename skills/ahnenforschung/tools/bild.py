#!/usr/bin/env python3
"""Gemeinsame Bildfunktionen der Werkzeuge (Ausschnitt, Rahmen, Gegenlesen, Buchkarte, Website-Export).

Bevorzugt **Pillow** (Python-Paket, ohne externes Programm, unter Windows ohne PATH-Neustart), sonst **ImageMagick**
(`magick`, außerhalb von Windows auch das alte `convert`). Erzwingen: Umgebungsvariable AHNENFORSCHUNG_BILD=pillow|magick.

Aufruf direkt:  bild.py   -> zeigt, welche Bildbibliothek benutzt wird (für die Einrichtung, Code 1 = keine)
"""
import glob, os, shutil, subprocess, sys

FEHLT = ("Weder Pillow noch ImageMagick gefunden. Am einfachsten Pillow installieren:\n"
         "  Windows:        python -m pip install Pillow\n"
         "  Debian/Ubuntu:  sudo apt install python3-pil      Fedora: sudo dnf install python3-pillow\n"
         "  Arch:           sudo pacman -S python-pillow      macOS:  brew install pillow\n"
         "(oder das Einrichtungsprogramm aus dem README starten) und erneut ausführen.")
ROT = "#d7302a"


def _magick_pfad():
    return (shutil.which("magick") or next(iter(sorted(glob.glob(r"C:\Program Files\ImageMagick*\magick.exe"))), None)
            or (os.name != "nt" and shutil.which("convert")) or None)   # unter Windows ist convert.exe ein anderes Programm


def _pillow():
    try:
        from PIL import Image  # noqa: F401
        return True
    except ImportError:
        return False


def backend():
    """'pillow', 'magick' oder None."""
    wahl = os.environ.get("AHNENFORSCHUNG_BILD", "").lower()
    if wahl == "magick":
        return "magick" if _magick_pfad() else None
    if wahl == "pillow":
        return "pillow" if _pillow() else None
    if _pillow():
        return "pillow"
    return "magick" if _magick_pfad() else None


def brauche():
    """Bricht mit verständlicher Meldung ab, wenn keine Bildbibliothek da ist. Gibt das Backend zurück."""
    b = backend()
    if not b:
        sys.exit(FEHLT)
    return b


def schrift():
    """Schriftdatei für Beschriftungen; None = keine gefunden."""
    for muster in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "/usr/share/fonts/**/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
                   "/Library/Fonts/Arial.ttf", "/usr/share/fonts/**/*.ttf"):
        f = next(iter(sorted(glob.glob(muster, recursive=True))), None)
        if f:
            return f
    return None


# ---------------------------------------------------------------- Pillow

def _oeffne(src, drehen=False):
    from PIL import Image, ImageOps
    img = Image.open(src)
    img.seek(0)
    if drehen:
        img = ImageOps.exif_transpose(img)
    return img


def _kontrast(img):
    """Wie ImageMagick `-colorspace Gray -contrast-stretch 2%x35%`: dunkelste 2 % nach Schwarz, hellste 35 % nach Weiß."""
    g = img.convert("L")
    hist = g.histogram()
    n = sum(hist)
    lo, s = 0, 0
    for v, c in enumerate(hist):
        s += c
        if s >= 0.02 * n:
            lo = v
            break
    hi, s = 255, 0
    for v in range(255, -1, -1):
        s += hist[v]
        if s >= 0.35 * n:
            hi = v
            break
    if hi <= lo:
        return g
    return g.point([0 if v <= lo else 255 if v >= hi else round((v - lo) * 255 / (hi - lo)) for v in range(256)])


def _speichere(img, out, quality=90, icc=None):
    if out.lower().endswith((".jpg", ".jpeg")) and img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    kw = {"quality": quality} if out.lower().endswith((".jpg", ".jpeg")) else {}
    if icc:
        kw["icc_profile"] = icc
    img.save(out, **kw)   # ohne exif= schreibt Pillow keine EXIF-Daten (GPS usw. fallen weg)


def _font(groesse):
    from PIL import ImageFont
    f = schrift()
    if f:
        try:
            return ImageFont.truetype(f, groesse)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=groesse)
    except TypeError:   # Pillow < 10.1
        return ImageFont.load_default()


def _verkleinere(img, max_b=None, max_h=None, breite=None):
    from PIL import Image
    w, h = img.size
    if breite:
        return img.resize((breite, max(1, round(h * breite / w))), Image.LANCZOS)
    f = min((max_b or w) / w, (max_h or h) / h)
    if f < 1:
        return img.resize((max(1, round(w * f)), max(1, round(h * f))), Image.LANCZOS)
    return img


def _anbauen(img, text, seite, groesse):
    """Beschriftung links (Rand 190 px) oder oben (Rand) in Dunkelrot auf Weiß, wie in buchkarte.py."""
    from PIL import Image, ImageDraw
    img = img.convert("RGB")
    w, h = img.size
    if seite == "oben":
        rand = 56 if groesse >= 40 else 48
        neu = Image.new("RGB", (w, h + rand), "white")
        neu.paste(img, (0, rand))
        d = ImageDraw.Draw(neu)
        font = _font(groesse)
        tw = d.textlength(text, font=font)
        d.text(((w - tw) / 2, 6), text, fill="#B00000", font=font)
    else:
        neu = Image.new("RGB", (w + 190, h), "white")
        neu.paste(img, (190, 0))
        d = ImageDraw.Draw(neu)
        font = _font(groesse)
        try:
            d.text((12, h / 2), text, fill="#B00000", font=font, anchor="lm")
        except ValueError:   # Bitmap-Schrift (altes Pillow ohne TrueType) kennt keinen Anker
            d.text((12, max(0, h / 2 - 6)), text, fill="#B00000", font=font)
    return neu


# ---------------------------------------------------------------- ImageMagick

def _m(*args, check=True):
    return subprocess.run([_magick_pfad(), *args], capture_output=True, text=True, check=check)


def _crop_arg(box, w, h):
    x0, y0, x1, y1 = box
    return f"{round((x1 - x0) * w)}x{round((y1 - y0) * h)}+{round(x0 * w)}+{round(y0 * h)}"


KONTRAST_IM = ["-colorspace", "Gray", "-contrast-stretch", "2%x35%"]


# ---------------------------------------------------------------- öffentliche Funktionen

def groesse(src, drehen=False):
    """(Breite, Höhe) des ersten Bildes; drehen = nach EXIF-Ausrichtung."""
    if brauche() == "pillow":
        return _oeffne(src, drehen).size
    w, h = _m(src + "[0]", *(["-auto-orient"] if drehen else []), "-format", "%w %h", "info:").stdout.split()
    return int(w), int(h)


def ausschnitt(src, out, box=None, kontrast=False, drehen=False, ohne_metadaten=False, quality=90,
               max_px=None, breite=None):
    """Schneidet box (Anteile 0..1) aus src, optional Kontrast, verkleinert auf max_px (nur kleiner) oder setzt die
    Breite (breite, auch größer) und speichert nach out."""
    if brauche() == "pillow":
        img = _oeffne(src, drehen)
        icc = img.info.get("icc_profile") if ohne_metadaten else None
        if box:
            w, h = img.size
            x0, y0, x1, y1 = box
            img = img.crop((round(x0 * w), round(y0 * h), round(x0 * w) + round((x1 - x0) * w),
                            round(y0 * h) + round((y1 - y0) * h)))
        if kontrast:
            img = _kontrast(img)
            icc = None
        img = _verkleinere(img, max_px, max_px, breite)
        _speichere(img, out, quality, icc)
        return
    cmd = [src + "[0]"] + (["-auto-orient"] if drehen else [])
    if box:
        w, h = groesse(src, drehen)
        cmd += ["-crop", _crop_arg(box, w, h), "+repage"]
    if kontrast:
        cmd += KONTRAST_IM
    if max_px:
        cmd += ["-resize", f"{max_px}x{max_px}>"]
    if breite:
        cmd += ["-resize", f"{breite}x"]
    if ohne_metadaten:
        cmd += ["+profile", "!icc,*", "+set", "comment"]
    _m(*cmd, "-quality", str(quality), out)


def rahmen(src, out, boxes, staerke, quality=90):
    """Zeichnet rote Rechtecke (Anteile 0..1) in eine Kopie von src."""
    if brauche() == "pillow":
        from PIL import ImageDraw
        img = _oeffne(src).convert("RGB")
        w, h = img.size
        d = ImageDraw.Draw(img)
        for x0, y0, x1, y1 in boxes:
            d.rectangle([round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)], outline=ROT, width=staerke)
        _speichere(img, out, quality)
        return
    w, h = groesse(src)
    cmd = [src, "-fill", "none", "-stroke", ROT, "-strokewidth", str(staerke)]
    for x0, y0, x1, y1 in boxes:
        cmd += ["-draw", f"rectangle {x0 * w:.0f},{y0 * h:.0f},{x1 * w:.0f},{y1 * h:.0f}"]
    _m(*cmd, "-quality", str(quality), out)


def beschrifte(src, out, box, text, seite):
    """Buchkarte: Ausschnitt box, auf 1600 px Breite begrenzt, Beschriftung links oder oben, grauer Rand 2 px.
    Gibt False zurück (mit Meldung), wenn es nicht geht."""
    try:
        if brauche() == "pillow":
            from PIL import ImageOps
            img = _oeffne(src)
            if box:
                w, h = img.size
                img = img.crop(tuple(round(v) for v in (box[0] * w, box[1] * h, box[2] * w, box[3] * h)))
            img = _verkleinere(img, 1600)
            img = _anbauen(img, text, seite, 40)
            _speichere(ImageOps.expand(img, border=2, fill="#888888"), out)
            return True
        W, H = groesse(src)
        x0, y0, x1, y1 = box or (0, 0, 1, 1)
        w, h = round((x1 - x0) * W), round((y1 - y0) * H)
        if w > 1600:
            w, h = 1600, max(1, round(h * 1600 / w))
        args = [src + "[0]"]
        if box:
            args += ["-crop", _crop_arg(box, W, H), "+repage"]
        # Rand mit -extent statt -splice: -splice scheitert in ImageMagick 6 („pixels are not authentic“)
        args += ["-resize", "1600x>", "-background", "white"]
        f = schrift()
        if seite == "oben":
            args += ["-gravity", "South", "-extent", f"{w}x{h + 56}"]
        else:
            args += ["-gravity", "East", "-extent", f"{w + (190 if f else 8)}x{h}"]
        if f:
            args += ["-fill", "#B00000", "-pointsize", "40", "-font", f]
            args += ["-gravity", "North", "-annotate", "+0+6", text] if seite == "oben" else \
                    ["-gravity", "West", "-annotate", "+12+0", text]
        _m(*args, "-bordercolor", "#888", "-border", "2", out)
        return True
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"  {text}: Bild nicht lesbar ({getattr(e, 'stderr', '') or e})".strip(), file=sys.stderr)
        return False


def streifen(src, out, px, text, quality=92):
    """Schneidet das Rechteck px=(x, y, breite, höhe) in voller Auflösung aus, Beschriftung oben."""
    try:
        if brauche() == "pillow":
            x, y, w, h = px
            img = _oeffne(src).crop((x, y, x + w, y + h))
            _speichere(_anbauen(img, text, "oben", 32), out, quality)
            return True
        x, y, w, h = px
        args = [src + "[0]", "-crop", f"{w}x{h}+{x}+{y}", "+repage", "-background", "white"]
        f = schrift()
        if f:   # -extent statt -splice (ImageMagick 6)
            args += ["-gravity", "South", "-extent", f"{w}x{h + 48}", "-fill", "#B00000", "-pointsize", "32",
                     "-font", f, "-gravity", "North", "-annotate", "+0+6", text]
        _m(*args, "-quality", str(quality), out)
        return True
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"  {text}: Bild nicht lesbar ({getattr(e, 'stderr', '') or e})".strip(), file=sys.stderr)
        return False


def zusammensetzen(teile, out, nebeneinander, quality=85):
    """Bilder neben- oder untereinander auf weißem Grund (wie ImageMagick +append / -append)."""
    if brauche() == "pillow":
        from PIL import Image
        bilder = [_oeffne(t).convert("RGB") for t in teile]
        if nebeneinander:
            neu = Image.new("RGB", (sum(b.width for b in bilder), max(b.height for b in bilder)), "white")
            x = 0
            for b in bilder:
                neu.paste(b, (x, 0))
                x += b.width
        else:
            neu = Image.new("RGB", (max(b.width for b in bilder), sum(b.height for b in bilder)), "white")
            y = 0
            for b in bilder:
                neu.paste(b, (0, y))
                y += b.height
        _speichere(neu, out, quality)
        return
    _m(*teile, "-background", "white", "+append" if nebeneinander else "-append", "-quality", str(quality), out)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        if hasattr(_s, "reconfigure"):
            _s.reconfigure(encoding="utf-8", errors="replace")
    b = backend()
    if b == "pillow":
        import PIL
        print(f"Bilder: Pillow {PIL.__version__}")
    elif b == "magick":
        print(f"Bilder: ImageMagick ({_magick_pfad()}) – Pillow wäre einfacher, geht aber auch so.")
    else:
        print(FEHLT)
        sys.exit(1)
