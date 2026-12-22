"""Kerning measured from the drawings.

Each pair of letters that stand side by side without joining is set so that the shortest distance
between the two shapes is LETTER_GAP. Nothing can touch, and tails still tuck under neighbours.
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, List, Tuple

from config import LETTER_GAP
from geometry import Shape

STEP = 10
Y_MIN, Y_MAX = -420, 1100
ROWS = (Y_MAX - Y_MIN) // STEP
EMPTY = 1e6
REACH = int(LETTER_GAP // STEP)
GRAIN = 4  # Kerning is rounded to this, always towards more space; one step is not worth a pair

Profile = List[float]
ClassPair = Tuple[List[str], List[str], int]


def _extents(shape: Shape) -> Tuple[Profile, Profile]:
    """Leftmost and rightmost x in each row."""
    left, right = [EMPTY] * ROWS, [-EMPTY] * ROWS
    for contour in shape.contours:
        for (x0, y0), (x1, y1) in zip(contour, contour[1:] + contour[:1]):
            steps = max(1, math.ceil(abs(y1 - y0) / 4))
            for i in range(steps + 1):
                t = i / steps
                row = int((y0 + (y1 - y0) * t - Y_MIN) // STEP)
                if 0 <= row < ROWS:
                    x = x0 + (x1 - x0) * t
                    left[row] = min(left[row], x)
                    right[row] = max(right[row], x)
    return left, right


def _grow(space: Profile) -> Profile:
    """Space left beside a shape after surrounding it with a LETTER_GAP margin."""
    out = [EMPTY] * ROWS
    for dy in range(-REACH, REACH + 1):
        reach = math.sqrt(LETTER_GAP ** 2 - (max(0, abs(dy) - 1) * STEP) ** 2) if dy else LETTER_GAP
        for row in range(max(0, -dy), min(ROWS, ROWS - dy)):
            value = space[row] - reach
            if value < out[row + dy]:
                out[row + dy] = value
    return out


class Spacer:
    def __init__(self, glyphs: Dict[str, Tuple[Shape, float]]):
        self.before: Dict[str, Profile] = {}  # Space from the origin to the shape
        self.after: Dict[str, Profile] = {}   # Space from the shape to the advance, margin included
        for name, (shape, advance) in glyphs.items():
            left, right = _extents(shape)
            self.before[name] = left
            self.after[name] = _grow([advance - x if x > -EMPTY else EMPTY for x in right])

    def kern(self, left: str, right: str, tuck: int) -> int:
        """Adjustment between two glyphs in visual order; it never tightens by more than `tuck`."""
        tightest = min(a + b for a, b in zip(self.after[left], self.before[right]))
        value = max(-tuck, GRAIN * math.ceil(-tightest / GRAIN))
        return value if abs(value) > GRAIN else 0

    def classes(self, lefts: Iterable[str], rights: Iterable[str], tuck: int) -> List[ClassPair]:
        """Kerning for every pair, with glyphs that behave alike gathered into classes."""
        rights = sorted(rights)
        rows: Dict[Tuple[int, ...], List[str]] = {}
        for a in sorted(lefts):
            rows.setdefault(tuple(self.kern(a, b, tuck) for b in rights), []).append(a)
        columns: Dict[Tuple[int, ...], List[str]] = {}
        for i, b in enumerate(rights):
            columns.setdefault(tuple(row[i] for row in rows), []).append(b)
        return [(members, group, value) for column, group in columns.items()
                for members, value in zip(rows.values(), column) if value]
