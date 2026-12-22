"""Build every Pofaki font, the editable UFOs, the SVGs and the release ZIP.

Six fonts share one set of metrics, so Shadow, Outline and Regular line up when stacked:
Regular (solid), Bold (lighter and roomier), Outline, Shadow, 3D (outline and shadow in one
colour) and Color (all three layers in one COLR/CPAL file).
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import ufo2ft
import ufoLib2
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    ALEF_TOP,
    ASCENDER,
    BAR,
    BOLD_DOT_INSET,
    BOLD_INSET,
    BOLD_TRACKING,
    BRAND_FILL,
    BRAND_INK,
    CLEAR,
    DESCENDER,
    DESIGNER,
    FAMILY_NAME,
    JOIN_OVERLAP,
    LINE_GAP,
    OUTLINE_RADIUS,
    SEAM_OVERLAP,
    SHADOW_DX,
    SHADOW_DY,
    UPM,
    VERSION,
    VERSION_MAJOR,
    VERSION_MINOR,
    X_HEIGHT,
)
from geometry import (
    Shape,
    cut_joins,
    diff,
    draw_path_to_pen,
    extrude,
    offset,
    path_to_svg_d,
    rect,
    translate,
    union,
    with_joins,
)
from glyphs_farsi import GlyphDef, build_all_farsi_glyphs
from glyphs_latin import build_all_latin_glyphs
from opentype import PERSIAN_LETTERS, UNICODE_ALIASES, build_features_fea
from spacing import Spacer

DIST_DIR = ROOT / "dist"
UFO_DIR = DIST_DIR / "ufo"
SVG_DIR = DIST_DIR / "svg"
FONT_DIR = DIST_DIR / "fonts"
SLUG = FAMILY_NAME.lower()
ZIP_PATH = DIST_DIR / f"{SLUG}-font-v{VERSION}.zip"

LIGATURES = ("lam_alef", "lam_alefMadda", "lam_alefHamzaAbove", "lam_alefHamzaBelow")
EMPTY = Shape()


# ---------------------------------------------------------------------------
# Which sides join
# ---------------------------------------------------------------------------

def joins_left(name: str) -> bool:
    return name == "kashida" or any(part in ("init", "medi") for part in name.split(".")[1:])


def joins_right(name: str) -> bool:
    return name == "kashida" or any(part in ("medi", "fina") for part in name.split(".")[1:])


# ---------------------------------------------------------------------------
# Layers
# ---------------------------------------------------------------------------

def _layers(name: str, gdef: GlyphDef) -> Dict[str, Tuple[Shape, int]]:
    """Every cut of one glyph, as (shape, advance)."""
    fill, adv = gdef.path, gdef.width
    left, right = joins_left(name), joins_right(name)
    r = OUTLINE_RADIUS
    full = with_joins(fill, adv, left, right, 0, BAR)
    ink = offset(full, r)
    swept = extrude(ink, SHADOW_DX, SHADOW_DY)
    core = offset(full, -SEAM_OVERLAP)

    def cut(shape: Shape, bot: float) -> Shape:
        return cut_joins(shape, adv, left, right, bot, BAR + r, JOIN_OVERLAP)

    solid = cut(swept, SHADOW_DY - r)
    if right:
        # The single-colour cut has no fill on top to hide a shadow that reaches the next letter.
        solid = diff(solid, [rect(adv + CLEAR, BAR + r - 1, adv + 400, 2000)])

    slim, slim_adv = _slim(gdef, full, left, right)
    return {
        "Regular": (fill, adv),
        "Bold": (slim, slim_adv),
        "3D": (diff(solid, [core]), adv),
        "Outline": (diff(cut(ink, -r), [core]), adv),
        "Shadow": (diff(cut(swept, SHADOW_DY - r), [offset(full, r - SEAM_OVERLAP)]), adv),
    }


def _slim(gdef: GlyphDef, full: Shape, left: bool, right: bool) -> Tuple[Shape, int]:
    """The lighter cut: slimmer letters, nearly full dots, a little more air."""
    if gdef.is_mark:
        return offset(full, -BOLD_DOT_INSET), gdef.width
    # A dot is a small outer contour; counters run the other way round.
    dots, body = [], []
    for contour in full.contours:
        area = 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(contour, contour[1:] + contour[:1]))
        (dots if 0 < area < 28000 else body).append(contour)
    slim = union([offset(Shape(body), -BOLD_INSET), offset(Shape(dots), -BOLD_DOT_INSET)])
    slim = cut_joins(slim, gdef.width, left, right, 0, BAR, JOIN_OVERLAP)
    before, after = (0 if joined else BOLD_TRACKING // 2 for joined in (left, right))
    return translate(slim, before, 0), gdef.width + before + after


# ---------------------------------------------------------------------------
# Marks and kerning
# ---------------------------------------------------------------------------

def _mark_anchors(glyphs: Dict[str, GlyphDef]):
    """Top and bottom attachment points above the centre of every Persian letter."""
    marks: Dict[str, str] = {}
    bases: Dict[str, Tuple[Tuple[int, int], Tuple[int, int]]] = {}
    letters = {*PERSIAN_LETTERS, *LIGATURES, "kashida"}
    for name, g in glyphs.items():
        if g.is_mark:
            marks[name] = g.mark_anchor
        elif name.split(".")[0] in letters:
            x0, y0, x1, y1 = g.path.bounds
            cx = round((max(x0, 0) + min(x1, g.width)) / 2)
            bases[name] = ((cx, round(max(y1 + 56, 425))), (cx, round(min(y0 - 56, -72))))
    return marks, bases


def _kerning(glyphs: Dict[str, GlyphDef]):
    """Right-to-left and left-to-right kerning, as groups that each fill one lookup."""
    spacer = Spacer({n: (g.path, g.width) for n, g in glyphs.items()
                     if g.path and not g.is_mark and n not in (".notdef", "kashida") and not n.endswith(".tnum")})
    letters = {*PERSIAN_LETTERS, *LIGATURES, "hamza"}
    persian = [n for n in spacer.before if n.split(".")[0] in letters]
    latin = [n for n in spacer.before if n not in persian and glyphs[n].unicode and chr(glyphs[n].unicode).isalnum()]
    signs = [n for n in spacer.before if n not in persian and n not in latin]
    # In visual order the left glyph needs a free right side, and the right glyph a free left side.
    lefts = [n for n in persian if not joins_right(n)]
    rights = [n for n in persian if not joins_left(n)]
    rtl = [spacer.classes(lefts, rights, 60), spacer.classes(lefts, signs, 20), spacer.classes(signs, rights, 20)]
    ltr = [spacer.classes(latin, latin, 52), spacer.classes(latin, signs, 20), spacer.classes(signs, latin, 20)]
    return rtl, ltr


# ---------------------------------------------------------------------------
# Font files
# ---------------------------------------------------------------------------

def _set_info(font: ufoLib2.Font, family: str, style: str, weight: int) -> None:
    info = font.info
    info.familyName, info.styleName = family, style
    info.versionMajor, info.versionMinor = VERSION_MAJOR, VERSION_MINOR * 100
    info.copyright = f"Copyright 2026 {DESIGNER} (SIL Open Font License 1.1)"
    info.openTypeNameDesigner = DESIGNER
    info.openTypeNameLicense = "SIL Open Font License, Version 1.1"
    info.openTypeNameLicenseURL = "https://openfontlicense.org/"
    info.unitsPerEm = UPM
    info.ascender, info.descender = ASCENDER, DESCENDER
    info.capHeight, info.xHeight = ALEF_TOP, X_HEIGHT
    # The same vertical metrics in every cut keep stacked layers aligned.
    info.openTypeHheaAscender = info.openTypeOS2TypoAscender = ASCENDER + 140
    info.openTypeHheaDescender = info.openTypeOS2TypoDescender = DESCENDER - 120
    info.openTypeHheaLineGap = info.openTypeOS2TypoLineGap = LINE_GAP
    info.openTypeOS2WinAscent = ASCENDER + 180
    info.openTypeOS2WinDescent = 160 - DESCENDER
    info.openTypeOS2WeightClass = weight


def _build_ufo(family: str, style: str, weight: int, glyphs: Dict[str, GlyphDef],
               layer: Dict[str, Tuple[Shape, int]], features: str) -> ufoLib2.Font:
    font = ufoLib2.Font()
    _set_info(font, family, style, weight)
    aliases: Dict[str, List[int]] = {}
    for cp, name in UNICODE_ALIASES.items():
        aliases.setdefault(name, []).append(cp)
    for name, g in glyphs.items():
        glyph = font.newGlyph(name)
        shape, glyph.width = layer[name]
        glyph.unicodes = ([g.unicode] if g.unicode is not None else []) + aliases.get(name, [])
        draw_path_to_pen(shape, glyph.getPen())
    font.features.text = features
    return font


def _compile_ttf(ufo: ufoLib2.Font) -> TTFont:
    return ufo2ft.compileTTF(ufo, cubicConversionError=0.0004, inplace=False)


def _save_ufo(ufo: ufoLib2.Font, name: str) -> None:
    ufo.save(UFO_DIR / f"{name}.ufo")


def _save_woff2(ttf_path: Path) -> None:
    font = TTFont(ttf_path)
    font.flavor = "woff2"
    font.save(ttf_path.with_suffix(".woff2"))


def _build_color(glyphs: Dict[str, GlyphDef], layers: Dict[str, Dict[str, Tuple[Shape, int]]], features: str) -> None:
    """COLR/CPAL v0. The base glyphs stay solid for apps without colour font support."""
    ufo = _build_ufo(f"{FAMILY_NAME} Color", "Regular", 900, glyphs, layers["Regular"], features)
    stacks: Dict[str, List[Tuple[str, int]]] = {}
    for name in glyphs:
        if name == ".notdef" or not glyphs[name].path:
            continue
        stacks[name] = []
        for cut, suffix, color in (("Shadow", "c_shd", 2), ("Outline", "c_out", 1), ("Regular", "c_fil", 0)):
            shape, adv = layers[cut][name]
            if shape:
                layer = ufo.newGlyph(f"{name}.{suffix}")
                layer.width = adv
                draw_path_to_pen(shape, layer.getPen())
                stacks[name].append((layer.name, color))

    ttf = _compile_ttf(ufo)

    def rgba(color: str) -> Tuple[float, ...]:
        return (*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)), 1.0)

    ttf["CPAL"] = buildCPAL([[rgba(fill), rgba(BRAND_INK), rgba(BRAND_INK)] for fill in (BRAND_FILL, "#FEF6E9", "#FFD63C")])
    ttf["COLR"] = buildCOLR(stacks, version=0)
    path = FONT_DIR / f"{FAMILY_NAME}-Color.ttf"
    ttf.save(path)
    _save_woff2(path)
    _save_ufo(ufo, f"{FAMILY_NAME}-Color")


def _export_svgs(glyphs: Dict[str, GlyphDef], layers: Dict[str, Dict[str, Tuple[Shape, int]]]) -> None:
    for name, g in glyphs.items():
        if not g.path or name == ".notdef":
            continue
        width = max(g.width + 260, 520)
        paths = "\n".join(
            f'  <path d="{path_to_svg_d(translate(layers[cut][name][0], 130, 0), ASCENDER)}" fill="{color}"/>'
            for cut, color in (("Shadow", BRAND_INK), ("Outline", BRAND_INK), ("Regular", BRAND_FILL)))
        (SVG_DIR / f"{name.replace('.', '_')}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 1280" width="{width}" height="1280">\n{paths}\n</svg>\n',
            encoding="utf-8")


def main() -> None:
    print(f"1/5 Drawing {FAMILY_NAME} {VERSION}")
    glyphs = {**build_all_farsi_glyphs(), **build_all_latin_glyphs()}

    # One shared width lines up prices and tables that mix both scripts.
    digits = [g for g in glyphs.values() if g.unicode in (*range(0x30, 0x3A), *range(0x06F0, 0x06FA))]
    cell = max(g.width for g in digits)
    for digit in digits:
        name = digit.name + ".tnum"
        glyphs[name] = GlyphDef(name, cell, translate(digit.path, (cell - digit.width) / 2, 0))

    print(f"2/5 Cutting outline, shadow, 3D and Bold for {len(glyphs)} glyphs")
    layers: Dict[str, Dict[str, Tuple[Shape, int]]] = {cut: {} for cut in ("Regular", "Bold", "3D", "Outline", "Shadow")}
    for name, g in glyphs.items():
        cuts = _layers(name, g) if g.path else {cut: (EMPTY, g.width) for cut in layers}
        for cut, value in cuts.items():
            layers[cut][name] = value

    marks, bases = _mark_anchors(glyphs)
    rtl, ltr = _kerning(glyphs)
    print(f"3/5 Setting features, with {sum(map(len, rtl))} Persian and {sum(map(len, ltr))} Latin kerning classes")
    features = build_features_fea(glyphs, rtl, ltr, marks, bases)

    for folder in (UFO_DIR, SVG_DIR, FONT_DIR):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)

    print("4/5 Compiling fonts")
    for cut, layer in layers.items():
        family = FAMILY_NAME if cut == "Regular" else f"{FAMILY_NAME} {cut}"
        style, weight = ("Bold", 700) if cut == "Bold" else ("Regular", 900)
        ufo = _build_ufo(family, style, weight, glyphs, layer, features)
        slug = f"{FAMILY_NAME}-{cut}"
        _save_ufo(ufo, slug)
        ufo2ft.compileOTF(ufo, inplace=False).save(FONT_DIR / f"{slug}.otf")
        _compile_ttf(ufo).save(FONT_DIR / f"{slug}.ttf")
        _save_woff2(FONT_DIR / f"{slug}.ttf")
    _build_color(glyphs, layers, features)

    print("5/5 Writing SVGs and the release ZIP")
    _export_svgs(glyphs, layers)
    for old in DIST_DIR.glob("*.zip"):
        old.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for ext in ("otf", "ttf", "woff2"):
            for path in sorted(FONT_DIR.glob(f"*.{ext}")):
                zf.write(path, f"{SLUG}-font/{ext.upper()}/{path.name}")
        for doc in ("OFL.txt", "README.md"):
            zf.write(ROOT / doc, f"{SLUG}-font/{doc}")
    print(f"Done: {len(list(FONT_DIR.iterdir()))} font files and {ZIP_PATH.name}")


if __name__ == "__main__":
    main()
