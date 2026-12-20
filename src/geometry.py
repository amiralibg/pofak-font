"""Vector geometry, cubic Bezier builders, slit cutters, and comic layer generators."""

from __future__ import annotations

import math
from typing import Iterable, List, Sequence, Tuple, Union

import pathops
import pyclipper

Point = Tuple[float, float]
CLIPPER_SCALE = 100.0


# ---------------------------------------------------------------------------
# Basic vector math
# ---------------------------------------------------------------------------

def _vsub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def _vadd(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def _vmul(a: Point, s: float) -> Point:
    return (a[0] * s, a[1] * s)


def _vlen(a: Point) -> float:
    return math.hypot(a[0], a[1])


def _vnorm(a: Point) -> Point:
    l = math.hypot(a[0], a[1])
    if l < 1e-9:
        return (0.0, 0.0)
    return (a[0] / l, a[1] / l)


def _lerp(a: Point, b: Point, t: float) -> Point:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---------------------------------------------------------------------------
# Path constructors (true cubic Beziers via skia-pathops)
# ---------------------------------------------------------------------------

def rounded_poly(
    points: Sequence[Point],
    radii: Union[float, Sequence[float]],
    tension: float = 0.62,
) -> pathops.Path:
    """Create a closed cubic Bezier path from a polygon with per-vertex squircle rounding.

    tension=0.5523 approximates a circular arc; 0.60-0.65 gives plump, pressurized
    superellipse corners characteristic of comic/bubble display lettering.
    """
    n = len(points)
    if n < 3:
        raise ValueError("rounded_poly requires at least 3 points")

    if isinstance(radii, (int, float)):
        rad_list = [float(radii)] * n
    else:
        rad_list = [float(r) for r in radii]
        if len(rad_list) != n:
            raise ValueError("radii length must match points length")

    # Compute clamped corner tangent start/end points for every vertex
    in_pts: List[Point] = []
    out_pts: List[Point] = []
    used_r: List[float] = []

    for i in range(n):
        p_prev = points[(i - 1) % n]
        p_curr = points[i]
        p_next = points[(i + 1) % n]

        v_in = _vsub(p_prev, p_curr)
        v_out = _vsub(p_next, p_curr)
        len_in = _vlen(v_in)
        len_out = _vlen(v_out)

        r = min(rad_list[i], len_in * 0.48, len_out * 0.48)
        r = max(0.0, r)
        used_r.append(r)

        u_in = _vnorm(v_in)
        u_out = _vnorm(v_out)
        in_pts.append(_vadd(p_curr, _vmul(u_in, r)))
        out_pts.append(_vadd(p_curr, _vmul(u_out, r)))

    p = pathops.Path()
    p.moveTo(*in_pts[0])
    for i in range(n):
        p_curr = points[i]
        pi = in_pts[i]
        po = out_pts[i]
        if used_r[i] > 0.5:
            c1 = _lerp(pi, p_curr, tension)
            c2 = _lerp(po, p_curr, tension)
            p.cubicTo(c1[0], c1[1], c2[0], c2[1], po[0], po[1])
        else:
            p.lineTo(*p_curr)
        next_in = in_pts[(i + 1) % n]
        if _vlen(_vsub(next_in, po)) > 0.5:
            p.lineTo(*next_in)
    p.close()
    return simplify(p)


def smooth_closed_blob(points: Sequence[Point], smoothness: float = 0.34) -> pathops.Path:
    """Create a smooth closed cubic Bezier loop through control points (Catmull-Rom style)."""
    n = len(points)
    if n < 3:
        raise ValueError("smooth_closed_blob requires at least 3 points")

    p = pathops.Path()
    p.moveTo(*points[0])
    for i in range(n):
        p0 = points[(i - 1) % n]
        p1 = points[i]
        p2 = points[(i + 1) % n]
        p3 = points[(i + 2) % n]

        t1 = _vsub(p2, p0)
        t2 = _vsub(p3, p1)
        c1 = _vadd(p1, _vmul(t1, smoothness * 0.5))
        c2 = _vsub(p2, _vmul(t2, smoothness * 0.5))
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    p.close()
    return simplify(p)


def ellipse_path(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float = 0.0,
    squircle: float = 0.58,
) -> pathops.Path:
    """Create an inflated ellipse / superellipse centered at (cx, cy)."""
    k = squircle
    pts_local = [
        ((rx, 0), (rx, ry * k), (rx * k, ry), (0, ry)),
        ((0, ry), (-rx * k, ry), (-rx, ry * k), (-rx, 0)),
        ((-rx, 0), (-rx, -ry * k), (-rx * k, -ry), (0, -ry)),
        ((0, -ry), (rx * k, -ry), (rx, -ry * k), (rx, 0)),
    ]
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def xform(pt: Point) -> Point:
        x, y = pt
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)

    p = pathops.Path()
    p.moveTo(*xform(pts_local[0][0]))
    for _start, c1, c2, end in pts_local:
        a = xform(c1)
        b = xform(c2)
        e = xform(end)
        p.cubicTo(a[0], a[1], b[0], b[1], e[0], e[1])
    p.close()
    return simplify(p)


def _eval_catmull_rom_open(pts: Sequence[Point], samples_per_seg: int = 16) -> List[Point]:
    """Sample an open Catmull-Rom spline smoothly."""
    n = len(pts)
    if n < 2:
        return list(pts)
    if n == 2:
        return [_lerp(pts[0], pts[1], i / samples_per_seg) for i in range(samples_per_seg + 1)]

    # Phantom endpoints for natural tangents
    ext = [
        _vsub(_vmul(pts[0], 2.0), pts[1]),
        *pts,
        _vsub(_vmul(pts[-1], 2.0), pts[-2]),
    ]
    out: List[Point] = []
    for i in range(n - 1):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        steps = samples_per_seg
        for s in range(steps):
            t = s / steps
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    out.append(pts[-1])
    return out


def tapered_stroke(
    spine_pts: Sequence[Point],
    widths: Union[float, Sequence[float]],
    cap_roundness: float = 0.75,
    samples_per_seg: int = 28,
) -> pathops.Path:
    """Build an ultra-smooth, glossy variable-width stroke along a Catmull-Rom spline."""
    n = len(spine_pts)
    if n < 2:
        raise ValueError("tapered_stroke needs at least 2 spine points")

    if isinstance(widths, (int, float)):
        w_ctrl = [float(widths)] * n
    else:
        w_ctrl = [float(w) for w in widths]
        if len(w_ctrl) != n:
            raise ValueError("widths length must match spine_pts length")

    sampled = _eval_catmull_rom_open(spine_pts, samples_per_seg=samples_per_seg)
    m = len(sampled)

    w_sampled: List[float] = []
    for idx in range(m):
        u = idx / (m - 1) * (n - 1)
        seg = min(int(u), n - 2)
        frac = u - seg
        # Quintic smootherstep (C2 continuous width transition — zero subtle ripples!)
        sf = frac * frac * frac * (frac * (frac * 6.0 - 15.0) + 10.0)
        w_sampled.append(w_ctrl[seg] * (1.0 - sf) + w_ctrl[seg + 1] * sf)

    left_pts: List[Point] = []
    right_pts: List[Point] = []
    tangents: List[Point] = []

    for i in range(m):
        if i == 0:
            t = _vnorm(_vsub(sampled[1], sampled[0]))
        elif i == m - 1:
            t = _vnorm(_vsub(sampled[-1], sampled[-2]))
        else:
            t = _vnorm(_vsub(sampled[i + 1], sampled[i - 1]))
        tangents.append(t)
        nx, ny = -t[1], t[0]
        hw = w_sampled[i] * 0.5
        left_pts.append((sampled[i][0] + nx * hw, sampled[i][1] + ny * hw))
        right_pts.append((sampled[i][0] - nx * hw, sampled[i][1] - ny * hw))

    def make_cap(center: Point, tangent: Point, hw: float, is_end: bool) -> List[Point]:
        tx, ty = tangent if is_end else (-tangent[0], -tangent[1])
        nx, ny = -ty, tx
        ext = hw * cap_roundness
        cap_steps = 16
        pts: List[Point] = []
        # Smooth superellipse cap (n=2.35) — glossy pillowy ends without flat facets!
        exp = 2.0 / 2.35
        for k in range(1, cap_steps):
            ang = math.pi * 0.5 - (math.pi * k / cap_steps)
            ca = math.cos(ang)
            sa = math.sin(ang)
            sca = math.copysign(abs(ca) ** exp, ca)
            ssa = math.copysign(abs(sa) ** exp, sa)
            pts.append((
                center[0] + tx * (sca * ext) + nx * (ssa * hw),
                center[1] + ty * (sca * ext) + ny * (ssa * hw),
            ))
        return pts

    end_cap = make_cap(sampled[-1], tangents[-1], w_sampled[-1] * 0.5, is_end=True)
    start_cap = make_cap(sampled[0], tangents[0], w_sampled[0] * 0.5, is_end=False)

    poly = left_pts + end_cap + list(reversed(right_pts)) + start_cap
    return _clipper_poly_to_smooth_path([poly], simplify_tol=0.75)


def slit_cut(
    spine_pts: Sequence[Point],
    widths: Union[float, Sequence[float]] = 30.0,
) -> pathops.Path:
    """Create a smooth, round-tipped curved slit cutter to subtract from a glyph."""
    return tapered_stroke(spine_pts, widths, cap_roundness=0.95, samples_per_seg=14)


# ---------------------------------------------------------------------------
# Boolean & transform operations
# ---------------------------------------------------------------------------

def simplify(p: pathops.Path) -> pathops.Path:
    return pathops.simplify(p, fix_winding=True)


def union(paths: Iterable[pathops.Path]) -> pathops.Path:
    plist = [p for p in paths if p is not None and len(p) > 0]
    if not plist:
        return pathops.Path()
    if len(plist) == 1:
        return simplify(plist[0])
    out = pathops.Path()
    pathops.union(plist, out.getPen(), fix_winding=True)
    return out


def diff(subject: pathops.Path, clips: Iterable[pathops.Path]) -> pathops.Path:
    clist = [c for c in clips if c is not None and len(c) > 0]
    if not clist:
        return simplify(subject)
    out = pathops.Path()
    pathops.difference([subject], clist, out.getPen(), fix_winding=True)
    return out


def translate(p: pathops.Path, dx: float, dy: float) -> pathops.Path:
    out = pathops.Path()
    for verb, pts in p:
        tpts = [(x + dx, y + dy) for (x, y) in pts]
        _replay_verb(out, verb, tpts)
    return out


def scale(p: pathops.Path, sx: float, sy: float, ox: float = 0.0, oy: float = 0.0) -> pathops.Path:
    out = pathops.Path()
    for verb, pts in p:
        tpts = [(ox + (x - ox) * sx, oy + (y - oy) * sy) for (x, y) in pts]
        _replay_verb(out, verb, tpts)
    return simplify(out)


def _replay_verb(dst: pathops.Path, verb: pathops.PathVerb, pts: List[Point]) -> None:
    if verb == pathops.PathVerb.MOVE:
        dst.moveTo(*pts[0])
    elif verb == pathops.PathVerb.LINE:
        dst.lineTo(*pts[0])
    elif verb == pathops.PathVerb.QUAD:
        dst.quadTo(pts[0][0], pts[0][1], pts[1][0], pts[1][1])
    elif verb == pathops.PathVerb.CUBIC:
        dst.cubicTo(pts[0][0], pts[0][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
    elif verb == pathops.PathVerb.CLOSE:
        dst.close()


def path_bounds(p: pathops.Path) -> Tuple[float, float, float, float]:
    """Return (xmin, ymin, xmax, ymax) or (0, 0, 0, 0) if empty."""
    if p is None or len(p) == 0:
        return (0.0, 0.0, 0.0, 0.0)
    b = p.bounds
    if b is None:
        return (0.0, 0.0, 0.0, 0.0)
    return (float(b[0]), float(b[1]), float(b[2]), float(b[3]))


# ---------------------------------------------------------------------------
# Flattening, Clipper dilation (Outline) & 3D extrusion (Shadow)
# ---------------------------------------------------------------------------

def _flatten_cubic(p0: Point, p1: Point, p2: Point, p3: Point, tol: float = 0.8) -> List[Point]:
    """Adaptively flatten a cubic Bezier segment into polyline vertices (excluding p0)."""
    # Flatness criterion: max distance of control points to chord p0-p3
    dx, dy = p3[0] - p0[0], p3[1] - p0[1]
    d2 = abs((p1[0] - p3[0]) * dy - (p1[1] - p3[1]) * dx)
    d3 = abs((p2[0] - p3[0]) * dy - (p2[1] - p3[1]) * dx)
    chord_sq = dx * dx + dy * dy
    if (d2 + d3) * (d2 + d3) <= tol * tol * max(chord_sq, 1.0):
        return [p3]
    p01 = _lerp(p0, p1, 0.5)
    p12 = _lerp(p1, p2, 0.5)
    p23 = _lerp(p2, p3, 0.5)
    p012 = _lerp(p01, p12, 0.5)
    p123 = _lerp(p12, p23, 0.5)
    p0123 = _lerp(p012, p123, 0.5)
    return _flatten_cubic(p0, p01, p012, p0123, tol) + _flatten_cubic(p0123, p123, p23, p3, tol)


def _flatten_quad(p0: Point, p1: Point, p2: Point, tol: float = 0.8) -> List[Point]:
    c1 = _lerp(p0, p1, 2.0 / 3.0)
    c2 = _lerp(p2, p1, 2.0 / 3.0)
    return _flatten_cubic(p0, c1, c2, p2, tol)


def path_to_polygons(p: pathops.Path, tol: float = 0.8) -> List[List[Point]]:
    """Flatten a pathops.Path into closed polygons."""
    polys: List[List[Point]] = []
    curr: List[Point] = []
    last: Point = (0.0, 0.0)
    start: Point = (0.0, 0.0)

    for verb, pts in p:
        if verb == pathops.PathVerb.MOVE:
            if len(curr) >= 3:
                polys.append(curr)
            curr = [pts[0]]
            last = pts[0]
            start = pts[0]
        elif verb == pathops.PathVerb.LINE:
            curr.append(pts[0])
            last = pts[0]
        elif verb == pathops.PathVerb.CUBIC:
            curr.extend(_flatten_cubic(last, pts[0], pts[1], pts[2], tol))
            last = pts[2]
        elif verb == pathops.PathVerb.QUAD:
            curr.extend(_flatten_quad(last, pts[0], pts[1], tol))
            last = pts[1]
        elif verb == pathops.PathVerb.CLOSE:
            if len(curr) >= 3:
                if _vlen(_vsub(curr[-1], start)) < 1e-4:
                    curr.pop()
                if len(curr) >= 3:
                    polys.append(curr)
            curr = []
            last = start
    if len(curr) >= 3:
        polys.append(curr)
    return polys


def _rdp_closed(poly: List[Point], tol: float) -> List[Point]:
    """Simplify a closed polygon using Ramer-Douglas-Peucker while preserving corners."""
    if len(poly) <= 4:
        return poly

    def rdp_open(pts: List[Point], eps: float) -> List[Point]:
        if len(pts) <= 2:
            return pts
        a, b = pts[0], pts[-1]
        abx, aby = b[0] - a[0], b[1] - a[1]
        ab_len = math.hypot(abx, aby)
        max_d = -1.0
        idx = 0
        for i in range(1, len(pts) - 1):
            px, py = pts[i]
            if ab_len < 1e-9:
                d = math.hypot(px - a[0], py - a[1])
            else:
                d = abs((px - a[0]) * aby - (py - a[1]) * abx) / ab_len
            if d > max_d:
                max_d = d
                idx = i
        if max_d > eps:
            left = rdp_open(pts[: idx + 1], eps)
            right = rdp_open(pts[idx:], eps)
            return left[:-1] + right
        return [a, b]

    # Split at two farthest points for stable closed RDP
    best_i = 0
    best_j = len(poly) // 2
    p0 = poly[0]
    best_dist = -1.0
    for i in range(1, len(poly)):
        d = (poly[i][0] - p0[0]) ** 2 + (poly[i][1] - p0[1]) ** 2
        if d > best_dist:
            best_dist = d
            best_j = i

    half1 = rdp_open(poly[best_i : best_j + 1], tol)
    half2 = rdp_open(poly[best_j:] + [poly[best_i]], tol)
    res = half1[:-1] + half2[:-1]
    return res if len(res) >= 3 else poly


def _clipper_poly_to_smooth_path(
    polys: Sequence[Sequence[Point]],
    simplify_tol: float = 1.4,
) -> pathops.Path:
    """Convert polygon contours into a clean, smooth pathops.Path with cubic curves."""
    # First union/clean via Clipper so self-intersections are impossible
    pc = pyclipper.Pyclipper()
    scaled_in = []
    for poly in polys:
        if len(poly) < 3:
            continue
        sp = [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        scaled_in.append(sp)
    if not scaled_in:
        return pathops.Path()

    pc.AddPaths(scaled_in, pyclipper.PT_SUBJECT, True)
    solution = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    return _scaled_clipper_to_path(solution, simplify_tol=simplify_tol)


def _chaikin_smooth_closed(pts: List[Point], sharp_deg: float = 36.0, passes: int = 2) -> List[Point]:
    """Corner-preserving Chaikin curve refinement: eliminates micro-wobbles while keeping crisp corners."""
    curr = list(pts)
    for _ in range(passes):
        n = len(curr)
        if n < 5:
            break
        # Identify true sharp corners to pin untouched
        is_corner = [False] * n
        for i in range(n):
            v1 = _vnorm(_vsub(curr[i], curr[(i - 1) % n]))
            v2 = _vnorm(_vsub(curr[(i + 1) % n], curr[i]))
            dot = max(-1.0, min(1.0, v1[0] * v2[0] + v1[1] * v2[1]))
            if math.degrees(math.acos(dot)) >= sharp_deg:
                is_corner[i] = True

        nxt: List[Point] = []
        for i in range(n):
            p_prev = curr[(i - 1) % n]
            p_curr = curr[i]
            p_next = curr[(i + 1) % n]
            if is_corner[i]:
                nxt.append(p_curr)
            else:
                # 1/4 - 3/4 smooth Chaikin midpoint pair on smooth runs (skip if segment is very long flat edge)
                d_prev = _vlen(_vsub(p_curr, p_prev))
                d_next = _vlen(_vsub(p_next, p_curr))
                if d_prev > 120.0 or d_next > 120.0:
                    nxt.append(p_curr)
                else:
                    # Gentle B-spline relaxation: 0.2*prev + 0.6*curr + 0.2*next (keeps exact vertex count!)
                    nxt.append((
                        0.20 * p_prev[0] + 0.60 * p_curr[0] + 0.20 * p_next[0],
                        0.20 * p_prev[1] + 0.60 * p_curr[1] + 0.20 * p_next[1],
                    ))
        curr = nxt
    return curr


def _scaled_clipper_to_path(
    solution: Sequence[Sequence[Tuple[int, int]]],
    simplify_tol: float = 0.85,
) -> pathops.Path:
    """Convert pyclipper integer solution polygons to glossy, G1-smooth cubic Bezier curves."""
    out = pathops.Path()
    for spoly in solution:
        if len(spoly) < 3:
            continue
        pts = [(x / CLIPPER_SCALE, y / CLIPPER_SCALE) for x, y in spoly]
        pts = _chaikin_smooth_closed(pts, sharp_deg=34.0, passes=2)
        pts = _rdp_closed(pts, simplify_tol)
        n = len(pts)
        if n < 3:
            continue

        sharp = [False] * n
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_curr = pts[i]
            p_next = pts[(i + 1) % n]
            v1 = _vnorm(_vsub(p_curr, p_prev))
            v2 = _vnorm(_vsub(p_next, p_curr))
            dot = max(-1.0, min(1.0, v1[0] * v2[0] + v1[1] * v2[1]))
            ang = math.degrees(math.acos(dot))
            if ang >= 38.0:
                sharp[i] = True

        tangents: List[Point] = [(0.0, 0.0)] * n
        for i in range(n):
            if not sharp[i]:
                d_in = _vlen(_vsub(pts[i], pts[(i - 1) % n]))
                d_out = _vlen(_vsub(pts[(i + 1) % n], pts[i]))
                # Chord-length weighted tangent prevents bulges at uneven spans!
                u_in = _vnorm(_vsub(pts[i], pts[(i - 1) % n]))
                u_out = _vnorm(_vsub(pts[(i + 1) % n], pts[i]))
                tangents[i] = _vnorm((u_in[0] * d_out + u_out[0] * d_in, u_in[1] * d_out + u_out[1] * d_in))

        out.moveTo(*pts[0])
        for i in range(n):
            j = (i + 1) % n
            a, b = pts[i], pts[j]
            seg_len = _vlen(_vsub(b, a))
            if sharp[i] and sharp[j]:
                out.lineTo(*b)
            else:
                k = seg_len * 0.34
                if not sharp[i]:
                    c1 = _vadd(a, _vmul(tangents[i], k))
                else:
                    c1 = _lerp(a, b, 0.33)
                if not sharp[j]:
                    c2 = _vsub(b, _vmul(tangents[j], k))
                else:
                    c2 = _lerp(b, a, 0.33)
                out.cubicTo(c1[0], c1[1], c2[0], c2[1], b[0], b[1])
        out.close()

    return simplify(out)


def dilate_path(p: pathops.Path, radius: float) -> pathops.Path:
    """Create the glossy, vector-clean dilated comic-ink Outline backplate for a glyph."""
    if p is None or len(p) == 0:
        return pathops.Path()

    polys = path_to_polygons(p, tol=0.5)
    scaled = [
        [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        for poly in polys
        if len(poly) >= 3
    ]
    if not scaled:
        return pathops.Path()

    pc = pyclipper.Pyclipper()
    pc.AddPaths(scaled, pyclipper.PT_SUBJECT, True)
    cleaned = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    pco = pyclipper.PyclipperOffset(arc_tolerance=0.22 * CLIPPER_SCALE)
    pco.AddPaths(cleaned, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    dilated = pco.Execute(radius * CLIPPER_SCALE)
    return _scaled_clipper_to_path(dilated, simplify_tol=1.0)


def erode_path(p: pathops.Path, inset: float) -> pathops.Path:
    """Slim a master glyph inward by `inset` units for the readable companion Bold text weight."""
    if p is None or len(p) == 0 or inset <= 0:
        return p

    polys = path_to_polygons(p, tol=0.5)
    scaled = [
        [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        for poly in polys
        if len(poly) >= 3
    ]
    if not scaled:
        return pathops.Path()

    pc = pyclipper.Pyclipper()
    pc.AddPaths(scaled, pyclipper.PT_SUBJECT, True)
    cleaned = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    pco = pyclipper.PyclipperOffset(arc_tolerance=0.22 * CLIPPER_SCALE)
    pco.AddPaths(cleaned, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    eroded = pco.Execute(-inset * CLIPPER_SCALE)
    if not eroded:
        return p
    return _scaled_clipper_to_path(eroded, simplify_tol=0.9)


def extrude_shadow_path(
    p: pathops.Path,
    outline_radius: float,
    dx: float,
    dy: float,
    steps: int = 10,
) -> pathops.Path:
    """Create a silky-smooth 3D extruded comic drop-shadow distinct from Outline."""
    if p is None or len(p) == 0:
        return pathops.Path()

    polys = path_to_polygons(p, tol=0.6)
    scaled = [
        [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        for poly in polys
        if len(poly) >= 3
    ]
    if not scaled:
        return pathops.Path()

    pc0 = pyclipper.Pyclipper()
    pc0.AddPaths(scaled, pyclipper.PT_SUBJECT, True)
    cleaned = pc0.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    pco = pyclipper.PyclipperOffset(arc_tolerance=0.30 * CLIPPER_SCALE)
    pco.AddPaths(cleaned, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    base_shadow = pco.Execute((outline_radius * 0.82) * CLIPPER_SCALE)

    pc = pyclipper.Pyclipper()
    t_start = 0.38
    for s in range(steps + 1):
        t = t_start + (1.0 - t_start) * (s / max(1, steps))
        sx = int(round(dx * t * CLIPPER_SCALE))
        sy = int(round(dy * t * CLIPPER_SCALE))
        shifted = [[(x + sx, y + sy) for (x, y) in poly] for poly in base_shadow]
        pc.AddPaths(shifted, pyclipper.PT_SUBJECT, True)

    extruded = pc.Execute(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)
    return _scaled_clipper_to_path(extruded, simplify_tol=1.2)


# ---------------------------------------------------------------------------
# Drawing helpers to UFO & SVG
# ---------------------------------------------------------------------------

def draw_path_to_pen(p: pathops.Path, pen) -> None:
    """Replay a pathops.Path into a ufoLib2 / fontTools pen as pure cubic Beziers."""
    if p is None or len(p) == 0:
        return
    last: Point = (0.0, 0.0)
    start: Point = (0.0, 0.0)
    for verb, pts in p:
        if verb == pathops.PathVerb.MOVE:
            pen.moveTo(pts[0])
            last = pts[0]
            start = pts[0]
        elif verb == pathops.PathVerb.LINE:
            pen.lineTo(pts[0])
            last = pts[0]
        elif verb == pathops.PathVerb.CUBIC:
            pen.curveTo(pts[0], pts[1], pts[2])
            last = pts[2]
        elif verb == pathops.PathVerb.QUAD:
            c1 = _lerp(last, pts[0], 2.0 / 3.0)
            c2 = _lerp(pts[1], pts[0], 2.0 / 3.0)
            pen.curveTo(c1, c2, pts[1])
            last = pts[1]
        elif verb == pathops.PathVerb.CLOSE:
            pen.closePath()
            last = start


def path_to_svg_d(p: pathops.Path, flip_y: bool = True, y_height: float = 0.0) -> str:
    """Convert pathops.Path to SVG path d-string (optionally flipping Y for SVG coords)."""
    if p is None or len(p) == 0:
        return ""

    def fy(y: float) -> float:
        return (y_height - y) if flip_y else y

    parts: List[str] = []
    for verb, pts in p:
        if verb == pathops.PathVerb.MOVE:
            parts.append(f"M {pts[0][0]:.2f} {fy(pts[0][1]):.2f}")
        elif verb == pathops.PathVerb.LINE:
            parts.append(f"L {pts[0][0]:.2f} {fy(pts[0][1]):.2f}")
        elif verb == pathops.PathVerb.CUBIC:
            parts.append(
                f"C {pts[0][0]:.2f} {fy(pts[0][1]):.2f} "
                f"{pts[1][0]:.2f} {fy(pts[1][1]):.2f} "
                f"{pts[2][0]:.2f} {fy(pts[2][1]):.2f}"
            )
        elif verb == pathops.PathVerb.QUAD:
            parts.append(
                f"Q {pts[0][0]:.2f} {fy(pts[0][1]):.2f} "
                f"{pts[1][0]:.2f} {fy(pts[1][1]):.2f}"
            )
        elif verb == pathops.PathVerb.CLOSE:
            parts.append("Z")
    return " ".join(parts)
