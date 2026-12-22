"""Regression checks on the shipped files: naming, shaping, outlines and the space between letters."""

from io import BytesIO
from pathlib import Path
import sys
import unittest

import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from config import BAR, FAMILY_NAME, OUTLINE_RADIUS, VERSION  # noqa: E402
from geometry import Shape, intersect, offset, rect, sample_cubic, translate, union  # noqa: E402

FONTS = ROOT / "dist" / "fonts"
JOIN_BOTH = "بپتثجچحخسشصضطظعغفقکگلمنهیئ"
JOIN_RIGHT = "اآأإدذرزژوؤۀة"
LETTERS = JOIN_BOTH + JOIN_RIGHT


def load(name):
    font = TTFont(FONTS / name)
    font.flavor = None
    data = BytesIO()
    font.save(data)
    return font, hb.Font(hb.Face(data.getvalue()))


def shape(font, text, **features):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, features)
    return [(font.get_glyph_name(info.codepoint), pos.x_advance, pos.y_offset, pos.x_offset)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


class Outlines:
    """Glyph shapes as drawn in a compiled font."""

    def __init__(self, font):
        self.glyphs = font.getGlyphSet()
        self.cache = {}

    def __getitem__(self, name):
        if name not in self.cache:
            pen = DecomposingRecordingPen(self.glyphs)
            self.glyphs[name].draw(pen)
            contours, last = [], None
            for verb, pts in pen.value:
                if verb == "moveTo":
                    contours.append([pts[0]])
                elif verb == "lineTo":
                    contours[-1].append(pts[0])
                elif verb == "qCurveTo":
                    offs, end = pts[:-1], pts[-1]
                    for i, c in enumerate(offs):
                        stop = end if i == len(offs) - 1 else tuple((a + b) / 2 for a, b in zip(c, offs[i + 1]))
                        c1 = tuple(a + 2 / 3 * (b - a) for a, b in zip(last, c))
                        c2 = tuple(a + 2 / 3 * (b - a) for a, b in zip(stop, c))
                        contours[-1] += sample_cubic(last, c1, c2, stop, 8)
                        last = stop
                if pts:
                    last = contours[-1][-1]
            # TrueType contours run clockwise; Shape wants the opposite.
            self.cache[name] = union([Shape(c[::-1] for c in contours)])
        return self.cache[name]


def placed(font, outlines, text):
    x, out = 0, []
    for name, advance, y, dx in shape(font, text):
        out.append((name, translate(outlines[name], x + dx, y)))
        x += advance
    return out


def nearer_than(a, b, distance):
    return len(intersect(offset(a, distance / 2), offset(b, distance / 2))) > 0


class FontTests(unittest.TestCase):
    def test_names(self):
        files = sorted(FONTS.iterdir())
        self.assertEqual(len(files), 17)
        for path in files:
            with self.subTest(file=path.name):
                self.assertTrue(path.name.startswith(FAMILY_NAME + "-"))
                names = [str(record) for record in TTFont(path)["name"].names]
                self.assertTrue(any(FAMILY_NAME in n for n in names))
                self.assertFalse([n for n in names if "Pofak" in n.replace(FAMILY_NAME, "")])
        self.assertEqual([p.name for p in ROOT.glob("dist/*.zip")], [f"pofaki-font-v{VERSION}.zip"])

    def test_shaping(self):
        widths = {}
        for path in sorted(FONTS.iterdir()):
            with self.subTest(file=path.name):
                _, font = load(path.name)
                for text in ["۱۲٫۵٪", "پُفَکی", "خانۀ ما", "خانهٔ", "Café – [ÁÉÑ]…"]:
                    self.assertNotIn(".notdef", [g[0] for g in shape(font, text)])
                mark, advance, y, _ = shape(font, "خانهٔ")[0]
                self.assertEqual((mark, advance), ("hamzaAbove", 0))
                self.assertGreater(y, 420)
                self.assertEqual(shape(font, "خانۀ")[0][0], "hehHamza.fina")
                for word, suffix in [("لا", ""), ("لأ", "HamzaAbove"), ("لإ", "HamzaBelow"), ("لآ", "Madda")]:
                    for lead in ("", "ب"):
                        self.assertEqual(shape(font, lead + word)[0][0], "lam_alef" + suffix + (".fina" if lead else ""))
                dots = shape(font, "پپ", ss01=True)
                self.assertEqual([g[0] for g in dots], ["peh.fina.ss01", "peh.init.calt.ss01"])
                self.assertEqual([g[1] for g in dots], [g[1] for g in shape(font, "پپ")])
                advances = {g[1] for digits in ("۰۱۲۳۴۵۶۷۸۹", "0123456789") for g in shape(font, digits, tnum=True)}
                self.assertEqual(len(advances), 1)
                if path.stem != f"{FAMILY_NAME}-Bold":
                    # The layers only line up if every cut sets text identically.
                    for text in ("پشتیبانی", "دارا ورزش", "۱۲٫۵٪", "چشمک", "Pofaki AVATAR"):
                        result = shape(font, text, ss01=True, tnum=True)
                        self.assertEqual(result, widths.setdefault(text, result))

    def test_counters_and_dots_stay_open(self):
        for cut in ("Regular", "Bold"):
            outlines = Outlines(load(f"{FAMILY_NAME}-{cut}.ttf")[0])
            for name, contours in [("jeem", 2), ("tcheh", 3), ("tcheh.ss01", 4), ("jeem.fina", 2), ("tcheh.fina", 3),
                                   ("tcheh.fina.ss01", 4), ("noon", 2), ("sad.init", 2), ("tah", 2), ("ain.medi", 2),
                                   ("meem.init", 2), ("meem.medi", 2), ("heh.init", 3), ("heh.medi", 3), ("heh.fina", 2)]:
                with self.subTest(cut=cut, glyph=name):
                    self.assertEqual(len(outlines[name]), contours)

    def test_heh_is_not_meem(self):
        """هـ stands well above مـ and has two eyes; both were one low ring before 2.0."""
        outlines = Outlines(load(f"{FAMILY_NAME}-Regular.ttf")[0])
        self.assertGreater(outlines["heh.init"].bounds[3], outlines["meem.init"].bounds[3] + 100)
        self.assertGreater(outlines["heh.fina"].bounds[3], outlines["meem.fina"].bounds[3] + 60)

    def test_neighbours_never_touch(self):
        """Fills keep an outline's width apart, so ink never cuts into the next letter."""
        ttf, font = load(f"{FAMILY_NAME}-Regular.ttf")
        outlines = Outlines(ttf)
        latin = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
        digits = "۰۱۲۳۴۵۶۷۸۹"
        pairs = [a + b for a in JOIN_RIGHT for b in LETTERS] + ["ب" + a + b for a in JOIN_RIGHT for b in LETTERS]
        pairs += [a + b for a in latin for b in latin] + [a + b for a in digits for b in digits]
        close = []
        for text in pairs:
            left, right = placed(font, outlines, text)[:2]
            if nearer_than(left[1], right[1], OUTLINE_RADIUS):
                close.append(text)
        self.assertEqual(close, [])

    def test_joined_letters_meet_only_at_the_baseline(self):
        ttf, font = load(f"{FAMILY_NAME}-Regular.ttf")
        outlines = Outlines(ttf)
        band = rect(-2000, -20, 4000, BAR + 20)
        close = []
        for a in JOIN_BOTH:
            for b in LETTERS:
                for text in (a + b, "ب" + a + b + "ب"):
                    glyphs = placed(font, outlines, text)
                    for (_, left), (_, right) in zip(glyphs, glyphs[1:]):
                        clash = intersect(offset(left, 10), offset(right, 10))
                        if len(clash) and union([clash, band]).bounds != band.bounds:
                            close.append(text)
        self.assertEqual(sorted(set(close)), [])


if __name__ == "__main__":
    unittest.main()
