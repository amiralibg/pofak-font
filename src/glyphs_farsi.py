"""Complete 32-letter Farsi alphabet (all 4 positional forms) + لا ligatures + آ ئ ؤ ة + ۰–۹ digits."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import pathops

from components import (
    JOIN_RIGHT_OVERLAP,
    almond_loop,
    boat_fina_body,
    boat_isol_body,
    deep_bowl_fina_body,
    deep_bowl_isol_body,
    dot_double,
    dot_single,
    dot_triple_above,
    dot_triple_below,
    hah_fina_body,
    hah_init_body,
    hah_isol_body,
    hah_medi_body,
    join_bridge,
    mark_hamza,
    mark_madda,
    reh_fina_body,
    reh_isol_body,
    slit_head_blob,
    tooth_init_body,
    tooth_medi_body,
)
from config import ALEF_TOP, JOIN_OVERLAP
from geometry import (
    diff,
    ellipse_path,
    rounded_poly,
    slit_cut,
    tapered_stroke,
    translate,
    union,
)


@dataclass
class GlyphDef:
    name: str
    width: int
    path: pathops.Path
    unicode: int | None = None
    is_mark: bool = False
    mark_anchor: str | None = None  # "top" or "bottom" for combining marks


def _g(
    name: str,
    width: int,
    path: pathops.Path,
    unicode: int | None = None,
    is_mark: bool = False,
    mark_anchor: str | None = None,
) -> GlyphDef:
    return GlyphDef(
        name=name,
        width=int(round(width)),
        path=path,
        unicode=unicode,
        is_mark=is_mark,
        mark_anchor=mark_anchor,
    )


# ---------------------------------------------------------------------------
# 1. ALEF (ا) + ALEF MADDA (آ) + ALEF HAMZA ABOVE/BELOW (أ إ)
# ---------------------------------------------------------------------------

def build_alef_family() -> List[GlyphDef]:
    isol_path = rounded_poly(
        [
            (18, -10),
            (236, -4),
            (252, ALEF_TOP + 6),
            (8, ALEF_TOP - 4),
        ],
        radii=[60, 60, 64, 64],
        tension=0.64,
    )
    adv_f = 282
    bridge = join_bridge(70, adv_f + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    pillar = rounded_poly(
        [
            (16, -12),
            (236, -8),
            (250, ALEF_TOP + 6),
            (8, ALEF_TOP - 4),
        ],
        radii=[68, 50, 64, 64],
        tension=0.64,
    )
    fina_path = union([bridge, pillar])

    # Shorter Alef base for Madda/Hamza so marks fit cleanly inside ascender!
    short_isol = rounded_poly(
        [(18, -10), (236, -4), (250, 610), (10, 602)],
        radii=[60, 60, 62, 62],
        tension=0.64,
    )
    short_fina = union([
        bridge,
        rounded_poly([(16, -12), (236, -8), (248, 610), (10, 602)], radii=[68, 50, 62, 62], tension=0.64),
    ])

    return [
        _g("alef", 264, isol_path, 0x0627),
        _g("alef.fina", adv_f, fina_path),
        _g("alefMadda", 285, union([translate(short_isol, 10, 0), mark_madda(142, 742)]), 0x0622),
        _g("alefMadda.fina", adv_f, union([short_fina, mark_madda(130, 742)])),
        _g("alefHamzaAbove", 268, union([short_isol, mark_hamza(132, 755, 0.85)]), 0x0623),
        _g("alefHamzaAbove.fina", adv_f, union([short_fina, mark_hamza(130, 755, 0.85)])),
        _g("alefHamzaBelow", 264, union([isol_path, mark_hamza(132, -118, 0.85)]), 0x0625),
        _g("alefHamzaBelow.fina", adv_f, union([fina_path, mark_hamza(130, -118, 0.85)])),
    ]


# ---------------------------------------------------------------------------
# 2. BEH (ب), PEH (پ), TEH (ت), THEH (ث) - dual-joining
# ---------------------------------------------------------------------------

def build_beh_family() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    b_isol, w_bi = boat_isol_body()
    b_init, w_bn = tooth_init_body()
    b_medi, w_bm = tooth_medi_body()
    b_fina, w_bf = boat_fina_body()

    # BEH (1 dot below + calt wide alternate for tight dot clusters like ببین / بی)
    b_init_w, w_bnw = tooth_init_body(extra_width=32)
    glyphs.append(_g("beh", w_bi, union([b_isol, dot_single(268, -110)]), 0x0628))
    glyphs.append(_g("beh.init", w_bn, union([b_init, dot_single(162, -108)])))
    glyphs.append(_g("beh.init.calt", w_bnw, union([b_init_w, dot_single(204, -108)])))
    glyphs.append(_g("beh.medi", w_bm, union([b_medi, dot_single(104, -108)])))
    glyphs.append(_g("beh.fina", w_bf, union([b_fina, dot_single(252, -110)])))

    # PEH (3 dots below + calt wide alternate)
    glyphs.append(_g("peh", w_bi, union([b_isol, dot_triple_below(268, -102)]), 0x067E))
    glyphs.append(_g("peh.init", w_bn, union([b_init, dot_triple_below(162, -100)])))
    glyphs.append(_g("peh.init.calt", w_bnw, union([b_init_w, dot_triple_below(204, -100)])))
    glyphs.append(_g("peh.medi", w_bm, union([b_medi, dot_triple_below(104, -100)])))
    glyphs.append(_g("peh.fina", w_bf, union([b_fina, dot_triple_below(236, -102)])))

    # TEH (2-dot bar above + calt wide alternate for clusters like تئو / تی / تن)
    glyphs.append(_g("teh", w_bi, union([b_isol, dot_double(268, 412)]), 0x062A))
    glyphs.append(_g("teh.init", w_bn, union([b_init, dot_double(164, 434, width_scale=0.86)])))
    glyphs.append(_g("teh.init.calt", w_bnw, union([b_init_w, dot_double(206, 438, width_scale=0.86)])))
    glyphs.append(_g("teh.medi", w_bm, union([b_medi, dot_double(104, 428, width_scale=0.86)])))
    glyphs.append(_g("teh.fina", w_bf, union([b_fina, dot_double(252, 412)])))

    # THEH (3 dots above: bar + diamond)
    glyphs.append(_g("theh", w_bi, union([b_isol, dot_triple_above(268, 410)]), 0x062B))
    glyphs.append(_g("theh.init", w_bn, union([b_init, dot_triple_above(164, 432)])))
    glyphs.append(_g("theh.medi", w_bm, union([b_medi, dot_triple_above(104, 426)])))
    glyphs.append(_g("theh.fina", w_bf, union([b_fina, dot_triple_above(252, 410)])))

    return glyphs


# ---------------------------------------------------------------------------
# 3. JEEM (ج), TCHEH (چ), HAH (ح), KHAH (خ) - dual-joining
# ---------------------------------------------------------------------------

def build_hah_family() -> List[GlyphDef]:
    h_isol, w_hi = hah_isol_body()
    h_init, w_hn = hah_init_body()
    h_medi, w_hm = hah_medi_body()
    h_fina, w_hf = hah_fina_body()

    return [
        # HAH (no dots)
        _g("hah", w_hi, h_isol, 0x062D),
        _g("hah.init", w_hn, h_init),
        _g("hah.medi", w_hm, h_medi),
        _g("hah.fina", w_hf, h_fina),
        # JEEM (1 dot inside belly in isol/fina, below in init/medi)
        _g("jeem", w_hi, union([h_isol, dot_single(278, 86, scale_factor=0.88)]), 0x062C),
        _g("jeem.init", w_hn, union([h_init, dot_single(220, -108)])),
        _g("jeem.medi", w_hm, union([h_medi, dot_single(215, -108)])),
        _g("jeem.fina", w_hf, union([h_fina, dot_single(285, 82, scale_factor=0.88)])),
        # TCHEH (3 dots inside/below)
        _g("tcheh", w_hi, union([h_isol, dot_triple_below(282, 128)]), 0x0686),
        _g("tcheh.init", w_hn, union([h_init, dot_triple_below(220, -100)])),
        _g("tcheh.medi", w_hm, union([h_medi, dot_triple_below(215, -100)])),
        _g("tcheh.fina", w_hf, union([h_fina, dot_triple_below(288, 124)])),
        # KHAH (1 dot above hood)
        _g("khah", w_hi, union([h_isol, dot_single(258, 566)]), 0x062E),
        _g("khah.init", w_hn, union([h_init, dot_single(265, 535)])),
        _g("khah.medi", w_hm, union([h_medi, dot_single(255, 530)])),
        _g("khah.fina", w_hf, union([h_fina, dot_single(275, 545)])),
    ]


# ---------------------------------------------------------------------------
# 4. DAL (د) & THAL (ذ) - right-joining
# ---------------------------------------------------------------------------

def build_dal_family() -> List[GlyphDef]:
    # Smoother curved comic arch on Dal / Thal
    adv_i = 365
    spine_i = [(118, 344), (258, 282), (262, 114), (88, 92)]
    body_i = tapered_stroke(spine_i, widths=[190, 218, 224, 188], cap_roundness=0.58, samples_per_seg=22)
    mouth_i = slit_cut([(20, 218), (138, 212), (176, 200)], widths=[42.0, 34.0, 20.0])
    body_i = diff(body_i, [mouth_i])

    adv_f = 395
    bridge = join_bridge(225, adv_f + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    spine_f = [(128, 360), (282, 294), (284, 112), (90, 92)]
    dal_f = tapered_stroke(spine_f, widths=[190, 218, 224, 188], cap_roundness=0.58, samples_per_seg=22)
    body_f = diff(union([bridge, dal_f]), [slit_cut([(22, 224), (146, 214), (190, 202)], widths=[42.0, 34.0, 20.0])])

    return [
        _g("dal", adv_i, body_i, 0x062F),
        _g("dal.fina", adv_f, body_f),
        _g("thal", adv_i, union([body_i, dot_single(220, 514)]), 0x0630),
        _g("thal.fina", adv_f, union([body_f, dot_single(238, 526)])),
    ]


# ---------------------------------------------------------------------------
# 5. REH (ر), ZEH (ز), JEH (ژ) - right-joining
# ---------------------------------------------------------------------------

def build_reh_family() -> List[GlyphDef]:
    r_isol, w_ri = reh_isol_body()
    r_fina, w_rf = reh_fina_body()

    return [
        _g("reh", w_ri, r_isol, 0x0631),
        _g("reh.fina", w_rf, r_fina),
        _g("zeh", w_ri, union([r_isol, dot_single(236, 472)]), 0x0632),
        _g("zeh.fina", w_rf, union([r_fina, dot_single(244, 340)])),
        _g("jeh", w_ri, union([r_isol, dot_triple_above(236, 466)]), 0x0698),
        _g("jeh.fina", w_rf, union([r_fina, dot_triple_above(242, 344)])),
    ]


# ---------------------------------------------------------------------------
# 6. SEEN (س) & SHEEN (ش) - dual-joining
# ---------------------------------------------------------------------------

def _seen_three_teeth(connect_right: bool, connect_left: bool) -> Tuple[pathops.Path, int]:
    adv = 475 if connect_right else 465
    x_l = -JOIN_OVERLAP if connect_left else 22
    x_r = (adv + JOIN_RIGHT_OVERLAP) if connect_right else (adv - 16)
    bridge = join_bridge(x_l, x_r, belly_dip=-12.0)

    t1 = ellipse_path(384, 212, 80, 140, angle_deg=4.0, squircle=0.62)
    t2 = ellipse_path(248, 204, 78, 132, angle_deg=2.0, squircle=0.62)
    t3 = ellipse_path(112, 198, 76, 128, angle_deg=0.0, squircle=0.62)
    body = union([bridge, t1, t2, t3])
    slits = [
        slit_cut([(316, 355), (317, 232), (322, 196)], widths=[30.0, 26.0, 16.0]),
        slit_cut([(180, 345), (181, 228), (186, 194)], widths=[30.0, 26.0, 16.0]),
    ]
    return diff(body, slits), adv


def _seen_full(connect_right: bool) -> Tuple[pathops.Path, int]:
    bowl, _ = deep_bowl_isol_body()
    adv = 715 if connect_right else 700
    bridge = join_bridge(325, (adv + JOIN_RIGHT_OVERLAP) if connect_right else 680, belly_dip=-10.0)
    t1 = ellipse_path(612, 212, 80, 140, angle_deg=4.0, squircle=0.62)
    t2 = ellipse_path(470, 202, 78, 132, angle_deg=2.0, squircle=0.62)
    body = union([bowl, bridge, t1, t2])
    slits = [
        slit_cut([(542, 355), (543, 232), (548, 196)], widths=[30.0, 26.0, 16.0]),
        slit_cut([(400, 345), (401, 228), (406, 194)], widths=[30.0, 26.0, 16.0]),
    ]
    return diff(body, slits), adv


def build_seen_family() -> List[GlyphDef]:
    s_isol, w_so = _seen_full(False)
    s_init, w_si = _seen_three_teeth(False, True)
    s_medi, w_sm = _seen_three_teeth(True, True)
    s_fina, w_sf = _seen_full(True)

    return [
        _g("seen", w_so, s_isol, 0x0633),
        _g("seen.init", w_si, s_init),
        _g("seen.medi", w_sm, s_medi),
        _g("seen.fina", w_sf, s_fina),
        _g("sheen", w_so, union([s_isol, dot_triple_above(468, 444)]), 0x0634),
        _g("sheen.init", w_si, union([s_init, dot_triple_above(248, 444)])),
        _g("sheen.medi", w_sm, union([s_medi, dot_triple_above(248, 444)])),
        _g("sheen.fina", w_sf, union([s_fina, dot_triple_above(468, 444)])),
    ]


# ---------------------------------------------------------------------------
# 7. SAD (ص) & DAD (ض) - dual-joining (almond loop + crisp tooth + deep bowl!)
# ---------------------------------------------------------------------------

def _sad_head_unit(connect_right: bool, connect_left: bool) -> Tuple[pathops.Path, int]:
    adv = 535 if connect_right else 515
    x_l = -JOIN_OVERLAP if connect_left else 22
    x_r = (adv + JOIN_RIGHT_OVERLAP) if connect_right else (adv - 16)
    bridge = join_bridge(x_l, x_r, belly_dip=-10.0)

    # Plump tilted almond loop on right + crisp Sad tooth on left!
    loop_cx = 315 if connect_right else 305
    outer, slit = almond_loop(loop_cx, 178, rx=196, ry=154)
    tooth = ellipse_path(102, 200, 72, 134, angle_deg=0.0, squircle=0.60)
    body = diff(union([bridge, outer, tooth]), [slit])
    return body, adv


def _sad_full(connect_right: bool) -> Tuple[pathops.Path, int]:
    bowl, _ = deep_bowl_isol_body()
    adv = 790 if connect_right else 770
    bridge = join_bridge(330, (adv + JOIN_RIGHT_OVERLAP) if connect_right else 750, belly_dip=-10.0)
    loop_cx = 568 if connect_right else 558
    outer, slit = almond_loop(loop_cx, 182, rx=198, ry=156)
    body = diff(union([bowl, bridge, outer]), [slit])
    return body, adv


def build_sad_family() -> List[GlyphDef]:
    p_isol, w_po = _sad_full(False)
    p_init, w_pi = _sad_head_unit(False, True)
    p_medi, w_pm = _sad_head_unit(True, True)
    p_fina, w_pf = _sad_full(True)

    return [
        _g("sad", w_po, p_isol, 0x0635),
        _g("sad.init", w_pi, p_init),
        _g("sad.medi", w_pm, p_medi),
        _g("sad.fina", w_pf, p_fina),
        _g("dad", w_po, union([p_isol, dot_single(558, 444)]), 0x0636),
        _g("dad.init", w_pi, union([p_init, dot_single(305, 444)])),
        _g("dad.medi", w_pm, union([p_medi, dot_single(315, 444)])),
        _g("dad.fina", w_pf, union([p_fina, dot_single(568, 444)])),
    ]


# ---------------------------------------------------------------------------
# 8. TAH (ط) & ZAH (ظ) - dual-joining (plump almond loop + tall comic mast!)
# ---------------------------------------------------------------------------

def _tah_body(connect_right: bool, connect_left: bool) -> Tuple[pathops.Path, int]:
    adv = 485 if connect_right else 465
    x_l = -JOIN_OVERLAP if connect_left else 22
    x_r = (adv + JOIN_RIGHT_OVERLAP) if connect_right else (adv - 16)
    bridge = join_bridge(x_l, x_r, belly_dip=-10.0)

    cx = 262 if connect_right else 252
    outer, slit = almond_loop(cx, 172, rx=204, ry=156)
    # Tall vertical Alef-like mast rising out of the left side of the almond loop!
    mast = rounded_poly(
        [(cx - 196, 120), (cx - 18, 120), (cx - 8, ALEF_TOP + 6), (cx - 204, ALEF_TOP - 4)],
        radii=[45, 45, 62, 62],
        tension=0.64,
    )
    body = diff(union([bridge, outer, mast]), [slit])
    return body, adv


def build_tah_family() -> List[GlyphDef]:
    t_isol, w_to = _tah_body(False, False)
    t_init, w_ti = _tah_body(False, True)
    t_medi, w_tm = _tah_body(True, True)
    t_fina, w_tf = _tah_body(True, False)

    return [
        _g("tah", w_to, t_isol, 0x0637),
        _g("tah.init", w_ti, t_init),
        _g("tah.medi", w_tm, t_medi),
        _g("tah.fina", w_tf, t_fina),
        _g("zah", w_to, union([t_isol, dot_single(348, 444)]), 0x0638),
        _g("zah.init", w_ti, union([t_init, dot_single(348, 444)])),
        _g("zah.medi", w_tm, union([t_medi, dot_single(358, 444)])),
        _g("zah.fina", w_tf, union([t_fina, dot_single(358, 444)])),
    ]


# ---------------------------------------------------------------------------
# 9. AIN (ع) & GHAIN (غ) - dual-joining (iconic comic C-head + heart crown!)
# ---------------------------------------------------------------------------

def build_ain_family() -> List[GlyphDef]:
    # Isolated: chunky upper C-head sitting over sweeping deep C-belly!
    adv_i = 475
    spine_ai = [
        (362, 412),
        (174, 418),
        (146, 268),
        (348, 224),
        (158, 152),
        (106, -12),
        (238, -76),
        (395, -48),
    ]
    body_ai = tapered_stroke(
        spine_ai,
        widths=[152, 166, 174, 184, 198, 212, 220, 186],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    mouth_top = slit_cut([(425, 318), (274, 314), (235, 336)], widths=[52.0, 40.0, 26.0])
    mouth_bot = slit_cut([(435, 112), (288, 108), (242, 54), (318, 32)], widths=[46.0, 38.0, 34.0, 30.0])
    body_ai = diff(body_ai, [mouth_top, mouth_bot])

    # Initial (عـ): bold open C-head opening right, flowing cleanly into left baseline!
    adv_n = 395
    bridge_n = join_bridge(-JOIN_OVERLAP, 260, belly_dip=-10.0)
    head_n = tapered_stroke(
        [(334, 376), (178, 390), (144, 245), (305, 140)],
        widths=[158, 174, 184, 192],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    body_an = diff(
        union([bridge_n, head_n]),
        [slit_cut([(390, 276), (262, 274), (235, 294)], widths=[44.0, 34.0, 22.0])],
    )

    # Medial (ـعـ): iconic Persian flat-top heart/triangle crown with internal slit!
    adv_m = 345
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_m + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    crown_m = rounded_poly(
        [(85, 80), (262, 80), (312, 378), (34, 378)],
        radii=[55, 55, 76, 76],
        tension=0.64,
    )
    slit_m = slit_cut([(128, 282), (174, 244), (218, 282)], widths=[28.0, 34.0, 28.0])
    body_am = diff(union([bridge_m, crown_m]), [slit_m])

    # Final (ـع): inverted crown connected from right, sweeping into deep C-belly!
    adv_f = 480
    bridge_f = join_bridge(280, adv_f + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    crown_f = rounded_poly(
        [(188, 145), (344, 145), (382, 386), (132, 386)],
        radii=[55, 55, 74, 74],
        tension=0.64,
    )
    belly_f = tapered_stroke(
        [(295, 195), (148, 140), (108, -14), (238, -76), (395, -48)],
        widths=[196, 202, 214, 220, 186],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    slit_fc = slit_cut([(214, 294), (258, 258), (298, 294)], widths=[26.0, 32.0, 26.0])
    mouth_fb = slit_cut([(435, 108), (288, 104), (242, 52), (318, 30)], widths=[46.0, 38.0, 34.0, 30.0])
    body_af = diff(union([bridge_f, crown_f, belly_f]), [slit_fc, mouth_fb])

    return [
        _g("ain", adv_i, body_ai, 0x0639),
        _g("ain.init", adv_n, body_an),
        _g("ain.medi", adv_m, body_am),
        _g("ain.fina", adv_f, body_af),
        _g("ghain", adv_i, union([body_ai, dot_single(242, 594)]), 0x063A),
        _g("ghain.init", adv_n, union([body_an, dot_single(235, 566)])),
        _g("ghain.medi", adv_m, union([body_am, dot_single(174, 502)])),
        _g("ghain.fina", adv_f, union([body_af, dot_single(256, 510)])),
    ]


# ---------------------------------------------------------------------------
# 10. FEH (ف) & QAF (ق) - dual-joining (Feh=wide boat + 1 dot, Qaf=deep bowl + 2-dot bar!)
# ---------------------------------------------------------------------------

def build_feh_qaf() -> List[GlyphDef]:
    # --- Shared init & medi slit-head bodies ---
    adv_init = 335
    bridge_i = join_bridge(-JOIN_OVERLAP, 220, belly_dip=-12.0)
    neck_i = rounded_poly([(80, -12), (318, -6), (324, 240), (85, 220)], radii=[55, 88, 50, 40], tension=0.64)
    head_i, slit_i = slit_head_blob(195, 272, rx=154, ry=148, slit_dx=4, slit_dy=6)
    base_init = diff(union([bridge_i, neck_i, head_i]), [slit_i])

    adv_medi = 290
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP, belly_dip=-12.0)
    head_m, slit_m = slit_head_blob(146, 232, rx=150, ry=152, slit_dx=0, slit_dy=12)
    base_medi = diff(union([bridge_m, head_m]), [slit_m])

    # --- FEH isol & fina (wide boat) ---
    adv_fo = 625
    boat_fo = tapered_stroke(
        [(492, 215), (468, 98), (285, 84), (100, 108), (88, 268)],
        widths=[196, 212, 220, 204, 172],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    head_fo, slit_fo = slit_head_blob(465, 294, rx=154, ry=148, slit_dx=4, slit_dy=6)
    feh_isol = union([diff(union([boat_fo, head_fo]), [slit_fo]), dot_single(465, 536)])

    adv_ff = 635
    bridge_ff = join_bridge(440, adv_ff + JOIN_RIGHT_OVERLAP, belly_dip=-8.0)
    boat_ff = tapered_stroke(
        [(500, 155), (464, 96), (285, 84), (100, 108), (88, 268)],
        widths=[198, 212, 220, 204, 172],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    head_ff, slit_ff = slit_head_blob(462, 268, rx=152, ry=148, slit_dx=2, slit_dy=8)
    feh_fina = union([diff(union([bridge_ff, boat_ff, head_ff]), [slit_ff]), dot_single(462, 514)])

    # --- QAF isol & fina (deep Nun-style bowl + 2-dot pill bar!) ---
    adv_qo = 495
    bowl_qo = tapered_stroke(
        [(378, 280), (366, 70), (234, -24), (100, 72), (94, 310)],
        widths=[192, 208, 224, 204, 178],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    head_qo, slit_qo = slit_head_blob(348, 302, rx=152, ry=148, slit_dx=2, slit_dy=6)
    qaf_isol = union([diff(union([bowl_qo, head_qo]), [slit_qo]), dot_double(346, 534)])

    adv_qf = 515
    bridge_qf = join_bridge(335, adv_qf + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    bowl_qf = tapered_stroke(
        [(396, 132), (366, 52), (234, -24), (100, 72), (94, 310)],
        widths=[196, 208, 224, 204, 178],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    head_qf, slit_qf = slit_head_blob(355, 274, rx=150, ry=148, slit_dx=2, slit_dy=8)
    qaf_fina = union([diff(union([bridge_qf, bowl_qf, head_qf]), [slit_qf]), dot_double(352, 512)])

    return [
        _g("feh", adv_fo, feh_isol, 0x0641),
        _g("feh.init", adv_init, union([base_init, dot_single(195, 516)])),
        _g("feh.medi", adv_medi, union([base_medi, dot_single(146, 484)])),
        _g("feh.fina", adv_ff, feh_fina),
        _g("qaf", adv_qo, qaf_isol, 0x0642),
        _g("qaf.init", adv_init, union([base_init, dot_double(195, 508, width_scale=0.95)])),
        _g("qaf.medi", adv_medi, union([base_medi, dot_double(146, 478, width_scale=0.92)])),
        _g("qaf.fina", adv_qf, qaf_fina),
    ]


# ---------------------------------------------------------------------------
# 11. KAF (ک) & GAF (گ) - dual-joining (Gaf adds twin parallel comic serkesh!)
# ---------------------------------------------------------------------------

def build_kaf_gaf() -> List[GlyphDef]:
    # Polished Kaf & Gaf: exact-parallel 38-deg twin comic serkesh bars & silky smooth joins!
    adv_isol = 595
    boat_ki = tapered_stroke(
        [(476, 466), (466, 112), (286, 84), (100, 108), (88, 268)],
        widths=[186, 210, 220, 204, 174],
        cap_roundness=0.54,
        samples_per_seg=22,
    )
    # Exact 38-deg serkesh bar (dx=136, dy=106)
    serkesh_ki = tapered_stroke([(424, 444), (560, 550)], widths=[138, 146], cap_roundness=0.56, samples_per_seg=14)
    kaf_isol = union([boat_ki, serkesh_ki])
    # Second parallel Gaf bar shifted cleanly perpendicular up-left!
    gaf_bar_i = tapered_stroke([(384, 566), (520, 672)], widths=[102, 106], cap_roundness=0.58, samples_per_seg=12)

    adv_init = 390
    bridge_i = join_bridge(-JOIN_OVERLAP, 315, belly_dip=-10.0)
    # Smooth continuous Kaf crown + sturdy right curve (zero pinch gap into vav/alef!)
    arm_i = tapered_stroke(
        [(356, 536), (176, 396), (266, 222), (235, 96)],
        widths=[158, 182, 198, 194],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    kaf_init = diff(union([bridge_i, arm_i]), [slit_cut([(28, 272), (118, 262), (164, 222)], widths=[30.0, 26.0, 18.0])])
    gaf_bar_n = tapered_stroke([(176, 514), (322, 628)], widths=[100, 104], cap_roundness=0.58, samples_per_seg=12)

    adv_medi = 380
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    arm_m = tapered_stroke(
        [(352, 536), (172, 396), (242, 220), (206, 98)],
        widths=[158, 182, 196, 194],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    kaf_medi = diff(union([bridge_m, arm_m]), [slit_cut([(26, 268), (108, 258), (150, 220)], widths=[28.0, 24.0, 16.0])])
    gaf_bar_m = tapered_stroke([(172, 514), (318, 628)], widths=[100, 104], cap_roundness=0.58, samples_per_seg=12)

    adv_fina = 615
    bridge_f = join_bridge(400, adv_fina + JOIN_RIGHT_OVERLAP, belly_dip=-8.0)
    kaf_fina = union([bridge_f, boat_ki, serkesh_ki])

    return [
        _g("kaf", adv_isol, kaf_isol, 0x06A9),
        _g("kaf.init", adv_init, kaf_init),
        _g("kaf.medi", adv_medi, kaf_medi),
        _g("kaf.fina", adv_fina, kaf_fina),
        _g("gaf", adv_isol, union([kaf_isol, gaf_bar_i]), 0x06AF),
        _g("gaf.init", adv_init, union([kaf_init, gaf_bar_n])),
        _g("gaf.medi", adv_medi, union([kaf_medi, gaf_bar_m])),
        _g("gaf.fina", adv_fina, union([kaf_fina, gaf_bar_i])),
    ]


# ---------------------------------------------------------------------------
# 12. LAM (ل) + MANDATORY LAM-ALEF LIGATURES (لا / ـلا / لآ / ـلآ)
# ---------------------------------------------------------------------------

def build_lam_and_ligatures() -> List[GlyphDef]:
    # Isolated Lam: tall sturdy stem sweeping down into deep Nun bowl!
    adv_lo = 455
    bowl_lo = tapered_stroke(
        [(356, 610), (354, 72), (226, -24), (98, 72), (92, 310)],
        widths=[198, 208, 224, 204, 178],
        cap_roundness=0.54,
        samples_per_seg=22,
    )

    # Initial Lam (لـ): tall stem curving smoothly into left baseline
    adv_li = 278
    bridge_li = join_bridge(-JOIN_OVERLAP, 168, belly_dip=-10.0)
    stem_li = rounded_poly(
        [(52, -10), (264, -6), (274, ALEF_TOP + 6), (48, ALEF_TOP - 4)],
        radii=[52, 66, 64, 64],
        tension=0.64,
    )
    lam_init = union([bridge_li, stem_li])

    # Medial Lam (ـلـ): tall stem riding seamlessly on unbroken baseline!
    adv_lm = 276
    bridge_lm = join_bridge(-JOIN_OVERLAP, adv_lm + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    stem_lm = rounded_poly(
        [(38, -8), (244, -8), (252, ALEF_TOP + 6), (34, ALEF_TOP - 4)],
        radii=[46, 46, 64, 64],
        tension=0.64,
    )
    lam_medi = union([bridge_lm, stem_lm])

    # Final Lam (ـل): connects from right, rises tall, sweeps into deep bowl!
    adv_lf = 475
    bridge_lf = join_bridge(330, adv_lf + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    lam_fina = union([bridge_lf, bowl_lo])

    # --- MANDATORY LAM-ALEF LIGATURE (لا isol & ـلا fina!) ---
    # Classic plump Persian comic crossed/cradled لا!
    adv_la = 475
    # Left sweeping Alef stroke coming down-right into a solid flat base
    la_left = tapered_stroke(
        [(112, 608), (195, 310), (356, 98), (94, 92)],
        widths=[186, 198, 208, 188],
        cap_roundness=0.54,
        samples_per_seg=20,
    )
    # Right sweeping Lam stroke coming down-left across into the cradled triangle
    la_right = tapered_stroke(
        [(372, 616), (288, 310), (144, 102)],
        widths=[188, 198, 206],
        cap_roundness=0.54,
        samples_per_seg=20,
    )
    la_isol = union([la_left, la_right])
    # Crisp triangular counter slit inside the bottom cradle of لا!
    la_slit = slit_cut([(232, 168), (232, 128)], widths=[42.0, 48.0])
    # Top V-valley clearance between the two horns
    la_v = slit_cut([(242, 660), (242, 470)], widths=[56.0, 32.0])
    la_isol = diff(la_isol, [la_slit, la_v])

    adv_laf = 532
    bridge_laf = join_bridge(300, adv_laf + JOIN_RIGHT_OVERLAP, belly_dip=-8.0)
    la_fina = union([bridge_laf, la_isol])

    # لآ (Lam + Alef Madda)
    la_madda_isol = union([la_isol, mark_madda(240, 748)])
    la_madda_fina = union([la_fina, mark_madda(240, 748)])

    return [
        _g("lam", adv_lo, bowl_lo, 0x0644),
        _g("lam.init", adv_li, lam_init),
        _g("lam.medi", adv_lm, lam_medi),
        _g("lam.fina", adv_lf, lam_fina),
        _g("lam_alef", adv_la, la_isol, 0xFEFB),
        _g("lam_alef.fina", adv_laf, la_fina, 0xFEFC),
        _g("lam_alefMadda", adv_la, la_madda_isol, 0xFEF5),
        _g("lam_alefMadda.fina", adv_laf, la_madda_fina, 0xFEF6),
    ]


# ---------------------------------------------------------------------------
# 13. MEEM (م) - dual-joining
# ---------------------------------------------------------------------------

def build_meem() -> List[GlyphDef]:
    adv_isol = 395
    tail_m = tapered_stroke(
        [(292, 212), (262, 304), (164, 290), (108, 148), (88, -108)],
        widths=[194, 214, 222, 212, 192],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    dome_m = ellipse_path(228, 218, 166, 150, angle_deg=-8.0, squircle=0.62)
    body_o = diff(union([tail_m, dome_m]), [slit_cut([(338, 128), (248, 200), (174, 168), (158, 118)], widths=[30.0, 32.0, 28.0, 20.0])])

    adv_init = 335
    bridge_i = join_bridge(-JOIN_OVERLAP, 205, belly_dip=-12.0)
    dome_i = ellipse_path(192, 168, 152, 158, angle_deg=-10.0, squircle=0.62)
    body_i = diff(union([bridge_i, dome_i]), [slit_cut([(272, 74), (206, 162), (146, 144)], widths=[30.0, 32.0, 24.0])])

    adv_medi = 295
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP, belly_dip=-16.0)
    lobe_m = ellipse_path(148, 108, 138, 148, angle_deg=-6.0, squircle=0.62)
    body_m = diff(union([bridge_m, lobe_m]), [slit_cut([(190, 146), (148, 92), (108, 114)], widths=[28.0, 32.0, 26.0])])

    adv_fina = 410
    bridge_f = join_bridge(200, adv_fina + JOIN_RIGHT_OVERLAP, belly_dip=-8.0)
    tail_f = tapered_stroke(
        [(314, 116), (222, 202), (114, 162), (92, -112)],
        widths=[196, 216, 212, 192],
        cap_roundness=0.56,
        samples_per_seg=20,
    )
    lobe_f = ellipse_path(242, 172, 156, 144, angle_deg=-6.0, squircle=0.62)
    body_f = diff(union([bridge_f, tail_f, lobe_f]), [slit_cut([(296, 82), (222, 164), (162, 146)], widths=[30.0, 32.0, 24.0])])

    return [
        _g("meem", adv_isol, body_o, 0x0645),
        _g("meem.init", adv_init, body_i),
        _g("meem.medi", adv_medi, body_m),
        _g("meem.fina", adv_fina, body_f),
    ]


# ---------------------------------------------------------------------------
# 14. NOON (ن) - dual-joining
# ---------------------------------------------------------------------------

def build_noon() -> List[GlyphDef]:
    n_isol, w_ni = deep_bowl_isol_body()
    n_init, w_nn = tooth_init_body()
    n_init_w, w_nnw = tooth_init_body(extra_width=30)
    n_medi, w_nm = tooth_medi_body()
    n_fina, w_nf = deep_bowl_fina_body()

    return [
        _g("noon", w_ni, union([n_isol, dot_single(226, 328)]), 0x0646),
        _g("noon.init", w_nn, union([n_init, dot_single(168, 446)])),
        _g("noon.init.calt", w_nnw, union([n_init_w, dot_single(206, 448)])),
        _g("noon.medi", w_nm, union([n_medi, dot_single(104, 438)])),
        _g("noon.fina", w_nf, union([n_fina, dot_single(226, 328)])),
    ]


# ---------------------------------------------------------------------------
# 15. VAV (و) + VAV HAMZA (ؤ) - right-joining
# ---------------------------------------------------------------------------

def build_vav_family() -> List[GlyphDef]:
    adv_i = 355
    tail_i = tapered_stroke([(256, 272), (248, 100), (174, -16), (72, -72)], widths=[188, 216, 210, 160], cap_roundness=0.58, samples_per_seg=20)
    head_i, slit_i = slit_head_blob(206, 284, rx=154, ry=150, slit_dx=0, slit_dy=6)
    body_i = diff(union([tail_i, head_i]), [slit_i])

    adv_f = 375
    bridge_f = join_bridge(210, adv_f + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    tail_f = tapered_stroke([(274, 210), (254, 82), (176, -20), (72, -74)], widths=[194, 216, 210, 160], cap_roundness=0.58, samples_per_seg=20)
    head_f, slit_f = slit_head_blob(220, 268, rx=154, ry=150, slit_dx=2, slit_dy=8)
    body_f = diff(union([bridge_f, tail_f, head_f]), [slit_f])

    return [
        _g("vav", adv_i, body_i, 0x0648),
        _g("vav.fina", adv_f, body_f),
        _g("vavHamza", adv_i, union([body_i, mark_hamza(206, 535, 0.84)]), 0x0624),
        _g("vavHamza.fina", adv_f, union([body_f, mark_hamza(220, 520, 0.84)])),
    ]


# ---------------------------------------------------------------------------
# 16. HEH (ه) + TEH MARBUTA (ة) - dual-joining
# ---------------------------------------------------------------------------

def build_heh_family() -> List[GlyphDef]:
    adv_isol = 350
    body_o = diff(
        ellipse_path(175, 200, 162, 186, angle_deg=-8.0, squircle=0.63),
        [slit_cut([(162, 262), (186, 200), (168, 138)], widths=[32.0, 36.0, 28.0])],
    )

    adv_init = 375
    bridge_i = join_bridge(-JOIN_OVERLAP, 235, belly_dip=-14.0)
    dome_i = rounded_poly([(38, -14), (354, -10), (372, 242), (242, 412), (46, 315)], radii=[72, 114, 122, 120, 96], tension=0.64)
    body_i = diff(
        union([bridge_i, dome_i]),
        [slit_cut([(168, 298), (244, 248), (240, 170), (160, 160)], widths=[28.0, 32.0, 28.0, 24.0])],
    )

    adv_medi = 310
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    upper_puff = ellipse_path(158, 246, 138, 132, angle_deg=-6.0, squircle=0.63)
    lower_drop = ellipse_path(148, 28, 136, 126, angle_deg=8.0, squircle=0.63)
    body_m = diff(
        union([bridge_m, upper_puff, lower_drop]),
        [
            slit_cut([(138, 278), (160, 252), (174, 224)], widths=[26.0, 32.0, 24.0]),
            slit_cut([(166, 58), (148, 26), (132, -2)], widths=[26.0, 32.0, 24.0]),
        ],
    )

    adv_fina = 340
    bridge_f = join_bridge(170, adv_fina + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    oval_f = ellipse_path(162, 198, 158, 186, angle_deg=8.0, squircle=0.63)
    body_f = diff(
        union([bridge_f, oval_f]),
        [slit_cut([(126, 248), (172, 220), (168, 152)], widths=[30.0, 34.0, 26.0])],
    )

    return [
        _g("heh", adv_isol, body_o, 0x0647),
        _g("heh.init", adv_init, body_i),
        _g("heh.medi", adv_medi, body_m),
        _g("heh.fina", adv_fina, body_f),
        _g("tehMarbuta", adv_isol, union([body_o, dot_double(175, 474, width_scale=0.92)]), 0x0629),
        _g("tehMarbuta.fina", adv_fina, union([body_f, dot_double(162, 472, width_scale=0.92)])),
    ]


# ---------------------------------------------------------------------------
# 17. FARSI YEH (ی) + YEH WITH HAMZA (ئ) - dual-joining
# ---------------------------------------------------------------------------

def build_yeh_family() -> List[GlyphDef]:
    y_init, w_yn = tooth_init_body()
    y_init_w, w_ynw = tooth_init_body(extra_width=32)
    y_medi, w_ym = tooth_medi_body()

    adv_isol = 480
    body_yi = tapered_stroke(
        [(392, 294), (292, 248), (382, 68), (244, -36), (100, 62), (110, 250)],
        widths=[174, 188, 208, 224, 204, 176],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    body_yi = diff(body_yi, [slit_cut([(232, 284), (284, 200), (298, 152)], widths=[30.0, 26.0, 18.0])])

    adv_fina = 490
    bridge_yf = join_bridge(330, adv_fina + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    bowl_yf = tapered_stroke(
        [(408, 96), (380, 16), (242, -42), (102, 56), (112, 256)],
        widths=[192, 208, 224, 204, 176],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    body_yf = union([bridge_yf, bowl_yf])

    return [
        _g("farsiYeh", adv_isol, body_yi, 0x06CC),
        _g("farsiYeh.init", w_yn, union([y_init, dot_double(162, -104, width_scale=0.82)])),
        _g("farsiYeh.init.calt", w_ynw, union([y_init_w, dot_double(204, -104, width_scale=0.80)])),
        _g("farsiYeh.medi", w_ym, union([y_medi, dot_double(104, -104, width_scale=0.80)])),
        _g("farsiYeh.fina", adv_fina, body_yf),
        # YEH WITH HAMZA (ئ — compact crisp Hamza preventing collisions in تئو / نامه‌ای!)
        _g("yehHamza", adv_isol, union([body_yi, mark_hamza(244, 434, 0.78)]), 0x0626),
        _g("yehHamza.init", w_yn, union([y_init, mark_hamza(166, 466, 0.76)])),
        _g("yehHamza.medi", w_ym, union([y_medi, mark_hamza(96, 462, 0.74)])),
        _g("yehHamza.fina", adv_fina, union([body_yf, mark_hamza(244, 424, 0.78)])),
    ]


# ---------------------------------------------------------------------------
# 18. PERSIAN DIGITS (۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹) — chunky comic numerals!
# ---------------------------------------------------------------------------

def build_persian_digits() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    # ۰ (zero) — chunky rounded comic diamond!
    glyphs.append(_g("zeroPersian", 330, dot_single(165, 290, scale_factor=1.68), 0x06F0))

    # ۱ (one) — sturdy jaunty comic vertical pillar (like ۱۸۸۸ in Image 1!)
    one_p = rounded_poly([(52, -6), (252, -4), (266, 650), (38, 638)], radii=[58, 58, 64, 64], tension=0.64)
    glyphs.append(_g("onePersian", 305, one_p, 0x06F1))

    # ۲ (two) — hooked right top + sturdy downward leg
    two_p = tapered_stroke(
        [(368, 578), (288, 442), (168, 498), (156, 78)],
        widths=[168, 184, 194, 198],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    glyphs.append(_g("twoPersian", 455, two_p, 0x06F2))

    # ۳ (three) — twin wavy scallops on top + sturdy downward leg
    three_p = tapered_stroke(
        [(430, 566), (366, 452), (282, 542), (218, 452), (146, 526), (138, 78)],
        widths=[156, 174, 170, 176, 186, 194],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    glyphs.append(_g("threePersian", 515, three_p, 0x06F3))

    # ۴ (four) — crisp iconic Persian comic curled 4!
    four_p = tapered_stroke(
        [(412, 578), (258, 498), (402, 378), (192, 348), (146, 78)],
        widths=[154, 170, 168, 184, 192],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    four_cut = slit_cut([(445, 456), (345, 456)], widths=[44.0, 28.0])
    glyphs.append(_g("fourPersian", 495, diff(four_p, [four_cut]), 0x06F4))

    # ۵ (five) — plump upside-down comic heart / puff with crisp central slit!
    five_body = rounded_poly(
        [(44, 52), (436, 52), (452, 342), (240, 620), (28, 342)],
        radii=[115, 115, 128, 124, 128],
        tension=0.64,
    )
    five_slit = slit_cut([(240, 392), (240, 212)], widths=[42.0, 48.0])
    five_notch = slit_cut([(240, -10), (240, 74)], widths=[48.0, 30.0])
    glyphs.append(_g("fivePersian", 480, diff(five_body, [five_slit, five_notch]), 0x06F5))

    # ۶ (six) — iconic Persian comic 6 with crisp open upper hook + sweeping leg!
    six_p = tapered_stroke(
        [(378, 576), (178, 536), (156, 372), (356, 384), (172, 248), (138, 72)],
        widths=[154, 168, 174, 166, 188, 194],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    six_cut = slit_cut([(410, 470), (275, 464)], widths=[48.0, 30.0])
    glyphs.append(_g("sixPersian", 470, diff(six_p, [six_cut]), 0x06F6))

    # ۷ (seven) — bold chunky comic V!
    seven_p = tapered_stroke(
        [(98, 574), (242, 92), (388, 574)],
        widths=[184, 206, 184],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    seven_v = slit_cut([(242, 650), (242, 378)], widths=[66.0, 34.0])
    glyphs.append(_g("sevenPersian", 485, diff(seven_p, [seven_v]), 0x06F7))

    # ۸ (eight) — bold chunky comic inverted-V / mountain (like ۱۸۸۸ in Image 1!)
    eight_p = tapered_stroke(
        [(98, 86), (242, 568), (388, 86)],
        widths=[184, 206, 184],
        cap_roundness=0.54,
        samples_per_seg=18,
    )
    eight_v = slit_cut([(242, 20), (242, 272)], widths=[66.0, 34.0])
    glyphs.append(_g("eightPersian", 485, diff(eight_p, [eight_v]), 0x06F8))

    # ۹ (nine) — plump slit-counter head on top + sweeping downward stem!
    nine_stem = tapered_stroke([(312, 438), (288, 224), (214, 72)], widths=[194, 202, 188], cap_roundness=0.56, samples_per_seg=18)
    nine_head, nine_slit = slit_head_blob(228, 456, rx=164, ry=160, slit_dx=0, slit_dy=4)
    glyphs.append(_g("ninePersian", 440, diff(union([nine_stem, nine_head]), [nine_slit]), 0x06F9))

    return glyphs


# ---------------------------------------------------------------------------
# 19. SMART KASHIDA (ـ U+0640) & PERSIAN DIACRITICS / ERAB (َ ِ ُ ّ ْ ً ٍ ٌ ٰ)
# ---------------------------------------------------------------------------

def build_kashida_and_diacritics() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    # Smart stretchable Kashida / Tatweel (ـ): seamless 184u baseline bar with bilateral overlap!
    kash_adv = 220
    kash_path = join_bridge(-JOIN_OVERLAP, kash_adv + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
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
# 20. Persian Punctuation & Spaces (FIXED guillemets « » with generous breathing room!)
# ---------------------------------------------------------------------------

def build_farsi_punctuation() -> List[GlyphDef]:
    glyphs: List[GlyphDef] = []

    glyphs.append(_g("space", 270, pathops.Path(), 0x0020))
    glyphs.append(_g("uni200C", 0, pathops.Path(), 0x200C))
    glyphs.append(_g("uni200D", 0, pathops.Path(), 0x200D))

    nd_outer = rounded_poly([(50, 0), (450, 0), (450, 620), (50, 620)], radii=75, tension=0.62)
    nd_inner = rounded_poly([(165, 130), (335, 130), (335, 490), (165, 490)], radii=45, tension=0.62)
    glyphs.append(_g(".notdef", 500, diff(nd_outer, [nd_inner])))

    # Crisp, compact comic Guillemets « » with generous 100u sidebearings so they NEVER collide with words!
    def chevron_left(ox: float) -> pathops.Path:
        return tapered_stroke([(ox + 104, 342), (ox + 18, 232), (ox + 104, 122)], widths=[84, 92, 84], cap_roundness=0.58, samples_per_seg=16)

    def chevron_right(ox: float) -> pathops.Path:
        return tapered_stroke([(ox + 18, 342), (ox + 104, 232), (ox + 18, 122)], widths=[84, 92, 84], cap_roundness=0.58, samples_per_seg=16)

    # Centered inside adv=510 -> ~102u clear sidebearing on BOTH left and right!
    glyphs.append(_g("guillemotleft", 510, union([chevron_left(112), chevron_left(264)]), 0x00AB))
    glyphs.append(_g("guillemotright", 510, union([chevron_right(112), chevron_right(264)]), 0x00BB))

    # Arabic Comma (،), Semicolon (؛), Question (؟), Percent (٪) — generous optical breathing room!
    comma = tapered_stroke([(146, 80), (184, 190), (122, 282)], widths=[128, 132, 94], cap_roundness=0.56, samples_per_seg=16)
    glyphs.append(_g("arabicComma", 315, comma, 0x060C))
    glyphs.append(_g("arabicSemicolon", 320, union([translate(comma, 4, 150), dot_single(158, 82, 0.96)]), 0x061B))

    q_curve = tapered_stroke([(262, 578), (140, 610), (120, 468), (226, 370), (194, 288)], widths=[134, 148, 142, 138, 128], cap_roundness=0.56, samples_per_seg=18)
    glyphs.append(_g("arabicQuestion", 395, union([q_curve, dot_single(194, 72, 1.04)]), 0x061F))

    pct_slash = tapered_stroke([(115, 74), (395, 586)], widths=[116, 116], cap_roundness=0.56, samples_per_seg=14)
    pct_dots = union([dot_single(130, 490, 1.15), dot_single(380, 170, 1.15)])
    glyphs.append(_g("arabicPercent", 510, union([pct_slash, pct_dots]), 0x066A))

    glyphs.append(_g("hamza", 295, mark_hamza(148, 225, 1.06), 0x0621))

    return glyphs


# ---------------------------------------------------------------------------
# RTL Kerning Pairs (tight interlocking comic word clusters!)
# ---------------------------------------------------------------------------

def build_farsi_kern_pairs() -> List[Tuple[str, str, int]]:
    right_rehs = ["reh", "reh.fina", "zeh", "zeh.fina", "jeh", "jeh.fina", "vav", "vav.fina", "vavHamza", "vavHamza.fina"]
    right_dals = ["dal", "dal.fina", "thal", "thal.fina"]
    right_alefs = ["alef", "alef.fina", "alefMadda", "alefMadda.fina", "alefHamzaAbove", "alefHamzaAbove.fina"]

    low_followers = [
        "beh", "beh.init", "peh", "peh.init", "teh", "teh.init", "theh", "theh.init",
        "jeem", "jeem.init", "tcheh", "tcheh.init", "hah", "hah.init", "khah", "khah.init",
        "noon", "noon.init", "seen", "seen.init", "sheen", "sheen.init",
        "sad", "sad.init", "dad", "dad.init", "tah", "tah.init", "zah", "zah.init",
        "ain", "ain.init", "ghain", "ghain.init",
        "feh", "feh.init", "qaf", "qaf.init",
        "kaf", "kaf.init", "gaf", "gaf.init",
        "meem", "meem.init", "heh", "heh.init",
        "farsiYeh", "farsiYeh.init", "yehHamza", "yehHamza.init",
        "dal", "thal", "reh", "zeh", "jeh", "vav", "vavHamza",
    ]
    tall_followers = ["alef", "alefMadda", "lam", "lam.init", "lam_alef"]

    pairs: List[Tuple[str, str, int]] = []
    for r in right_rehs:
        for f in low_followers:
            pairs.append((r, f, -64))
        for f in tall_followers:
            pairs.append((r, f, -44))

    for d in right_dals:
        for f in low_followers:
            pairs.append((d, f, -34))

    for a in right_alefs:
        for f in ["reh", "zeh", "jeh", "dal", "thal", "vav", "meem", "meem.init", "heh", "heh.init", "noon", "noon.init", "yehHamza", "yehHamza.init"]:
            pairs.append((a, f, -24))

    return pairs


def build_all_farsi_glyphs() -> Dict[str, GlyphDef]:
    all_list: List[GlyphDef] = []
    all_list.extend(build_farsi_punctuation())
    all_list.extend(build_kashida_and_diacritics())
    all_list.extend(build_alef_family())
    all_list.extend(build_beh_family())
    all_list.extend(build_hah_family())
    all_list.extend(build_dal_family())
    all_list.extend(build_reh_family())
    all_list.extend(build_seen_family())
    all_list.extend(build_sad_family())
    all_list.extend(build_tah_family())
    all_list.extend(build_ain_family())
    all_list.extend(build_feh_qaf())
    all_list.extend(build_kaf_gaf())
    all_list.extend(build_lam_and_ligatures())
    all_list.extend(build_meem())
    all_list.extend(build_noon())
    all_list.extend(build_vav_family())
    all_list.extend(build_heh_family())
    all_list.extend(build_yeh_family())
    all_list.extend(build_persian_digits())
    return {g.name: g for g in all_list}
