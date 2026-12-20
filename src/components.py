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

JOIN_RIGHT_OVERLAP = 3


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


class DotStyle:
    def __init__(self, separate: bool = False):
        self.separate = separate

    def double(self, cx: float, cy: float, width_scale: float = 1.0) -> pathops.Path:
        """Crisp, symmetrical merged 2-dot pill bar (smooth architectural pillow)."""
        if self.separate:
            offset = 61 * width_scale
            return union([dot_single(cx + dx, cy, 0.76 * width_scale) for dx in (-offset, offset)])
        hw = (DOT_BAR_WIDTH * 0.5) * width_scale
        hh = DOT_BAR_HEIGHT * 0.5
        pts = [
            (cx - hw, cy - hh),
            (cx + hw, cy - hh),
            (cx + hw, cy + hh),
            (cx - hw, cy + hh),
        ]
        return rounded_poly(pts, radii=hh * 0.96, tension=0.60)


    def triple_below(self, cx: float, cy: float) -> pathops.Path:
        """3-dot cluster below (پ / چ): chunky bar on top + rounded diamond tucked beneath."""
        bar = self.double(cx, cy, width_scale=0.96)
        diamond = dot_single(cx, cy - 126.0, scale_factor=0.86)
        return union([bar, diamond])


    def triple_above(self, cx: float, cy: float) -> pathops.Path:
        """3-dot cluster above (ش / ث / ژ): chunky bar below + rounded diamond perched above."""
        bar = self.double(cx, cy, width_scale=0.96)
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
    # Separate the curved head and diagonal foot to avoid a self-intersecting turn.
    head = tapered_stroke(
        [(cx + x * s, cy + y * s) for x, y in [(60, 82), (-24, 86), (-64, 32), (-24, -20), (52, -22)]],
        widths=58 * s, cap_roundness=0.6, samples_per_seg=16,
    )
    foot = tapered_stroke(
        [(cx + 76 * s, cy - 14 * s), (cx - 82 * s, cy - 91 * s)],
        widths=58 * s, cap_roundness=0.6, samples_per_seg=16,
    )
    return union([head, foot])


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
    """Initial tooth: liquid-smooth poised puff gliding onto razor-clean baseline."""
    adv = 250 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, 165 + extra_width)
    cheek = ellipse_path(164 + extra_width, 182, 84, 156, angle_deg=0.0, squircle=0.62)
    cushion = rounded_poly(
        [(40, JOIN_BOT), (248 + extra_width, JOIN_BOT), (248 + extra_width, 198), (40, JOIN_TOP)],
        radii=[20, 86, 48, 12],
        tension=0.62,
    )
    return union([bridge, cushion, cheek]), adv


def tooth_medi_body(extra_width: int = 0) -> Tuple[pathops.Path, int]:
    """Medial tooth: sleek, symmetrical rounded scallop rising cleanly from baseline."""
    adv = 232 + extra_width
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP)
    bump = ellipse_path(116 + extra_width * 0.5, 200, 72, 134, angle_deg=0.0, squircle=0.60)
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
    adv = 472
    spine = [
        (382, 308),
        (372, 72),
        (236, -24),
        (100, 72),
        (92, 318),
    ]
    body = tapered_stroke(
        spine,
        widths=[172, 202, 220, 200, 172],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    return body, adv


def deep_bowl_fina_body() -> Tuple[pathops.Path, int]:
    """Final deep bowl connecting smoothly from right."""
    adv = 486
    bridge = join_bridge(340, adv + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    spine = [
        (408, 114),
        (374, 48),
        (236, -24),
        (100, 72),
        (92, 318),
    ]
    bowl = tapered_stroke(
        spine,
        widths=[188, 202, 220, 200, 172],
        cap_roundness=0.58,
        samples_per_seg=22,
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
    """Final Reh / Zeh / Jeh curving smoothly down-left from baseline (safe right clearance!)."""
    adv = 392
    bridge = join_bridge(230, adv + JOIN_RIGHT_OVERLAP)
    spine = [
        (286, 92),
        (251, -2),
        (176, -62),
        (86, -78),
    ]
    sweep = tapered_stroke(
        spine,
        widths=[168, 180, 178, 166],
        cap_roundness=0.58,
        samples_per_seg=22,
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
    """Return (outer_head_blob, crisp_centered_teardrop_counter)."""
    outer = ellipse_path(cx, cy, rx, ry, angle_deg=-4.0, squircle=0.60)
    slit = ellipse_path(cx + slit_dx, cy + slit_dy, 49.0, 58.0, angle_deg=0.0, squircle=0.58)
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
    """Shared open bowl. Keep the inner wall clear of the three-dot cluster."""
    roof = tapered_stroke(
        [(116, 371), (282, 409), (440, 366)],
        widths=[150, 166, 156], cap_roundness=0.58, samples_per_seg=24,
    )
    bowl = tapered_stroke(
        [(436, 362), (218, 295), (109, 146), (128, -60), (302, -136), (456, -110)],
        widths=[156, 158, 168, 174, 168, 148], cap_roundness=0.58, samples_per_seg=24,
    )
    return union([roof, bowl]), 560


def hah_init_body() -> Tuple[pathops.Path, int]:
    """Initial حـ/جـ/چـ/خـ: graceful open-mouthed Persian arch gliding onto unbroken baseline."""
    adv = 475
    bridge = join_bridge(-JOIN_OVERLAP, 365)
    arch = tapered_stroke(
        [(98, 356), (248, 404), (382, 298), (332, 108)],
        widths=[152, 168, 174, 180],
        cap_roundness=0.58,
        samples_per_seg=26,
    )
    return union([bridge, arch]), adv


def hah_medi_body() -> Tuple[pathops.Path, int]:
    """Medial ـحـ/ـجـ/ـچـ/ـخـ: smooth right-to-left connection with poised open Persian arch."""
    adv = 505
    bridge = join_bridge(-JOIN_OVERLAP, adv + JOIN_RIGHT_OVERLAP)
    arch = tapered_stroke(
        [(98, 356), (248, 404), (380, 296), (330, 108)],
        widths=[152, 168, 174, 180],
        cap_roundness=0.58,
        samples_per_seg=26,
    )
    return union([bridge, arch]), adv


def hah_fina_body() -> Tuple[pathops.Path, int]:
    bowl, _ = hah_isol_body()
    adv = 650
    entry = tapered_stroke(
        [(432, 366), (526, 282), (542, 88)],
        widths=[156, 152, 168], cap_roundness=0.58, samples_per_seg=24,
    )
    return union([bowl, entry, join_bridge(542, adv + JOIN_RIGHT_OVERLAP)]), adv
