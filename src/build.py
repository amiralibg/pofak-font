"""Master compiler for Pofak Bilingual Display v1.1 (Regular/Black + Bold Text + Outline + 3D Shadow)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Dict, Tuple

import pathops
import ufo2ft
import ufoLib2
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import (
    ASCENDER,
    BOLD_ERODE_RADIUS,
    BOLD_EXTRA_TRACKING,
    BRAND_FILL,
    BRAND_INK,
    DESCENDER,
    DESIGNER,
    FAMILY_NAME,
    LINE_GAP,
    OUTLINE_RADIUS,
    SHADOW_DX,
    SHADOW_DY,
    SHADOW_STEPS,
    UPM,
    X_HEIGHT,
)
from geometry import (
    dilate_path,
    draw_path_to_pen,
    erode_path,
    extrude_shadow_path,
    path_bounds,
    path_to_svg_d,
    translate,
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

    persian_prefixes = set(PERSIAN_LETTERS.keys()) | {"lam_alef", "lam_alefMadda", "kashida"}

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
        # Safely clear letterforms & dots while sitting snug!
        top_y = int(round(max(ymax + 56, 425)))
        bot_y = int(round(min(ymin - 56, -72)))
        base_anchors[name] = ((cx, top_y), (cx, bot_y))

    return mark_glyphs, base_anchors


def _is_left_connecting(gname: str) -> bool:
    return gname.endswith(".init") or gname.endswith(".medi") or gname.endswith(".init.calt") or gname == "kashida"


def _is_right_connecting(gname: str) -> bool:
    return gname.endswith(".medi") or gname.endswith(".fina") or gname == "kashida"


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
    font.info.familyName = family_name
    font.info.styleName = style_name
    font.info.versionMajor = 1
    font.info.versionMinor = 100
    font.info.copyright = f"Copyright 2026 {DESIGNER} (SIL Open Font License 1.1)"
    font.info.openTypeNameDesigner = DESIGNER
    font.info.openTypeNameLicense = "SIL Open Font License, Version 1.1"
    font.info.openTypeNameLicenseURL = "https://openfontlicense.org/"

    font.info.unitsPerEm = UPM
    font.info.ascender = ASCENDER
    font.info.descender = DESCENDER
    font.info.capHeight = 675
    font.info.xHeight = X_HEIGHT

    # Identical vertical metrics across all layers & weights for exact alignment
    font.info.openTypeHheaAscender = ASCENDER + 140
    font.info.openTypeHheaDescender = DESCENDER - 120
    font.info.openTypeHheaLineGap = LINE_GAP
    font.info.openTypeOS2TypoAscender = ASCENDER + 140
    font.info.openTypeOS2TypoDescender = DESCENDER - 120
    font.info.openTypeOS2TypoLineGap = LINE_GAP
    font.info.openTypeOS2WinAscent = ASCENDER + 180
    font.info.openTypeOS2WinDescent = abs(DESCENDER - 160)
    font.info.openTypeOS2WeightClass = weight_class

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
    print("1/4 Building Pofak v1.1 full bilingual glyph set (32 Farsi + لا + Kashida + calt + erab + English + Numbers)...")
    glyph_defs: Dict[str, GlyphDef] = {}
    glyph_defs.update(build_all_farsi_glyphs())
    glyph_defs.update(build_all_latin_glyphs())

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

    fill_paths: Dict[str, pathops.Path] = {}
    bold_paths: Dict[str, pathops.Path] = {}
    bold_widths: Dict[str, int] = {}
    outline_paths: Dict[str, pathops.Path] = {}
    shadow_paths: Dict[str, pathops.Path] = {}

    print(f"2/4 Generating Bold (-{BOLD_ERODE_RADIUS:.0f}u), Outline (+{OUTLINE_RADIUS:.0f}u), and 3D Shadow layers for {len(glyph_defs)} glyphs...")
    for name, gdef in glyph_defs.items():
        fill_paths[name] = gdef.path
        if gdef.path is None or len(gdef.path) == 0:
            bold_paths[name] = pathops.Path()
            outline_paths[name] = pathops.Path()
            shadow_paths[name] = pathops.Path()
            bold_widths[name] = gdef.width
        else:
            # Companion Bold text weight: slimmer strokes + wider open counters!
            # Keep marks slightly less eroded so diacritics stay crisp
            inset = BOLD_ERODE_RADIUS * (0.55 if gdef.is_mark else 1.0)
            bp = erode_path(gdef.path, inset)
            # Only add extra breathing tracking on non-connecting edges so connected Persian joins NEVER break!
            extra_l = 0 if _is_left_connecting(name) else (BOLD_EXTRA_TRACKING // 2)
            extra_r = 0 if _is_right_connecting(name) else (BOLD_EXTRA_TRACKING // 2)
            if gdef.is_mark:
                extra_l = extra_r = 0
            if extra_l > 0:
                bp = translate(bp, extra_l, 0)
            bold_paths[name] = bp
            bold_widths[name] = gdef.width + extra_l + extra_r

            outline_paths[name] = dilate_path(gdef.path, OUTLINE_RADIUS)
            shadow_paths[name] = extrude_shadow_path(
                gdef.path,
                outline_radius=OUTLINE_RADIUS,
                dx=SHADOW_DX,
                dy=SHADOW_DY,
                steps=SHADOW_STEPS,
            )

    UFO_DIR.mkdir(parents=True, exist_ok=True)
    FONT_DIR.mkdir(parents=True, exist_ok=True)

    layer_specs = [
        (FAMILY_NAME, "Regular", 900, f"{FAMILY_NAME}-Regular", fill_paths, None),
        (f"{FAMILY_NAME} Text", "Bold", 700, f"{FAMILY_NAME}-Bold", bold_paths, bold_widths),
        (f"{FAMILY_NAME} Outline", "Regular", 900, f"{FAMILY_NAME}-Outline", outline_paths, None),
        (f"{FAMILY_NAME} Shadow", "Regular", 900, f"{FAMILY_NAME}-Shadow", shadow_paths, None),
    ]

    print("3/4 Compiling UFO, OTF, TTF, and WOFF2 binaries for all 4 family fonts...")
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
        print(f"    -> {slug}: OTF ({otf_path.stat().st_size // 1024} KB), TTF ({ttf_path.stat().st_size // 1024} KB), WOFF2 ({woff2_path.stat().st_size // 1024} KB)")

    print("4/4 Exporting individual layered SVGs & release ZIP bundle...")
    _export_svgs(glyph_defs, fill_paths, outline_paths, shadow_paths)

    # Package clean downloadable release ZIP (OTF + TTF + WOFF2 + OFL.txt + README.md)
    import zipfile
    zip_path = DIST_DIR / "pofak-font-v1.3.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for ext, folder in [("otf", "OTF"), ("ttf", "TTF"), ("woff2", "WOFF2")]:
            for fpath in sorted(FONT_DIR.glob(f"*.{ext}")):
                zf.write(fpath, f"pofak-font/{folder}/{fpath.name}")
        for doc in ["OFL.txt", "README.md"]:
            dp = ROOT / doc
            if dp.exists():
                zf.write(dp, f"pofak-font/{doc}")
    print(f"    -> Packaged release zip: {zip_path} ({zip_path.stat().st_size // 1024} KB)")
    print(f"Done! {len(glyph_defs)} glyphs compiled cleanly across 4 fonts to:", DIST_DIR)


if __name__ == "__main__":
    main()
