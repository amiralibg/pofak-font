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
    samples_per_seg: int = 34,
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
        cap_steps = 20
        pts: List[Point] = []
        # Smooth superellipse cap (n=2.25) — liquid-smooth pillowy ends
        exp = 2.0 / 2.25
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
    return _clipper_poly_to_smooth_path([poly], simplify_tol=0.48)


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


def _resample_open_arc(pts: List[Point], step: float = 8.0) -> List[Point]:
    """Resample an open polyline at uniform arc-length intervals (keeping exact endpoints)."""
    if len(pts) <= 2:
        return list(pts)
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + _vlen(_vsub(pts[i], pts[i - 1])))
    total = cum[-1]
    if total < step * 1.5:
        return list(pts)
    n_seg = max(2, int(round(total / step)))
    out = [pts[0]]
    j = 0
    for k in range(1, n_seg):
        target = total * (k / n_seg)
        while j < len(cum) - 2 and cum[j + 1] < target:
            j += 1
        span = cum[j + 1] - cum[j]
        t = (target - cum[j]) / span if span > 1e-9 else 0.0
        out.append(_lerp(pts[j], pts[j + 1], t))
    out.append(pts[-1])
    return out


def _taubin_smooth_open(pts: List[Point], passes: int = 8, lam: float = 0.45, mu: float = -0.47) -> List[Point]:
    """Volume-preserving Taubin (lambda/mu) low-pass smoothing on an open run with pinned endpoints.

    Completely eliminates hand-sketched micro-wobbles while preserving exact stroke thickness
    and flat straight runs!
    """
    if len(pts) <= 3:
        return list(pts)
    curr = list(pts)
    n = len(curr)
    for _ in range(passes):
        for w in (lam, mu):
            nxt = [curr[0]]
            for i in range(1, n - 1):
                mx = 0.5 * (curr[i - 1][0] + curr[i + 1][0])
                my = 0.5 * (curr[i - 1][1] + curr[i + 1][1])
                nxt.append((curr[i][0] + w * (mx - curr[i][0]), curr[i][1] + w * (my - curr[i][1])))
            nxt.append(curr[-1])
            curr = nxt
    return curr


def _taubin_smooth_closed(pts: List[Point], passes: int = 8, lam: float = 0.45, mu: float = -0.47) -> List[Point]:
    """Volume-preserving Taubin smoothing on an all-smooth closed loop (e.g. circles, ovals, bowls)."""
    n = len(pts)
    if n <= 4:
        return list(pts)
    curr = list(pts)
    for _ in range(passes):
        for w in (lam, mu):
            nxt = []
            for i in range(n):
                p_prev = curr[(i - 1) % n]
                p_next = curr[(i + 1) % n]
                mx = 0.5 * (p_prev[0] + p_next[0])
                my = 0.5 * (p_prev[1] + p_next[1])
                nxt.append((curr[i][0] + w * (mx - curr[i][0]), curr[i][1] + w * (my - curr[i][1])))
            curr = nxt
    return curr


def _eval_cubic(p0: Point, c1: Point, c2: Point, p3: Point, t: float) -> Point:
    mt = 1.0 - t
    mt2 = mt * mt
    t2 = t * t
    return (
        mt2 * mt * p0[0] + 3.0 * mt2 * t * c1[0] + 3.0 * mt * t2 * c2[0] + t2 * t * p3[0],
        mt2 * mt * p0[1] + 3.0 * mt2 * t * c1[1] + 3.0 * mt * t2 * c2[1] + t2 * t * p3[1],
    )


def _fit_cubic_segment(
    pts: List[Point],
    t_hat1: Point,
    t_hat2: Point,
    max_err: float,
    depth: int = 0,
) -> List[Tuple[Point, Point, Point]]:
    """Philip Schneider's least-squares cubic Bezier fitter (Graphic Gems).

    Returns a list of (c1, c2, end_pt) cubic segments matching `pts` within `max_err`.
    """
    n = len(pts)
    p0, p3 = pts[0], pts[-1]
    if n == 2:
        dist = _vlen(_vsub(p3, p0)) / 3.0
        return [(_vadd(p0, _vmul(t_hat1, dist)), _vadd(p3, _vmul(t_hat2, dist)), p3)]

    # Chord-length parameterization
    u = [0.0]
    for i in range(1, n):
        u.append(u[-1] + _vlen(_vsub(pts[i], pts[i - 1])))
    total = u[-1]
    if total < 1e-6:
        return [(_lerp(p0, p3, 1.0 / 3.0), _lerp(p0, p3, 2.0 / 3.0), p3)]
    u = [x / total for x in u]

    # Build least-squares 2x2 matrix for alpha1, alpha2
    c00 = c01 = c11 = x0 = x1 = 0.0
    for i in range(n):
        ti = u[i]
        mt = 1.0 - ti
        b0 = mt * mt * mt
        b1 = 3.0 * mt * mt * ti
        b2 = 3.0 * mt * ti * ti
        b3 = ti * ti * ti

        a1 = (t_hat1[0] * b1, t_hat1[1] * b1)
        a2 = (t_hat2[0] * b2, t_hat2[1] * b2)
        c00 += a1[0] * a1[0] + a1[1] * a1[1]
        c01 += a1[0] * a2[0] + a1[1] * a2[1]
        c11 += a2[0] * a2[0] + a2[1] * a2[1]

        tmp_x = pts[i][0] - (p0[0] * (b0 + b1) + p3[0] * (b2 + b3))
        tmp_y = pts[i][1] - (p0[1] * (b0 + b1) + p3[1] * (b2 + b3))
        x0 += a1[0] * tmp_x + a1[1] * tmp_y
        x1 += a2[0] * tmp_x + a2[1] * tmp_y

    det = c00 * c11 - c01 * c01
    if abs(det) < 1e-9:
        alpha1 = alpha2 = total / 3.0
    else:
        alpha1 = (c11 * x0 - c01 * x1) / det
        alpha2 = (c00 * x1 - c01 * x0) / det

    # Guard against negative/wild handle lengths
    seg_len = _vlen(_vsub(p3, p0))
    eps = 1e-6 * max(seg_len, 1.0)
    if alpha1 < eps or alpha2 < eps or alpha1 > total * 1.2 or alpha2 > total * 1.2:
        alpha1 = alpha2 = total / 3.0

    c1 = _vadd(p0, _vmul(t_hat1, alpha1))
    c2 = _vadd(p3, _vmul(t_hat2, alpha2))

    # Check max squared error
    worst_err = 0.0
    split_idx = n // 2
    for i in range(1, n - 1):
        q = _eval_cubic(p0, c1, c2, p3, u[i])
        d = _vlen(_vsub(pts[i], q))
        if d > worst_err:
            worst_err = d
            split_idx = i

    if worst_err <= max_err or depth >= 8 or n <= 4:
        return [(c1, c2, p3)]

    # Split at point of worst error with smooth shared tangent
    split_idx = max(1, min(n - 2, split_idx))
    t_center = _vnorm(_vsub(pts[split_idx + 1], pts[split_idx - 1]))
    if _vlen(t_center) < 1e-6:
        t_center = _vnorm(_vsub(p3, p0))
    left = _fit_cubic_segment(pts[: split_idx + 1], t_hat1, (-t_center[0], -t_center[1]), max_err, depth + 1)
    right = _fit_cubic_segment(pts[split_idx:], t_center, t_hat2, max_err, depth + 1)
    return left + right


def _is_nearly_straight(pts: List[Point], tol: float = 0.55) -> bool:
    if len(pts) <= 2:
        return True
    a, b = pts[0], pts[-1]
    abx, aby = b[0] - a[0], b[1] - a[1]
    ab_len = math.hypot(abx, aby)
    if ab_len < 1e-6:
        return True
    for p in pts[1:-1]:
        d = abs((p[0] - a[0]) * aby - (p[1] - a[1]) * abx) / ab_len
        if d > tol:
            return False
    return True


def _scaled_clipper_to_path(
    solution: Sequence[Sequence[Tuple[int, int]]],
    simplify_tol: float = 0.72,
) -> pathops.Path:
    """Convert pyclipper polygons to foundry-grade smooth cubic Beziers (Taubin + Schneider fitter)."""
    out = pathops.Path()
    for spoly in solution:
        if len(spoly) < 3:
            continue
        # Drop microscopic boolean dust specks (< 160 sq font units)
        area_u2 = abs(pyclipper.Area(spoly)) / (CLIPPER_SCALE * CLIPPER_SCALE)
        if area_u2 < 160.0:
            continue

        raw_pts = [(x / CLIPPER_SCALE, y / CLIPPER_SCALE) for x, y in spoly]
        # Clean duplicate consecutive vertices
        pts: List[Point] = []
        for p in raw_pts:
            if not pts or _vlen(_vsub(p, pts[-1])) > 0.25:
                pts.append(p)
        if len(pts) > 2 and _vlen(_vsub(pts[0], pts[-1])) <= 0.25:
            pts.pop()
        if len(pts) < 3:
            continue

        # Detect intentional sharp corners (angle >= 46 deg) OR endpoints of long straight baseline edges
        n = len(pts)
        corners: List[int] = []
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_curr = pts[i]
            p_next = pts[(i + 1) % n]
            d_in = _vlen(_vsub(p_curr, p_prev))
            d_out = _vlen(_vsub(p_next, p_curr))
            v1 = _vnorm(_vsub(p_curr, p_prev))
            v2 = _vnorm(_vsub(p_next, p_curr))
            dot = max(-1.0, min(1.0, v1[0] * v2[0] + v1[1] * v2[1]))
            ang = math.degrees(math.acos(dot))
            # Pin sharp corners AND corners meeting long flat edges (e.g., baseline join cuts!)
            if ang >= 44.0 or (ang >= 18.0 and (d_in > 32.0 or d_out > 32.0)):
                corners.append(i)

        if not corners:
            # All-smooth closed loop (ellipse, bowl, dot, etc.):
            # Uniformly resample, Taubin-smooth with zero shrinkage, then split at 2 extrema for clean Schneider cubics!
            loop = pts + [pts[0]]
            res = _resample_open_arc(loop, step=7.0)[:-1]
            res = _taubin_smooth_closed(res, passes=6)
            m = len(res)
            if m < 4:
                continue
            # Split at leftmost and rightmost extrema for symmetric, clean cubic nodes
            idx_min = min(range(m), key=lambda k: (res[k][0], res[k][1]))
            res = res[idx_min:] + res[:idx_min]
            half = max(2, m // 2)
            run1 = res[: half + 1]
            run2 = res[half:] + [res[0]]

            t0 = _vnorm(_vsub(res[1], res[-1]))
            th = _vnorm(_vsub(res[(half + 1) % m], res[half - 1]))
            segs = (
                _fit_cubic_segment(run1, t0, (-th[0], -th[1]), max_err=simplify_tol)
                + _fit_cubic_segment(run2, th, (-t0[0], -t0[1]), max_err=simplify_tol)
            )
            out.moveTo(*res[0])
            for c1, c2, end in segs:
                out.cubicTo(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
            out.close()
        else:
            # Split contour into runs between pinned corners
            out.moveTo(*pts[corners[0]])
            nc = len(corners)
            for ci in range(nc):
                s_idx = corners[ci]
                e_idx = corners[(ci + 1) % nc]
                if nc == 1:
                    # Single-corner closed contour (e.g. teardrop comma, vav, beh.fina):
                    # split smoothly at the opposite point so p0 != p3 for Schneider cubic fitting!
                    full_run = pts[s_idx:] + pts[: s_idx + 1]
                    run_res = _resample_open_arc(full_run, step=7.0)
                    run_sm = _taubin_smooth_open(run_res, passes=6)
                    hm = max(2, len(run_sm) // 2)
                    r1 = run_sm[: hm + 1]
                    r2 = run_sm[hm:]
                    k1 = min(2, len(r1) - 1)
                    k2 = max(0, len(r2) - 3)
                    t_start = _vnorm(_vsub(r1[k1], r1[0]))
                    t_mid = _vnorm(_vsub(run_sm[min(len(run_sm) - 1, hm + 1)], run_sm[max(0, hm - 1)]))
                    t_end = _vnorm(_vsub(r2[k2], r2[-1]))
                    segs = (
                        _fit_cubic_segment(r1, t_start, (-t_mid[0], -t_mid[1]), max_err=simplify_tol)
                        + _fit_cubic_segment(r2, t_mid, t_end, max_err=simplify_tol)
                    )
                    for c1, c2, end in segs:
                        out.cubicTo(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
                    continue

                if e_idx > s_idx:
                    run = pts[s_idx : e_idx + 1]
                else:
                    run = pts[s_idx:] + pts[: e_idx + 1]

                if _is_nearly_straight(run, tol=0.55):
                    out.lineTo(*run[-1])
                else:
                    run_res = _resample_open_arc(run, step=7.0)
                    run_sm = _taubin_smooth_open(run_res, passes=6)
                    # Estimate clean endpoint tangents over ~2-step chord
                    k1 = min(2, len(run_sm) - 1)
                    k2 = max(0, len(run_sm) - 3)
                    t_start = _vnorm(_vsub(run_sm[k1], run_sm[0]))
                    t_end = _vnorm(_vsub(run_sm[k2], run_sm[-1]))
                    segs = _fit_cubic_segment(run_sm, t_start, t_end, max_err=simplify_tol)
                    for c1, c2, end in segs:
                        out.cubicTo(c1[0], c1[1], c2[0], c2[1], end[0], end[1])
            out.close()

    return simplify(out)


def polish_glyph_path(
    p: pathops.Path,
    adv: int,
    connect_left: bool = False,
    connect_right: bool = False,
    join_bot: float = 0.0,
    join_top: float = 176.0,
    fillet_radius: float = 12.0,
    join_overlap: float = 3.0,
) -> pathops.Path:
    """Foundry-grade optical polish pass on a finished master glyph:

    1. Extends connecting baseline stubs outward so concave-corner filleting never rounds join ends.
    2. Applies gentle concave-corner filleting (morphological closing `r = fillet_radius`) to turn
       harsh union armpits into silky optical ink transitions!
    3. Re-fits all curves with Taubin smoothing + Schneider least-squares cubic Beziers.
    4. Trims connecting baseline stubs cleanly to [-join_overlap, adv + join_overlap] so Fill
       NEVER bleeds past Outline while maintaining a 100% solid 6u seamless join!
    """
    if p is None or len(p) == 0:
        return pathops.Path()

    ext = _extend_connecting_baseline(p, adv, connect_left, connect_right, join_bot, join_top)

    # Flatten cleanly and apply concave fillet (dilate +r then erode -r) while protecting internal counters
    polys = path_to_polygons(ext, tol=0.38)
    scaled = [
        [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        for poly in polys
        if len(poly) >= 3
    ]
    if not scaled:
        return pathops.Path()

    pc = pyclipper.Pyclipper()
    pc.AddPaths(scaled, pyclipper.PT_SUBJECT, True)
    tree = pc.Execute2(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    # Separate outer shells (which benefit from concave-corner filleting) from internal holes (keep crisp!)
    outer_shells: List[List[Tuple[int, int]]] = []
    hole_polys: List[List[Tuple[int, int]]] = []
    island_polys: List[List[Tuple[int, int]]] = []

    def _walk(node, depth: int = 0) -> None:
        for ch in node.Childs:
            if depth == 0:
                outer_shells.append(ch.Contour)
            elif depth == 1:
                hole_polys.append(ch.Contour)
            else:
                island_polys.append(ch.Contour)
            _walk(ch, depth + 1)

    _walk(tree, 0)

    # Concave fillet ONLY on outer shells (never shrinks or plugs internal slit/oval counters!)
    if fillet_radius > 0 and outer_shells:
        # Only fillet large letter bodies, leave small dots crisp and round
        big_shells = []
        small_shells = []
        for s in outer_shells:
            area = abs(pyclipper.Area(s)) / (CLIPPER_SCALE * CLIPPER_SCALE)
            if area >= 26000.0:
                big_shells.append(s)
            else:
                small_shells.append(s)

        filleted_big = big_shells
        if big_shells:
            pco1 = pyclipper.PyclipperOffset(arc_tolerance=0.14 * CLIPPER_SCALE)
            pco1.AddPaths(big_shells, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
            grown = pco1.Execute(fillet_radius * CLIPPER_SCALE)
            if grown:
                pco2 = pyclipper.PyclipperOffset(arc_tolerance=0.14 * CLIPPER_SCALE)
                pco2.AddPaths(grown, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
                shrunk = pco2.Execute(-fillet_radius * CLIPPER_SCALE)
                if shrunk:
                    filleted_big = shrunk
        all_outer = filleted_big + small_shells
    else:
        all_outer = outer_shells

    # Re-subtract crisp internal holes & add any islands back
    outer_path = _scaled_clipper_to_path(all_outer, simplify_tol=0.58)
    if hole_polys:
        # Reverse hole winding to positive for pathops difference
        hole_pos = [list(reversed(h)) for h in hole_polys]
        hole_path = _scaled_clipper_to_path(hole_pos, simplify_tol=0.45)
        result = diff(outer_path, [hole_path])
    else:
        result = outer_path

    if island_polys:
        isl_path = _scaled_clipper_to_path(island_polys, simplify_tol=0.45)
        result = union([result, isl_path])

    return _trim_join_extensions(
        result,
        adv,
        connect_left,
        connect_right,
        y_min=join_bot - 10.0,
        y_max=join_top + 10.0,
        overlap=join_overlap,
    )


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

    pco = pyclipper.PyclipperOffset(arc_tolerance=0.18 * CLIPPER_SCALE)
    pco.AddPaths(cleaned, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
    dilated = pco.Execute(radius * CLIPPER_SCALE)
    return _scaled_clipper_to_path(dilated, simplify_tol=0.78)


def erode_path(p: pathops.Path, inset: float, dot_inset: float | None = None) -> pathops.Path:
    """Optically slim a master glyph inward for the cleaner companion Display Bold cut.

    When `dot_inset` is provided, small standalone contours (Persian dots / diacritics)
    receive a much gentler inset so they stay plump and legible instead of shrinking to pinpricks.
    """
    if p is None or len(p) == 0 or inset <= 0:
        return p

    polys = path_to_polygons(p, tol=0.4)
    scaled = [
        [(int(round(x * CLIPPER_SCALE)), int(round(y * CLIPPER_SCALE))) for x, y in poly]
        for poly in polys
        if len(poly) >= 3
    ]
    if not scaled:
        return pathops.Path()

    pc = pyclipper.Pyclipper()
    pc.AddPaths(scaled, pyclipper.PT_SUBJECT, True)
    tree = pc.Execute2(pyclipper.CT_UNION, pyclipper.PFT_NONZERO, pyclipper.PFT_NONZERO)

    def _poly_area_u2(contour: Sequence[Tuple[int, int]]) -> float:
        return abs(pyclipper.Area(contour)) / (CLIPPER_SCALE * CLIPPER_SCALE)

    # Separate outer shells + their nested holes into "body" vs "small dot" groups
    body_paths: List[List[Tuple[int, int]]] = []
    dot_paths: List[List[Tuple[int, int]]] = []

    def _collect(node) -> None:
        for child in node.Childs:
            area = _poly_area_u2(child.Contour)
            is_small_dot = (dot_inset is not None) and (area < 28000.0) and (len(child.Childs) == 0)
            if is_small_dot:
                dot_paths.append(child.Contour)
            else:
                body_paths.append(child.Contour)
                for hole in child.Childs:
                    body_paths.append(hole.Contour)
                    # Recurse for any islands inside holes
                    _collect(hole)

    _collect(tree)

    out_sol: List[List[Tuple[int, int]]] = []
    if body_paths:
        pco = pyclipper.PyclipperOffset(arc_tolerance=0.18 * CLIPPER_SCALE)
        pco.AddPaths(body_paths, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        out_sol.extend(pco.Execute(-inset * CLIPPER_SCALE))
    if dot_paths:
        di = dot_inset if dot_inset is not None else inset
        pco_d = pyclipper.PyclipperOffset(arc_tolerance=0.18 * CLIPPER_SCALE)
        pco_d.AddPaths(dot_paths, pyclipper.JT_ROUND, pyclipper.ET_CLOSEDPOLYGON)
        out_sol.extend(pco_d.Execute(-di * CLIPPER_SCALE))

    if not out_sol:
        return p
    return _scaled_clipper_to_path(out_sol, simplify_tol=0.65)


def _rect_path(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    p = pathops.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y0)
    p.lineTo(x1, y1)
    p.lineTo(x0, y1)
    p.close()
    return p


def _extend_connecting_baseline(
    p: pathops.Path,
    adv: int,
    connect_left: bool,
    connect_right: bool,
    join_bot: float = 0.0,
    join_top: float = 176.0,
    ext: float = 260.0,
) -> pathops.Path:
    """Temporarily extend connecting baseline stubs outward so dilation never caps join seams."""
    parts = [p]
    if connect_left:
        parts.append(_rect_path(-ext, join_bot, 20.0, join_top))
    if connect_right:
        parts.append(_rect_path(adv - 20.0, join_bot, adv + ext, join_top))
    return union(parts)


def _trim_join_extensions(
    p: pathops.Path,
    adv: int,
    connect_left: bool,
    connect_right: bool,
    y_min: float = -120.0,
    y_max: float = 280.0,
    overlap: float = 2.0,
) -> pathops.Path:
    """Slice away ONLY the synthetic baseline extension tails outside [-overlap, adv+overlap]."""
    clips: List[pathops.Path] = []
    if connect_left:
        clips.append(_rect_path(-500.0, y_min, -overlap, y_max))
    if connect_right:
        clips.append(_rect_path(adv + overlap, y_min, adv + 500.0, y_max))
    if not clips:
        return p
    return diff(p, clips)


def hollow_outline_path(
    p: pathops.Path,
    radius: float,
    adv: int,
    connect_left: bool = False,
    connect_right: bool = False,
    join_bot: float = 0.0,
    join_top: float = 176.0,
    inner_overlap: float = 2.5,
) -> pathops.Path:
    """Build a crisp, readable HOLLOW comic outline (Outline \\ inset(Fill)) with open Persian joins!

    - Standalone: renders as an ultra-clean hollow comic outline with inked internal slit counters.
    - Stacked over Pofak-Regular or inside COLR: zero hairline seam and zero black walls cutting joins!
    """
    if p is None or len(p) == 0:
        return pathops.Path()
    ext_fill = _extend_connecting_baseline(p, adv, connect_left, connect_right, join_bot, join_top)
    outer = dilate_path(ext_fill, radius)
    # Inset the cutout by `inner_overlap` so stacking with Fill has zero anti-aliasing crack
    inner = erode_path(ext_fill, inner_overlap) if inner_overlap > 0 else ext_fill
    hollow = diff(outer, [inner])
    return _trim_join_extensions(
        hollow,
        adv,
        connect_left,
        connect_right,
        y_min=join_bot - radius - 30.0,
        y_max=join_top + radius + 30.0,
        overlap=3.0,
    )


def hollow_3d_path(
    p: pathops.Path,
    outline_radius: float,
    dx: float,
    dy: float,
    steps: int,
    adv: int,
    connect_left: bool = False,
    connect_right: bool = False,
    join_bot: float = 0.0,
    join_top: float = 176.0,
    inner_overlap: float = 2.5,
) -> pathops.Path:
    """Build a single-font monochrome 3D Sticker font: (Outline ∪ 3D Shadow) \\ inset(Fill)!

    Completely readable on its own in EVERY app (even apps without COLR color font support),
    with open seamless Persian baseline joins and crisp black internal slit counters.
    """
    if p is None or len(p) == 0:
        return pathops.Path()
    ext_fill = _extend_connecting_baseline(p, adv, connect_left, connect_right, join_bot, join_top)
    outer = dilate_path(ext_fill, outline_radius)
    shd = extrude_shadow_path(ext_fill, outline_radius=outline_radius, dx=dx, dy=dy, steps=steps)
    combined = union([outer, shd])
    inner = erode_path(ext_fill, inner_overlap) if inner_overlap > 0 else ext_fill
    hollow = diff(combined, [inner])
    # Trim synthetic extension tails cleanly at join boundaries (including below baseline for shadow)
    return _trim_join_extensions(
        hollow,
        adv,
        connect_left,
        connect_right,
        y_min=join_bot - outline_radius + min(0.0, dy) - 40.0,
        y_max=join_top + outline_radius + 30.0,
        overlap=3.0,
    )


def colr_shadow_path(
    p: pathops.Path,
    outline_radius: float,
    dx: float,
    dy: float,
    steps: int,
    adv: int,
    connect_left: bool = False,
    connect_right: bool = False,
    join_bot: float = 0.0,
    join_top: float = 176.0,
) -> pathops.Path:
    """Build a COLR-safe 3D extruded shadow ribbon (Shadow \\ Outline) that never cuts joined Fills!"""
    if p is None or len(p) == 0:
        return pathops.Path()
    ext_fill = _extend_connecting_baseline(p, adv, connect_left, connect_right, join_bot, join_top)
    outer = dilate_path(ext_fill, outline_radius - 2.0)
    shd = extrude_shadow_path(ext_fill, outline_radius=outline_radius, dx=dx, dy=dy, steps=steps)
    ribbon = diff(shd, [outer])
    # Never spill across the neighbor's connecting baseline join plane!
    return _trim_join_extensions(
        ribbon,
        adv,
        connect_left,
        connect_right,
        y_min=join_bot - outline_radius + min(0.0, dy) - 40.0,
        y_max=join_top + outline_radius + 30.0,
        overlap=3.0,
    )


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
