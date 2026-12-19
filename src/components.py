"""Reusable inflated Persian letterform components — v1.0 readability & full-alphabet edition."""

from __future__ import annotations

from typing import Tuple

import pathops

from config import (
    DOT_BAR_HEIGHT,
    DOT_BAR_WIDTH,
    DOT_DIAMOND_SIZE,
    JOIN_BOT,
    JOIN_OVERLAP,
    JOIN_TOP,
    TOOTH_TOP,
)
from geometry import (
    diff,
    ellipse_path,
    rounded_poly,
    slit_cut,
    tapered_stroke,
    union,
)

JOIN_RIGHT_OVERLAP = 18


# ---------------------------------------------------------------------------
# Signature Dots (Noqteh) + Hamza + Madda
# ---------------------------------------------------------------------------

def dot_single(cx: float, cy: float, scale_factor: float = 1.0) -> pathops.Path:
    """Plump rounded diamond dot."""
    s = (DOT_DIAMOND_SIZE * 0.54) * scale_factor
    pts = [
        (cx, cy + s),
        (cx + s * 1.05, cy),
        (cx, cy - s),
        (cx - s * 1.05, cy),
    ]
    return rounded_poly(pts, radii=s * 0.56, tension=0.64)


def dot_double(cx: float, cy: float, width_scale: float = 1.0) -> pathops.Path:
    """Signature merged 2-dot chunky rounded pill bar."""
    hw = (DOT_BAR_WIDTH * 0.5) * width_scale
    hh = DOT_BAR_HEIGHT * 0.5
    pts = [
        (cx - hw, cy - hh - 2),
        (cx + hw, cy - hh + 3),
        (cx + hw - 3, cy + hh + 2),
        (cx - hw + 3, cy + hh - 3),
    ]
    return rounded_poly(pts, radii=hh * 0.92, tension=0.63)


def dot_triple_below(cx: float, cy: float) -> pathops.Path:
    """3-dot cluster below (پ / چ): chunky bar on top + rounded diamond tucked beneath."""
    bar = dot_double(cx, cy, width_scale=0.96)
    diamond = dot_single(cx, cy - 126.0, scale_factor=0.86)
    return union([bar, diamond])


def dot_triple_above(cx: float, cy: float) -> pathops.Path:
    """3-dot cluster above (ش / ث / ژ): chunky bar below + rounded diamond perched above."""
    bar = dot_double(cx, cy, width_scale=0.96)
    diamond = dot_single(cx, cy + 126.0, scale_factor=0.86)
    return union([bar, diamond])


def mark_madda(cx: float, cy: float) -> pathops.Path:
    """Chunky wavy comic Madda (~) for آ and لآ."""
    return tapered_stroke(
        [(cx - 125, cy - 18), (cx - 42, cy + 26), (cx + 42, cy - 22), (cx + 125, cy + 20)],
        widths=[84, 96, 96, 84],
        cap_roundness=0.58,
        samples_per_seg=14,
    )


def mark_hamza(cx: float, cy: float, scale_f: float = 1.0) -> pathops.Path:
    """Crisp compact comic Hamza (ء) for ئ، ؤ، أ، إ — tuned to avoid neighbor dot collisions."""
    s = scale_f
    return tapered_stroke(
        [
            (cx + 48 * s, cy + 54 * s),
            (cx - 24 * s, cy + 62 * s),
            (cx - 40 * s, cy + 8 * s),
            (cx + 46 * s, cy - 12 * s),
            (cx - 56 * s, cy - 54 * s),
        ],
        widths=[66 * s, 74 * s, 76 * s, 72 * s, 64 * s],
        cap_roundness=0.58,
        samples_per_seg=14,
    )


# ---------------------------------------------------------------------------
# Seamless baseline connector (slimmer 184u height -> crisp readability!)
# ---------------------------------------------------------------------------

def join_bridge(x_left: float, x_right: float, belly_dip: float = -10.0) -> pathops.Path:
    """Horizontal baseline bar guaranteed exact JOIN_BOT..JOIN_TOP at both ends."""
    p = pathops.Path()
    p.moveTo(x_left, JOIN_BOT)
    p.cubicTo(
        x_left + (x_right - x_left) * 0.28,
        JOIN_BOT + belly_dip,
        x_left + (x_right - x_left) * 0.72,
        JOIN_BOT + belly_dip,
        x_right,
        JOIN_BOT,
    )
    p.lineTo(x_right, JOIN_TOP)
    p.lineTo(x_left, JOIN_TOP)
    p.close()
    return p


# ---------------------------------------------------------------------------
# Tooth & Boat family (ب پ ت ث ن ی) — heightened peak for instant legibility!
# ---------------------------------------------------------------------------

def tooth_init_body(extra_width: int = 0) -> Tuple[pathops.Path, int]:
    """Initial tooth: crisp upright comic puff curving cleanly into 184u baseline."""
    adv = 250 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, 155 + extra_width, belly_dip=-12.0)
    cheek = ellipse_path(164 + extra_width, 178, 86, 166, angle_deg=6.0, squircle=0.64)
    cushion = rounded_poly(
        [(40, -12), (244 + extra_width, -6), (248 + extra_width, 200), (40, 184)],
        radii=[40, 86, 52, 20],
        tension=0.64,
    )
    return union([bridge, cushion, cheek]), adv


def tooth_medi_body(extra_width: int = 0) -> Tuple[pathops.Path, int]:
    """Medial tooth: clear, unmistakable rounded tooth peaking at y=338 over 184u bar."""
    adv = 205 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP, belly_dip=-12.0)
    bump = ellipse_path(102 + extra_width * 0.5, 204, 72, 136, angle_deg=0.0, squircle=0.60)
    return union([bridge, bump]), adv


def boat_isol_body() -> Tuple[pathops.Path, int]:
    """Isolated Beh/Peh/Teh/Theh plump cartoon boat."""
    adv = 535
    spine = [
        (444, 286),
        (434, 108),
        (268, 84),
        (100, 108),
        (88, 268),
    ]
    body = tapered_stroke(
        spine,
        widths=[174, 208, 218, 204, 170],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return body, adv


def boat_fina_body() -> Tuple[pathops.Path, int]:
    """Final Beh/Peh/Teh/Theh boat flowing seamlessly from right."""
    adv = 500
    bridge = join_bridge(320, adv + JOIN_RIGHT_OVERLAP, belly_dip=-8.0)
    spine = [
        (445, 96),
        (274, 84),
        (104, 108),
        (90, 272),
    ]
    boat = tapered_stroke(
        spine,
        widths=[192, 218, 204, 172],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return union([bridge, boat]), adv


# ---------------------------------------------------------------------------
# Deep Bowl family (ن ق س ش ص ض ل)
# ---------------------------------------------------------------------------

def deep_bowl_isol_body() -> Tuple[pathops.Path, int]:
    """Deep, open-mouthed plump horseshoe bowl for Nun/Qaf/Seen/Sad/Lam."""
    adv = 450
    spine = [
        (362, 304),
        (354, 72),
        (226, -24),
        (98, 72),
        (92, 314),
    ]
    body = tapered_stroke(
        spine,
        widths=[178, 206, 224, 204, 176],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return body, adv


def deep_bowl_fina_body() -> Tuple[pathops.Path, int]:
    """Final deep bowl connecting smoothly from right."""
    adv = 465
    bridge = join_bridge(325, adv + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    spine = [
        (388, 114),
        (358, 48),
        (226, -24),
        (98, 72),
        (92, 314),
    ]
    bowl = tapered_stroke(
        spine,
        widths=[190, 206, 224, 204, 176],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return union([bridge, bowl]), adv


# ---------------------------------------------------------------------------
# Reh / Zeh / Jeh sweeping crescent curves
# ---------------------------------------------------------------------------

def reh_isol_body() -> Tuple[pathops.Path, int]:
    """Juicy comic crescent sweep for isolated Reh / Zeh / Jeh."""
    adv = 325
    spine = [
        (232, 304),
        (224, 110),
        (164, -14),
        (74, -68),
    ]
    body = tapered_stroke(
        spine,
        widths=[184, 214, 208, 160],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return body, adv


def reh_fina_body() -> Tuple[pathops.Path, int]:
    """Final Reh / Zeh / Jeh curving smoothly down-left from baseline."""
    adv = 335
    bridge = join_bridge(210, adv + JOIN_RIGHT_OVERLAP, belly_dip=-4.0)
    spine = [
        (294, 102),
        (242, 42),
        (168, -24),
        (72, -74),
    ]
    sweep = tapered_stroke(
        spine,
        widths=[192, 214, 208, 160],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    return union([bridge, sweep]), adv


# ---------------------------------------------------------------------------
# Plump Slit-Counter Head (ف ق و) — crisper, more readable teardrop counter!
# ---------------------------------------------------------------------------

def slit_head_blob(
    cx: float,
    cy: float,
    rx: float = 154.0,
    ry: float = 150.0,
    slit_dx: float = 0.0,
    slit_dy: float = 0.0,
) -> Tuple[pathops.Path, pathops.Path]:
    """Return (outer_head_blob, crisp_readable_teardrop_slit)."""
    outer = ellipse_path(cx, cy, rx, ry, angle_deg=-5.0, squircle=0.62)
    slit = slit_cut(
        [
            (cx + slit_dx - 14, cy + slit_dy + 42),
            (cx + slit_dx + 6, cy + slit_dy + 2),
            (cx + slit_dx - 10, cy + slit_dy - 40),
        ],
        widths=[30.0, 36.0, 26.0],
    )
    return outer, slit


# ---------------------------------------------------------------------------
# Almond Loop primitive (ص ض ط ظ) — iconic horizontal puffed almond with crisp slit!
# ---------------------------------------------------------------------------

def almond_loop(cx: float, cy: float, rx: float = 195.0, ry: float = 148.0) -> Tuple[pathops.Path, pathops.Path]:
    """Plump tilted Persian almond loop + crisp horizontal-curved slit counter (for ص ض ط ظ)."""
    outer = ellipse_path(cx, cy, rx, ry, angle_deg=12.0, squircle=0.63)
    slit = slit_cut(
        [
            (cx - 58, cy - 12),
            (cx + 2, cy + 16),
            (cx + 62, cy + 4),
        ],
        widths=[28.0, 36.0, 28.0],
    )
    return outer, slit


# ---------------------------------------------------------------------------
# Hah / Jeem / Tcheh / Khah (ج چ ح خ) — iconic Persian comic curved hood + C-belly!
# ---------------------------------------------------------------------------

def hah_isol_body() -> Tuple[pathops.Path, int]:
    """Isolated ح/ج/چ/خ: chunky wavy comic roof sweeping into a deep open C-belly!"""
    adv = 510
    # Upper curved Persian roof from left to right, then sweeping down-left into giant C-belly!
    spine = [
        (108, 355),
        (256, 396),
        (398, 350),
        (206, 208),
        (114, 48),
        (216, -68),
        (392, -52),
    ]
    body = tapered_stroke(
        spine,
        widths=[168, 186, 182, 196, 212, 222, 188],
        cap_roundness=0.56,
        samples_per_seg=22,
    )
    # Crisp inner crease under the roof neck so the C-mouth reads instantly!
    mouth = slit_cut(
        [(430, 145), (298, 128), (242, 72), (318, 42)],
        widths=[46.0, 40.0, 34.0, 32.0],
    )
    # Keep upper left throat crisp
    throat = slit_cut(
        [(52, 232), (138, 248), (195, 272)],
        widths=[34.0, 28.0, 22.0],
    )
    return diff(body, [mouth, throat]), adv


def hah_init_body() -> Tuple[pathops.Path, int]:
    """Initial حـ/جـ/چـ/خـ: bold sloped Persian comic hood flowing into unbroken baseline."""
    adv = 445
    bridge = join_bridge(-JOIN_OVERLAP, 345, belly_dip=-12.0)
    hood = tapered_stroke(
        [(132, 342), (288, 362), (376, 288), (255, 118)],
        widths=[172, 186, 188, 198],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    body = union([bridge, hood])
    # Clean under-hood throat slit opening left so حـ reads instantly!
    throat = slit_cut(
        [(48, 224), (156, 228), (218, 212)],
        widths=[36.0, 32.0, 22.0],
    )
    return diff(body, [throat]), adv


def hah_medi_body() -> Tuple[pathops.Path, int]:
    """Medial ـحـ/ـجـ/ـچـ/ـخـ: connects seamlessly from right, lifts into angled comic hood, exits left."""
    adv = 440
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP, belly_dip=-12.0)
    hood = tapered_stroke(
        [(122, 336), (275, 356), (366, 278), (265, 118)],
        widths=[170, 186, 188, 196],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    body = union([bridge, hood])
    throat = slit_cut(
        [(42, 222), (146, 226), (206, 212)],
        widths=[34.0, 30.0, 22.0],
    )
    return diff(body, [throat]), adv


def hah_fina_body() -> Tuple[pathops.Path, int]:
    """Final ـح/ـج/ـچ/ـخ: connects from right into roof & sweeps down into deep open C-belly!"""
    adv = 530
    bridge = join_bridge(330, adv + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    spine = [
        (435, 145),
        (368, 345),
        (175, 355),
        (114, 152),
        (134, -22),
        (268, -74),
        (408, -48),
    ]
    belly = tapered_stroke(
        spine,
        widths=[188, 186, 178, 204, 214, 222, 188],
        cap_roundness=0.56,
        samples_per_seg=22,
    )
    body = union([bridge, belly])
    mouth = slit_cut(
        [(448, 128), (312, 120), (248, 66), (324, 38)],
        widths=[46.0, 38.0, 34.0, 32.0],
    )
    return diff(body, [mouth]), adv
