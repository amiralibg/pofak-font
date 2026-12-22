"""The Persian alphabet in every joining form, لا ligatures, digits, vowel marks and punctuation."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List

from components import (
    DotStyle,
    bar,
    boat,
    bowl,
    build,
    dot_single,
    eye,
    mark_hamza,
    mark_madda,
    ring,
    tooth,
)
from config import ALEF_TOP, BAR, CLEAR, JOIN_OVERLAP, SIDE, TOOTH_TOP, TOOTH_WIDTH
from geometry import (
    Shape,
    box,
    diff,
    ellipse_path,
    polygon,
    rect,
    rounded_poly,
    sample_cubic,
    slit_cut,
    soften,
    stroke,
    tapered_stroke,
    translate,
    union,
)


@dataclass
class GlyphDef:
    name: str
    width: int
    path: Shape
    unicode: int | None = None
    is_mark: bool = False
    mark_anchor: str | None = None  # "top" or "bottom" for combining marks


def _g(name: str, width: float, path: Shape, unicode: int | None = None,
       is_mark: bool = False, mark_anchor: str | None = None) -> GlyphDef:
    return GlyphDef(name, int(round(width)), path, unicode, is_mark, mark_anchor)


def _add(shape: Shape, *marks: Shape) -> Shape:
    return union([shape, *marks])


# ---------------------------------------------------------------------------
# ا آ أ إ
# ---------------------------------------------------------------------------

def build_alef_family() -> List[GlyphDef]:
    w = 212
    x0, x1 = SIDE, SIDE + w
    cx = (x0 + x1) / 2
    adv, adv_f = x1 + SIDE, x1 + CLEAR

    def stem(top: float, joined: bool) -> Shape:
        return build([rect(x0, 0, x1, top)], adv_f if joined else adv, right=joined)

    out = []
    for name, cp, top, mark in [
        ("alef", 0x0627, ALEF_TOP, None),
        ("alefMadda", 0x0622, 604, mark_madda(cx, 742)),
        ("alefHamzaAbove", 0x0623, 604, mark_hamza(cx, 762, 0.85)),
        ("alefHamzaBelow", 0x0625, ALEF_TOP, mark_hamza(cx, -152, 0.85)),
    ]:
        extra = [mark] if mark else []
        out.append(_g(name, adv, _add(stem(top, False), *extra), cp))
        out.append(_g(name + ".fina", adv_f, _add(stem(top, True), *extra)))
    return out


# ---------------------------------------------------------------------------
# ب پ ت ث
# ---------------------------------------------------------------------------

def _tooth_init(extra: float = 0) -> tuple[Shape, float, float]:
    """Body, advance and dot centre of the first tooth in a word."""
    x0 = CLEAR + 14 + extra
    x1 = x0 + 158
    adv = x1 + SIDE
    return build([bar(0, x1 - 60), tooth(x0, 158)], adv, left=True), adv, (x0 + x1) / 2


def _tooth_medi() -> tuple[Shape, float, float]:
    adv = TOOTH_WIDTH + 2 * CLEAR
    return build([bar(0, adv), tooth(CLEAR)], adv, left=True, right=True), adv, adv / 2


def build_beh_family(dots: DotStyle) -> List[GlyphDef]:
    x0, x1 = SIDE, 536
    isol, w_isol, c_isol = build([boat(x0, x1)], x1 + SIDE), x1 + SIDE, (x0 + x1) / 2
    init, w_init, c_init = _tooth_init()
    wide, w_wide, c_wide = _tooth_init(34)
    medi, w_medi, c_medi = _tooth_medi()
    w_fina = 440
    fina, c_fina = build([boat(x0, w_fina, right_top=None)], w_fina, right=True), 232

    out = []
    for name, cp, above, mark in [
        ("beh", 0x0628, False, lambda cx, y, s: dot_single(cx, y - 8)),
        ("peh", 0x067E, False, lambda cx, y, s: dots.triple_below(cx, y)),
        ("teh", 0x062A, True, lambda cx, y, s: dots.double(cx, y, s)),
        ("theh", 0x062B, True, lambda cx, y, s: dots.triple_above(cx, y)),
    ]:
        y_bowl, y_tooth = (330, TOOTH_TOP + 96) if above else (-100, -100)
        if name in ("teh", "theh"):
            y_bowl = 346
        out += [
            _g(name, w_isol, _add(isol, mark(c_isol, y_bowl, 1.0)), cp),
            _g(name + ".init", w_init, _add(init, mark(c_init, y_tooth, 0.88))),
            _g(name + ".init.calt", w_wide, _add(wide, mark(c_wide, y_tooth, 0.88))),
            _g(name + ".medi", w_medi, _add(medi, mark(c_medi, y_tooth, 0.84))),
            _g(name + ".fina", w_fina, _add(fina, mark(c_fina + (52 if above else 0), y_bowl, 1.0))),
        ]
    return out


# ---------------------------------------------------------------------------
# ج چ ح خ
# ---------------------------------------------------------------------------

def _hah_belly(x_end: float) -> Shape:
    """Slanted throat and open belly under the roof."""
    return stroke((x_end - 60, 372), [(300, 336), (102, 250), (102, 92)],
                  [(102, -70), (210, -134), (x_end + 10, -118)], width=(150, 156))


def build_hah_family(dots: DotStyle) -> List[GlyphDef]:
    adv_i = 520
    isol = build([_hah_belly(476), stroke((62, 350), [(150, 392), (300, 384), (476, 366)], width=(136, 150))], adv_i)

    adv_f = 660
    roof = stroke((62, 350), [(140, 388), (280, 388), (390, 376)], [(540, 360), (568, 280), (568, 88)], width=(136, 164))
    fina = build([_hah_belly(460), roof, bar(486, adv_f)], adv_f, right=True)

    def arch(joined: bool) -> tuple[Shape, float]:
        adv = 508 if joined else 478
        hood = stroke((56, 384), [(170, 464), (370, 440), (370, 262)], [(370, 170), (352, 100), (352, 0)],
                      width=(134, 166))
        return build([bar(0, adv if joined else 420), hood], adv, left=True, right=joined), adv

    init, w_init = arch(False)
    medi, w_medi = arch(True)

    def tcheh_in(cx: float) -> Shape:
        return union([dots.double(cx, 146, 0.74), dot_single(cx, 40, 0.74)])

    out = []
    for name, cp, inside, below, above in [
        ("hah", 0x062D, None, None, None),
        ("jeem", 0x062C, lambda cx: dot_single(cx, 100, 0.94), lambda cx: dot_single(cx, -108), None),
        ("tcheh", 0x0686, tcheh_in, lambda cx: dots.triple_below(cx, -100), None),
        ("khah", 0x062E, None, None, lambda cx, y: dot_single(cx, y)),
    ]:
        def dress(shape: Shape, inner_x: float, below_x: float, top: tuple[float, float], enclosed: bool) -> Shape:
            if above:
                return _add(shape, above(*top))
            mark, x = (inside, inner_x) if enclosed else (below, below_x)
            return _add(shape, mark(x)) if mark else shape

        out += [
            _g(name, adv_i, dress(isol, 330, 0, (262, 566), True), cp),
            _g(name + ".init", w_init, dress(init, 0, 214, (244, 592), False)),
            _g(name + ".medi", w_medi, dress(medi, 0, 214, (244, 592), False)),
            _g(name + ".fina", adv_f, dress(fina, 336, 0, (280, 566), True)),
        ]
    return out


# ---------------------------------------------------------------------------
# د ذ
# ---------------------------------------------------------------------------

def build_dal_family() -> List[GlyphDef]:
    def body(adv: float, joined: bool) -> Shape:
        back = stroke((118, 384), [(236, 330), (270, 220), (262, 70)], width=(180, 196))
        foot = box(SIDE, 0, 358, BAR, [0, 90 if not joined else 0, 0, 0])
        return build([back, foot], adv, right=joined)

    adv_i, adv_f = 382, 396
    isol, fina = body(adv_i, False), body(adv_f, True)
    return [
        _g("dal", adv_i, isol, 0x062F),
        _g("dal.fina", adv_f, fina),
        _g("thal", adv_i, _add(isol, dot_single(206, 554)), 0x0630),
        _g("thal.fina", adv_f, _add(fina, dot_single(206, 554))),
    ]


# ---------------------------------------------------------------------------
# ر ز ژ
# ---------------------------------------------------------------------------

def build_reh_family(dots: DotStyle) -> List[GlyphDef]:
    adv_i = 350
    isol = build([stroke((232, 330), [(232, 200)], [(232, 20), (180, -70), (52, -96)], width=(188, 172))], adv_i)
    adv_f = 372
    fina = build([bar(260, adv_f), stroke((372, 88), [(300, 88)], [(238, 60), (222, -70), (52, -100)], width=(176, 168))],
                 adv_f, right=True)
    return [
        _g("reh", adv_i, isol, 0x0631),
        _g("reh.fina", adv_f, fina),
        _g("zeh", adv_i, _add(isol, dot_single(232, 452)), 0x0632),
        _g("zeh.fina", adv_f, _add(fina, dot_single(236, 300))),
        _g("jeh", adv_i, _add(isol, dots.triple_above(232, 432)), 0x0698),
        _g("jeh.fina", adv_f, _add(fina, dots.triple_above(236, 284))),
    ]


# ---------------------------------------------------------------------------
# س ش
# ---------------------------------------------------------------------------

def build_seen_family(dots: DotStyle) -> List[GlyphDef]:
    w, gap = 128, 60
    pitch = w + gap

    def teeth(x: float, count: int) -> list[Shape]:
        return [tooth(x + i * pitch, w) for i in range(count)]

    def head(joined: bool) -> tuple[Shape, float, float]:
        x = CLEAR + (0 if joined else 10)
        end = x + 2 * pitch + w
        adv = end + (CLEAR if joined else SIDE)
        return build([bar(0, adv if joined else end - 50), *teeth(x, 3)], adv, left=True, right=joined), adv, x + pitch + w / 2

    def full(joined: bool) -> tuple[Shape, float, float]:
        x = 460 - w
        end = x + 2 * pitch + w
        adv = end + (CLEAR if joined else SIDE)
        cup = bowl(SIDE, 460, TOOTH_TOP - 60, right_horn=w)
        parts = [cup, bar(400, adv if joined else end - 50), *teeth(x, 3)]
        # The first tooth stands on the bowl, so clear the bowl's inside again.
        return build(parts, adv, right=joined), adv, x + pitch + w / 2

    forms = [("", full(False)), (".init", head(False)), (".medi", head(True)), (".fina", full(True))]
    out = []
    for name, cp in (("seen", 0x0633), ("sheen", 0x0634)):
        for suffix, (body, adv, cx) in forms:
            shape = _add(body, dots.triple_above(cx, TOOTH_TOP + 94)) if name == "sheen" else body
            out.append(_g(name + suffix, adv, shape, cp if not suffix else None))
    return out


# ---------------------------------------------------------------------------
# ص ض ط ظ
# ---------------------------------------------------------------------------

def _almond(x0: float, x1: float, top: float = 330) -> tuple[Shape, Shape]:
    """Low loop with a level base, and its counter."""
    loop = box(x0, 0, x1, top, [0, 110, 168, 190])
    cy = 176
    return loop, eye((x0 + x1) / 2 + 8, cy, (x1 - x0) / 2 - 104, 42)


def build_sad_family() -> List[GlyphDef]:
    w = 136

    def head(joined: bool) -> tuple[Shape, float, float]:
        x = CLEAR + (0 if joined else 6)
        lx0 = x + w - 4
        lx1 = lx0 + 372
        adv = lx1 + (CLEAR if joined else SIDE)
        loop, hole = _almond(lx0, lx1)
        return build([bar(0, adv if joined else lx1 - 120), tooth(x, w), loop], adv,
                     left=True, right=joined, counters=[hole]), adv, (lx0 + lx1) / 2

    def full(joined: bool) -> tuple[Shape, float, float]:
        lx0, lx1 = 456, 828
        adv = lx1 + (CLEAR if joined else SIDE)
        loop, hole = _almond(lx0, lx1)
        cup = bowl(SIDE, 460, TOOTH_TOP - 60, right_horn=w)
        return build([cup, tooth(460 - w, w), bar(400, adv if joined else lx1 - 120), loop], adv,
                     right=joined, counters=[hole]), adv, (lx0 + lx1) / 2

    out = []
    for name, cp in (("sad", 0x0635), ("dad", 0x0636)):
        for suffix, (body, adv, cx) in [("", full(False)), (".init", head(False)), (".medi", head(True)), (".fina", full(True))]:
            shape = _add(body, dot_single(cx, 446)) if name == "dad" else body
            out.append(_g(name + suffix, adv, shape, cp if not suffix else None))
    return out


def build_tah_family() -> List[GlyphDef]:
    def body(left: bool, right: bool) -> tuple[Shape, float]:
        x0 = CLEAR if left else SIDE
        x1 = x0 + 440
        adv = x1 + (CLEAR if right else SIDE)
        loop, _ = _almond(x0 + 60, x1)
        hole = eye(x1 - 158, 176, 74, 42)
        mast = rect(x0, 0, x0 + 178, ALEF_TOP)
        return build([mast, loop, bar(0 if left else x0, adv if right else x1 - 120)], adv,
                     left=left, right=right, counters=[hole]), adv

    out = []
    for name, cp in (("tah", 0x0637), ("zah", 0x0638)):
        for suffix, left, right in [("", False, False), (".init", True, False), (".medi", True, True), (".fina", False, True)]:
            shape, adv = body(left, right)
            if name == "zah":
                shape = _add(shape, dot_single((CLEAR if left else SIDE) + 312, 450))
            out.append(_g(name + suffix, adv, shape, cp if not suffix else None))
    return out


# ---------------------------------------------------------------------------
# ع غ
# ---------------------------------------------------------------------------

def build_ain_family() -> List[GlyphDef]:
    adv_i = 484
    isol = build([
        stroke((396, 414), [(250, 474), (122, 440), (122, 334)], [(122, 236), (240, 226), (386, 232)], width=(142, 138)),
        stroke((262, 214), [(150, 190), (102, 120), (102, 40)], [(102, -96), (210, -140), (444, -112)], width=(130, 154)),
    ], adv_i)

    adv_n = 432
    init = build([bar(0, 408), stroke((384, 398), [(250, 462), (110, 420), (110, 280)], [(110, 190), (160, 130), (250, 88)],
                                      width=(146, 170))], adv_n, left=True)

    def head(cx: float) -> tuple[Shape, Shape]:
        crown = rounded_poly([(cx - 92, 0), (cx + 92, 0), (cx + 160, 378), (cx - 160, 378)], [0, 0, 70, 70])
        return crown, rounded_poly([(cx, 178), (cx + 74, 276), (cx - 74, 276)], [30, 26, 26])

    adv_m = 320 + 2 * CLEAR
    crown, hole = head(adv_m / 2)
    medi = build([bar(0, adv_m), crown], adv_m, left=True, right=True, counters=[hole])

    adv_f = 486
    crown, hole = head(258)
    fina = build([crown, bar(230, adv_f), stroke((262, 88), [(150, 88), (100, 50), (100, -20)],
                                                 [(100, -130), (200, -180), (436, -170)], width=(176, 140))],
                 adv_f, right=True, counters=[hole])

    out = []
    for name, cp in (("ain", 0x0639), ("ghain", 0x063A)):
        for suffix, adv, shape, dot in [("", adv_i, isol, (262, 634)), (".init", adv_n, init, (246, 614)),
                                        (".medi", adv_m, medi, (adv_m / 2, 494)), (".fina", adv_f, fina, (258, 494))]:
            out.append(_g(name + suffix, adv, _add(shape, dot_single(*dot)) if name == "ghain" else shape,
                          cp if not suffix else None))
    return out


# ---------------------------------------------------------------------------
# ف ق
# ---------------------------------------------------------------------------

def build_feh_qaf(dots: DotStyle) -> List[GlyphDef]:
    rx, ry, cy = 154, 150, 262

    def head(cx: float) -> tuple[Shape, Shape]:
        return ring(cx, cy, rx, ry), eye(cx, cy + 4, 50, 48)

    cx_n = CLEAR + 8 + rx
    adv_n = cx_n + rx + SIDE
    knob, hole = head(cx_n)
    init = build([bar(0, cx_n), knob, box(cx_n - rx + 40, 0, cx_n + rx, cy, [0, 60, 0, 0])], adv_n, left=True, counters=[hole])

    cx_m = CLEAR + rx
    adv_m = 2 * cx_m
    knob, hole = head(cx_m)
    medi = build([bar(0, adv_m), knob], adv_m, left=True, right=True, counters=[hole])

    def feh(joined: bool) -> tuple[Shape, float, float]:
        cx = 470
        adv = cx + rx + (CLEAR if joined else SIDE)
        knob, hole = head(cx)
        hull = boat(SIDE, cx + rx, right_top=None)
        stem = box(cx - rx + 26, 0, cx + rx, cy, [0, 0 if joined else 110, 0, 0])
        base = [hull, stem] if joined else [boat(SIDE, cx + 60, right_top=None), stem]
        return build([*base, knob], adv, right=joined, counters=[hole]), adv, cx

    def qaf(joined: bool) -> tuple[Shape, float, float]:
        cx = 356
        adv = cx + rx + (CLEAR if joined else SIDE)
        knob, hole = head(cx)
        cup = bowl(SIDE, cx + rx, cy, left_top=300, right_horn=190)
        parts = [cup, knob] + ([bar(cx, adv)] if joined else [])
        return build(parts, adv, right=joined, counters=[hole]), adv, cx

    out = []
    for name, cp, full in (("feh", 0x0641, feh), ("qaf", 0x0642, qaf)):
        for suffix, (shape, adv, cx) in [("", full(False)), (".init", (init, adv_n, cx_n)),
                                         (".medi", (medi, adv_m, cx_m)), (".fina", full(True))]:
            mark = dot_single(cx, 526) if name == "feh" else dots.double(cx, 506)
            out.append(_g(name + suffix, adv, _add(shape, mark), cp if not suffix else None))
    return out


# ---------------------------------------------------------------------------
# ک گ
# ---------------------------------------------------------------------------

def build_kaf_gaf() -> List[GlyphDef]:
    slope = 0.70  # Every arm rises at the same angle

    def arm(x: float, y: float, reach: float, thick: float) -> Shape:
        """Bar rising to the right whose upper edge starts at (x, y)."""
        drop = thick * math.hypot(1, slope)
        lean = drop * slope / (1 + slope ** 2)  # Square off the far end
        end = x + reach
        return polygon((x, y - drop), (end + lean, y - drop + (reach + lean) * slope), (end, y + reach * slope), (x, y))

    def second(x: float, y: float, reach: float) -> Shape:
        drop = 98 * math.hypot(1, slope)
        lean = drop * slope / (1 + slope ** 2)
        return soften(polygon((x + lean, y - drop + lean * slope), (x + reach + lean, y - drop + (reach + lean) * slope),
                              (x + reach, y + reach * slope), (x, y)), 34, 0)

    def tip(x: float, reach: float, thick: float) -> float:
        """Right end of an arm. It must stay inside a joined letter, or it hits a following ل or ک."""
        return x + reach + thick * math.hypot(1, slope) * slope / (1 + slope ** 2)

    out = []
    for name, cp in (("kaf", 0x06A9), ("gaf", 0x06AF)):
        gaf = name == "gaf"
        thick, y = (126, 372) if gaf else (146, 420)
        drop = thick * math.hypot(1, slope)
        for suffix, joined in (("", False), (".fina", True)):
            x1 = 506 if joined else 530
            x = x1 - 176
            reach = 184 if joined else 236
            adv = round(tip(x, reach, thick)) + (CLEAR if joined else 0)
            shoulder = y - drop + 176 * slope
            parts = [boat(SIDE, x1, right_top=shoulder, horn=150), rect(x, 170, x1, shoulder), arm(x, y, reach, thick)]
            if joined:
                parts.append(bar(x1 - 150, adv))
            marks = [second(x - 14, y + 170, reach + 16)] if gaf else []
            out.append(_g(name + suffix, adv, build(parts, adv, right=joined, marks=marks), cp if not suffix else None))
        for suffix, joined in ((".init", False), (".medi", True)):
            x, reach = 52, 292
            adv = round(tip(x, reach, thick)) + (CLEAR if joined else 8)
            back = polygon((150, 0), (372, 0), (372, 100), (x + 198, y - drop + 132), (x, y - 40), (x, y - drop), (176, 150))
            parts = [bar(0, adv if joined else 340), back, arm(x, y, reach, thick)]
            marks = [second(x - 8, y + 170, reach + 10)] if gaf else []
            out.append(_g(name + suffix, adv, build(parts, adv, left=True, right=joined, marks=marks)))
    return out


# ---------------------------------------------------------------------------
# ل لا
# ---------------------------------------------------------------------------

def build_lam_and_ligatures() -> List[GlyphDef]:
    w = 200
    out = []
    for suffix, joined in (("", False), (".fina", True)):
        x1 = 520
        adv = x1 + (CLEAR if joined else SIDE)
        parts = [bowl(SIDE, x1, ALEF_TOP, right_horn=w)] + ([bar(x1 - 60, adv)] if joined else [])
        out.append(_g("lam" + suffix, adv, build(parts, adv, right=joined), 0x0644 if not suffix else None))
    x = CLEAR
    out.append(_g("lam.init", x + w + SIDE, build([bar(0, x + w - 60), rect(x, 0, x + w, ALEF_TOP)], x + w + SIDE, left=True)))
    adv = w + 2 * CLEAR
    out.append(_g("lam.medi", adv, build([bar(0, adv), rect(x, 0, x + w, ALEF_TOP)], adv, left=True, right=True)))

    def lam_alef(joined: bool) -> tuple[Shape, float]:
        adv = 500 + (CLEAR if joined else SIDE)
        alef = stroke((124, 650), [(150, 460), (240, 330), (376, 130)], width=(186, 140))
        lam = stroke((400, 650), [(400, 430), (330, 300), (150, 110)], width=(186, 170))
        base = rounded_poly([(48, 0), (476, 0), (476, 96), (368, 330), (156, 330), (48, 96)], [70, 70, 60, 0, 0, 60])
        hole = rounded_poly([(262, 262), (186, 138), (338, 138)], [26, 30, 30])
        parts = [alef, lam, base] + ([bar(400, adv)] if joined else [])
        return build(parts, adv, right=joined, counters=[hole], concave=20), adv

    for suffix, joined, cps in (("", False, (0xFEFB, 0xFEF7, 0xFEF9, 0xFEF5)), (".fina", True, (0xFEFC, 0xFEF8, 0xFEFA, 0xFEF6))):
        shape, adv = lam_alef(joined)
        for (kind, mark), cp in zip([("", None), ("HamzaAbove", mark_hamza(124, 806, 0.8)),
                                     ("HamzaBelow", mark_hamza(262, -152, 0.8)), ("Madda", mark_madda(262, 794))], cps, strict=True):
            out.append(_g("lam_alef" + kind + suffix, adv, _add(shape, mark) if mark else shape, cp))
    return out


# ---------------------------------------------------------------------------
# م : a low ring with one round eye
# ---------------------------------------------------------------------------

def build_meem() -> List[GlyphDef]:
    rx, ry, cy = 152, 152, 152
    hole = lambda cx, y=cy: eye(cx, y + 4, 50, 46)

    def full(joined: bool) -> tuple[Shape, float]:
        cx = 312
        adv = cx + rx + (CLEAR if joined else SIDE)
        tail = stroke((300, 218), [(150, 218), (112, 160), (112, 40)], [(112, -196)], width=176)
        parts = [ring(cx, cy + 14, rx, ry + 14), tail] + ([bar(cx, adv)] if joined else [])
        return build(parts, adv, right=joined, counters=[hole(cx + 8, cy + 10)]), adv

    isol, w_i = full(False)
    fina, w_f = full(True)
    cx_n = CLEAR + rx
    adv_n = cx_n + rx + SIDE
    init = build([bar(0, cx_n), ring(cx_n, cy, rx, ry)], adv_n, left=True, counters=[hole(cx_n)])
    adv_m = 2 * cx_n
    medi = build([bar(0, adv_m), ring(cx_n, 128, rx, 164)], adv_m, left=True, right=True, counters=[hole(cx_n, 124)])
    return [
        _g("meem", w_i, isol, 0x0645),
        _g("meem.init", adv_n, init),
        _g("meem.medi", adv_m, medi),
        _g("meem.fina", w_f, fina),
    ]


# ---------------------------------------------------------------------------
# ن
# ---------------------------------------------------------------------------

def build_noon() -> List[GlyphDef]:
    x1 = 506
    cx = (SIDE + x1) / 2

    def full(joined: bool) -> tuple[Shape, float]:
        adv = x1 + (CLEAR if joined else SIDE)
        parts = [bowl(SIDE, x1, 296, right_horn=150)] + ([bar(x1 - 70, adv)] if joined else [])
        return build(parts, adv, right=joined), adv

    isol, w_i = full(False)
    fina, w_f = full(True)
    init, w_n, c_n = _tooth_init()
    wide, w_w, c_w = _tooth_init(34)
    medi, w_m, c_m = _tooth_medi()
    y = TOOTH_TOP + 106
    return [
        _g("noon", w_i, _add(isol, dot_single(cx, 344)), 0x0646),
        _g("noon.init", w_n, _add(init, dot_single(c_n, y))),
        _g("noon.init.calt", w_w, _add(wide, dot_single(c_w, y))),
        _g("noon.medi", w_m, _add(medi, dot_single(c_m, y))),
        _g("noon.fina", w_f, _add(fina, dot_single(cx, 344))),
    ]


# ---------------------------------------------------------------------------
# و ؤ
# ---------------------------------------------------------------------------

def build_vav_family() -> List[GlyphDef]:
    rx, ry, cy, cx = 154, 150, 262, 196

    def body(joined: bool) -> tuple[Shape, float]:
        adv = cx + rx + (CLEAR if joined else SIDE)
        tail = stroke((262, 262), [(262, 180)], [(256, 0), (190, -78), (52, -100)], width=(176, 168))
        parts = [ring(cx, cy, rx, ry), tail] + ([bar(250, adv)] if joined else [])
        return build(parts, adv, right=joined, counters=[eye(cx, cy + 4, 50, 48)]), adv

    isol, w_i = body(False)
    fina, w_f = body(True)
    hamza = mark_hamza(cx, 560, 0.84)
    return [
        _g("vav", w_i, isol, 0x0648),
        _g("vav.fina", w_f, fina),
        _g("vavHamza", w_i, _add(isol, hamza), 0x0624),
        _g("vavHamza.fina", w_f, _add(fina, hamza)),
    ]


# ---------------------------------------------------------------------------
# ه : tall, and with two eyes wherever it joins to the left, so it never reads as م
# ---------------------------------------------------------------------------

def build_heh_family(dots: DotStyle) -> List[GlyphDef]:
    adv_i = 372
    isol = build([ring(186, 206, 162, 206)], adv_i, counters=[eye(186, 206, 52, 84)])

    # هـ rises to a tip at the upper left; a slanted wall splits its two eyes.
    adv_n = 512
    x0, x1 = 60, adv_n - SIDE
    dome = polygon((x0, 0), (300, 0), *sample_cubic((300, 0), (430, 0), (x1, 80), (x1, 210)),
                   *sample_cubic((x1, 210), (x1, 390), (300, 452), (x0, 446)))
    init = build([bar(0, 300), dome], adv_n, left=True,
                 counters=[ellipse_path(350, 204, 50, 90, 12, 0.60), ellipse_path(186, 232, 46, 80, 12, 0.60)])

    # ـهـ is a figure eight threaded by the baseline.
    adv_m = 300 + 2 * CLEAR
    cx = adv_m / 2
    medi = build([bar(0, adv_m), ring(cx, 268, 146, 140), ring(cx, -36, 146, 134)], adv_m, left=True, right=True,
                 counters=[eye(cx, 278, 50, 48), eye(cx, -46, 50, 46)])

    # ـه stands tall beside the join.
    adv_f = 372
    fina = build([ring(182, 214, 158, 214), bar(190, adv_f)], adv_f, right=True, counters=[eye(178, 226, 50, 84)])

    return [
        _g("heh", adv_i, isol, 0x0647),
        _g("heh.init", adv_n, init),
        _g("heh.medi", adv_m, medi),
        _g("heh.fina", adv_f, fina),
        _g("hehHamza", adv_i, _add(isol, mark_hamza(186, 562, 0.82)), 0x06C0),
        _g("hehHamza.fina", adv_f, _add(fina, mark_hamza(182, 578, 0.82))),
        _g("tehMarbuta", adv_i, _add(isol, dots.double(186, 506, 0.92)), 0x0629),
        _g("tehMarbuta.fina", adv_f, _add(fina, dots.double(182, 522, 0.92))),
    ]


# ---------------------------------------------------------------------------
# ی ئ
# ---------------------------------------------------------------------------

def build_yeh_family(dots: DotStyle) -> List[GlyphDef]:
    init, w_n, c_n = _tooth_init()
    wide, w_w, c_w = _tooth_init(34)
    medi, w_m, c_m = _tooth_medi()

    adv_i = 548
    isol = build([
        bowl(SIDE, 508, 140, left_top=276, bottom=-162, right_horn=150, thick=158, round_y=220),
        stroke((524, 356), [(390, 356)], [(250, 356), (250, 152), (380, 152)], [(440, 152), (433, 90), (433, 20)],
               width=(136, 150)),
    ], adv_i, convex=50)

    adv_f = 520
    fina = build([bowl(SIDE, 486, 100, left_top=276, bottom=-162, right_horn=200, thick=164, round_y=220),
                  bar(286, adv_f)], adv_f, right=True)

    y = TOOTH_TOP + 128
    return [
        _g("farsiYeh", adv_i, isol, 0x06CC),
        _g("farsiYeh.init", w_n, _add(init, dots.double(c_n, -100, 0.86))),
        _g("farsiYeh.init.calt", w_w, _add(wide, dots.double(c_w, -100, 0.86))),
        _g("farsiYeh.medi", w_m, _add(medi, dots.double(c_m, -100, 0.84))),
        _g("farsiYeh.fina", adv_f, fina),
        _g("yehHamza", adv_i, _add(isol, mark_hamza(336, 566, 0.78)), 0x0626),
        _g("yehHamza.init", w_n, _add(init, mark_hamza(c_n, y, 0.78))),
        _g("yehHamza.medi", w_m, _add(medi, mark_hamza(c_m, y, 0.76))),
        _g("yehHamza.fina", adv_f, _add(fina, mark_hamza(290, 330, 0.78))),
    ]


# ---------------------------------------------------------------------------
# ۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹
# ---------------------------------------------------------------------------

def build_persian_digits() -> List[GlyphDef]:
    top = 650
    w = 196

    def cup(count: int) -> Shape:
        """Crown of ۲ and ۳: a block with `count` notches from above."""
        notch, horn = 58, 122
        right = SIDE + w + count * (notch + horn)
        block = box(SIDE, 330, right, top, [0, 130, 0, 0])
        cuts = [box(x, 486, x + notch, top + 200, [notch / 2, notch / 2, 0, 0])
                for x in (SIDE + w + i * (notch + horn) for i in range(count))]
        return build([rect(SIDE, 0, SIDE + w, top), diff(block, cuts)], 0, convex=50)

    four = build([
        stroke((436, 570), [(300, 630), (170, 600), (170, 470)], [(170, 360), (280, 372), (430, 372)], width=(142, 142)),
        stroke((150, 440), [(124, 300), (122, 160), (122, 0)], width=w),
    ], 0)
    five = build([rounded_poly([(256, 700), (30, 300), (30, 0), (482, 0), (482, 300)], [120, 190, 150, 150, 190])], 0,
                 counters=[rounded_poly([(256, 440), (176, 260), (176, 168), (336, 168), (336, 260)], [40, 70, 54, 54, 70])])
    six = build([
        stroke((410, 574), [(250, 640), (130, 580), (130, 470)], [(130, 350), (250, 350), (400, 366)], width=(142, 150)),
        stroke((330, 360), [(210, 290), (160, 160), (152, 0)], width=(170, w)),
    ], 0)
    seven = build([stroke((112, 650), [(262, 60)], width=w), stroke((412, 650), [(262, 60)], width=w), box(180, 0, 344, 180)], 0)
    eight = build([stroke((112, 0), [(262, 590)], width=w), stroke((412, 0), [(262, 590)], width=w), box(180, 470, 344, 650)], 0)
    nine = build([ring(190, 484, 166, 166), stroke((272, 484), [(272, 260), (250, 120), (232, 0)], width=(168, 186))], 0,
                 counters=[eye(190, 490, 54, 56)])
    shapes = [
        ("zero", dot_single(0, 300, 1.7)),
        ("one", build([rect(0, 0, 212, top)], 0)),
        ("two", cup(1)),
        ("three", cup(2)),
        ("four", four),
        ("five", five),
        ("six", six),
        ("seven", seven),
        ("eight", eight),
        ("nine", nine),
    ]
    out = []
    for value, (name, shape) in enumerate(shapes):
        x0, _, x1, _ = shape.bounds
        out.append(_g(name + "Persian", x1 - x0 + 2 * SIDE, translate(shape, SIDE - x0, 0), 0x06F0 + value))
    return out


# ---------------------------------------------------------------------------
# Kashida and vowel marks
# ---------------------------------------------------------------------------

def build_kashida_and_diacritics() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    # Smart stretchable Kashida / Tatweel (ـ): seamless 184u baseline bar with bilateral overlap!
    kash_adv = 220
    kash_path = rect(-JOIN_OVERLAP, 0, kash_adv + JOIN_OVERLAP, BAR)
    glyphs.append(_g("kashida", kash_adv, kash_path, 0x0640))

    # Zero-width comic Persian diacritics centered at x=0 (positioned via OpenType `mark` anchors!)
    # Fatha (َ) & Kasra (ِ) — chunky tilted comic dash
    dash = tapered_stroke([(-74, -22), (74, 34)], widths=[72, 72], cap_roundness=0.58, samples_per_seg=12)
    glyphs.append(_g("fatha", 0, translate(dash, 0, 74), 0x064E, is_mark=True, mark_anchor="top"))
    glyphs.append(_g("kasra", 0, translate(dash, 0, -74), 0x0650, is_mark=True, mark_anchor="bottom"))

    # Fathatan (ً) & Kasratan (ٍ) — twin stacked comic dashes
    double_dash = union([translate(dash, 0, 42), translate(dash, 0, -42)])
    glyphs.append(_g("fathatan", 0, translate(double_dash, 0, 108), 0x064B, is_mark=True, mark_anchor="top"))
    glyphs.append(_g("kasratan", 0, translate(double_dash, 0, -108), 0x064D, is_mark=True, mark_anchor="bottom"))

    # Damma (ُ) — cute mini comic Vav curl above
    damma_head = ellipse_path(10, 118, 56, 54, squircle=0.62)
    damma_tail = tapered_stroke([(42, 92), (24, 32), (-46, 4)], widths=[64, 66, 54], cap_roundness=0.58, samples_per_seg=14)
    damma_slit = slit_cut([(6, 134), (12, 104)], widths=[22.0, 22.0])
    damma_p = diff(union([damma_head, damma_tail]), [damma_slit])
    glyphs.append(_g("damma", 0, damma_p, 0x064F, is_mark=True, mark_anchor="top"))

    # Dammatan (ٌ) — twin playful comic damma
    dammatan_p = union([translate(damma_p, -26, 0), translate(damma_p, 38, 18)])
    glyphs.append(_g("dammatan", 0, dammatan_p, 0x064C, is_mark=True, mark_anchor="top"))

    # Shadda (ّ) — chunky comic W-crown above
    shadda_p = tapered_stroke(
        [(-84, 138), (-42, 46), (0, 112), (42, 46), (84, 138)],
        widths=[66, 70, 68, 70, 66],
        cap_roundness=0.58,
        samples_per_seg=16,
    )
    glyphs.append(_g("shadda", 0, shadda_p, 0x0651, is_mark=True, mark_anchor="top"))

    # Sukun (ْ) — chunky comic donut ring above
    sukun_outer = ellipse_path(0, 88, 72, 72, squircle=0.62)
    sukun_inner = ellipse_path(0, 88, 24, 24, squircle=0.60)
    glyphs.append(_g("sukun", 0, diff(sukun_outer, [sukun_inner]), 0x0652, is_mark=True, mark_anchor="top"))

    # Superscript Alef (ٰ) — chunky mini vertical dagger Alef
    dagger = rounded_poly([(-34, 28), (34, 28), (40, 178), (-40, 178)], radii=26, tension=0.64)
    glyphs.append(_g("alefSuperscript", 0, dagger, 0x0670, is_mark=True, mark_anchor="top"))

    return glyphs


# ---------------------------------------------------------------------------
# Punctuation and spaces
# ---------------------------------------------------------------------------

def build_farsi_punctuation() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    glyphs.append(_g("space", 270, Shape(), 0x0020))
    glyphs.append(_g("uni200C", 0, Shape(), 0x200C))
    glyphs.append(_g("uni200D", 0, Shape(), 0x200D))

    nd_outer = rounded_poly([(50, 0), (450, 0), (450, 620), (50, 620)], radii=75, tension=0.62)
    nd_inner = rounded_poly([(165, 130), (335, 130), (335, 490), (165, 490)], radii=45, tension=0.62)
    glyphs.append(_g(".notdef", 500, diff(nd_outer, [nd_inner])))

    # Crisp, compact comic Guillemets « » with generous 100u sidebearings so they NEVER collide with words!
    def chevron_left(ox: float) -> Shape:
        return tapered_stroke([(ox + 104, 342), (ox + 18, 232), (ox + 104, 122)], widths=[84, 92, 84], cap_roundness=0.58, samples_per_seg=16)

    def chevron_right(ox: float) -> Shape:
        return tapered_stroke([(ox + 18, 342), (ox + 104, 232), (ox + 18, 122)], widths=[84, 92, 84], cap_roundness=0.58, samples_per_seg=16)

    # Centered inside adv=510 -> ~102u clear sidebearing on BOTH left and right!
    glyphs.append(_g("guillemotleft", 510, union([chevron_left(112), chevron_left(264)]), 0x00AB))
    glyphs.append(_g("guillemotright", 510, union([chevron_right(112), chevron_right(264)]), 0x00BB))

    # Authentic Persian Comma (، U+060C): plump bottom droplet + convex-LEFT tail sweeping UP-RIGHT!
    comma_head = ellipse_path(198, 108, 76, 78, angle_deg=-8.0, squircle=0.58)
    comma_tail = tapered_stroke(
        [(182, 92), (138, 186), (168, 268), (236, 326)],
        widths=[128, 114, 86, 56],
        cap_roundness=0.72,
        samples_per_seg=20,
    )
    comma = union([comma_head, comma_tail])
    glyphs.append(_g("arabicComma", 365, comma, 0x060C))

    # Arabic Thousands Separator (٬ U+066C): glossy downward comic droplet comma!
    thous_head = ellipse_path(168, 198, 74, 76, angle_deg=8.0, squircle=0.58)
    thous_tail = tapered_stroke(
        [(182, 206), (218, 118), (186, 36), (120, -22)],
        widths=[122, 108, 82, 54],
        cap_roundness=0.72,
        samples_per_seg=20,
    )
    glyphs.append(_g("arabicThousands", 345, union([thous_head, thous_tail]), 0x066C))

    glyphs.append(_g("arabicSemicolon", 365, union([translate(comma, 0, 154), dot_single(184, 72, 0.92)]), 0x061B))

    # Mirror image of the Latin question mark.
    hook = soften(stroke((326, 486), [(326, 646), (86, 646), (86, 492)], [(86, 390), (202, 420), (202, 220)], width=148), 46, 14)
    glyphs.append(_g("arabicQuestion", 416, union([hook, dot_single(202, 74, 1.06)]), 0x061F))

    pct_slash = tapered_stroke([(115, 74), (395, 586)], widths=[116, 116], cap_roundness=0.56, samples_per_seg=14)
    pct_dots = union([dot_single(130, 490, 1.15), dot_single(380, 170, 1.15)])
    glyphs.append(_g("arabicPercent", 510, union([pct_slash, pct_dots]), 0x066A))

    decimal = tapered_stroke([(85, 42), (178, 151)], widths=[90, 90], cap_roundness=0.6)
    glyphs.append(_g("arabicDecimal", 264, decimal, 0x066B))
    glyphs.append(_g("hamzaAbove", 0, mark_hamza(0, 102, 0.82), 0x0654, True, "top"))
    glyphs.append(_g("hamzaBelow", 0, mark_hamza(0, -102, 0.82), 0x0655, True, "bottom"))
    glyphs.append(_g("hamza", 295, mark_hamza(148, 225, 1.06), 0x0621))

    return glyphs


def build_all_farsi_glyphs() -> Dict[str, GlyphDef]:
    all_list: List[GlyphDef] = []
    def add_dotted(builder):
        standard = builder(DotStyle())
        all_list.extend(standard)
        for base, alternate in zip(standard, builder(DotStyle(separate=True)), strict=True):
            if base.path != alternate.path:
                all_list.append(_g(base.name + ".ss01", base.width, alternate.path))

    all_list.extend(build_farsi_punctuation())
    all_list.extend(build_kashida_and_diacritics())
    all_list.extend(build_alef_family())
    add_dotted(build_beh_family)
    add_dotted(build_hah_family)
    all_list.extend(build_dal_family())
    add_dotted(build_reh_family)
    add_dotted(build_seen_family)
    all_list.extend(build_sad_family())
    all_list.extend(build_tah_family())
    all_list.extend(build_ain_family())
    add_dotted(build_feh_qaf)
    all_list.extend(build_kaf_gaf())
    all_list.extend(build_lam_and_ligatures())
    all_list.extend(build_meem())
    all_list.extend(build_noon())
    all_list.extend(build_vav_family())
    add_dotted(build_heh_family)
    add_dotted(build_yeh_family)
    all_list.extend(build_persian_digits())
    return {g.name: g for g in all_list}
