"""Matching chunky comic English (A-Z, a-z), Western digits (0-9), and punctuation for Pofak."""

from __future__ import annotations

import unicodedata
from typing import Dict, List, Tuple

import pathops

from components import dot_single
from config import ALEF_TOP, X_HEIGHT
from geometry import (
    diff,
    ellipse_path,
    rounded_poly,
    slit_cut,
    tapered_stroke,
    translate,
    union,
)
from glyphs_farsi import GlyphDef, _g

CAP = ALEF_TOP  # 675u — matches Persian Alef/Lam height!
XH = X_HEIGHT   # 480u — big chunky cartoon lowercase!


def _pill_box(x0: float, y0: float, x1: float, y1: float, r: float = 64.0) -> pathops.Path:
    return rounded_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], radii=r, tension=0.63)


# ---------------------------------------------------------------------------
# UPPERCASE A - Z (inflated comic silhouettes + crisp Pofak slit counters!)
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
    b_top = ellipse_path(322, 485, 206, 190, squircle=0.64)
    b_bot = ellipse_path(340, 195, 224, 198, squircle=0.64)
    b_body = union([b_stem, b_top, b_bot])
    b_cuts = [
        slit_cut([(278, 520), (278, 456)], widths=[80.0, 84.0]),
        slit_cut([(290, 232), (290, 160)], widths=[80.0, 84.0]),
        slit_cut([(570, 355), (465, 355)], widths=[56.0, 36.0]),
    ]
    g.append(_g("B", 585, diff(b_body, b_cuts), ord("B")))

    # C: chunky plump C with wide crisp mouth opening right
    c_body = ellipse_path(292, CAP * 0.5, 266, CAP * 0.5 + 8, squircle=0.64)
    c_mouth = slit_cut([(575, 338), (382, 338), (292, 338)], widths=[186.0, 154.0, 128.0])
    g.append(_g("C", 580, diff(c_body, [c_mouth, _pill_box(206, 166, 360, 504, 74)]), ord("C")))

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

    # G: chunky C with inner hook bar
    g_body = ellipse_path(305, CAP * 0.5, 276, CAP * 0.5 + 8, squircle=0.64)
    g_eye = _pill_box(210, 160, 386, 510, 82)
    g_mouth = _pill_box(260, 346, 640, 470, 46)
    g_bar = _pill_box(312, 238, 546, 346, 32)
    g.append(_g("G", 605, union([diff(g_body, [g_eye, g_mouth]), g_bar]), ord("G")))

    # H: twin chunky pillars fused by crossbar
    h_body = _pill_box(36, 0, 540, CAP, r=66)
    h_top = slit_cut([(288, CAP + 25), (288, 460)], widths=[92.0, 58.0])
    h_bot = slit_cut([(288, -25), (288, 215)], widths=[92.0, 58.0])
    g.append(_g("H", 576, diff(h_body, [h_top, h_bot]), ord("H")))

    # I: bold slightly flared comic pillar (matches Persian Alef!)
    i_body = rounded_poly([(46, 0), (264, 0), (274, CAP), (36, CAP)], radii=64, tension=0.64)
    g.append(_g("I", 310, i_body, ord("I")))

    # J: plump hook sweeping left at bottom
    j_body = tapered_stroke([(345, 585), (345, 165), (230, 86), (112, 165)], widths=[210, 216, 212, 186], cap_roundness=0.54, samples_per_seg=20)
    g.append(_g("J", 475, j_body, ord("J")))

    # K: chunky pillar + energetic comic kick legs
    k_stem = _pill_box(36, 0, 268, CAP, r=62)
    k_top = tapered_stroke([(185, 345), (455, 585)], widths=[205, 198], cap_roundness=0.54, samples_per_seg=14)
    k_bot = tapered_stroke([(205, 345), (470, 90)], widths=[205, 206], cap_roundness=0.54, samples_per_seg=14)
    k_body = union([k_stem, k_top, k_bot])
    k_c1 = slit_cut([(325, CAP + 20), (268, 492)], widths=[72.0, 42.0])
    k_c2 = slit_cut([(338, -20), (272, 185)], widths=[72.0, 42.0])
    k_c3 = slit_cut([(570, 338), (430, 338)], widths=[92.0, 48.0])
    g.append(_g("K", 575, diff(k_body, [k_c1, k_c2, k_c3]), ord("K")))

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
    p_head = ellipse_path(316, 448, 228, 228, squircle=0.64)
    p_body = union([p_stem, p_head])
    p_slit = slit_cut([(284, 496), (284, 405)], widths=[86.0, 86.0])
    g.append(_g("P", 560, diff(p_body, [p_slit]), ord("P")))

    # Q: O with playful chunky tail kicking down-right!
    q_tail = tapered_stroke([(350, 145), (528, -32)], widths=[154, 146], cap_roundness=0.56, samples_per_seg=14)
    q_body = diff(union([o_body, q_tail]), [o_slit])
    g.append(_g("Q", 605, q_body, ord("Q")))

    # R: P + chunky comic kick leg!
    r_leg = tapered_stroke([(278, 265), (462, 86)], widths=[208, 206], cap_roundness=0.54, samples_per_seg=14)
    r_body = union([p_stem, p_head, r_leg])
    r_cut_b = slit_cut([(305, -24), (285, 165)], widths=[76.0, 44.0])
    r_cut_r = slit_cut([(570, 255), (448, 255)], widths=[64.0, 38.0])
    g.append(_g("R", 575, diff(r_body, [p_slit, r_cut_b, r_cut_r]), ord("R")))

    # S: super juicy inflated S with clean twin opposing slot cuts!
    s_body = rounded_poly([(42, 0), (508, 0), (522, 330), (508, CAP), (42, CAP), (28, 345)], radii=[150, 160, 110, 150, 150, 110], tension=0.64)
    s_c1 = slit_cut([(545, 456), (268, 456)], widths=[92.0, 72.0])
    s_c2 = slit_cut([(8, 218), (282, 218)], widths=[92.0, 72.0])
    g.append(_g("S", 550, diff(s_body, [s_c1, s_c2]), ord("S")))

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

    # X: plump crossed comic X
    x_1 = tapered_stroke([(125, 585), (455, 90)], widths=[205, 205], cap_roundness=0.54, samples_per_seg=14)
    x_2 = tapered_stroke([(455, 585), (125, 90)], widths=[205, 205], cap_roundness=0.54, samples_per_seg=14)
    x_body = union([x_1, x_2])
    x_cuts = [
        slit_cut([(290, CAP + 22), (290, 488)], widths=[86.0, 42.0]),
        slit_cut([(290, -22), (290, 188)], widths=[86.0, 42.0]),
        slit_cut([(12, 338), (156, 338)], widths=[80.0, 40.0]),
        slit_cut([(568, 338), (424, 338)], widths=[80.0, 40.0]),
    ]
    g.append(_g("X", 580, diff(x_body, x_cuts), ord("X")))

    # Y: chunky V-top on sturdy stem
    y_v = rounded_poly([(164, 240), (396, 240), (538, CAP), (22, CAP)], radii=[60, 60, 64, 64], tension=0.64)
    y_stem = _pill_box(164, 0, 396, 360, r=62)
    y_cut = slit_cut([(280, CAP + 25), (280, 412)], widths=[108.0, 46.0])
    g.append(_g("Y", 560, diff(union([y_v, y_stem]), [y_cut]), ord("Y")))

    # Z: ICONIC HUGE CHUNKY COMIC Z with angled diagonal slashes (clearly distinct from 2!)
    z_body = rounded_poly([(26, 0), (534, 0), (520, 230), (534, CAP), (26, CAP), (40, 445)], radii=[58, 58, 42, 58, 58, 42], tension=0.63)
    z_c1 = slit_cut([(-4, 468), (225, 452), (288, 405)], widths=[76.0, 56.0, 34.0])
    z_c2 = slit_cut([(564, 206), (335, 222), (272, 268)], widths=[76.0, 56.0, 34.0])
    g.append(_g("Z", 560, diff(z_body, [z_c1, z_c2]), ord("Z")))

    return g


# ---------------------------------------------------------------------------
# LOWERCASE a - z (chunky cartoon display proportion, XH=480!)
# ---------------------------------------------------------------------------

def build_latin_lower() -> List[GlyphDef]:
    g: List[GlyphDef] = []

    # a: chunky comic single-story/two-story plump a
    a_bowl = ellipse_path(232, 238, 212, 244, squircle=0.64)
    a_stem = _pill_box(276, 0, 476, XH, r=62)
    a_slit = slit_cut([(236, 296), (236, 174)], widths=[86.0, 86.0])
    g.append(_g("a", 508, diff(union([a_bowl, a_stem]), [a_slit]), ord("a")))

    # b: tall left ascender + big plump belly
    b_stem = _pill_box(32, 0, 246, CAP, r=60)
    b_bowl = ellipse_path(286, 238, 224, 244, squircle=0.64)
    b_slit = slit_cut([(278, 296), (278, 174)], widths=[86.0, 86.0])
    g.append(_g("b", 535, diff(union([b_stem, b_bowl]), [b_slit]), ord("b")))

    # c: chunky lowercase c
    c_body = ellipse_path(246, 240, 224, 246, squircle=0.64)
    c_cut = slit_cut([(485, 240), (312, 240), (246, 240)], widths=[148.0, 124.0, 100.0])
    g.append(_g("c", 486, diff(c_body, [c_cut, _pill_box(180, 120, 304, 360, 58)]), ord("c")))

    # d: mirror of b
    d_stem = _pill_box(289, 0, 503, CAP, r=60)
    d_bowl = ellipse_path(249, 238, 224, 244, squircle=0.64)
    d_slit = slit_cut([(256, 296), (256, 174)], widths=[86.0, 86.0])
    g.append(_g("d", 535, diff(union([d_stem, d_bowl]), [d_slit]), ord("d")))

    # e: plump rounded e with crisp eye slit + lower right smile notch
    e_body = ellipse_path(254, 240, 232, 246, squircle=0.64)
    e_eye = slit_cut([(210, 326), (298, 326)], widths=[86.0, 86.0])
    e_cut = slit_cut([(505, 165), (320, 165)], widths=[88.0, 68.0])
    g.append(_g("e", 505, diff(e_body, [e_eye, e_cut]), ord("e")))

    # f: tall curved comic hook + crossbar
    f_hook = tapered_stroke([(176, 86), (176, 540), (292, 594)], widths=[204, 204, 186], cap_roundness=0.54, samples_per_seg=18)
    f_bar = _pill_box(28, 300, 368, 462, r=56)
    g.append(_g("f", 385, union([f_hook, f_bar]), ord("f")))

    # g: plump comic bowl + chunky curving tail
    g_bowl = ellipse_path(250, 244, 224, 242, squircle=0.64)
    g_tail = tapered_stroke([(384, 385), (384, -46), (235, -130), (105, -86)], widths=[198, 202, 198, 176], cap_roundness=0.56, samples_per_seg=20)
    g_slit = slit_cut([(246, 302), (246, 184)], widths=[86.0, 86.0])
    g.append(_g("g", 522, diff(union([g_bowl, g_tail]), [g_slit]), ord("g")))

    # h: tall left ascender + plump comic arch
    h_stem = _pill_box(32, 0, 244, CAP, r=60)
    h_arch = rounded_poly([(120, 0), (496, 0), (496, XH), (120, XH)], radii=[56, 60, 148, 56], tension=0.64)
    h_cut = slit_cut([(270, -24), (270, 225)], widths=[84.0, 52.0])
    g.append(_g("h", 528, diff(union([h_stem, h_arch]), [h_cut]), ord("h")))

    # i: sturdy lowercase pillar + signature Pofak rounded diamond dot!
    i_stem = _pill_box(42, 0, 246, XH, r=60)
    i_dot = dot_single(144, 608, scale_factor=1.18)
    g.append(_g("i", 288, union([i_stem, i_dot]), ord("i")))

    # j: curving descender hook + signature diamond dot!
    j_body = tapered_stroke([(236, 396), (236, -42), (126, -124)], widths=[198, 202, 178], cap_roundness=0.56, samples_per_seg=18)
    j_dot = dot_single(234, 608, scale_factor=1.18)
    g.append(_g("j", 358, union([j_body, j_dot]), ord("j")))

    # k: tall stem + chunky kick legs
    k_stem = _pill_box(32, 0, 240, CAP, r=60)
    k_top = tapered_stroke([(175, 248), (418, 412)], widths=[188, 178], cap_roundness=0.54, samples_per_seg=14)
    k_bot = tapered_stroke([(188, 248), (430, 82)], widths=[188, 192], cap_roundness=0.54, samples_per_seg=14)
    k_c1 = slit_cut([(300, -20), (262, 142)], widths=[68.0, 38.0])
    k_c2 = slit_cut([(520, 248), (392, 248)], widths=[82.0, 42.0])
    g.append(_g("k", 525, diff(union([k_stem, k_top, k_bot]), [k_c1, k_c2]), ord("k")))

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
    p_bowl = ellipse_path(286, 242, 224, 244, squircle=0.64)
    p_slit = slit_cut([(278, 302), (278, 180)], widths=[86.0, 86.0])
    g.append(_g("p", 535, diff(union([p_stem, p_bowl]), [p_slit]), ord("p")))

    # q: mirror of p
    q_stem = _pill_box(289, -185, 503, XH, r=60)
    q_bowl = ellipse_path(249, 242, 224, 244, squircle=0.64)
    q_slit = slit_cut([(256, 302), (256, 180)], widths=[86.0, 86.0])
    g.append(_g("q", 535, diff(union([q_stem, q_bowl]), [q_slit]), ord("q")))

    # r: chunky stem + playful top-right shoulder wave (like "Wineer"!)
    r_stem = _pill_box(32, 0, 244, XH, r=60)
    r_arm = rounded_poly([(140, 250), (392, 250), (392, XH), (140, XH)], radii=[56, 76, 98, 56], tension=0.64)
    g.append(_g("r", 408, union([r_stem, r_arm]), ord("r")))

    # s: juicy lowercase s with twin opposing slots
    s_body = rounded_poly([(32, 0), (428, 0), (438, 240), (428, XH), (32, XH), (22, 240)], radii=[124, 128, 86, 124, 124, 86], tension=0.64)
    s_c1 = slit_cut([(462, 326), (228, 326)], widths=[78.0, 62.0])
    s_c2 = slit_cut([(-4, 152), (232, 152)], widths=[78.0, 62.0])
    g.append(_g("s", 460, diff(s_body, [s_c1, s_c2]), ord("s")))

    # t: sturdy comic t with taller ascender + curved foot + crossbar
    t_stem = tapered_stroke([(185, 608), (185, 118), (305, 86)], widths=[198, 204, 184], cap_roundness=0.54, samples_per_seg=18)
    t_bar = _pill_box(26, 315, 376, 470, r=56)
    g.append(_g("t", 400, union([t_stem, t_bar]), ord("t")))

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

    # x: chunky comic x
    x_1 = tapered_stroke([(112, 402), (392, 78)], widths=[186, 186], cap_roundness=0.54, samples_per_seg=14)
    x_2 = tapered_stroke([(392, 402), (112, 78)], widths=[186, 186], cap_roundness=0.54, samples_per_seg=14)
    x_cuts = [
        slit_cut([(252, XH + 22), (252, 345)], widths=[76.0, 38.0]),
        slit_cut([(252, -22), (252, 135)], widths=[76.0, 38.0]),
        slit_cut([(8, 240), (132, 240)], widths=[70.0, 36.0]),
        slit_cut([(496, 240), (372, 240)], widths=[70.0, 36.0]),
    ]
    g.append(_g("x", 504, diff(union([x_1, x_2]), x_cuts), ord("x")))

    # y: chunky u-cup + sweeping descender tail
    y_u = rounded_poly([(32, 0), (488, 0), (488, XH), (32, XH)], radii=[150, 70, 60, 60], tension=0.64)
    y_tail = tapered_stroke([(384, 280), (384, -46), (242, -128), (118, -86)], widths=[194, 200, 196, 174], cap_roundness=0.56, samples_per_seg=18)
    y_cut = slit_cut([(260, XH + 24), (260, 256)], widths=[88.0, 50.0])
    g.append(_g("y", 520, diff(union([y_u, y_tail]), [y_cut]), ord("y")))

    # z: chunky lowercase z
    z_body = rounded_poly([(26, 0), (446, 0), (436, 180), (446, XH), (26, XH), (36, 300)], radii=[60, 60, 44, 60, 60, 44], tension=0.64)
    z_c1 = slit_cut([(4, 314), (218, 314)], widths=[62.0, 38.0])
    z_c2 = slit_cut([(468, 166), (254, 166)], widths=[62.0, 38.0])
    g.append(_g("z", 472, diff(z_body, [z_c1, z_c2]), ord("z")))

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

    # 2 (unmistakable curved comic arch + clean diagonal sweep + sturdy flat base!)
    d2_arch = tapered_stroke(
        [(136, 488), (274, 578), (416, 484), (364, 342), (146, 134)],
        widths=[188, 196, 206, 206, 208],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    d2_base = _pill_box(36, 0, 504, 212, r=60)
    d2_c1 = slit_cut([(0, 355), (218, 368)], widths=[92.0, 52.0])
    d2_c2 = slit_cut([(542, 265), (344, 245)], widths=[88.0, 48.0])
    g.append(_g("two", 542, diff(union([d2_arch, d2_base]), [d2_c1, d2_c2]), ord("2")))

    # 3 (wider, crisper left openings so 3 pops cleanly at small sizes!)
    d3_top = ellipse_path(268, 488, 234, 188, squircle=0.64)
    d3_bot = ellipse_path(274, 192, 246, 196, squircle=0.64)
    d3_c1 = slit_cut([(-6, 478), (242, 478)], widths=[86.0, 48.0])
    d3_c2 = slit_cut([(-6, 196), (248, 196)], widths=[86.0, 48.0])
    d3_w = slit_cut([(544, 348), (415, 348)], widths=[66.0, 40.0])
    g.append(_g("three", 548, diff(union([d3_top, d3_bot]), [d3_c1, d3_c2, d3_w]), ord("3")))

    # 4 (clearer triangular counter slit!)
    d4_stem = _pill_box(276, 0, 498, CAP, r=60)
    d4_bar = _pill_box(28, 185, 530, 392, r=60)
    d4_diag = tapered_stroke([(124, 294), (356, 592)], widths=[188, 192], cap_roundness=0.54, samples_per_seg=14)
    d4_slit = slit_cut([(254, 436), (254, 386)], widths=[46.0, 62.0])
    g.append(_g("four", 556, diff(union([d4_stem, d4_bar, d4_diag]), [d4_slit]), ord("4")))

    # 5 (like "2025"!)
    d5_top = _pill_box(42, 340, 496, CAP, r=64)
    d5_bot = ellipse_path(274, 212, 242, 218, squircle=0.64)
    d5_c1 = slit_cut([(532, 456), (274, 456)], widths=[68.0, 44.0])
    d5_c2 = slit_cut([(8, 212), (262, 212)], widths=[68.0, 44.0])
    g.append(_g("five", 542, diff(union([d5_top, d5_bot]), [d5_c1, d5_c2]), ord("5")))

    # 6
    d6_bot = ellipse_path(274, 218, 244, 224, squircle=0.64)
    d6_top = tapered_stroke([(136, 292), (168, 520), (372, 578)], widths=[212, 204, 188], cap_roundness=0.56, samples_per_seg=18)
    d6_slit = slit_cut([(274, 272), (274, 162)], widths=[86.0, 86.0])
    g.append(_g("six", 548, diff(union([d6_bot, d6_top]), [d6_slit]), ord("6")))

    # 7
    d7_top = _pill_box(30, 442, 502, CAP, r=64)
    d7_leg = tapered_stroke([(402, 558), (212, 86)], widths=[204, 210], cap_roundness=0.54, samples_per_seg=16)
    g.append(_g("seven", 532, union([d7_top, d7_leg]), ord("7")))

    # 8
    d8_top = ellipse_path(274, 490, 224, 188, squircle=0.64)
    d8_bot = ellipse_path(274, 192, 244, 198, squircle=0.64)
    d8_s1 = slit_cut([(274, 520), (274, 464)], widths=[86.0, 86.0])
    d8_s2 = slit_cut([(274, 224), (274, 160)], widths=[86.0, 86.0])
    g.append(_g("eight", 548, diff(union([d8_top, d8_bot]), [d8_s1, d8_s2]), ord("8")))

    # 9
    d9_top = ellipse_path(274, 458, 244, 224, squircle=0.64)
    d9_bot = tapered_stroke([(410, 386), (378, 158), (174, 96)], widths=[212, 204, 188], cap_roundness=0.56, samples_per_seg=18)
    d9_slit = slit_cut([(274, 512), (274, 404)], widths=[86.0, 86.0])
    g.append(_g("nine", 548, diff(union([d9_top, d9_bot]), [d9_slit]), ord("9")))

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

    q_curve = tapered_stroke([(132, 578), (256, 610), (280, 468), (174, 370), (204, 288)], widths=[134, 148, 142, 138, 128], cap_roundness=0.56, samples_per_seg=18)
    g.append(_g("question", 390, union([q_curve, dot_single(204, 74, 1.06)]), ord("?")))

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


def build_latin_kern_pairs() -> List[Tuple[str, str, int]]:
    return [
        ("A", "V", -54), ("V", "A", -54), ("A", "W", -46), ("W", "A", -46),
        ("A", "Y", -54), ("Y", "A", -54), ("A", "T", -46), ("T", "A", -46),
        ("L", "T", -48), ("L", "V", -44), ("L", "Y", -48), ("P", "A", -44),
        ("F", "A", -44), ("T", "o", -38), ("T", "a", -36), ("T", "e", -38),
        ("V", "a", -36), ("V", "o", -36), ("W", "a", -32), ("Y", "o", -38),
        ("v", "a", -24), ("w", "a", -22), ("y", "a", -22), ("r", "a", -24),
        ("r", "o", -20), ("f", "o", -20), ("f", "a", -20),
    ]


def build_all_latin_glyphs() -> Dict[str, GlyphDef]:
    all_list: List[GlyphDef] = []
    all_list.extend(build_latin_upper())
    all_list.extend(build_latin_lower())
    all_list.extend(build_latin_digits())
    all_list.extend(build_latin_punctuation())
    glyphs = {g.name: g for g in all_list}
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
        body = _pill_box(42, 0, 246, XH, 60) if letter == "i" else base.path
        y = 0 if accent == "cedilla" else CAP if letter.isupper() else XH
        mark = translate(accents[accent], base.width / 2, y)
        name = letter + accent
        glyphs[name] = _g(name, base.width, union([body, mark]), ord(char))

    dollar = union([glyphs["S"].path, _pill_box(226, 604, 324, 772, 34),
                    _pill_box(226, -102, 324, 66, 34)])
    glyphs["dollar"] = _g("dollar", 550, dollar, ord("$"))
    return glyphs
