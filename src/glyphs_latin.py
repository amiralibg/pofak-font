"""Matching chunky comic English (A-Z, a-z), Western digits (0-9), and punctuation for Pofaki."""

from __future__ import annotations

import unicodedata
from typing import Dict, List

from components import dot_single
from config import ALEF_TOP, SIDE, X_HEIGHT
from geometry import (
    Shape,
    box,
    diff,
    ellipse_path,
    intersect,
    polygon,
    rect,
    rounded_poly,
    slit_cut,
    soften,
    stroke,
    tapered_stroke,
    translate,
    union,
)
from glyphs_farsi import GlyphDef, _g

CAP = ALEF_TOP  # 675u — matches Persian Alef/Lam height!
XH = X_HEIGHT   # 480u — big chunky cartoon lowercase!


def _pill_box(x0: float, y0: float, x1: float, y1: float, r: float = 64.0) -> Shape:
    return rounded_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], radii=r, tension=0.63)


def _cut(parts, counters=(), convex: float = 52, concave: float = 14) -> Shape:
    """Fuse parts, give them the family's corners, then open the counters."""
    return diff(soften(union(parts), convex, concave), counters)


def _level(shape: Shape, top: float) -> Shape:
    """Trim a diagonal flat at the baseline and at `top`."""
    return intersect(shape, rect(-400, 0, 1400, top))


def _snake(top: float, w: float, x0: float, x1: float) -> Shape:
    """Spine of S: three level bars joined by two half rounds."""
    y0, y1, y2 = top - w / 2, top / 2, w / 2
    r = (y0 - y1) / 2
    k = r * 4 / 3
    left, right = x0 + w / 2 + r, x1 - w / 2 - r
    return stroke((x1 - 24, y0), [(left, y0)], [(left - k, y0), (left - k, y1), (left, y1)], [(right, y1)],
                  [(right + k, y1), (right + k, y2), (right, y2)], [(x0 + 16, y2)], width=w)


def _tail(x: float, end: float = 84) -> Shape:
    """Descender of g j y."""
    return stroke((x, XH), [(x, 10)], [(x, -130), (x - 100, -154), (x - 384 + end, -154)], width=(204, 146))


def _question() -> Shape:
    """Hook of ? centred on x = 0; ؟ mirrors it."""
    return _cut([stroke((-118, 486), [(-118, 646), (122, 646), (122, 492)], [(122, 390), (6, 420), (6, 220)], width=148)], convex=46)


# ---------------------------------------------------------------------------
# UPPERCASE A - Z (inflated comic silhouettes + crisp Pofaki slit counters!)
# ---------------------------------------------------------------------------

def build_latin_upper() -> List[GlyphDef]:
    g: List[GlyphDef] = []

    # A: chunky wide pyramid with crisp triangular slit + bottom arch cut
    a_body = rounded_poly([(24, 0), (546, 0), (410, CAP), (160, CAP)], radii=[62, 62, 74, 74], tension=0.64)
    a_top = slit_cut([(285, 488), (285, 425)], widths=[42.0, 56.0])
    a_bot = slit_cut([(285, -18), (285, 165)], widths=[96.0, 62.0])
    g.append(_g("A", 570, diff(a_body, [a_top, a_bot]), ord("A")))

    # B: plump double-bubble with waist notch + two crisp slit counters
    b_stem = _pill_box(36, 0, 320, CAP, r=60)
    b_top = ellipse_path(322, 485, 206, 185, squircle=0.64)
    b_bot = ellipse_path(340, 195, 224, 195, squircle=0.64)
    b_body = union([b_stem, b_top, b_bot, rect(200, 0, 330, CAP)])
    b_cuts = [
        slit_cut([(278, 520), (278, 456)], widths=[80.0, 84.0]),
        slit_cut([(290, 232), (290, 160)], widths=[80.0, 84.0]),
        slit_cut([(570, 355), (465, 355)], widths=[56.0, 36.0]),
    ]
    g.append(_g("B", 585, diff(b_body, b_cuts), ord("B")))

    c_mouth = rounded_poly([(208, 262), (640, 196), (640, 474), (208, 408)], [56, 0, 0, 56])
    g.append(_g("C", 0, _cut([diff(ellipse_path(292, 335, 268, 343, squircle=0.64), [c_mouth])]), ord("C")))

    # D: super sturdy comic D with single crisp vertical slit counter
    d_body = rounded_poly([(36, 0), (350, 0), (545, 165), (545, 510), (350, CAP), (36, CAP)], radii=[62, 85, 155, 155, 85, 62], tension=0.64)
    d_slit = slit_cut([(285, 458), (285, 218)], widths=[86.0, 86.0])
    g.append(_g("D", 575, diff(d_body, [d_slit]), ord("D")))

    # E: chunky solid block with two crisp right-side slot cutouts
    e_body = _pill_box(36, 0, 496, CAP, r=66)
    e_c1 = slit_cut([(525, 462), (285, 462)], widths=[64.0, 48.0])
    e_c2 = slit_cut([(525, 212), (285, 212)], widths=[64.0, 48.0])
    g.append(_g("E", 525, diff(e_body, [e_c1, e_c2]), ord("E")))

    # F: chunky E without bottom bar
    f_body = rounded_poly([(36, 0), (268, 0), (268, 220), (475, 220), (475, CAP), (36, CAP)], radii=[62, 62, 35, 62, 66, 66], tension=0.64)
    f_c1 = slit_cut([(510, 458), (275, 458)], widths=[64.0, 48.0])
    g.append(_g("F", 500, diff(f_body, [f_c1]), ord("F")))

    g_eye = union([box(212, 178, 330, 440, 54), polygon((240, 336), (640, 336), (640, 492), (240, 432))])
    g_body = union([diff(ellipse_path(305, 335, 276, 343, squircle=0.64), [g_eye]), box(330, 160, 581, 336)])
    g.append(_g("G", 0, _cut([g_body], convex=44), ord("G")))

    # H: twin chunky pillars fused by crossbar
    h_body = _pill_box(36, 0, 540, CAP, r=66)
    h_top = slit_cut([(288, CAP + 25), (288, 460)], widths=[92.0, 58.0])
    h_bot = slit_cut([(288, -25), (288, 215)], widths=[92.0, 58.0])
    g.append(_g("H", 576, diff(h_body, [h_top, h_bot]), ord("H")))

    # I: bold slightly flared comic pillar (matches Persian Alef!)
    i_body = rounded_poly([(46, 0), (264, 0), (274, CAP), (36, CAP)], radii=64, tension=0.64)
    g.append(_g("I", 310, i_body, ord("I")))

    g.append(_g("J", 0, _cut([stroke((320, CAP), [(320, 270)], [(320, 170), (262, 98), (170, 98)], [(40, 98)], width=(210, 196))]), ord("J")))

    k_arms = [stroke((150, 300), [(560, 780)], width=190), stroke((150, 370), [(560, -110)], width=190)]
    g.append(_g("K", 0, _cut([box(36, 0, 250, CAP), *(_level(a, CAP) for a in k_arms)]), ord("K")))

    # L: sturdy chunky L
    l_body = rounded_poly([(36, 0), (470, 0), (470, 232), (268, 232), (268, CAP), (36, CAP)], radii=[62, 64, 62, 28, 64, 64], tension=0.64)
    g.append(_g("L", 495, l_body, ord("L")))

    # M: super wide bouncy twin-peak comic M
    m_body = rounded_poly([(30, 0), (670, 0), (656, CAP), (44, CAP)], radii=[64, 64, 72, 72], tension=0.64)
    m_top = slit_cut([(350, CAP + 20), (350, 420)], widths=[92.0, 46.0])
    m_b1 = slit_cut([(228, -20), (228, 225)], widths=[92.0, 72.0])
    m_b2 = slit_cut([(472, -20), (472, 225)], widths=[92.0, 72.0])
    g.append(_g("M", 700, diff(m_body, [m_top, m_b1, m_b2]), ord("M")))

    # Parallel diagonal edges with vertical, equal-width stems.
    n_body = rounded_poly(
        [(32, 0), (212, 0), (212, 325), (390, 0), (608, 0),
         (608, CAP), (428, CAP), (428, 345), (250, CAP), (32, CAP)],
        radii=[52, 52, 22, 46, 52, 52, 52, 22, 46, 52], tension=0.63,
    )
    g.append(_g("N", 640, n_body, ord("N")))

    # O: iconic plump superellipse O with signature central vertical slit!
    o_body = ellipse_path(298, CAP * 0.5, 272, CAP * 0.5 + 8, squircle=0.64)
    o_slit = slit_cut([(298, 456), (298, 218)], widths=[86.0, 86.0])
    g.append(_g("O", 596, diff(o_body, [o_slit]), ord("O")))

    # P: big top bubble + sturdy left leg
    p_stem = _pill_box(36, 0, 272, CAP, r=62)
    p_head = ellipse_path(316, 446, 228, 224, squircle=0.64)
    p_body = union([p_stem, p_head, rect(200, 230, 316, CAP)])
    p_slit = slit_cut([(284, 496), (284, 405)], widths=[86.0, 86.0])
    g.append(_g("P", 560, diff(p_body, [p_slit]), ord("P")))

    q_tail = stroke((330, 210), [(530, -30)], width=150)
    g.append(_g("Q", 0, _cut([o_body, q_tail], [o_slit]), ord("Q")))

    r_leg = _level(stroke((210, 420), [(520, -110)], width=204), CAP)
    g.append(_g("R", 0, _cut([p_body, r_leg], [p_slit]), ord("R")))

    g.append(_g("S", 0, _cut([_snake(CAP, 176, 24, 526)]), ord("S")))

    # T: chunky top hat + sturdy central pillar
    t_top = _pill_box(22, 438, 538, CAP, r=66)
    t_stem = _pill_box(164, 0, 396, 540, r=62)
    g.append(_g("T", 560, union([t_top, t_stem]), ord("T")))

    # U: plump deep U cup
    u_body = rounded_poly([(36, 0), (540, 0), (540, CAP), (36, CAP)], radii=[180, 180, 64, 64], tension=0.64)
    u_cut = slit_cut([(288, CAP + 25), (288, 248)], widths=[96.0, 56.0])
    g.append(_g("U", 576, diff(u_body, [u_cut]), ord("U")))

    # V: bold inverted pyramid with crisp deep V-valley
    v_body = rounded_poly([(156, 0), (414, 0), (546, CAP), (24, CAP)], radii=[72, 72, 64, 64], tension=0.64)
    v_cut = slit_cut([(285, CAP + 25), (285, 290)], widths=[108.0, 46.0])
    g.append(_g("V", 570, diff(v_body, [v_cut]), ord("V")))

    # W: wide bouncy W
    w_body = rounded_poly([(68, 0), (632, 0), (674, CAP), (26, CAP)], radii=[72, 72, 64, 64], tension=0.64)
    w_t1 = slit_cut([(232, CAP + 22), (232, 375)], widths=[72.0, 42.0])
    w_t2 = slit_cut([(468, CAP + 22), (468, 375)], widths=[72.0, 42.0])
    w_bot = slit_cut([(350, -22), (350, 215)], widths=[84.0, 44.0])
    g.append(_g("W", 700, diff(w_body, [w_t1, w_t2, w_bot]), ord("W")))

    x_arms = [stroke((-10, -160), [(570, 830)], width=206), stroke((570, -160), [(-10, 830)], width=206)]
    g.append(_g("X", 0, _cut([_level(a, CAP) for a in x_arms]), ord("X")))

    # Y: chunky V-top on sturdy stem
    y_v = rounded_poly([(164, 240), (396, 240), (538, CAP), (22, CAP)], radii=[60, 60, 64, 64], tension=0.64)
    y_stem = _pill_box(164, 0, 396, 360, r=62)
    y_cut = slit_cut([(280, CAP + 25), (280, 412)], widths=[108.0, 46.0])
    g.append(_g("Y", 560, diff(union([y_v, y_stem]), [y_cut]), ord("Y")))

    g.append(_g("Z", 0, _cut([box(28, 494, 532, CAP), box(28, 0, 532, 176),
                              polygon((28, 90), (300, 90), (532, 580), (260, 580))]), ord("Z")))

    return g


# ---------------------------------------------------------------------------
# LOWERCASE a - z (chunky cartoon display proportion, XH=480!)
# ---------------------------------------------------------------------------

def build_latin_lower() -> List[GlyphDef]:
    g: List[GlyphDef] = []

    # a: chunky comic single-story/two-story plump a
    a_bowl = ellipse_path(232, 240, 212, 240, squircle=0.64)
    a_stem = _pill_box(276, 0, 476, XH, r=62)
    a_slit = slit_cut([(236, 296), (236, 174)], widths=[86.0, 86.0])
    g.append(_g("a", 508, diff(union([a_bowl, a_stem, rect(232, 0, 340, XH)]), [a_slit]), ord("a")))

    # b: tall left ascender + big plump belly
    b_stem = _pill_box(32, 0, 246, CAP, r=60)
    b_bowl = ellipse_path(286, 240, 224, 240, squircle=0.64)
    b_slit = slit_cut([(278, 296), (278, 174)], widths=[86.0, 86.0])
    g.append(_g("b", 535, diff(union([b_stem, b_bowl, rect(180, 0, 286, XH)]), [b_slit]), ord("b")))

    c_mouth = rounded_poly([(180, 186), (560, 140), (560, 340), (180, 294)], [48, 0, 0, 48])
    g.append(_g("c", 0, _cut([diff(ellipse_path(246, 240, 224, 246, squircle=0.64), [c_mouth])], convex=44), ord("c")))

    # d: mirror of b
    d_stem = _pill_box(289, 0, 503, CAP, r=60)
    d_bowl = ellipse_path(249, 240, 224, 240, squircle=0.64)
    d_slit = slit_cut([(256, 296), (256, 174)], widths=[86.0, 86.0])
    g.append(_g("d", 535, diff(union([d_stem, d_bowl, rect(249, 0, 350, XH)]), [d_slit]), ord("d")))

    # e: plump rounded e with crisp eye slit + lower right smile notch
    e_body = ellipse_path(254, 240, 232, 246, squircle=0.64)
    e_eye = slit_cut([(210, 326), (298, 326)], widths=[86.0, 86.0])
    e_cut = slit_cut([(505, 165), (320, 165)], widths=[88.0, 68.0])
    g.append(_g("e", 505, diff(e_body, [e_eye, e_cut]), ord("e")))

    f_hook = stroke((170, 0), [(170, 420)], [(170, 580), (250, 590), (376, 590)], width=(200, 160))
    g.append(_g("f", 0, _cut([f_hook, box(24, 296, 366, 440)]), ord("f")))

    g_bowl = ellipse_path(250, 241, 224, 239, squircle=0.64)
    g_slit = slit_cut([(246, 302), (246, 184)], widths=[86.0, 86.0])
    g.append(_g("g", 0, _cut([g_bowl, _tail(384), rect(250, 240, 390, XH)], [g_slit]), ord("g")))

    # h: tall left ascender + plump comic arch
    h_stem = _pill_box(32, 0, 244, CAP, r=60)
    h_arch = rounded_poly([(120, 0), (496, 0), (496, XH), (120, XH)], radii=[56, 60, 148, 56], tension=0.64)
    h_cut = slit_cut([(270, -24), (270, 225)], widths=[84.0, 52.0])
    g.append(_g("h", 528, diff(union([h_stem, h_arch]), [h_cut]), ord("h")))

    # i: sturdy lowercase pillar + signature Pofaki rounded diamond dot!
    i_stem = _pill_box(42, 0, 246, XH, r=60)
    i_dot = dot_single(144, 608, scale_factor=1.18)
    g.append(_g("i", 288, union([i_stem, i_dot]), ord("i")))

    g.append(_g("j", 0, union([_cut([_tail(236, 90)]), dot_single(236, 608, 1.18)]), ord("j")))

    k_arms = [stroke((140, 190), [(520, 580)], width=176), stroke((140, 310), [(530, -100)], width=176)]
    g.append(_g("k", 0, _cut([box(32, 0, 240, CAP), *(_level(a, XH) for a in k_arms)]), ord("k")))

    # l: tall rounded pillar
    l_body = _pill_box(42, 0, 250, CAP, r=62)
    g.append(_g("l", 292, l_body, ord("l")))

    # m: wide double-arch comic m
    m_body = rounded_poly([(30, 0), (676, 0), (676, XH), (30, XH)], radii=[58, 58, 138, 72], tension=0.64)
    m_c1 = slit_cut([(254, -22), (254, 224)], widths=[92.0, 72.0])
    m_c2 = slit_cut([(452, -22), (452, 224)], widths=[92.0, 72.0])
    g.append(_g("m", 706, diff(m_body, [m_c1, m_c2]), ord("m")))

    # n: single-arch comic n
    n_body = rounded_poly([(32, 0), (492, 0), (492, XH), (32, XH)], radii=[60, 60, 152, 72], tension=0.64)
    n_cut = slit_cut([(262, -24), (262, 224)], widths=[88.0, 52.0])
    g.append(_g("n", 524, diff(n_body, [n_cut]), ord("n")))

    # o: plump superellipse o with vertical slit counter!
    o_body = ellipse_path(254, 240, 232, 246, squircle=0.64)
    o_slit = slit_cut([(254, 304), (254, 176)], widths=[86.0, 86.0])
    g.append(_g("o", 508, diff(o_body, [o_slit]), ord("o")))

    # p: descender stem + plump belly
    p_stem = _pill_box(32, -185, 246, XH, r=60)
    p_bowl = ellipse_path(286, 240, 224, 240, squircle=0.64)
    p_slit = slit_cut([(278, 302), (278, 180)], widths=[86.0, 86.0])
    g.append(_g("p", 535, diff(union([p_stem, p_bowl, rect(180, 0, 286, XH)]), [p_slit]), ord("p")))

    # q: mirror of p
    q_stem = _pill_box(289, -185, 503, XH, r=60)
    q_bowl = ellipse_path(249, 240, 224, 240, squircle=0.64)
    q_slit = slit_cut([(256, 302), (256, 180)], widths=[86.0, 86.0])
    g.append(_g("q", 535, diff(union([q_stem, q_bowl, rect(249, 0, 350, XH)]), [q_slit]), ord("q")))

    # r: chunky stem + playful top-right shoulder wave (like "Wineer"!)
    r_stem = _pill_box(32, 0, 244, XH, r=60)
    r_arm = rounded_poly([(140, 250), (392, 250), (392, XH), (140, XH)], radii=[56, 76, 98, 56], tension=0.64)
    g.append(_g("r", 408, union([r_stem, r_arm]), ord("r")))

    g.append(_g("s", 0, _cut([_snake(XH, 130, 24, 440)], concave=8), ord("s")))

    t_stem = stroke((180, 632), [(180, 240)], [(180, 150), (222, 84), (300, 84)], [(376, 84)], width=(200, 168))
    g.append(_g("t", 0, _cut([t_stem, box(24, 330, 370, XH)]), ord("t")))

    # u: plump inverted n
    u_body = rounded_poly([(32, 0), (492, 0), (492, XH), (32, XH)], radii=[152, 72, 60, 60], tension=0.64)
    u_cut = slit_cut([(262, XH + 24), (262, 256)], widths=[88.0, 52.0])
    g.append(_g("u", 524, diff(u_body, [u_cut]), ord("u")))

    # v: chunky lowercase v
    v_body = rounded_poly([(142, 0), (362, 0), (482, XH), (22, XH)], radii=[68, 68, 60, 60], tension=0.64)
    v_cut = slit_cut([(252, XH + 24), (252, 210)], widths=[96.0, 42.0])
    g.append(_g("v", 504, diff(v_body, [v_cut]), ord("v")))

    # w: wide bouncy w
    w_body = rounded_poly([(62, 0), (598, 0), (636, XH), (24, XH)], radii=[68, 68, 60, 60], tension=0.64)
    w_t1 = slit_cut([(218, XH + 22), (218, 265)], widths=[66.0, 38.0])
    w_t2 = slit_cut([(442, XH + 22), (442, 265)], widths=[66.0, 38.0])
    w_bot = slit_cut([(330, -22), (330, 152)], widths=[74.0, 40.0])
    g.append(_g("w", 660, diff(w_body, [w_t1, w_t2, w_bot]), ord("w")))

    x_arms = [stroke((-20, -120), [(500, 600)], width=182), stroke((500, -120), [(-20, 600)], width=182)]
    g.append(_g("x", 0, _cut([_level(a, XH) for a in x_arms]), ord("x")))

    y_u = rounded_poly([(32, 0), (488, 0), (488, XH), (32, XH)], radii=[150, 0, 0, 0])
    y_cut = slit_cut([(260, XH + 24), (260, 256)], widths=[88.0, 50.0])
    g.append(_g("y", 0, _cut([diff(union([y_u, _tail(390)]), [y_cut])], convex=48), ord("y")))

    g.append(_g("z", 0, _cut([box(28, 338, 450, XH), box(28, 0, 450, 142),
                              polygon((28, 70), (252, 70), (450, 410), (226, 410))]), ord("z")))

    return g


# ---------------------------------------------------------------------------
# WESTERN DIGITS 0 - 9 (chunky "2025" comic poster style!)
# ---------------------------------------------------------------------------

def build_latin_digits() -> List[GlyphDef]:
    g: List[GlyphDef] = []

    # 0
    d0 = ellipse_path(274, CAP * 0.5, 248, CAP * 0.5 + 6, squircle=0.64)
    d0_s = slit_cut([(274, 462), (274, 212)], widths=[86.0, 86.0])
    g.append(_g("zero", 548, diff(d0, [d0_s]), ord("0")))

    # 1
    d1_stem = _pill_box(138, 0, 362, CAP, r=62)
    d1_flag = tapered_stroke([(82, 476), (252, 580)], widths=[168, 182], cap_roundness=0.54, samples_per_seg=12)
    g.append(_g("one", 425, union([d1_stem, d1_flag]), ord("1")))

    d2_arch = stroke((122, 462), [(122, 624), (414, 624), (414, 470)], [(414, 370), (320, 290), (130, 90)], width=(196, 204))
    g.append(_g("two", 0, _cut([d2_arch, box(30, 0, 516, 180)]), ord("2")))

    d3 = [stroke((44, 582), [(280, 582)], [(438, 582), (438, 335), (280, 335)], [(190, 335)], width=176),
          stroke((190, 335), [(296, 335)], [(460, 335), (460, 88), (296, 88)], [(36, 88)], width=176)]
    g.append(_g("three", 0, _cut(d3), ord("3")))

    d4 = polygon((24, 124), (290, 124), (290, 0), (502, 0), (502, 124), (566, 124), (566, 300), (502, 300),
                 (502, CAP), (274, CAP), (24, 330))
    d4_eye = rounded_poly([(198, 300), (300, 300), (300, 452)], [24, 24, 24])
    g.append(_g("four", 0, _cut([d4], [d4_eye]), ord("4")))

    d5 = [box(54, 500, 492, CAP), box(54, 268, 250, CAP),
          stroke((54, 352), [(286, 352)], [(462, 352), (462, 86), (286, 86)], [(34, 86)], width=172)]
    g.append(_g("five", 0, _cut(d5), ord("5")))

    d6 = _cut([ellipse_path(274, 218, 246, 224, squircle=0.64),
               stroke((468, 582), [(250, 600), (126, 460), (126, 220)], width=(176, 196))],
              [slit_cut([(274, 266), (274, 172)], widths=86)])
    g.append(_g("six", 0, d6, ord("6")))

    d7_leg = _level(stroke((446, CAP + 60), [(180, -80)], width=212), CAP)
    g.append(_g("seven", 0, _cut([box(30, 486, 508, CAP), d7_leg]), ord("7")))

    # 8
    d8_top = ellipse_path(274, 490, 224, 188, squircle=0.64)
    d8_bot = ellipse_path(274, 192, 244, 198, squircle=0.64)
    d8_s1 = slit_cut([(274, 520), (274, 464)], widths=[86.0, 86.0])
    d8_s2 = slit_cut([(274, 224), (274, 160)], widths=[86.0, 86.0])
    g.append(_g("eight", 548, diff(union([d8_top, d8_bot]), [d8_s1, d8_s2]), ord("8")))

    nine = Shape([(548 - x, CAP - y) for x, y in c] for c in d6.contours)
    g.append(_g("nine", 0, nine, ord("9")))

    return g


# ---------------------------------------------------------------------------
# LATIN PUNCTUATION (. , ! ? : ; - + / & @ # % ( ) ' ")
# ---------------------------------------------------------------------------

def build_latin_punctuation() -> List[GlyphDef]:
    g: List[GlyphDef] = []

    for name, char, width in [("endash", "–", 540), ("emdash", "—", 900), ("minus", "−", 570)]:
        g.append(_g(name, width, _pill_box(38, 262, width - 38, 378, 46), ord(char)))
    g.append(_g("ellipsis", 660, union([dot_single(x, 82) for x in (110, 330, 550)]), 0x2026))
    g.append(_g("equal", 570, union([_pill_box(38, y, 532, y + 102, 40) for y in (168, 370)]), ord("=")))
    g.append(_g("underscore", 560, _pill_box(12, -152, 548, -40, 38), ord("_")))
    g.append(_g("multiply", 550, union([tapered_stroke([(x, 168), (550 - x, 472)], 118) for x in (123, 427)]), 0xD7))
    g.append(_g("divide", 570, union([_pill_box(38, 262, 532, 378, 46), dot_single(285, 128), dot_single(285, 512)]), 0xF7))
    for side, x, char in [("left", 44, "["), ("right", 182, "]")]:
        bracket = union([_pill_box(x, -90, x + 122, 692, 38),
                         _pill_box(44, -90, 304, 24, 38), _pill_box(44, 578, 304, 692, 38)])
        g.append(_g("bracket" + side, 348, bracket, ord(char)))
    for side, y, sign in [("left", 490, 1), ("right", 600, -1)]:
        quote = tapered_stroke([(112, y), (118, y + sign * 94), (170, y + sign * 164)], [126, 112, 72])
        g.append(_g("quote" + side, 244, quote, 0x2018 + (sign < 0)))
        g.append(_g("quotedbl" + side, 430, union([quote, translate(quote, 186, 0)]), 0x201C + (sign < 0)))

    # Generous balanced sidebearings so punctuation never crashes into Persian or Latin words!
    g.append(_g("period", 275, dot_single(138, 82, 1.06), ord(".")))
    g.append(_g("periodcentered", 260, dot_single(130, 315, 0.96), 0x00B7))
    g.append(_g("comma", 275, tapered_stroke([(146, 146), (142, 42), (100, -64)], widths=[132, 128, 90], cap_roundness=0.56, samples_per_seg=14), ord(",")))

    ex_bar = rounded_poly([(94, 206), (230, 206), (256, CAP), (68, CAP)], radii=[58, 58, 68, 68], tension=0.64)
    g.append(_g("exclam", 324, union([ex_bar, dot_single(162, 74, 1.06)]), ord("!")))

    g.append(_g("question", 416, union([translate(_question(), 208, 0), dot_single(214, 74, 1.06)]), ord("?")))

    g.append(_g("colon", 275, union([dot_single(138, 396, 1.04), dot_single(138, 86, 1.04)]), ord(":")))
    g.append(_g("semicolon", 280, union([dot_single(140, 396, 1.04), tapered_stroke([(144, 146), (140, 42), (98, -64)], widths=[128, 124, 88], cap_roundness=0.56, samples_per_seg=14)]), ord(";")))

    g.append(_g("hyphen", 350, _pill_box(36, 245, 314, 385, r=58), ord("-")))
    g.append(_g("plus", 460, union([_pill_box(36, 240, 424, 380, r=54), _pill_box(160, 116, 300, 504, r=54)]), ord("+")))
    g.append(_g("slash", 380, tapered_stroke([(86, 48), (294, 628)], widths=[146, 146], cap_roundness=0.56, samples_per_seg=14), ord("/")))

    # %
    pct_slash = tapered_stroke([(110, 74), (390, 586)], widths=[116, 116], cap_roundness=0.56, samples_per_seg=14)
    g.append(_g("percent", 500, union([pct_slash, dot_single(125, 490, 1.15), dot_single(375, 170, 1.15)]), ord("%")))

    # #
    h1 = _pill_box(40, 404, 480, 514, r=44)
    h2 = _pill_box(40, 166, 480, 276, r=44)
    v1 = tapered_stroke([(158, 60), (206, 616)], widths=[118, 118], cap_roundness=0.54, samples_per_seg=12)
    v2 = tapered_stroke([(322, 60), (370, 616)], widths=[118, 118], cap_roundness=0.54, samples_per_seg=12)
    g.append(_g("numbersign", 520, union([h1, h2, v1, v2]), ord("#")))

    # &
    amp_top = ellipse_path(246, 512, 176, 164, squircle=0.64)
    amp_bot = ellipse_path(254, 198, 224, 206, squircle=0.64)
    amp_tail = tapered_stroke([(350, 286), (485, 84)], widths=[168, 168], cap_roundness=0.54, samples_per_seg=12)
    amp_s1 = slit_cut([(246, 536), (246, 488)], widths=[86.0, 86.0])
    amp_s2 = slit_cut([(226, 224), (226, 164)], widths=[86.0, 86.0])
    g.append(_g("ampersand", 565, diff(union([amp_top, amp_bot, amp_tail]), [amp_s1, amp_s2]), ord("&")))

    # @
    at_outer = ellipse_path(312, 330, 278, 300, squircle=0.64)
    at_cut = slit_cut([(585, 196), (402, 162)], widths=[92.0, 72.0])
    at_eye = slit_cut([(284, 384), (284, 284)], widths=[86.0, 86.0])
    g.append(_g("at", 624, diff(at_outer, [at_cut, at_eye]), ord("@")))

    # ( )
    lp = tapered_stroke([(236, 636), (112, 338), (236, 38)], widths=[146, 166, 146], cap_roundness=0.56, samples_per_seg=18)
    rp = tapered_stroke([(94, 636), (218, 338), (94, 38)], widths=[146, 166, 146], cap_roundness=0.56, samples_per_seg=18)
    g.append(_g("parenleft", 330, lp, ord("(")))
    g.append(_g("parenright", 330, rp, ord(")")))

    # ' "
    sq = tapered_stroke([(112, 650), (108, 476)], widths=[126, 98], cap_roundness=0.56, samples_per_seg=12)
    g.append(_g("quotesingle", 220, sq, ord("'")))
    g.append(_g("quotedbl", 375, union([sq, translate(sq, 155, 0)]), ord('"')))

    return g


def build_all_latin_glyphs() -> Dict[str, GlyphDef]:
    all_list: List[GlyphDef] = []
    all_list.extend(build_latin_upper())
    all_list.extend(build_latin_lower())
    all_list.extend(build_latin_digits())
    all_list.extend(build_latin_punctuation())
    glyphs = {g.name: g for g in all_list}
    for g in all_list:
        g.path = soften(g.path, 0, 11)
        if chr(g.unicode).isalnum():
            x0, _, x1, _ = g.path.bounds
            g.path, g.width = translate(g.path, SIDE - x0, 0), round(x1 - x0) + 2 * SIDE
    # Use the same diamond and rounded strokes as Persian marks.
    accents = {
        "acute": tapered_stroke([(-60, 80), (60, 150)], 82),
        "grave": tapered_stroke([(60, 80), (-60, 150)], 82),
        "diaeresis": union([dot_single(x, 112, 0.87) for x in (-78, 78)]),
        "circumflex": tapered_stroke([(-94, 78), (0, 148), (94, 78)], 78),
        "tilde": tapered_stroke([(-108, 94), (-54, 138), (54, 86), (108, 130)], 72),
        "cedilla": tapered_stroke([(0, 20), (40, -94), (-54, -144)], 86),
    }
    for char in "ÀÁÂÃÄÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝàáâãäçèéêëìíîïñòóôõöùúûüýÿ":
        letter, combining = unicodedata.normalize("NFD", char)
        accent = unicodedata.name(combining).split()[1].lower()
        base = glyphs[letter]
        body = _pill_box(SIDE, 0, SIDE + 204, XH, 60) if letter == "i" else base.path
        y = 0 if accent == "cedilla" else CAP if letter.isupper() else XH
        mark = translate(accents[accent], base.width / 2, y)
        name = letter + accent
        glyphs[name] = _g(name, base.width, union([body, mark]), ord(char))

    big_s = glyphs["S"]
    x = big_s.width / 2
    dollar = union([big_s.path, _pill_box(x - 49, 604, x + 49, 772, 34), _pill_box(x - 49, -102, x + 49, 66, 34)])
    glyphs["dollar"] = _g("dollar", big_s.width, dollar, ord("$"))
    return glyphs
