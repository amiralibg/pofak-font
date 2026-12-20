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
    """Crisp, symmetrical merged 2-dot pill bar (smooth architectural pillow)."""
    hw = (DOT_BAR_WIDTH * 0.5) * width_scale
    hh = DOT_BAR_HEIGHT * 0.5
    pts = [
        (cx - hw, cy - hh),
        (cx + hw, cy - hh),
        (cx + hw, cy + hh),
        (cx - hw, cy + hh),
    ]
    return rounded_poly(pts, radii=hh * 0.96, tension=0.60)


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
    """Bold, chunky wavy comic Madda (~) weight-matched to Alef."""
    return tapered_stroke(
        [(cx - 134, cy - 16), (cx - 44, cy + 28), (cx + 44, cy - 22), (cx + 134, cy + 22)],
        widths=[96, 110, 110, 96],
        cap_roundness=0.58,
        samples_per_seg=16,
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

def join_bridge(x_left: float, x_right: float, belly_dip: float = 0.0) -> pathops.Path:
    """Razor-clean, glass-smooth horizontal baseline ribbon (eliminates choppy baseline bumps!)."""
    p = pathops.Path()
    p.moveTo(x_left, JOIN_BOT)
    p.lineTo(x_right, JOIN_BOT)
    p.lineTo(x_right, JOIN_TOP)
    p.lineTo(x_left, JOIN_TOP)
    p.close()
    return p


# ---------------------------------------------------------------------------
# Tooth & Boat family (ب پ ت ث ن ی) — clean architectural silhouette!
# ---------------------------------------------------------------------------

def tooth_init_body(extra_width: int = 0) -> Tuple[pathops.Path, int]:
    """Initial tooth: smooth, poised upright puff gliding onto razor-clean baseline."""
    adv = 250 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, 165 + extra_width)
    cheek = ellipse_path(164 + extra_width, 180, 84, 158, angle_deg=2.0, squircle=0.62)
    cushion = rounded_poly(
        [(40, JOIN_BOT), (244 + extra_width, JOIN_BOT), (246 + extra_width, 200), (40, JOIN_TOP)],
        radii=[24, 82, 48, 12],
        tension=0.60,
    )
    return union([bridge, cushion, cheek]), adv


def tooth_medi_body(extra_width: int = 0) -> Tuple[pathops.Path, int]:
    """Medial tooth: sleek, symmetrical rounded scallop rising cleanly from baseline."""
    adv = 205 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP)
    bump = ellipse_path(102 + extra_width * 0.5, 204, 72, 132, angle_deg=0.0, squircle=0.60)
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
# Almond Loop primitive (ص ض ط ظ) — sleek Persian tilted teardrop + clear counter!
# ---------------------------------------------------------------------------

def almond_loop(cx: float, cy: float, rx: float = 192.0, ry: float = 136.0) -> Tuple[pathops.Path, pathops.Path]:
    """Sleek tilted Persian almond eye + crisp open slit counter (for ص ض ط ظ)."""
    outer = ellipse_path(cx, cy, rx, ry, angle_deg=14.0, squircle=0.62)
    slit = slit_cut(
        [
            (cx - 66, cy - 14),
            (cx + 2, cy + 16),
            (cx + 68, cy + 6),
        ],
        widths=[34.0, 46.0, 34.0],
    )
    return outer, slit


# ---------------------------------------------------------------------------
# Hah / Jeem / Tcheh / Khah (ج چ ح خ) — cleanly hand-sculpted open Persian C-belly!
# ---------------------------------------------------------------------------

def hah_isol_body() -> Tuple[pathops.Path, int]:
    """Isolated ح/ج/چ/خ: smooth arched comic roof sweeping cleanly into an open C-belly."""
    adv = 495
    # Stroke 1: graceful arched comic roof on top
    roof = tapered_stroke(
        [(104, 326), (242, 382), (376, 352)],
        widths=[164, 180, 178],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    # Stroke 2: clean sweeping deep C-belly naturally open on the right (no hacked cutouts!)
    belly = tapered_stroke(
        [(368, 344), (218, 242), (118, 92), (146, -42), (288, -76), (406, -24)],
        widths=[174, 184, 200, 212, 218, 184],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    return union([roof, belly]), adv


def hah_init_body() -> Tuple[pathops.Path, int]:
    """Initial حـ/جـ/چـ/خـ: crisp arched Persian brow flowing smoothly into unbroken baseline."""
    adv = 435
    bridge = join_bridge(-JOIN_OVERLAP, 335, belly_dip=-10.0)
    roof = tapered_stroke(
        [(108, 338), (258, 380), (358, 286), (240, 108)],
        widths=[164, 180, 182, 192],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    body = union([bridge, roof])
    # Clean open throat under the left brow
    throat = slit_cut(
        [(26, 218), (142, 226), (186, 206)],
        widths=[38.0, 32.0, 20.0],
    )
    return diff(body, [throat]), adv


def hah_medi_body() -> Tuple[pathops.Path, int]:
    """Medial ـحـ/ـجـ/ـچـ/ـخـ: connects seamlessly right-to-left with clean arched comic brow."""
    adv = 430
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    roof = tapered_stroke(
        [(102, 336), (248, 378), (348, 282), (248, 108)],
        widths=[164, 180, 182, 192],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    body = union([bridge, roof])
    throat = slit_cut(
        [(24, 218), (136, 224), (178, 206)],
        widths=[36.0, 30.0, 20.0],
    )
    return diff(body, [throat]), adv


def hah_fina_body() -> Tuple[pathops.Path, int]:
    """Final ـح/ـج/ـچ/ـخ: smooth entry from right into arched roof & clean open C-belly!"""
    adv = 515
    bridge = join_bridge(345, adv + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    # Rise smoothly from right baseline into the roof, then sweep cleanly into open C-belly!
    entry_roof = tapered_stroke(
        [(430, 118), (376, 334), (195, 356)],
        widths=[186, 178, 170],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    belly = tapered_stroke(
        [(270, 316), (124, 148), (132, -32), (274, -76), (402, -26)],
        widths=[180, 198, 212, 218, 184],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    return union([bridge, entry_roof, belly]), adv
