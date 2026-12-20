"""Master compiler for Pofak Bilingual Display v1.5.

Compiles 6 coordinated fonts with identical metrics & Persian/Latin OpenType shaping:
  1. Pofak-Color   (COLR/CPAL pre-stacked 3D Color Font — works out of the box!)
  2. Pofak-3D      (Monochrome hollow Comic Outline + 3D Extruded Shadow — readable anywhere!)
  3. Pofak-Regular (Solid ultra-black comic display fill)
  4. Pofak-Bold    (Cleaner lighter display cut with dot-preserving optical slimming)
  5. Pofak-Outline (Hollow comic ink outline — readable standalone & seamlessly stackable)
  6. Pofak-Shadow  (Offset 3D extruded shadow ribbon for custom 3-color stacking)
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Tuple

import pathops
import ufo2ft
import ufoLib2
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    ASCENDER,
    BOLD_DOT_ERODE_RADIUS,
    BOLD_ERODE_RADIUS,
    BOLD_EXTRA_TRACKING,
    BRAND_FILL,
    BRAND_INK,
    DESCENDER,
    DESIGNER,
    FAMILY_NAME,
    JOIN_BOT,
    JOIN_OVERLAP,
    JOIN_TOP,
    LINE_GAP,
    OUTLINE_RADIUS,
    SHADOW_DX,
    SHADOW_DY,
    SHADOW_STEPS,
    UPM,
    X_HEIGHT,
)
from geometry import (
    colr_shadow_path,
    diff,
    draw_path_to_pen,
    erode_path,
    hollow_3d_path,
    hollow_outline_path,
    path_bounds,
    path_to_svg_d,
    polish_glyph_path,
    translate,
    union,
    _rect_path,
)
from glyphs_farsi import GlyphDef, build_all_farsi_glyphs, build_farsi_kern_pairs
from glyphs_latin import build_all_latin_glyphs, build_latin_kern_pairs
from opentype import PERSIAN_LETTERS, UNICODE_ALIASES, build_features_fea


DIST_DIR = ROOT / "dist"
UFO_DIR = DIST_DIR / "ufo"
SVG_DIR = DIST_DIR / "svg"
FONT_DIR = DIST_DIR / "fonts"


def _compute_persian_mark_anchors(
    glyph_defs: Dict[str, GlyphDef],
) -> Tuple[Dict[str, str], Dict[str, Tuple[Tuple[int, int], Tuple[int, int]]]]:
    """Compute optical top & bottom anchor coordinates for every Persian base glyph."""
    mark_glyphs: Dict[str, str] = {}
    base_anchors: Dict[str, Tuple[Tuple[int, int], Tuple[int, int]]] = {}

    persian_prefixes = set(PERSIAN_LETTERS.keys()) | {"lam_alef", "lam_alefMadda", "lam_alefHamzaAbove", "lam_alefHamzaBelow", "kashida"}

    for name, gdef in glyph_defs.items():
        if gdef.is_mark and gdef.mark_anchor:
            mark_glyphs[name] = gdef.mark_anchor
            continue
        root_name = name.split(".")[0]
        if root_name not in persian_prefixes:
            continue
        if gdef.path is None or len(gdef.path) == 0:
            continue
        xmin, ymin, xmax, ymax = path_bounds(gdef.path)
        cx = int(round((xmin + xmax) * 0.5))
        top_y = int(round(max(ymax + 56, 425)))
        bot_y = int(round(min(ymin - 56, -72)))
        base_anchors[name] = ((cx, top_y), (cx, bot_y))

    return mark_glyphs, base_anchors


def _is_left_connecting(gname: str) -> bool:
    gname = gname.removesuffix(".ss01")
    return (
        gname.endswith(".init")
        or gname.endswith(".medi")
        or gname.endswith(".init.calt")
        or gname == "kashida"
    )


def _is_right_connecting(gname: str) -> bool:
    gname = gname.removesuffix(".ss01")
    return gname.endswith(".medi") or gname.endswith(".fina") or gname == "kashida"


def _init_ufo_info(font: ufoLib2.Font, family_name: str, style_name: str, weight_class: int) -> None:
    font.info.familyName = family_name
    font.info.styleName = style_name
    font.info.versionMajor = 1
    font.info.versionMinor = 500
    font.info.copyright = f"Copyright 2026 {DESIGNER} (SIL Open Font License 1.1)"
    font.info.openTypeNameDesigner = DESIGNER
    font.info.openTypeNameLicense = "SIL Open Font License, Version 1.1"
    font.info.openTypeNameLicenseURL = "https://openfontlicense.org/"

    font.info.unitsPerEm = UPM
    font.info.ascender = ASCENDER
    font.info.descender = DESCENDER
    font.info.capHeight = 670
    font.info.xHeight = X_HEIGHT

    # Identical vertical metrics across all layers & weights for exact pixel alignment
    font.info.openTypeHheaAscender = ASCENDER + 140
    font.info.openTypeHheaDescender = DESCENDER - 120
    font.info.openTypeHheaLineGap = LINE_GAP
    font.info.openTypeOS2TypoAscender = ASCENDER + 140
    font.info.openTypeOS2TypoDescender = DESCENDER - 120
    font.info.openTypeOS2TypoLineGap = LINE_GAP
    font.info.openTypeOS2WinAscent = ASCENDER + 180
    font.info.openTypeOS2WinDescent = abs(DESCENDER - 160)
    font.info.openTypeOS2WeightClass = weight_class


def _build_ufo(
    family_name: str,
    style_name: str,
    weight_class: int,
    glyph_defs: Dict[str, GlyphDef],
    layer_paths: Dict[str, pathops.Path],
    features_fea: str,
    width_overrides: Dict[str, int] | None = None,
) -> ufoLib2.Font:
    font = ufoLib2.Font()
    _init_ufo_info(font, family_name, style_name, weight_class)

    extra_unicodes: Dict[str, list[int]] = {}
    for cp, gname in UNICODE_ALIASES.items():
        extra_unicodes.setdefault(gname, []).append(cp)

    for name, gdef in glyph_defs.items():
        glyph = font.newGlyph(name)
        glyph.width = width_overrides[name] if (width_overrides and name in width_overrides) else gdef.width
        unicodes = []
        if gdef.unicode is not None:
            unicodes.append(gdef.unicode)
        if name in extra_unicodes:
            for u in extra_unicodes[name]:
                if u not in unicodes:
                    unicodes.append(u)
        glyph.unicodes = unicodes

        p = layer_paths.get(name)
        if p is not None and len(p) > 0:
            pen = glyph.getPen()
            draw_path_to_pen(p, pen)

    font.features.text = features_fea
    return font


def _build_colr_font(
    glyph_defs: Dict[str, GlyphDef],
    fill_paths: Dict[str, pathops.Path],
    outline_paths: Dict[str, pathops.Path],
    shadow_paths: Dict[str, pathops.Path],
    features_fea: str,
) -> Tuple[ufoLib2.Font, TTFont]:
    """Build Pofak-Color: a single-file OpenType COLR/CPAL v0 pre-stacked 3D comic font!

    Base glyphs carry clean solid Fill outlines as monochrome fallback.
    Helper layer glyphs (.colr.shd / .colr.out / .colr.fil) are composited via COLR/CPAL
    AFTER full Arabic/Persian GSUB/GPOS shaping!
    """
    ufo = _build_ufo(f"{FAMILY_NAME} Color", "Regular", 900, glyph_defs, fill_paths, features_fea)

    color_layers: Dict[str, List[Tuple[str, int]]] = {}

    for name, gdef in glyph_defs.items():
        if name == ".notdef":
            continue
        fp = fill_paths.get(name)
        if fp is None or len(fp) == 0:
            continue

        layers_for_glyph: List[Tuple[str, int]] = []

        # Layer 0 (bottom): 3D Extruded Shadow (palette index 2)
        sp = shadow_paths.get(name)
        if sp is not None and len(sp) > 0:
            s_name = f"{name}.c_shd"
            sg = ufo.newGlyph(s_name)
            sg.width = gdef.width
            draw_path_to_pen(sp, sg.getPen())
            layers_for_glyph.append((s_name, 2))

        # Layer 1 (middle): Hollow Open-Join Comic Outline + inked slits (palette index 1)
        op = outline_paths.get(name)
        if op is not None and len(op) > 0:
            o_name = f"{name}.c_out"
            og = ufo.newGlyph(o_name)
            og.width = gdef.width
            draw_path_to_pen(op, og.getPen())
            layers_for_glyph.append((o_name, 1))

        # Layer 2 (top): Solid Comic Fill (palette index 0)
        f_name = f"{name}.c_fil"
        fg = ufo.newGlyph(f_name)
        fg.width = gdef.width
        draw_path_to_pen(fp, fg.getPen())
        layers_for_glyph.append((f_name, 0))

        color_layers[name] = layers_for_glyph

    ttf = ufo2ft.compileTTF(ufo, removeOverlaps=True, overlapsBackend="pathops", inplace=False)

    # Curated CPAL palettes: (Fill, Outline, 3D Shadow) as RGBA floats in [0..1]
    def _rgba(hex_str: str) -> Tuple[float, float, float, float]:
        h = hex_str.lstrip("#")
        return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0)

    palettes = [
        # Palette 0 (Default): Vermilion Red Fill + Jet Ink Outline + Jet Ink 3D Shadow
        [_rgba("#E8312A"), _rgba("#141414"), _rgba("#141414")],
        # Palette 1: Warm Cream Fill + Jet Ink Outline + Jet Ink 3D Shadow
        [_rgba("#FEF6E9"), _rgba("#141414"), _rgba("#141414")],
        # Palette 2: Poster Yellow Fill + Jet Ink Outline + Jet Ink 3D Shadow
        [_rgba("#FFD63C"), _rgba("#141414"), _rgba("#141414")],
    ]

    ttf["CPAL"] = buildCPAL(palettes)
    ttf["COLR"] = buildCOLR(color_layers, version=0)
    return ufo, ttf


def _export_svgs(
    glyph_defs: Dict[str, GlyphDef],
    fill_paths: Dict[str, pathops.Path],
    outline_paths: Dict[str, pathops.Path],
    shadow_paths: Dict[str, pathops.Path],
) -> None:
    if SVG_DIR.exists():
        shutil.rmtree(SVG_DIR)
    SVG_DIR.mkdir(parents=True, exist_ok=True)

    for name, gdef in glyph_defs.items():
        if name in (".notdef", "space", "uni200C", "uni200D"):
            continue
        safe = name.replace(".", "_")
        w = max(gdef.width + 260, 520)
        h = 1280
        y_base = 880

        def _d(p: pathops.Path) -> str:
            if p is None or len(p) == 0:
                return ""
            return path_to_svg_d(translate(p, 130, 0), flip_y=True, y_height=y_base)

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <path d="{_d(shadow_paths[name])}" fill="{BRAND_INK}"/>
  <path d="{_d(outline_paths[name])}" fill="{BRAND_INK}"/>
  <path d="{_d(fill_paths[name])}" fill="{BRAND_FILL}"/>
</svg>
'''
        (SVG_DIR / f"{safe}.svg").write_text(svg, encoding="utf-8")


def _save_woff2(ttf_path: Path, woff2_path: Path) -> None:
    tt = TTFont(ttf_path)
    tt.flavor = "woff2"
    tt.save(woff2_path)


def main() -> None:
    print("1/5 Building Pofak v1.5 full bilingual glyph set (32 Farsi + لا + Kashida + calt + erab + English + Numbers)...")
    glyph_defs: Dict[str, GlyphDef] = {}
    glyph_defs.update(build_all_farsi_glyphs())
    glyph_defs.update(build_all_latin_glyphs())

    # A shared advance keeps mixed-script prices and tables aligned.
    digits = [g for g in glyph_defs.values() if g.unicode in range(48, 58)
              or g.unicode in range(0x06F0, 0x06FA)]
    cell = max(g.width for g in digits)
    for digit in digits:
        name = digit.name + ".tnum"
        glyph_defs[name] = GlyphDef(name, cell, translate(digit.path, (cell - digit.width) / 2, 0))

    fill_paths: Dict[str, pathops.Path] = {}
    bold_paths: Dict[str, pathops.Path] = {}
    bold_widths: Dict[str, int] = {}
    outline_paths: Dict[str, pathops.Path] = {}
    shadow_paths: Dict[str, pathops.Path] = {}
    sticker3d_paths: Dict[str, pathops.Path] = {}

    print(
        f"2/5 Running foundry-grade polish (fillet + Taubin + Schneider cubics), "
        f"Bold (-{BOLD_ERODE_RADIUS:.1f}u / -{BOLD_DOT_ERODE_RADIUS:.1f}u), Hollow Outline (+{OUTLINE_RADIUS:.0f}u), "
        f"3D Sticker, and Shadow Ribbon for {len(glyph_defs)} glyphs..."
    )
    for name, gdef in glyph_defs.items():
        if gdef.path is None or len(gdef.path) == 0:
            fill_paths[name] = pathops.Path()
            bold_paths[name] = pathops.Path()
            outline_paths[name] = pathops.Path()
            shadow_paths[name] = pathops.Path()
            sticker3d_paths[name] = pathops.Path()
            bold_widths[name] = gdef.width
            continue

        c_left = _is_left_connecting(name)
        c_right = _is_right_connecting(name)

        # Auto-safeguard: ensure connecting glyph bodies in the lower/mid join band (y in [-40, 390])
        # stay >= 34u inside connecting edges so +36u outlines NEVER stab into adjacent letters!
        raw_p = gdef.path
        adv = gdef.width
        if (c_left or c_right) and not gdef.is_mark and name != "kashida":
            mid_body = diff(raw_p, [_rect_path(-300, -2, adv + 300, JOIN_TOP + 2)])
            # Focus on the collision band y in [-40, 390] (ignore high serkesh/madda/upper dots)
            band_clip = diff(mid_body, [_rect_path(-400, 390, adv + 400, 1200), _rect_path(-400, -500, adv + 400, -40)])
            if len(band_clip) > 0:
                bx0, _by0, bx1, _by1 = path_bounds(band_clip)
                min_clear = 34.0
                dx_shift = 0
                if c_left and bx0 < min_clear:
                    dx_shift = int(round(min_clear - bx0))
                    raw_p = translate(raw_p, dx_shift, 0)
                    raw_p = union([raw_p, _rect_path(-JOIN_OVERLAP, JOIN_BOT, dx_shift + 40, JOIN_TOP)])
                    adv += dx_shift
                    bx1 += dx_shift
                if c_right and (adv - bx1) < min_clear:
                    add_r = int(round(min_clear - (adv - bx1)))
                    raw_p = union([raw_p, _rect_path(adv - 40, JOIN_BOT, adv + add_r + JOIN_OVERLAP, JOIN_TOP)])
                    adv += add_r
                gdef.width = adv

        # Foundry optical polish: concave-corner fillet + Taubin smoothing + Schneider cubics + exact join trim!
        use_fillet = 0.0 if (gdef.is_mark or name in (".notdef", "kashida")) else 11.0
        polished = polish_glyph_path(
            raw_p,
            adv=adv,
            connect_left=c_left,
            connect_right=c_right,
            join_bot=JOIN_BOT,
            join_top=JOIN_TOP,
            fillet_radius=use_fillet,
            join_overlap=float(JOIN_OVERLAP),
        )
        gdef.path = polished
        fill_paths[name] = polished

        # Smart optical Bold: gently slims letter bodies while keeping dots & marks plump!
        body_inset = BOLD_DOT_ERODE_RADIUS if gdef.is_mark else BOLD_ERODE_RADIUS
        bp = erode_path(polished, body_inset, dot_inset=BOLD_DOT_ERODE_RADIUS)
        # Keep connecting baselines exact height/trim so Bold joins are 100% flush!
        if c_left or c_right:
            bp = polish_glyph_path(
                bp,
                adv=adv,
                connect_left=c_left,
                connect_right=c_right,
                join_bot=JOIN_BOT + body_inset,
                join_top=JOIN_TOP - body_inset,
                fillet_radius=0.0,
                join_overlap=float(JOIN_OVERLAP),
            )
        extra_l = 0 if (c_left or gdef.is_mark) else (BOLD_EXTRA_TRACKING // 2)
        extra_r = 0 if (c_right or gdef.is_mark) else (BOLD_EXTRA_TRACKING // 2)
        if extra_l > 0:
            bp = translate(bp, extra_l, 0)
        bold_paths[name] = bp
        bold_widths[name] = adv + extra_l + extra_r

        # Hollow open-join Outline (100% readable standalone, ZERO lines stabbing neighbors, ZERO fill bleed!)
        outline_paths[name] = hollow_outline_path(
            polished,
            radius=OUTLINE_RADIUS,
            adv=adv,
            connect_left=c_left,
            connect_right=c_right,
            join_bot=JOIN_BOT,
            join_top=JOIN_TOP,
            inner_overlap=2.5,
        )

        # Extruded 3D Shadow Ribbon (Shadow \ Outline, cleanly trimmed at Persian joins!)
        shadow_paths[name] = colr_shadow_path(
            polished,
            outline_radius=OUTLINE_RADIUS,
            dx=SHADOW_DX,
            dy=SHADOW_DY,
            steps=SHADOW_STEPS,
            adv=adv,
            connect_left=c_left,
            connect_right=c_right,
            join_bot=JOIN_BOT,
            join_top=JOIN_TOP,
        )

        # Single-font monochrome 3D Sticker: (Outline U Shadow) \ inset(Fill) — readable everywhere!
        sticker3d_paths[name] = hollow_3d_path(
            polished,
            outline_radius=OUTLINE_RADIUS,
            dx=SHADOW_DX,
            dy=SHADOW_DY,
            steps=SHADOW_STEPS,
            adv=adv,
            connect_left=c_left,
            connect_right=c_right,
            join_bot=JOIN_BOT,
            join_top=JOIN_TOP,
            inner_overlap=2.5,
        )

        # Zero-drop sanity assertion: no visible glyph may lose its Fill, Outline, or 3D geometry!
        assert len(polished) > 0, f"Polish dropped glyph {name}"
        assert len(outline_paths[name]) > 0, f"Hollow outline dropped glyph {name}"
        assert len(sticker3d_paths[name]) > 0, f"3D sticker dropped glyph {name}"

    # Compute mark anchors & OpenType features AFTER polish/shift so every diacritic centers accurately!
    mark_glyphs, base_anchors = _compute_persian_mark_anchors(glyph_defs)
    rtl_kern = build_farsi_kern_pairs()
    ltr_kern = build_latin_kern_pairs()
    features_fea = build_features_fea(
        glyph_defs.keys(),
        rtl_kern_pairs=rtl_kern,
        ltr_kern_pairs=ltr_kern,
        mark_glyphs=mark_glyphs,
        base_anchors=base_anchors,
    )

    UFO_DIR.mkdir(parents=True, exist_ok=True)
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    # Clean old font files so no stale artifacts remain
    for old in FONT_DIR.glob("*"):
        old.unlink()

    layer_specs = [
        (FAMILY_NAME, "Regular", 900, f"{FAMILY_NAME}-Regular", fill_paths, None),
        (f"{FAMILY_NAME} Bold", "Bold", 700, f"{FAMILY_NAME}-Bold", bold_paths, bold_widths),
        (f"{FAMILY_NAME} 3D", "Regular", 900, f"{FAMILY_NAME}-3D", sticker3d_paths, None),
        (f"{FAMILY_NAME} Outline", "Regular", 900, f"{FAMILY_NAME}-Outline", outline_paths, None),
        (f"{FAMILY_NAME} Shadow", "Regular", 900, f"{FAMILY_NAME}-Shadow", shadow_paths, None),
    ]

    print("3/5 Compiling UFO, OTF, TTF, and WOFF2 binaries for all 5 monochrome fonts...")
    for fam, style, wcls, slug, lpaths, w_ov in layer_specs:
        ufo = _build_ufo(fam, style, wcls, glyph_defs, lpaths, features_fea, width_overrides=w_ov)
        ufo_path = UFO_DIR / f"{slug}.ufo"
        if ufo_path.exists():
            shutil.rmtree(ufo_path)
        ufo.save(ufo_path)

        otf_path = FONT_DIR / f"{slug}.otf"
        ttf_path = FONT_DIR / f"{slug}.ttf"
        woff2_path = FONT_DIR / f"{slug}.woff2"

        otf = ufo2ft.compileOTF(ufo, removeOverlaps=True, overlapsBackend="pathops", inplace=False)
        otf.save(otf_path)

        ttf = ufo2ft.compileTTF(ufo, removeOverlaps=True, overlapsBackend="pathops", inplace=False)
        ttf.save(ttf_path)

        _save_woff2(ttf_path, woff2_path)
        print(
            f"    -> {slug}: OTF ({otf_path.stat().st_size // 1024} KB), "
            f"TTF ({ttf_path.stat().st_size // 1024} KB), WOFF2 ({woff2_path.stat().st_size // 1024} KB)"
        )

    print("4/5 Compiling Pofak-Color (OpenType COLR/CPAL pre-stacked 3D Color Font)...")
    color_ufo, color_ttf = _build_colr_font(glyph_defs, fill_paths, outline_paths, shadow_paths, features_fea)
    color_ufo_path = UFO_DIR / f"{FAMILY_NAME}-Color.ufo"
    if color_ufo_path.exists():
        shutil.rmtree(color_ufo_path)
    color_ufo.save(color_ufo_path)

    color_ttf_path = FONT_DIR / f"{FAMILY_NAME}-Color.ttf"
    color_woff2_path = FONT_DIR / f"{FAMILY_NAME}-Color.woff2"
    color_ttf.save(color_ttf_path)
    _save_woff2(color_ttf_path, color_woff2_path)
    print(
        f"    -> {FAMILY_NAME}-Color (COLR/CPAL): "
        f"TTF ({color_ttf_path.stat().st_size // 1024} KB), WOFF2 ({color_woff2_path.stat().st_size // 1024} KB)"
    )

    print("5/5 Exporting individual layered SVGs & release ZIP bundle (v1.5)...")
    _export_svgs(glyph_defs, fill_paths, outline_paths, shadow_paths)

    for old_zip in DIST_DIR.glob("pofak-font-*.zip"):
        old_zip.unlink()

    zip_path = DIST_DIR / "pofak-font-v1.5.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ext, folder in [("otf", "OTF"), ("ttf", "TTF"), ("woff2", "WOFF2")]:
            for fpath in sorted(FONT_DIR.glob(f"*.{ext}")):
                zf.write(fpath, f"pofak-font/{folder}/{fpath.name}")
        for doc in ["OFL.txt", "README.md"]:
            dp = ROOT / doc
            if dp.exists():
                zf.write(dp, f"pofak-font/{doc}")
    print(f"    -> Packaged release zip: {zip_path} ({zip_path.stat().st_size // 1024} KB)")
    print(f"Done! {len(glyph_defs)} glyphs compiled cleanly across 6 fonts to:", DIST_DIR)


if __name__ == "__main__":
    main()
