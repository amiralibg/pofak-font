"""Render Pofaki specimen posters, social artwork and layer diagrams."""

from __future__ import annotations

import base64
import math
import subprocess
from pathlib import Path
from typing import List, Tuple

import uharfbuzz as hb
from resvg_py import svg_to_bytes
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "dist" / "fonts"
ASSETS_DIR = ROOT / "assets"
RAW_DIR = ASSETS_DIR / "raw"

# Exact palette matched to our custom rubber-hose mascot artwork!
C_YELLOW = "#FFD63C"
C_CREAM = "#FEF6E9"
C_RED = "#E8312A"
C_INK = "#141414"
C_DARK = "#16161B"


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
    *,
    separate_dots: bool = False,
) -> Tuple[str, float]:
    face = hb.Face(ttf_path.read_bytes())
    hb_font = hb.Font(face)
    tt = TTFont(ttf_path)
    gs = tt.getGlyphSet()
    gorder = tt.getGlyphOrder()

    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    buf.script = script
    buf.language = language
    hb.shape(hb_font, buf, {"ss01": separate_dots})

    infos = buf.glyph_infos
    positions = buf.glyph_positions
    total_px = sum(p.x_advance for p in positions) * scale
    cx = x_center - total_px * 0.5
    parts: List[str] = []
    for info, pos in zip(infos, positions):
        gname = gorder[info.codepoint]
        pen = SVGPathPen(gs)
        gs[gname].draw(pen)
        d = pen.getCommands()
        gx = cx + pos.x_offset * scale
        gy = y_baseline - pos.y_offset * scale
        if d:
            parts.append(
                f'<path d="{d}" fill="{fill_color}" '
                f'transform="translate({gx:.2f},{gy:.2f}) scale({scale:.5f},{-scale:.5f})"/>'
            )
        cx += pos.x_advance * scale
    return "\n".join(parts), total_px


def _layered(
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
    *,
    separate_dots: bool = False,
) -> str:
    reg = FONT_DIR / "Pofaki-Regular.ttf"
    out = FONT_DIR / "Pofaki-Outline.ttf"
    shd = FONT_DIR / "Pofaki-Shadow.ttf"
    g_s, _ = _shape_svg(shd, text, shadow, scale, cx, y, direction, script, language, separate_dots=separate_dots)
    g_o, _ = _shape_svg(out, text, outline, scale, cx, y, direction, script, language, separate_dots=separate_dots)
    g_f, _ = _shape_svg(reg, text, fill, scale, cx, y, direction, script, language, separate_dots=separate_dots)
    return "\n".join([g_s, g_o, g_f])


def _svg_to_png(svg_str: str, png_path: Path, tmp_svg: Path) -> None:
    tmp_svg.write_text(svg_str, encoding="utf-8")
    subprocess.run(["magick", "-density", "96", str(tmp_svg), str(png_path)], check=True)
    tmp_svg.unlink(missing_ok=True)


def _halftone_dots_svg(x0: int, y0: int, w: int, h: int, step: int = 26, r: float = 2.6, color: str = "#141414", opacity: float = 0.12) -> str:
    dots: List[str] = [f'<g fill="{color}" opacity="{opacity}">']
    for y in range(y0, y0 + h, step):
        offset = (step // 2) if ((y // step) % 2) else 0
        for x in range(x0 + offset, x0 + w, step):
            dots.append(f'<circle cx="{x}" cy="{y}" r="{r}"/>')
    dots.append("</g>")
    return "\n".join(dots)


def _star_svg(cx: float, cy: float, r: float, color: str = C_INK) -> str:
    ri = r * 0.28
    pts = [
        (cx, cy - r), (cx + ri, cy - ri), (cx + r, cy), (cx + ri, cy + ri),
        (cx, cy + r), (cx - ri, cy + ri), (cx - r, cy), (cx - ri, cy - ri),
    ]
    pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{pstr}" fill="{color}"/>'


# ---------------------------------------------------------------------------
# 1. HERO BANNER (1600 x 820) — GitHub README Hero & Social Preview
# ---------------------------------------------------------------------------

def render_hero_banner() -> Path:
    W, H = 1600, 820
    elems = [
        f'<rect width="{W}" height="{H}" fill="{C_YELLOW}"/>',
        _halftone_dots_svg(30, 30, W - 60, H - 60, step=28, r=2.6, opacity=0.10),
        # Crisp bold graphic border frame
        f'<rect x="28" y="28" width="{W-56}" height="{H-56}" rx="42" fill="none" stroke="{C_INK}" stroke-width="10"/>',
        # Decorative cream burst pill behind mascot on left
        f'<circle cx="345" cy="410" r="268" fill="{C_YELLOW}" stroke="{C_INK}" stroke-width="8" stroke-dasharray="18 14"/>',
        # Cream tag pill on top right
        f'<rect x="742" y="96" width="664" height="92" rx="46" fill="{C_INK}"/>',
        f'<rect x="734" y="88" width="664" height="92" rx="46" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="7"/>',
        # Red badge pill bottom right
        f'<rect x="748" y="624" width="652" height="84" rx="42" fill="{C_INK}"/>',
        f'<rect x="740" y="616" width="652" height="84" rx="42" fill="{C_INK}" stroke="{C_INK}" stroke-width="6"/>',
        # Sparkles
        _star_svg(695, 195, 28, C_RED),
        _star_svg(1465, 290, 24, C_INK),
        _star_svg(1445, 560, 20, C_RED),
        _star_svg(660, 625, 22, C_INK),
        # Real HarfBuzz-rendered Pofaki Typography!
        _layered("«فونت آزاد فارسی و انگلیسی»", 0.068, 1066, 152, fill=C_RED),
        _layered("پُفَکی!", 0.245, 1066, 396, fill=C_RED),
        _layered("POFAKI 2026", 0.130, 1066, 566, fill=C_CREAM, direction="ltr", script="latn", language="en"),
        _shape_svg(FONT_DIR / "Pofaki-Bold.ttf", "SIL OFL 1.1 · 379 GLYPHS · 6 FONTS · COLR 3D", C_YELLOW, 0.032, 1066, 668, direction="ltr", script="latn", language="en")[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>"
    out_png = ASSETS_DIR / "hero-banner.png"
    _svg_to_png(svg, out_png, ASSETS_DIR / "_tmp_hero.svg")

    # Seamlessly composite our custom red puffy mascot on the left!
    canvas = Image.open(out_png).convert("RGBA")
    mascot = Image.open(RAW_DIR / "mascot_puff.jpg").convert("RGBA")
    # Crop slightly to keep mascot crisp and large, resize to 500x500
    w_m, h_m = mascot.size
    m_crop = mascot.crop((int(w_m * 0.10), int(h_m * 0.08), int(w_m * 0.90), int(h_m * 0.90))).resize((470, 470), Image.Resampling.LANCZOS)
    # Circular soft mask so mascot blends cleanly inside the yellow medallion
    mask = Image.new("L", (470, 470), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse((8, 8, 462, 462), fill=255)
    canvas.paste(m_crop, (110, 175), mask)
    canvas.convert("RGB").save(out_png, optimize=True)
    return out_png


# ---------------------------------------------------------------------------
# 2. FARSI GRAPHIC POSTER (1280 x 1620)
# ---------------------------------------------------------------------------

def render_farsi_poster() -> Path:
    W, H = 1280, 1620
    elems = [
        f'<rect width="{W}" height="{H}" fill="{C_RED}"/>',
        _halftone_dots_svg(32, 32, W - 64, H - 64, step=26, r=2.6, color="#141414", opacity=0.12),
        f'<rect x="32" y="32" width="{W-64}" height="{H-64}" rx="48" fill="none" stroke="{C_INK}" stroke-width="10"/>',
        # Giant Warm Yellow main poster card with hard comic shadow
        f'<rect x="92" y="216" width="1112" height="960" rx="52" fill="{C_INK}"/>',
        f'<rect x="78" y="202" width="1112" height="960" rx="52" fill="{C_YELLOW}" stroke="{C_INK}" stroke-width="9"/>',
        # Top Cream ribbon badge
        f'<rect x="278" y="88" width="740" height="104" rx="52" fill="{C_INK}"/>',
        f'<rect x="268" y="78" width="740" height="104" rx="52" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="8"/>',
        # Cream circular medallion for our Peace-Hand mascot!
        f'<circle cx="1055" cy="1008" r="154" fill="{C_INK}"/>',
        f'<circle cx="1045" cy="998" r="154" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="8"/>',
        # Bottom Cream specimen strip
        f'<rect x="92" y="1216" width="1112" height="328" rx="44" fill="{C_INK}"/>',
        f'<rect x="78" y="1202" width="1112" height="328" rx="44" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="9"/>',
        # Corner stars
        _star_svg(155, 290, 26, C_INK),
        _star_svg(1115, 295, 26, C_RED),
        _star_svg(160, 1080, 22, C_RED),
        # Real Pofaki Farsi Typography!
        _layered("«تایپوگرافیِ آزادِ فارسی!»", 0.082, 638, 152, fill=C_RED),
        _layered("عشق، آرامش", 0.175, 634, 412, fill=C_RED),
        _layered("و خوشحالی!", 0.175, 634, 612, fill=C_CREAM),
        _layered("چراغِ صبح و شب", 0.132, 540, 812, fill=C_RED),
        _layered("ســلام، تــهران!", 0.128, 515, 990, fill=C_CREAM),
        # Bottom strip: Bold Text weight + Persian digits + Kashida/diacritics showcase
        _layered("۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹ ٪", 0.094, 634, 1322, fill=C_RED),
        _shape_svg(FONT_DIR / "Pofaki-Bold.ttf", "«تئو» گفت: ببین، شیرینی و پشتیبانیِ پُفَکیِ مَحَبَّت!", C_INK, 0.068, 634, 1456)[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>"
    out_png = ASSETS_DIR / "poster-farsi.png"
    _svg_to_png(svg, out_png, ASSETS_DIR / "_tmp_farsi.svg")

    # Composite white-gloved peace hand mascot seamlessly inside the cream medallion!
    canvas = Image.open(out_png).convert("RGBA")
    hand = Image.open(RAW_DIR / "mascot_hand.jpg").convert("RGBA")
    wh, hh = hand.size
    h_crop = hand.crop((int(wh * 0.16), int(hh * 0.14), int(wh * 0.84), int(hh * 0.86))).resize((266, 266), Image.Resampling.LANCZOS)
    mask = Image.new("L", (266, 266), 0)
    ImageDraw.Draw(mask).ellipse((4, 4, 262, 262), fill=255)
    canvas.paste(h_crop, (912, 865), mask)
    canvas.convert("RGB").save(out_png, optimize=True)
    return out_png


# ---------------------------------------------------------------------------
# 3. BILINGUAL SPECIMEN POSTER (1280 x 1540) — Dark Editorial + Yellow + Red + Cream
# ---------------------------------------------------------------------------

def render_bilingual_poster() -> Path:
    W, H = 1280, 1540
    elems = [
        f'<rect width="{W}" height="{H}" fill="{C_DARK}"/>',
        _halftone_dots_svg(32, 32, W - 64, H - 64, step=28, r=2.2, color="#FEF6E9", opacity=0.07),
        f'<rect x="30" y="30" width="{W-60}" height="{H-60}" rx="46" fill="none" stroke="{C_YELLOW}" stroke-width="8"/>',
        # Top Red header banner
        f'<rect x="86" y="88" width="1122" height="390" rx="44" fill="{C_INK}"/>',
        f'<rect x="74" y="76" width="1122" height="390" rx="44" fill="{C_YELLOW}" stroke="{C_INK}" stroke-width="8"/>',
        # Cream alphabet specimen block
        f'<rect x="86" y="516" width="1122" height="944" rx="44" fill="{C_INK}"/>',
        f'<rect x="74" y="504" width="1122" height="944" rx="44" fill="{C_CREAM}" stroke="{C_INK}" stroke-width="8"/>',
        # Accent divider bar
        f'<line x1="130" y1="1018" x2="1140" y2="1018" stroke="{C_INK}" stroke-width="5" stroke-dasharray="14 10"/>',
        # Hero bilingual headline (shape RTL Farsi and LTR English cleanly side by side!)
        _layered("POFAKI BILINGUAL", 0.126, 635, 224, fill=C_RED, direction="ltr", script="latn", language="en"),
        _layered("فارسی", 0.118, 305, 386, fill=C_CREAM, direction="rtl", script="arab", language="fa"),
        _layered("+ English 2026!", 0.106, 775, 386, fill=C_CREAM, direction="ltr", script="latn", language="en"),
        # Uppercase, Lowercase, Western Digits
        _layered("ABCDEFGHIJKLM", 0.102, 635, 646, fill=C_RED, direction="ltr", script="latn", language="en"),
        _layered("NOPQRSTUVWXYZ", 0.102, 635, 774, fill=C_RED, direction="ltr", script="latn", language="en"),
        _shape_svg(FONT_DIR / "Pofaki-Regular.ttf", "abcdefghijklm · nopqrstuvwxyz", C_INK, 0.062, 635, 886, direction="ltr", script="latn", language="en")[0],
        _shape_svg(FONT_DIR / "Pofaki-Bold.ttf", "0123456789  & @ # % + - / ( ) ? ! : . ,", C_RED, 0.058, 635, 972, direction="ltr", script="latn", language="en")[0],
        # Full 32-letter Farsi + Black vs Bold Text comparison
        _shape_svg(FONT_DIR / "Pofaki-Regular.ttf", "آ ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض", C_INK, 0.068, 635, 1126)[0],
        _shape_svg(FONT_DIR / "Pofaki-Regular.ttf", "ط ظ ع غ ف ق ک گ ل م ن و ه ی لا", C_INK, 0.068, 635, 1228)[0],
        _shape_svg(FONT_DIR / "Pofaki-Bold.ttf", "پفکی بولد: وزن سبک‌تر برای زیرتیتر، برچسب و کپشن فارسی!", C_RED, 0.052, 635, 1340)[0],
        _shape_svg(FONT_DIR / "Pofaki-Bold.ttf", "Pofaki Bold: Lighter display cut for subheadings & badges.", C_INK, 0.039, 635, 1412, direction="ltr", script="latn", language="en")[0],
    ]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>"
    out_png = ASSETS_DIR / "poster-bilingual.png"
    _svg_to_png(svg, out_png, ASSETS_DIR / "_tmp_bilingual.svg")
    return out_png


# ---------------------------------------------------------------------------
# 4. STACKABLE 3-LAYER ANATOMY DIAGRAM (1480 x 560)
# ---------------------------------------------------------------------------

def render_layers_diagram() -> Path:
    W, H = 1480, 560
    reg = FONT_DIR / "Pofaki-Regular.ttf"
    out = FONT_DIR / "Pofaki-Outline.ttf"
    f3d = FONT_DIR / "Pofaki-3D.ttf"

    word = "پفکی!"
    scale = 0.126
    y_base = 286

    cards = [
        (46, 300, "#FFFFFF", "1. Pofaki-Regular"),
        (396, 300, "#FFFFFF", "2. Pofaki-Outline"),
        (746, 300, "#FFFFFF", "3. Pofaki-3D (Single)"),
        (1124, 310, C_YELLOW, "4. Pofaki-Color (COLR)"),
    ]

    elems = [
        f'<rect width="{W}" height="{H}" fill="{C_CREAM}"/>',
        f'<rect x="14" y="14" width="{W-28}" height="{H-28}" rx="38" fill="{C_INK}"/>',
        f'<rect x="22" y="22" width="{W-44}" height="{H-44}" rx="32" fill="{C_CREAM}"/>',
    ]

    for x, w, bg, _lbl in cards:
        elems.append(f'<rect x="{x+9}" y="73" width="{w}" height="388" rx="30" fill="{C_INK}"/>')
        elems.append(f'<rect x="{x-5}" y="59" width="{w+10}" height="398" rx="32" fill="{C_INK}"/>')
        elems.append(f'<rect x="{x}" y="64" width="{w}" height="388" rx="28" fill="{bg}"/>')

    # Clean visual showcase: every single font cut is 100% readable standalone!
    elems.append(_shape_svg(reg, word, C_RED, scale, 196, y_base)[0])
    elems.append(_shape_svg(out, word, C_INK, scale, 546, y_base)[0])
    elems.append(_shape_svg(f3d, word, C_INK, scale, 896, y_base)[0])
    elems.append(_layered(word, scale, 1279, y_base, fill=C_RED))

    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elems) + "\n</svg>"
    out_png = ASSETS_DIR / "poster-layers.png"
    _svg_to_png(svg, out_png, ASSETS_DIR / "_tmp_layers.svg")

    # Stamp crisp labels with PIL
    im = Image.open(out_png).convert("RGBA")
    draw = ImageDraw.Draw(im)
    try:
        font_lbl = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        font_hdr = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    except Exception:
        font_lbl = font_hdr = ImageFont.load_default()

    hdr = "READABLE STANDALONE CUTS + READY-TO-USE SINGLE-FILE COLR/CPAL 3D COLOR FONT"
    hb_box = draw.textbbox((0, 0), hdr, font=font_hdr)
    draw.text(((W - (hb_box[2] - hb_box[0])) * 0.5, 488), hdr, fill="#57534E", font=font_hdr)

    for x, w, _bg, lbl in cards:
        tb = draw.textbbox((0, 0), lbl, font=font_lbl)
        tw = tb[2] - tb[0]
        draw.text((x + (w - tw) * 0.5, 404), lbl, fill=C_INK, font=font_lbl)

    im.convert("RGB").save(out_png, optimize=True)
    return out_png


def _puff() -> str:
    art = []
    # A scalloped puff with diamond highlights echoing the Persian dots.
    lobes = [(800 + 352 * math.cos(i * math.pi / 6), 1025 + 352 * math.sin(i * math.pi / 6))
             for i in range(12)]
    for radius, offset, color in [(168, 26, C_INK), (168, 0, C_INK), (152, 0, C_RED)]:
        for x, y in lobes:
            art.append(f'<circle cx="{x + offset}" cy="{y + offset}" r="{radius}" fill="{color}"/>')
        art.append(f'<circle cx="800" cy="1025" r="360" fill="{color}"/>')
    art.append('<g transform="translate(800,1030) rotate(9) translate(-800,-1030)">')
    for x in (661, 939):
        art.append(f'<rect x="{x-60}" y="824" width="120" height="225" rx="60" fill="{C_INK}"/>')
        art.append(_star_svg(x - 8, 891, 34, C_CREAM))
    art.append(f'<path d="M532 1092 Q800 1460 1068 1092 M495 1121L570 1065 M1030 1065L1105 1121" '
               f'fill="none" stroke="{C_INK}" stroke-width="37" stroke-linecap="round"/></g>')
    return "".join(art)


def render_social_card() -> Path:
    """Landscape artwork for the release post and website link previews."""
    art = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="840" viewBox="0 0 1600 840">',
        f'<rect width="1600" height="840" fill="{C_YELLOW}"/>',
        '<g transform="translate(398 420) scale(.59) translate(-800 -1025)">',
        _puff(), '</g>',
    ]
    for x, y, r in [(136, 129, 53), (630, 117, 31), (668, 699, 51), (110, 667, 29)]:
        art.append(_star_svg(x, y, r))
    font = FONT_DIR / "Pofaki-Regular.ttf"
    latin = ("ltr", "latn", "en")
    art.append('<g transform="translate(1140 377) rotate(-5)">')
    for word, width, y, color, args in [
        ("پفکی!", 555, -75, C_RED, ("rtl", "arab", "fa")),
        ("POFAKI", 704, 248, C_CREAM, latin),
    ]:
        _, advance = _shape_svg(font, word, color, 1, 0, 0, *args)
        art.append(_layered(word, width / advance, 0, y, color, C_INK, C_INK, *args, separate_dots=args[1] == "arab"))
    art.append('</g>')
    art.append(f'<rect x="782" y="696" width="718" height="84" rx="42" fill="{C_INK}"/>')
    art.append(_shape_svg(font, "V2.0", C_YELLOW, .052, 870, 755, *latin)[0])
    art.append(_star_svg(960, 738, 18, C_RED))
    art.append(_shape_svg(font, "فونت آزاد فارسی و انگلیسی", C_CREAM, .052, 1222, 753)[0])
    art.append('</svg>')
    path = ASSETS_DIR / "pofaki-social-2.0.png"
    path.write_bytes(svg_to_bytes(svg_string="".join(art)))
    return path


def render_launch_poster() -> Path:
    """4:5 release print. Fit the shaped advances so all lettering uses Pofaki."""
    W, H = 1600, 2000
    art = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{C_YELLOW}"/>']

    def line(text, width, x, y, color, latin=False, layered=False):
        args = ("ltr", "latn", "en") if latin else ("rtl", "arab", "fa")
        font = FONT_DIR / "Pofaki-Regular.ttf"
        _, units = _shape_svg(font, text, color, 1, 0, 0, *args)
        if layered:
            art.append(_layered(text, width / units, x, y, color, C_INK, C_INK, *args, separate_dots=args[1] == "arab"))
        else:
            art.append(_shape_svg(font, text, color, width / units, x, y, *args)[0])

    line("TYPE SPECIMEN   /   2.0", 520, 330, 106, C_INK, True)
    line("فونت نمایشی فارسی و انگلیسی", 604, 1226, 104, C_INK)
    art.append(f'<path d="M72 146H1528" stroke="{C_INK}" stroke-width="8"/>')

    art.append(_puff())
    for x, y, size in [(157, 862, 85), (237, 752, 31), (1464, 878, 82), (1397, 1112, 48), (152, 1316, 50)]:
        art.append(_star_svg(x, y, size, C_INK))
    art.append('<g transform="translate(800,514) rotate(-6) translate(-800,-514)">')
    line("پفکی!", 1120, 790, 628, C_CREAM, layered=True)
    art.append('</g><g transform="translate(800,1580) rotate(-6) translate(-800,-1580)">')
    line("POFAKI", 1370, 786, 1695, C_CREAM, True, True)
    art.append('</g>')
    art.append(f'<path d="M72 1840H1528" stroke="{C_INK}" stroke-width="8"/>')
    line("POFAKI.AMIRALIBG.XYZ", 574, 360, 1940, C_INK, True)
    line("۶ فونت آزاد و رایگان", 480, 1288, 1938, C_INK)
    art.append(_star_svg(800, 1917, 42, C_RED))
    art.append('</svg>')
    path = ASSETS_DIR / "pofaki-2.0.png"
    path.write_bytes(svg_to_bytes(svg_string="".join(art)))
    return path


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    p1 = render_hero_banner()
    p2 = render_farsi_poster()
    p3 = render_bilingual_poster()
    p4 = render_layers_diagram()
    print("Generated posters:", p1, p2, p3, p4, render_launch_poster(), render_social_card())


if __name__ == "__main__":
    main()
