"""Regression checks for the shipped outlines and shaping, including WOFF2."""

from io import BytesIO
from pathlib import Path
import unittest

import uharfbuzz as hb
from fontTools.ttLib import TTFont


FONTS = Path(__file__).resolve().parents[1] / "dist" / "fonts"


def shape(font, text, **features):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer, features)
    return [(font.get_glyph_name(info.codepoint), pos.x_advance, pos.y_offset)
            for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)]


class FontTests(unittest.TestCase):
    def test_shaping(self):
        widths = {}
        files = sorted(FONTS.glob("Pofak-*.*"))
        self.assertEqual(len(files), 17)
        for path in files:
            with self.subTest(file=path.name):
                tt = TTFont(path)
                tt.flavor = None
                data = BytesIO()
                tt.save(data)
                font = hb.Font(hb.Face(data.getvalue()))
                for text in ["۱۲٫۵٪", "پُفَک", "خانۀ ما", "خانهٔ", "Café – [ÁÉÑ]…"]:
                    glyphs = shape(font, text)
                    self.assertNotIn(".notdef", [g[0] for g in glyphs])
                mark, advance, y = shape(font, "خانهٔ")[0]
                self.assertEqual((mark, advance), ("hamzaAbove", 0))
                self.assertGreater(y, 420)
                self.assertEqual(shape(font, "خانۀ")[0][0], "hehHamza.fina")
                for word, suffix in [("لا", ""), ("لأ", "HamzaAbove"), ("لإ", "HamzaBelow"), ("لآ", "Madda")]:
                    for lead in ("", "ب"):
                        expected = "lam_alef" + suffix + (".fina" if lead else "")
                        self.assertEqual(shape(font, lead + word)[0][0], expected)
                dots = shape(font, "پپ", ss01=True)
                self.assertEqual([g[0] for g in dots], ["peh.fina.ss01", "peh.init.calt.ss01"])
                self.assertEqual([g[1] for g in dots], [g[1] for g in shape(font, "پپ")])
                advances = {g[1] for digits in ("۰۱۲۳۴۵۶۷۸۹", "0123456789")
                            for g in shape(font, digits, tnum=True)}
                self.assertEqual(len(advances), 1)
                if path.stem != "Pofak-Bold":
                    for text in ("پشتیبانی", "۱۲٫۵٪", "چشمک", "Pofak"):
                        result = shape(font, text, ss01=True, tnum=True)
                        self.assertEqual(result, widths.setdefault(text, result))

    def test_dot_clearance_and_counters(self):
        for cut in ("Regular", "Bold"):
            outlines = TTFont(FONTS / f"Pofak-{cut}.ttf")["glyf"]
            for name, contours in [("jeem", 2), ("tcheh", 3), ("tcheh.ss01", 4),
                                   ("jeem.fina", 2), ("tcheh.fina", 3),
                                   ("tcheh.fina.ss01", 4), ("heh.medi", 3)]:
                with self.subTest(cut=cut, glyph=name):
                    self.assertEqual(outlines[name].numberOfContours, contours)
