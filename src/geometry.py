"""Exact outline geometry for Pofaki.

A Shape is a set of closed polygons, dense enough (chords of 4 units or less, 0.001 unit grid)
that every boolean, offset and shadow is exact to well under a font unit. Curves are fitted once,
at the very end, by `fit_contour`. Fitting between operations is what made older releases lumpy.
"""

from __future__ import annotations

import math
from functools import cached_property
from typing import Iterable, List, Sequence, Tuple, Union

import pyclipper

Point = Tuple[float, float]
Contour = List[Point]
Segment = Tuple[Point, ...]  # (end,) is a line, (c1, c2, end) is a cubic

GRID = 1000.0
MAX_CHORD = 4.0
ARC_TOLERANCE = 0.02


class Shape:
    """Closed contours under the nonzero rule: outer contours counter-clockwise, holes clockwise."""

    def __init__(self, contours: Iterable[Contour] = ()):
        self.contours = [c for c in contours if len(c) >= 3]

    def __len__(self) -> int:
        return len(self.contours)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Shape) and self.contours == other.contours

    __hash__ = None

    @cached_property
    def bounds(self) -> Tuple[float, float, float, float]:
        if not self.contours:
            return (0.0, 0.0, 0.0, 0.0)
        xs = [x for c in self.contours for x, _ in c]
        ys = [y for c in self.contours for _, y in c]
        return (min(xs), min(ys), max(xs), max(ys))

    @cached_property
    def fitted(self) -> List[Tuple[Point, List[Segment]]]:
        """(start, segments) for every contour, with smooth curves and nodes at the extremes."""
        return [f for f in (fit_contour(c) for c in self.contours) if f]


def path_bounds(shape: Shape) -> Tuple[float, float, float, float]:
    return shape.bounds


# ---------------------------------------------------------------------------
# Vector helpers
# ---------------------------------------------------------------------------

def _sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def _along(a: Point, direction: Point, s: float) -> Point:
    return (a[0] + direction[0] * s, a[1] + direction[1] * s)


def _dist(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _unit(a: Point) -> Point:
    length = math.hypot(*a)
    return (a[0] / length, a[1] / length) if length > 1e-9 else (0.0, 0.0)


def _lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _cubic(p0: Point, p1: Point, p2: Point, p3: Point, t: float) -> Point:
    m = 1.0 - t
    a, b, c, d = m * m * m, 3 * m * m * t, 3 * m * t * t, t * t * t
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
            a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def sample_cubic(p0: Point, p1: Point, p2: Point, p3: Point, chord: float = MAX_CHORD) -> Contour:
    """Points after p0, no further apart than `chord`."""
    n = max(4, math.ceil((_dist(p0, p1) + _dist(p1, p2) + _dist(p2, p3)) / chord))
    return [_cubic(p0, p1, p2, p3, i / n) for i in range(1, n + 1)]


# ---------------------------------------------------------------------------
# Booleans and offsets
# ---------------------------------------------------------------------------

def _to_grid(contours: Iterable[Contour]) -> List[List[Tuple[int, int]]]:
    return [[(round(x * GRID), round(y * GRID)) for x, y in c] for c in contours]


def _from_grid(paths) -> Shape:
    # Specks under one square unit are rounding residue from touching edges.
    return Shape([(x / GRID, y / GRID) for x, y in p] for p in paths
                 if abs(pyclipper.Area(p)) >= GRID * GRID)


def _boolean(kind: int, subject: Sequence[Contour], clip: Sequence[Contour] = ()) -> Shape:
    if not subject:
        return Shape()
    pc = pyclipper.Pyclipper()
    pc.AddPaths(_to_grid(subject), pyclipper.PT_SUBJECT, True)
    if clip:
        pc.AddPaths(_to_grid(clip), pyclipper.PT_CLIP, True)
    return _from_grid(pc.Execute(kind, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO))


def union(shapes: Iterable[Shape]) -> Shape:
    return _boolean(pyclipper.CT_UNION, [c for s in shapes for c in s.contours])


def diff(subject: Shape, clips: Iterable[Shape]) -> Shape:
    return _boolean(pyclipper.CT_DIFFERENCE, subject.contours, union(clips).contours)


def intersect(a: Shape, b: Shape) -> Shape:
    if not a or not b:
        return Shape()
    return _boolean(pyclipper.CT_INTERSECTION, a.contours, b.contours)


def translate(shape: Shape, dx: float, dy: float) -> Shape:
    return Shape([(x + dx, y + dy) for x, y in c] for c in shape.contours)


def offset(shape: Shape, distance: float) -> Shape:
    """Grow (positive) or shrink (negative) with round joins."""
    if not shape or not distance:
        return shape
    pco = pyclipper.PyclipperOffset(2.0, ARC_TOLERANCE * GRID)
    pco.AddPaths(_to_grid(shape.contours), pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    return _from_grid(pco.Execute(distance * GRID))


def soften(shape: Shape, convex: float, concave: float) -> Shape:
    """Round every corner to one radius: convex corners by opening, concave ones by closing."""
    if convex:
        shape = offset(offset(shape, -convex), convex)
    if concave:
        shape = offset(offset(shape, concave), -concave)
    return shape


def extrude(shape: Shape, dx: float, dy: float) -> Shape:
    """The exact area swept by moving `shape` along (dx, dy)."""
    parts = [c for s in (shape, translate(shape, dx, dy)) for c in s.contours]
    for contour in shape.contours:
        for a, b in zip(contour, contour[1:] + contour[:1]):
            quad = [a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]
            if (b[0] - a[0]) * dy - (b[1] - a[1]) * dx < 0:
                quad.reverse()
            parts.append(quad)
    return _boolean(pyclipper.CT_UNION, parts)


# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------

def rect(x0: float, y0: float, x1: float, y1: float) -> Shape:
    return Shape([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])


def polygon(*points: Point) -> Shape:
    return _boolean(pyclipper.CT_UNION, [list(points)] if _signed_area(points) > 0 else [list(points)[::-1]])


def _signed_area(points: Sequence[Point]) -> float:
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, [*points[1:], points[0]]))


def rounded_poly(points: Sequence[Point], radii: Union[float, Sequence[float]], tension: float = 0.60) -> Shape:
    """Polygon with a cubic corner of the given radius at every vertex."""
    n = len(points)
    radii = [radii] * n if isinstance(radii, (int, float)) else radii
    out: Contour = []
    for i, (p, r) in enumerate(zip(points, radii, strict=True)):
        before, after = points[i - 1], points[(i + 1) % n]
        # Two corners sharing an edge split it in proportion to their radii.
        r *= min(1.0, *(_dist(p, q) / (r + other) for q, other in
                        ((before, radii[i - 1]), (after, radii[(i + 1) % n])) if r + other > 0), 1.0)
        start, end = _along(p, _unit(_sub(before, p)), r), _along(p, _unit(_sub(after, p)), r)
        out.append(start)
        if r > 0:
            out += sample_cubic(start, _lerp(start, p, tension), _lerp(end, p, tension), end)
    return polygon(*out)


def box(x0: float, y0: float, x1: float, y1: float, r: Union[float, Sequence[float]] = 0.0) -> Shape:
    """Rectangle; radii run bottom-left, bottom-right, top-right, top-left."""
    return rounded_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def ellipse_path(cx: float, cy: float, rx: float, ry: float, angle_deg: float = 0.0, squircle: float = 0.5523) -> Shape:
    """Ellipse; squircle above 0.5523 makes it fuller towards the corners."""
    k = squircle
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))

    def at(x: float, y: float) -> Point:
        return (cx + x * rx * ca - y * ry * sa, cy + x * rx * sa + y * ry * ca)

    out: Contour = []
    for (x0, y0), (x1, y1) in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))):
        out += sample_cubic(at(x0, y0), at(x0 + k * x1, y0 + k * y1), at(x1 + k * x0, y1 + k * y0), at(x1, y1))
    return polygon(*out)


def _sweep(spine: Contour, widths: Sequence[float]) -> Shape:
    """Area covered by a flat-ended pen of changing width along a dense spine."""
    n = len(spine)
    normals = []
    for i in range(n):
        t = _unit(_sub(spine[min(i + 1, n - 1)], spine[max(i - 1, 0)]))
        normals.append((-t[1], t[0]))
    left = [_along(p, nrm, w / 2) for p, nrm, w in zip(spine, normals, widths)]
    right = [_along(p, nrm, -w / 2) for p, nrm, w in zip(spine, normals, widths)]
    parts = []
    for i in range(n - 1):
        quad = polygon(right[i], right[i + 1], left[i + 1], left[i])
        parts += quad.contours
    return _boolean(pyclipper.CT_UNION, parts)


def stroke(start: Point, *segments: Sequence[Point], width: Union[float, Tuple[float, float]]) -> Shape:
    """Flat-ended pen stroke. Each segment is [end] for a line or [c1, c2, end] for a curve.

    Give two widths to taper evenly from start to end.
    """
    spine: Contour = [start]
    for seg in segments:
        # A straight part stays one span, so its edges come out as true lines.
        spine += seg if len(seg) == 1 else sample_cubic(spine[-1], *seg)
    w0, w1 = (width, width) if isinstance(width, (int, float)) else width
    length = [0.0]
    for a, b in zip(spine, spine[1:]):
        length.append(length[-1] + _dist(a, b))
    return _sweep(spine, [w0 + (w1 - w0) * s / length[-1] for s in length])


def tapered_stroke(spine_pts: Sequence[Point], widths: Union[float, Sequence[float]],
                   cap_roundness: float = 0.75, samples_per_seg: int = 34) -> Shape:
    """Round-capped stroke through control points, with a width at each one.

    Two points make a plain straight wedge.
    """
    n = len(spine_pts)
    widths = [widths] * n if isinstance(widths, (int, float)) else widths
    spine: Contour = []
    ws: List[float] = []
    ends = [_sub((2 * spine_pts[0][0], 2 * spine_pts[0][1]), spine_pts[1]), *spine_pts,
            _sub((2 * spine_pts[-1][0], 2 * spine_pts[-1][1]), spine_pts[-2])]
    for i in range(n - 1):
        p0, p1, p2, p3 = ends[i:i + 4]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        pts = sample_cubic(p1, c1, c2, p2) if n > 2 else [p2]
        if not spine:
            spine.append(p1)
            ws.append(widths[0])
        for k, p in enumerate(pts, 1):
            t = k / len(pts)
            spine.append(p)
            ws.append(widths[i] + (widths[i + 1] - widths[i]) * t * t * (3 - 2 * t))
    caps = []
    for p, q, w in ((spine[0], spine[1], ws[0]), (spine[-1], spine[-2], ws[-1])):
        angle = math.degrees(math.atan2(p[1] - q[1], p[0] - q[0]))
        caps.append(ellipse_path(p[0], p[1], w / 2 * cap_roundness, w / 2, angle, 0.60))
    return union([_sweep(spine, ws), *caps])


def slit_cut(spine_pts: Sequence[Point], widths: Union[float, Sequence[float]] = 30.0) -> Shape:
    """Round-tipped cutter for counters and notches."""
    return tapered_stroke(spine_pts, widths, cap_roundness=0.95)


# ---------------------------------------------------------------------------
# Curve fitting
# ---------------------------------------------------------------------------

LINE_MIN = 18.0      # Straight edges at least this long stay lines
CORNER_DEG = 14.0    # Sharper turns are real corners, not samples of a curve
FIT_ERROR = 0.3


def _turn(a: Point, b: Point) -> float:
    return math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))


def _clean(contour: Contour) -> Contour:
    """Drop repeated and collinear points so each straight edge is a single span."""
    pts = [p for i, p in enumerate(contour) if _dist(p, contour[i - 1]) > 0.02]
    out: Contour = []
    n = len(pts)
    for i, p in enumerate(pts):
        a, b = _sub(p, out[-1] if out else pts[i - 1]), _sub(pts[(i + 1) % n], p)
        if abs(_turn(a, b)) > 0.03:
            out.append(p)
    return out


def _fit(pts: Contour, t0: Point, t1: Point, depth: int = 0) -> List[Segment]:
    """Least-squares cubics through pts; t0 points into the run, t1 points back into it."""
    p0, p3 = pts[0], pts[-1]
    if len(pts) == 2:
        d = _dist(p0, p3) / 3
        return [(_along(p0, t0, d), _along(p3, t1, d), p3)]
    u = [0.0]
    for a, b in zip(pts, pts[1:]):
        u.append(u[-1] + _dist(a, b))
    total = u[-1]
    u = [s / total for s in u]
    best = None
    for _ in range(4):
        c00 = c01 = c11 = x0 = x1 = 0.0
        for p, t in zip(pts, u):
            m = 1 - t
            b0, b1, b2, b3 = m * m * m, 3 * m * m * t, 3 * m * t * t, t * t * t
            a1, a2 = (t0[0] * b1, t0[1] * b1), (t1[0] * b2, t1[1] * b2)
            rx = p[0] - p0[0] * (b0 + b1) - p3[0] * (b2 + b3)
            ry = p[1] - p0[1] * (b0 + b1) - p3[1] * (b2 + b3)
            c00 += a1[0] * a1[0] + a1[1] * a1[1]
            c01 += a1[0] * a2[0] + a1[1] * a2[1]
            c11 += a2[0] * a2[0] + a2[1] * a2[1]
            x0 += a1[0] * rx + a1[1] * ry
            x1 += a2[0] * rx + a2[1] * ry
        det = c00 * c11 - c01 * c01
        h0 = (c11 * x0 - c01 * x1) / det if abs(det) > 1e-12 else total / 3
        h1 = (c00 * x1 - c01 * x0) / det if abs(det) > 1e-12 else total / 3
        if not (0.02 * total < h0 < total and 0.02 * total < h1 < total):
            h0 = h1 = total / 3
        c1, c2 = _along(p0, t0, h0), _along(p3, t1, h1)
        error, worst = max((_dist(p, _cubic(p0, c1, c2, p3, t)), i) for i, (p, t) in enumerate(zip(pts, u)))
        if best is None or error < best[0]:
            best = (error, worst, c1, c2)
        if error <= FIT_ERROR * 0.5:
            break
        # Newton step: move each parameter to the nearest point of the current curve.
        for i in range(1, len(pts) - 1):
            t, m = u[i], 1 - u[i]
            q = _sub(_cubic(p0, c1, c2, p3, t), pts[i])
            d1 = [3 * (m * m * (c1[k] - p0[k]) + 2 * m * t * (c2[k] - c1[k]) + t * t * (p3[k] - c2[k])) for k in (0, 1)]
            d2 = [6 * (m * (c2[k] - 2 * c1[k] + p0[k]) + t * (p3[k] - 2 * c2[k] + c1[k])) for k in (0, 1)]
            den = d1[0] ** 2 + d1[1] ** 2 + q[0] * d2[0] + q[1] * d2[1]
            if abs(den) > 1e-9:
                u[i] = min(1.0, max(0.0, t - (q[0] * d1[0] + q[1] * d1[1]) / den))
        u.sort()
    error, worst, c1, c2 = best
    if error <= FIT_ERROR or depth > 7 or len(pts) < 5:
        return [(c1, c2, p3)]
    k = max(2, min(len(pts) - 3, worst))
    t = _unit(_sub(pts[k + 1], pts[k - 1]))
    return _fit(pts[:k + 1], t0, (-t[0], -t[1]), depth + 1) + _fit(pts[k:], t, t1, depth + 1)


def fit_contour(contour: Contour) -> Tuple[Point, List[Segment]] | None:
    """Turn a dense polygon into lines and smooth cubics with nodes at corners and extremes."""
    pts = _clean(contour)
    n = len(pts)
    if n < 3:
        return None
    edges = [_sub(pts[(i + 1) % n], pts[i]) for i in range(n)]
    is_line = [math.hypot(*e) >= LINE_MIN for e in edges]

    # node index -> (incoming tangent, outgoing tangent)
    nodes: dict[int, Tuple[Point, Point]] = {}
    for i in range(n):
        e_in, e_out = edges[i - 1], edges[i]
        turn = _turn(e_in, e_out)
        if abs(turn) > CORNER_DEG:
            # Extrapolate half a chord so a curve ending at a corner keeps its true direction.
            nodes[i] = (_end_tangent(edges, is_line, i, -1), _end_tangent(edges, is_line, i, 1))
        elif is_line[i - 1] != is_line[i]:
            t = _unit(e_in if is_line[i - 1] else e_out)
            nodes[i] = (t, t)
        elif is_line[i]:
            nodes[i] = (_unit(e_in), _unit(e_out))
    for i in range(n):
        if i in nodes or is_line[i] or is_line[i - 1]:
            continue
        e_in, e_out = edges[i - 1], edges[i]
        for k in (0, 1):
            if e_in[k] * e_out[k] <= 0 and e_in[k] != 0:
                # Skip an extreme that nearly coincides with an existing node.
                if any((i + s * d) % n in nodes for d in range(1, 4) for s in (-1, 1)):
                    break
                t = (0.0, math.copysign(1.0, e_out[1])) if k == 0 else (math.copysign(1.0, e_out[0]), 0.0)
                nodes[i] = (t, t)
                break
    if len(nodes) < 2:
        for i in (0, n // 2):
            t = _unit(_sub(pts[(i + 1) % n], pts[i - 1]))
            nodes[i] = (t, t)

    order = sorted(nodes)
    segments: List[Segment] = []
    for a, b in zip(order, order[1:] + [order[0] + n]):
        if b == a + 1 and is_line[a % n]:
            segments.append((pts[b % n],))
            continue
        t_in = nodes[b % n][0]
        run = [pts[i % n] for i in range(a, b + 1)]
        # The samples are exact, so a few dozen describe a smooth run as well as hundreds do.
        step = max(1, (len(run) - 1) // 30)
        run = run[:-1:step] + [run[-1]]
        segments += _fit(run, nodes[a][1], (-t_in[0], -t_in[1]))
    return pts[order[0]], segments


def _end_tangent(edges: List[Point], is_line: List[bool], i: int, side: int) -> Point:
    n = len(edges)
    first, second = (i % n, (i + 1) % n) if side > 0 else ((i - 1) % n, (i - 2) % n)
    t = _unit(edges[first])
    if is_line[first] or is_line[second] or abs(_turn(edges[first], edges[second])) > CORNER_DEG:
        return t
    half = math.atan2(edges[first][1], edges[first][0]) - math.radians(
        _turn(edges[first], edges[second])) * math.hypot(*edges[first]) / (
        math.hypot(*edges[first]) + math.hypot(*edges[second]))
    return (math.cos(half), math.sin(half))


# ---------------------------------------------------------------------------
# Layers: outline and shadow, open where Persian letters join
# ---------------------------------------------------------------------------

JOIN_REACH = 300.0


def with_joins(shape: Shape, adv: float, left: bool, right: bool, bot: float, top: float) -> Shape:
    """Run the baseline bar on past each joining side, as if the neighbour were there."""
    parts = [shape]
    if left:
        parts.append(rect(-JOIN_REACH, bot, 60, top))
    if right:
        parts.append(rect(adv - 60, bot, adv + JOIN_REACH, top))
    return union(parts) if len(parts) > 1 else shape


def cut_joins(shape: Shape, adv: float, left: bool, right: bool, bot: float, top: float, overlap: float) -> Shape:
    """Remove the borrowed bars again. Anything above or below the band belongs to the letter."""
    clips = []
    if left:
        clips.append(rect(-JOIN_REACH - 200, bot, -overlap, top))
    if right:
        clips.append(rect(adv + overlap, bot, adv + JOIN_REACH + 200, top))
    return diff(shape, clips) if clips else shape


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def draw_path_to_pen(shape: Shape, pen) -> None:
    for start, segments in shape.fitted:
        pen.moveTo(start)
        for seg in segments:
            if len(seg) == 1:
                pen.lineTo(seg[0])
            else:
                pen.curveTo(*seg)
        pen.closePath()


def path_to_svg_d(shape: Shape, y_height: float = 0.0) -> str:
    """SVG path data with y pointing down from `y_height`."""
    def fmt(p: Point) -> str:
        return f"{p[0]:.2f} {y_height - p[1]:.2f}"

    parts: List[str] = []
    for start, segments in shape.fitted:
        parts.append("M " + fmt(start))
        parts += [("L " if len(s) == 1 else "C ") + " ".join(map(fmt, s)) for s in segments]
        parts.append("Z")
    return " ".join(parts)
