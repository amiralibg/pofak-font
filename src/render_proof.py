"""Render HarfBuzz proof sheets (Mint/Cobalt/Coral brand identity) for Pofak v1.1."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Tuple

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "dist" / "fonts"
PROOF_DIR = ROOT / "proofs"


def shape_line_to_svg_group(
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
    font_bytes = ttf_path.read_bytes()
    face = hb.Face(font_bytes)
    hb_font = hb.Font(face)
    tt = TTFont(ttf_path)
    glyph_set = tt.getGlyphSet()
    glyph_order = tt.getGlyphOrder()

    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    buf.script = script
    buf.language = language
    hb.shape(hb_font, buf)

    infos = buf.glyph_infos
    positions = buf.glyph_positions
    total_px = sum(p.x_advance for p in positions) * scale
    cursor_x = x_center - total_px * 0.5
    paths: List[str] = []

    for info, pos in zip(infos, positions):
        gname = glyph_order[info.codepoint]
        pen = SVGPathPen(glyph_set)
        glyph_set[gname].draw(pen)
        d = pen.getCommands()
        gx = cursor_x + pos.x_offset * scale
        gy = y_baseline - pos.y_offset * scale
        if d:
            paths.append(
                f'<path d="{d}" fill="{fill_color}" '
                f'transform="translate({gx:.2f},{gy:.2f}) scale({scale:.5f},{-scale:.5f})"/>'
            )
        cursor_x += pos.x_advance * scale

    return "\n".join(paths), total_px


def render_svg_to_png(svg_path: Path, png_path: Path, density: int = 110) -> None:
    subprocess.run(
        ["magick", "-density", str(density), str(svg_path), str(png_path)],
        check=True,
    )


def build_farsi_full_proof() -> Path:
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    reg = FONT_DIR / "Pofak-Regular.ttf"
    bold = FONT_DIR / "Pofak-Bold.ttf"
    out = FONT_DIR / "Pofak-Outline.ttf"
    shd = FONT_DIR / "Pofak-Shadow.ttf"

    W, H = 1480, 2060
    elements: List[str] = [
        f'<rect width="{W}" height="{H}" fill="#F8F7F2"/>',
        # Electric Cobalt hero banner
        '<rect x="65" y="45" width="1350" height="190" rx="95" fill="#2B34F5" stroke="#111118" stroke-width="10"/>',
        # Clean Cream card testing guillemets, calt dot clusters, Kaf/Gaf, Kashida & diacritics!
        '<rect x="65" y="270" width="1350" height="515" rx="48" fill="#FFFFFF" stroke="#111118" stroke-width="9"/>',
        # Berry Coral poster card
        '<rect x="65" y="820" width="1350" height="575" rx="48" fill="#FF5C77" stroke="#111118" stroke-width="10"/>',
        # Bottom comparison card: Pofak Black vs Pofak Bold (Text weight)!
        '<rect x="65" y="1430" width="1350" height="580" rx="44" fill="#FFFFFF" stroke="#111118" stroke-width="8"/>',
    ]

    def add_layered(text: str, scale: float, cx: float, y: float, fill: str = "#38F2B0") -> None:
        for fp, col in [(shd, "#111118"), (out, "#111118"), (reg, fill)]:
            g, _ = shape_line_to_svg_group(fp, text, col, scale, cx, y)
            elements.append(g)

    # 1. Hero banner (Mint on Cobalt)
    add_layered("«فونت آزاد پُفَک!»", 0.145, 740, 168, fill="#38F2B0")

    # 2. Polish verification card: guillemets, Kaf/Gaf, calt dot clusters, Kashida, diacritics!
    add_layered("«تایپوگرافی» و «گرافیک» تمیز.", 0.092, 740, 390, fill="#38F2B0")
    add_layered("«تئو» گفت: ببین، شیرینی و پشتیبانی!", 0.088, 740, 540, fill="#FF6B8B")
    add_layered("ســلام، تــهران و پــفکِ مَحَبَّت!", 0.092, 740, 695, fill="#A78BFA")

    # 3. Berry Coral showcase (all 32 Persian letters & ligatures)
    add_layered("عشق، آرامش و خوشحالی!", 0.122, 740, 965, fill="#F8F7F2")
    add_layered("چراغِ طلاییِ صبح و شب", 0.116, 740, 1135, fill="#38F2B0")
    add_layered("ضیافت، آفتاب و ژرفای هنر", 0.110, 740, 1295, fill="#F8F7F2")

    # 4. Pofak Black vs Pofak Bold (Text weight) standalone readability test + Persian digits!
    add_layered("۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹ ٪", 0.108, 740, 1565, fill="#38F2B0")
    g_blk, _ = shape_line_to_svg_group(reg, "پفک بلک: «طراحی پوستر، تیتر و هویت بصری» در سال ۱۴۰۵.", "#111118", 0.072, 740, 1720)
    g_bld, _ = shape_line_to_svg_group(bold, "پفک بولد: «طراحی پوستر، تیتر و هویت بصری» در سال ۱۴۰۵.", "#111118", 0.072, 740, 1845)
    g_bld2, _ = shape_line_to_svg_group(bold, "آ ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ه ی لا", "#2B34F5", 0.053, 740, 1955)
    elements.extend([g_blk, g_bld, g_bld2])

    svg_str = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elements) + "\n</svg>\n"
    svg_path = PROOF_DIR / "farsi_full_proof.svg"
    png_path = PROOF_DIR / "farsi_full_proof.png"
    svg_path.write_text(svg_str, encoding="utf-8")
    render_svg_to_png(svg_path, png_path, density=110)
    return png_path


def build_bilingual_proof() -> Path:
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    reg = FONT_DIR / "Pofak-Regular.ttf"
    bold = FONT_DIR / "Pofak-Bold.ttf"
    out = FONT_DIR / "Pofak-Outline.ttf"
    shd = FONT_DIR / "Pofak-Shadow.ttf"

    W, H = 1480, 1680
    elements: List[str] = [
        f'<rect width="{W}" height="{H}" fill="#F8F7F2"/>',
        '<rect x="65" y="45" width="1350" height="710" rx="48" fill="#2B34F5" stroke="#111118" stroke-width="10"/>',
        '<rect x="65" y="790" width="1350" height="840" rx="44" fill="#FFFFFF" stroke="#111118" stroke-width="8"/>',
    ]

    def add_latin(text: str, scale: float, cx: float, y: float, fill: str = "#38F2B0") -> None:
        for fp, col in [(shd, "#111118"), (out, "#111118"), (reg, fill)]:
            g, _ = shape_line_to_svg_group(fp, text, col, scale, cx, y, direction="ltr", script="latn", language="en")
            elements.append(g)

    add_latin("POFAK DISPLAY", 0.162, 740, 225, fill="#38F2B0")
    add_latin("open source 2026!", 0.145, 740, 425, fill="#FF6B8B")
    add_latin("Mint & Cobalt 0123456789", 0.098, 740, 620, fill="#F8F7F2")

    add_latin("ABCDEFGHIJKLM", 0.118, 740, 945, fill="#38F2B0")
    add_latin("NOPQRSTUVWXYZ", 0.118, 740, 1095, fill="#38F2B0")
    add_latin("abcdefghijklm", 0.122, 740, 1245, fill="#FF6B8B")
    add_latin("nopqrstuvwxyz", 0.122, 740, 1390, fill="#FF6B8B")

    g_blk, _ = shape_line_to_svg_group(reg, "Black: 0123456789 &@#%+-/()?!:.,", "#111118", 0.072, 740, 1500, direction="ltr", script="latn", language="en")
    g_bld, _ = shape_line_to_svg_group(bold, "Bold Text: Pofak readable caption weight 2026!", "#2B34F5", 0.068, 740, 1595, direction="ltr", script="latn", language="en")
    elements.extend([g_blk, g_bld])

    svg_str = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n' + "\n".join(elements) + "\n</svg>\n"
    svg_path = PROOF_DIR / "bilingual_proof.svg"
    png_path = PROOF_DIR / "bilingual_proof.png"
    svg_path.write_text(svg_str, encoding="utf-8")
    render_svg_to_png(svg_path, png_path, density=110)
    return png_path


if __name__ == "__main__":
    p1 = build_farsi_full_proof()
    p2 = build_bilingual_proof()
    print("Rendered proofs:", p1, p2)
