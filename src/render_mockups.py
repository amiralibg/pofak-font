"""Print Pofaki lettering onto photographs of a poster, a record, a tote bag and a cup."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path
from typing import List, Tuple

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "dist" / "fonts"
ASSETS_DIR = ROOT / "assets"
RAW_DIR = ASSETS_DIR / "raw"

C_RED = "#E02E26"
C_CREAM = "#FDF4E3"
C_YELLOW = "#FFD63C"
C_INK = "#161413"


def _shape_svg(
    ttf_path: Path,
    text: str,
    fill_color: str,
    scale: float,
    x_center: float,
    y_baseline: float,
    direction: str = "rtl",
    script: str = "arab",
    language: str = "fa",
) -> Tuple[str, float]:
    face = hb.Face(ttf_path.read_bytes())
    hf = hb.Font(face)
    tt = TTFont(ttf_path)
    gs = tt.getGlyphSet()
    go = tt.getGlyphOrder()

    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    buf.script = script
    buf.language = language
    hb.shape(hf, buf)

    tot = sum(p.x_advance for p in buf.glyph_positions) * scale
    x = x_center - tot * 0.5
    parts: List[str] = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gn = go[info.codepoint]
        pen = SVGPathPen(gs)
        gs[gn].draw(pen)
        d = pen.getCommands()
        gx = x + pos.x_offset * scale
        gy = y_baseline - pos.y_offset * scale
        if d:
            parts.append(
                f'<path d="{d}" fill="{fill_color}" '
                f'transform="translate({gx:.2f},{gy:.2f}) scale({scale:.5f},{-scale:.5f})"/>'
            )
        x += pos.x_advance * scale
    return "\n".join(parts), tot


def _layered_svg(
    text: str,
    scale: float,
    cx: float,
    y: float,
    fill: str = C_RED,
    outline: str = C_INK,
    shadow: str = C_INK,
    direction: str = "rtl",
    script: str = "arab",
    language: str = "fa",
) -> str:
    reg = FONT_DIR / "Pofaki-Regular.ttf"
    out = FONT_DIR / "Pofaki-Outline.ttf"
    shd = FONT_DIR / "Pofaki-Shadow.ttf"
    gs, _ = _shape_svg(shd, text, shadow, scale, cx, y, direction, script, language)
    go, _ = _shape_svg(out, text, outline, scale, cx, y, direction, script, language)
    gf, _ = _shape_svg(reg, text, fill, scale, cx, y, direction, script, language)
    return "\n".join([gs, go, gf])


def _render_svg_rgba(svg_str: str, w: int, h: int, tmp_name: str) -> Image.Image:
    tmp_svg = ASSETS_DIR / f"_tmp_{tmp_name}.svg"
    tmp_png = ASSETS_DIR / f"_tmp_{tmp_name}.png"
    tmp_svg.write_text(svg_str, encoding="utf-8")
    subprocess.run(
        ["magick", "-background", "none", "-density", "96", str(tmp_svg), "-resize", f"{w}x{h}!", str(tmp_png)],
        check=True,
    )
    im = Image.open(tmp_png).convert("RGBA")
    tmp_svg.unlink(missing_ok=True)
    tmp_png.unlink(missing_ok=True)
    return im


def _star(cx: float, cy: float, r: float, color: str = C_INK) -> str:
    ri = r * 0.28
    pts = [
        (cx, cy - r), (cx + ri, cy - ri), (cx + r, cy), (cx + ri, cy + ri),
        (cx, cy + r), (cx - ri, cy + ri), (cx - r, cy), (cx - ri, cy - ri),
    ]
    return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{color}"/>'


def _composite_realistic_print(
    base_img: Image.Image,
    art_rgba: Image.Image,
    box: Tuple[int, int, int, int],
    ink_opacity: float = 0.94,
    light_strength: float = 0.85,
    grain_strength: float = 0.28,
) -> Image.Image:
    """Blend crisp vector artwork physically into a photograph's real lighting, shadows, and surface grain."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    art = art_rgba.resize((bw, bh), Image.Resampling.LANCZOS)
    bg_crop = base_img.crop(box).convert("RGB")

    # Compute normalized surface luminance map (captures tree shadows, wrinkles, canvas weave, cup shading!)
    gray = bg_crop.convert("L")
    # Local high-pass texture (wrinkles & woven grain)
    blurred = gray.filter(ImageFilter.GaussianBlur(radius=6))
    # Median brightness of the printable surface so lit areas stay ~1.0 and shadows naturally darken ink
    hist = gray.histogram()
    total = bw * bh
    acc = 0
    ref_lum = 200.0
    for val, cnt in enumerate(hist):
        acc += cnt
        if acc >= total * 0.68:
            ref_lum = max(110.0, float(val))
            break

    art_px = art.load()
    bg_px = bg_crop.load()
    g_px = gray.load()
    b_px = blurred.load()

    out_crop = bg_crop.copy()
    o_px = out_crop.load()

    for y in range(bh):
        for x in range(bw):
            ar, ag, ab, aa = art_px[x, y]
            if aa == 0:
                continue
            alpha = (aa / 255.0) * ink_opacity

            # Smooth lighting factor from real surface luminance (shadows darken printed ink naturally)
            lum_ratio = g_px[x, y] / ref_lum
            light = 1.0 + (lum_ratio - 1.0) * light_strength
            light = max(0.45, min(1.12, light))

            # High-frequency micro-texture (paper fibers, wheatpaste creases, cotton canvas weave)
            micro = (g_px[x, y] - b_px[x, y]) * grain_strength

            pr = max(0, min(255, int(round(ar * light + micro))))
            pg = max(0, min(255, int(round(ag * light + micro))))
            pb = max(0, min(255, int(round(ab * light + micro))))

            # Slight warm matte ink lift on pure black so it looks like real silkscreen ink, not digital #000
            if ar < 30 and ag < 30 and ab < 30:
                pr = min(255, pr + 10)
                pg = min(255, pg + 8)
                pb = min(255, pb + 7)

            br, bg_c, bb = bg_px[x, y]
            o_px[x, y] = (
                int(round(br * (1.0 - alpha) + pr * alpha)),
                int(round(bg_c * (1.0 - alpha) + pg * alpha)),
                int(round(bb * (1.0 - alpha) + pb * alpha)),
            )

    res = base_img.copy()
    res.paste(out_crop, (x0, y0))
    return res


def _cylindrical_warp_rgba(im: Image.Image, sag_px: float = 16.0) -> Image.Image:
    """Wrap artwork gently onto a tapered cylindrical coffee cup surface."""
    w, h = im.size
    out = Image.new("RGBA", (w, h + int(sag_px * 2)), (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    cx = w * 0.5
    for y in range(out.size[1]):
        for x in range(w):
            # Normalized horizontal [-1, 1]
            u = (x - cx) / max(1.0, cx)
            # Subtle horizontal foreshortening near cup edges + gentle downward arc in center
            if abs(u) > 0.98:
                continue
            sx = cx + (math.asin(max(-0.98, min(0.98, u * 0.92))) / math.asin(0.92)) * cx
            # Taper slightly narrower toward bottom of cup
            v_norm = y / max(1.0, h)
            taper = 1.0 + 0.08 * (v_norm - 0.5)
            sx = cx + (sx - cx) * taper
            sy = y - sag_px * (1.0 - u * u)
            ix, iy = int(round(sx)), int(round(sy))
            if 0 <= ix < w and 0 <= iy < h:
                dst[x, y] = src[ix, iy]
    return out


# ---------------------------------------------------------------------------
# 1. TEHRAN STREET WHEATPASTE POSTER
# ---------------------------------------------------------------------------

def render_wheatpaste_mockup() -> Path:
    base = Image.open(RAW_DIR / "scene_wheatpaste.jpg").convert("RGB")
    # Printable yellow paper bounds: (160, 184, 704, 966) -> 544 x 782
    W, H = 1088, 1564
    reg = FONT_DIR / "Pofaki-Regular.ttf"
    bld = FONT_DIR / "Pofaki-Bold.ttf"
    f3d = FONT_DIR / "Pofaki-3D.ttf"

    elems = [
        # Bold silkscreen poster border frame
        f'<rect x="52" y="56" width="{W-104}" height="{H-112}" rx="42" fill="none" stroke="{C_INK}" stroke-width="14"/>',
        # Top pill badge
        f'<rect x="174" y="116" width="740" height="106" rx="53" fill="{C_INK}"/>',
        f'<rect x="164" y="106" width="740" height="106" rx="53" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="9"/>',
        _shape_svg(bld, "«فونت آزاد فارسی و انگلیسی»", C_RED, 0.064, W / 2 - 4, 182)[0],
        # Heroic Pofaki centerpiece!
        _layered_svg("پُفَکی!", 0.275, W / 2, 540, fill=C_RED),
        # Bold Persian statement
        _layered_svg("عشق، آرامش", 0.145, W / 2, 790, fill=C_CREAM),
        _layered_svg("و خوشحالی!", 0.145, W / 2, 975, fill=C_RED),
        # Graphic divider + stars
        f'<rect x="120" y="1078" width="{W-240}" height="7" rx="3" fill="{C_INK}"/>',
        _star(168, 355, 32, C_INK),
        _star(916, 465, 28, C_RED),
        _star(174, 935, 24, C_INK),
        # Hollow 3D English + Year
        _shape_svg(f3d, "POFAKI TYPE", C_INK, 0.125, W / 2, 1235, direction="ltr", script="latn", language="en")[0],
        # Bottom dark ticket strip (Persian RTL on right + Year LTR on left — 100% proper BiDi!)
        f'<rect x="116" y="1312" width="{W-232}" height="102" rx="51" fill="{C_INK}"/>',
        _shape_svg(bld, "تهران · گرافیک و تایپوگرافی", C_YELLOW, 0.056, W / 2 + 95, 1384)[0],
        _shape_svg(bld, "۱۴۰۵ ·", C_CREAM, 0.056, 240, 1384, direction="ltr", script="arab", language="fa")[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "\n".join(elems) + "</svg>"
    art = _render_svg_rgba(svg, W, H, "wheatpaste")
    res = _composite_realistic_print(base, art, (160, 184, 704, 966), ink_opacity=0.95, light_strength=0.92, grain_strength=0.35)
    out = ASSETS_DIR / "mockup-wheatpaste.jpg"
    res.save(out, quality=90, optimize=True)
    return out


# ---------------------------------------------------------------------------
# 2. INDIE VINYL RECORD SLEEVE
# ---------------------------------------------------------------------------

def render_vinyl_mockup() -> Path:
    base = Image.open(RAW_DIR / "scene_vinyl.jpg").convert("RGB")
    # Detect exact left edge of yellow vinyl jacket cleanly at y=512
    px = base.load()
    xs = [x for x in range(10, 720) if px[x, 512][0] - px[x, 512][2] > 95 and px[x, 512][0] > 180]
    ys = [y for y in range(100, 920) if px[360, y][0] - px[360, y][2] > 95 and px[360, y][0] > 180]
    box = (min(xs), min(ys), max(xs), max(ys))

    W, H = 1200, 1200
    bld = FONT_DIR / "Pofaki-Bold.ttf"
    f3d = FONT_DIR / "Pofaki-3D.ttf"

    elems = [
        # Minimal editorial record-sleeve frame
        f'<rect x="58" y="58" width="{W-116}" height="{H-116}" rx="34" fill="none" stroke="{C_INK}" stroke-width="11"/>',
        # Top catalog header (proper LTR for English & Persian year!)
        _shape_svg(bld, "SIDE A · 33 RPM", C_INK, 0.044, 290, 148, direction="ltr", script="latn", language="en")[0],
        _shape_svg(bld, "۱۴۰۵", C_RED, 0.068, 995, 152, direction="ltr", script="arab", language="fa")[0],
        f'<rect x="94" y="192" width="{W-188}" height="6" rx="3" fill="{C_INK}"/>',
        # Giant Persian album title!
        _layered_svg("چراغِ", 0.235, W / 2, 470, fill=C_RED),
        _layered_svg("صبح و شب", 0.178, W / 2, 705, fill=C_CREAM),
        # Subtle sparkle & English imprint in Pofaki-3D!
        _star(178, 400, 26, C_INK),
        _star(1020, 620, 28, C_RED),
        _shape_svg(f3d, "POFAKI SOUND", C_INK, 0.112, W / 2, 920, direction="ltr", script="latn", language="en")[0],
        # Bottom record label strip (separate LTR English & RTL Persian!)
        f'<rect x="112" y="998" width="{W-224}" height="88" rx="44" fill="{C_INK}"/>',
        _shape_svg(bld, "TEHRAN · OPEN SOURCE", C_YELLOW, 0.044, 455, 1058, direction="ltr", script="latn", language="en")[0],
        _shape_svg(bld, "تهران", C_CREAM, 0.054, 920, 1060)[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "\n".join(elems) + "</svg>"
    art = _render_svg_rgba(svg, W, H, "vinyl")
    res = _composite_realistic_print(base, art, box, ink_opacity=0.94, light_strength=0.88, grain_strength=0.30)
    out = ASSETS_DIR / "mockup-vinyl.jpg"
    res.save(out, quality=90, optimize=True)
    return out


# ---------------------------------------------------------------------------
# 3. ARTISAN SCREENPRINTED CANVAS TOTE BAG
# ---------------------------------------------------------------------------

def render_tote_mockup() -> Path:
    base = Image.open(RAW_DIR / "scene_tote.jpg").convert("RGB")
    # Printable center area of canvas tote: x=205..659 (w=454), y=492..946 (h=454)
    box = (205, 492, 659, 946)
    W, H = 1100, 1100
    bld = FONT_DIR / "Pofaki-Bold.ttf"
    out_f = FONT_DIR / "Pofaki-Outline.ttf"

    elems = [
        # Bold Risograph / screenprint composition
        _layered_svg("پُفَکی!", 0.295, W / 2, 345, fill=C_RED),
        _shape_svg(out_f, "گرافیکِ آزاد", C_INK, 0.155, W / 2, 590)[0],
        f'<rect x="150" y="670" width="{W-300}" height="9" rx="4" fill="{C_INK}"/>',
        _layered_svg("POFAKI", 0.145, W / 2, 855, fill=C_YELLOW, direction="ltr", script="latn", language="en"),
        _shape_svg(bld, "TEHRAN · SIL OFL 1.1 · ۱۴۰۵", C_INK, 0.046, W / 2, 975, direction="ltr", script="latn", language="en")[0],
        _star(140, 220, 28, C_INK),
        _star(960, 290, 24, C_RED),
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "\n".join(elems) + "</svg>"
    art = _render_svg_rgba(svg, W, H, "tote")
    res = _composite_realistic_print(base, art, box, ink_opacity=0.90, light_strength=0.95, grain_strength=0.48)
    out = ASSETS_DIR / "mockup-tote.jpg"
    res.save(out, quality=90, optimize=True)
    return out


# ---------------------------------------------------------------------------
# 4. ARTISAN CAFÉ TAKEAWAY CUP (WITH CYLINDRICAL WRAP & SHADING!)
# ---------------------------------------------------------------------------

def render_cup_mockup() -> Path:
    base = Image.open(RAW_DIR / "scene_cup.jpg").convert("RGB")
    # Printable cup face: x=382..642 (w=260, centered on 512), y=476..692 (h=216)
    W, H = 900, 720
    bld = FONT_DIR / "Pofaki-Bold.ttf"
    reg = FONT_DIR / "Pofaki-Regular.ttf"

    elems = [
        # Warm yellow pill stamp badge on cup
        f'<rect x="76" y="72" width="{W-152}" height="310" rx="155" fill="{C_INK}"/>',
        f'<rect x="64" y="60" width="{W-152}" height="310" rx="155" fill="{C_YELLOW}" stroke="{C_INK}" stroke-width="14"/>',
        _layered_svg("کافه پُفَکی!", 0.165, W / 2 - 4, 265, fill=C_RED),
        _shape_svg(reg, "قهوه و گفتگو", C_INK, 0.105, W / 2, 512)[0],
        _shape_svg(bld, "TEHRAN ROAST · ۱۴۰۵", C_RED, 0.056, W / 2, 620, direction="ltr", script="latn", language="en")[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">' + "\n".join(elems) + "</svg>"
    art = _render_svg_rgba(svg, W, H, "cup")
    warped = _cylindrical_warp_rgba(art, sag_px=26.0)
    res = _composite_realistic_print(base, warped, (376, 468, 646, 696), ink_opacity=0.92, light_strength=0.96, grain_strength=0.32)
    out = ASSETS_DIR / "mockup-cup.jpg"
    res.save(out, quality=90, optimize=True)
    return out


def _normalize_existing_posters() -> None:
    """Ensure all PNG posters are crisp web-safe 8-bit RGB PNGs (fixes 16-bit RGBA decoding issues)."""
    for name in ["poster-bilingual.png", "poster-farsi.png", "poster-layers.png", "hero-banner.png"]:
        p = ASSETS_DIR / name
        if p.exists():
            Image.open(p).convert("RGB").save(p, optimize=True)


def main() -> None:
    p1 = render_wheatpaste_mockup()
    p2 = render_vinyl_mockup()
    p3 = render_tote_mockup()
    p4 = render_cup_mockup()
    _normalize_existing_posters()
    print("Generated 4 real-world mockups:", p1, p2, p3, p4)


if __name__ == "__main__":
    main()
