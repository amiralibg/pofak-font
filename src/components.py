"""Shared parts of the Persian letters: corners, dots, teeth, bowls and rings.

One radius rounds every outer corner and one softens every inner corner, so letters built from
different parts still look cut from the same material.
"""

from __future__ import annotations

from typing import Iterable, Sequence

from config import (
    BAR,
    CONCAVE_RADIUS,
    CONVEX_RADIUS,
    DOT_BAR_HEIGHT,
    DOT_BAR_WIDTH,
    DOT_SIZE,
    JOIN_OVERLAP,
    TOOTH_TOP,
    TOOTH_WIDTH,
)
from geometry import (
    Shape,
    box,
    cut_joins,
    diff,
    ellipse_path,
    rect,
    rounded_poly,
    soften,
    stroke,
    union,
    with_joins,
)


def build(parts: Iterable[Shape], adv: float, *, left: bool = False, right: bool = False,
          counters: Sequence[Shape] = (), marks: Sequence[Shape] = (),
          convex: float = CONVEX_RADIUS, concave: float = CONCAVE_RADIUS) -> Shape:
    """Fuse the parts of a letter, round it, open its counters, then set its dots.

    `left` and `right` say on which sides the letter joins its neighbours.
    """
    body = with_joins(union(parts), adv, left, right, 0, BAR)
    body = diff(soften(body, convex, concave), counters) if counters else soften(body, convex, concave)
    return union([cut_joins(body, adv, left, right, 0, BAR, JOIN_OVERLAP), *marks])


# ---------------------------------------------------------------------------
# Dots, hamza and madda
# ---------------------------------------------------------------------------

def dot_single(cx: float, cy: float, scale_factor: float = 1.0) -> Shape:
    """Rounded diamond."""
    s = DOT_SIZE * 0.54 * scale_factor
    return rounded_poly([(cx, cy + s), (cx - s * 1.05, cy), (cx, cy - s), (cx + s * 1.05, cy)], s * 0.56, 0.60)


class DotStyle:
    """Two joined dots draw as a bar, or as separate diamonds for ss01."""

    def __init__(self, separate: bool = False):
        self.separate = separate

    def double(self, cx: float, cy: float, width_scale: float = 1.0) -> Shape:
        if self.separate:
            return union([dot_single(cx + dx * width_scale, cy, 0.76 * width_scale) for dx in (-61, 61)])
        hw, hh = DOT_BAR_WIDTH / 2 * width_scale, DOT_BAR_HEIGHT / 2
        return box(cx - hw, cy - hh, cx + hw, cy + hh, hh * 0.96)

    def triple_below(self, cx: float, cy: float) -> Shape:
        return union([self.double(cx, cy, 0.96), dot_single(cx, cy - 122, 0.86)])

    def triple_above(self, cx: float, cy: float) -> Shape:
        return union([self.double(cx, cy, 0.96), dot_single(cx, cy + 122, 0.86)])


def mark_madda(cx: float, cy: float) -> Shape:
    wave = stroke((cx - 142, cy - 26),
                  [(cx - 92, cy + 58), (cx - 42, cy + 44), (cx, cy)],
                  [(cx + 42, cy - 44), (cx + 92, cy - 58), (cx + 142, cy + 26)], width=92)
    return soften(wave, 38, 10)


def mark_hamza(cx: float, cy: float, scale: float = 1.0) -> Shape:
    def at(x: float, y: float):
        return (cx + x * scale, cy + y * scale)

    head = stroke(at(74, 74), [at(10, 112), at(-66, 88), at(-66, 30)], [at(-66, -14), at(-24, -34), at(56, -26)],
                  width=62 * scale)
    foot = stroke(at(96, -6), [at(-96, -92)], width=62 * scale)
    return soften(union([head, foot]), 24 * scale, 8 * scale)


# ---------------------------------------------------------------------------
# Teeth, bowls and rings
# ---------------------------------------------------------------------------

def bar(x0: float, x1: float) -> Shape:
    """Piece of the baseline connection."""
    return rect(x0, 0, x1, BAR)


def tooth(x0: float, width: float = TOOTH_WIDTH, top: float = TOOTH_TOP) -> Shape:
    """Upright tooth with a fully round top, standing on the baseline."""
    r = width / 2
    return box(x0, 0, x0 + width, top, [0, 0, r, r])


def ring(cx: float, cy: float, rx: float, ry: float) -> Shape:
    return ellipse_path(cx, cy, rx, ry, squircle=0.60)


def eye(cx: float, cy: float, rx: float, ry: float) -> Shape:
    return ellipse_path(cx, cy, rx, ry, squircle=0.60)


def boat(x0: float, x1: float, right_top: float | None = 326, left_top: float = 326, horn: float = 150) -> Shape:
    """Flat, wide bowl of ب ک ف. Pass right_top=None when the letter arrives along the baseline."""
    hull = box(x0, 0, x1, BAR + 80, [150, 150 if right_top else 0, 0, 0])
    inner = box(x0 + horn, BAR, x1 - horn if right_top else x1 + 10, BAR + 90, [46, 46 if right_top else 0, 0, 0])
    parts = [diff(hull, [inner]), rect(x0, BAR + 40, x0 + horn, left_top)]
    if right_top:
        parts.append(rect(x1 - horn, BAR + 40, x1, right_top))
    return union(parts)


def bowl(x0: float, x1: float, right_top: float, left_top: float = 296, bottom: float = -124,
         left_horn: float = 150, right_horn: float = 160, thick: float = 172, round_y: float = 236) -> Shape:
    """Deep round bowl of ن س ص ق ل ی."""
    def cup(a: float, b: float, y: float, ry: float) -> Shape:
        cx = (a + b) / 2
        return union([ellipse_path(cx, y + ry, cx - a, ry, squircle=0.62), rect(a, y + ry, b, 1200)])

    outer = cup(x0, x1, bottom, round_y)
    inner = cup(x0 + left_horn, x1 - right_horn, bottom + thick, round_y - thick + 60)
    caps = [rect(x0 - 1, left_top, x1 - right_horn, 1300), rect(x1 - right_horn - 1, right_top, x1 + 1, 1300)]
    return diff(outer, [inner, *caps])
