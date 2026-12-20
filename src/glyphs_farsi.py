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
    DotStyle,
    dot_single,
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
    # Clean, poised upright Alef with subtle symmetric top flare (zero crooked tilt!)
    isol_path = rounded_poly(
        [
            (22, 0),
            (242, 0),
            (248, ALEF_TOP),
            (16, ALEF_TOP),
        ],
        radii=[58, 58, 62, 62],
        tension=0.62,
    )
    adv_f = 282
    bridge = join_bridge(70, adv_f + JOIN_RIGHT_OVERLAP)
    pillar = rounded_poly(
        [
            (20, 0),
            (240, 0),
            (246, ALEF_TOP),
            (14, ALEF_TOP),
        ],
        radii=[64, 48, 62, 62],
        tension=0.62,
    )
    fina_path = union([bridge, pillar])

    short_isol = rounded_poly(
        [(22, 0), (242, 0), (246, 608), (18, 608)],
        radii=[58, 58, 60, 60],
        tension=0.62,
    )
    short_fina = union([
        bridge,
        rounded_poly([(20, 0), (240, 0), (244, 608), (16, 608)], radii=[64, 48, 60, 60], tension=0.62),
    ])

    return [
        _g("alef", 264, isol_path, 0x0627),
        _g("alef.fina", adv_f, fina_path),
        _g("alefMadda", 285, union([translate(short_isol, 10, 0), mark_madda(142, 742)]), 0x0622),
        _g("alefMadda.fina", adv_f, union([short_fina, mark_madda(130, 742)])),
        _g("alefHamzaAbove", 268, union([short_isol, mark_hamza(132, 755, 0.85)]), 0x0623),
        _g("alefHamzaAbove.fina", adv_f, union([short_fina, mark_hamza(130, 755, 0.85)])),
        _g("alefHamzaBelow", 264, union([isol_path, mark_hamza(132, -146, 0.85)]), 0x0625),
        _g("alefHamzaBelow.fina", adv_f, union([fina_path, mark_hamza(130, -146, 0.85)])),
    ]


# ---------------------------------------------------------------------------
# 2. BEH (ب), PEH (پ), TEH (ت), THEH (ث) - dual-joining
# ---------------------------------------------------------------------------

def build_beh_family(dots: DotStyle) -> List[GlyphDef]:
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
    glyphs.append(_g("beh.medi", w_bm, union([b_medi, dot_single(116, -108)])))
    glyphs.append(_g("beh.fina", w_bf, union([b_fina, dot_single(252, -110)])))

    # PEH (3 dots below + calt wide alternate)
    glyphs.append(_g("peh", w_bi, union([b_isol, dots.triple_below(268, -102)]), 0x067E))
    glyphs.append(_g("peh.init", w_bn, union([b_init, dots.triple_below(162, -100)])))
    glyphs.append(_g("peh.init.calt", w_bnw, union([b_init_w, dots.triple_below(204, -100)])))
    glyphs.append(_g("peh.medi", w_bm, union([b_medi, dots.triple_below(116, -100)])))
    glyphs.append(_g("peh.fina", w_bf, union([b_fina, dots.triple_below(236, -102)])))

    # TEH (2-dot bar above + calt wide alternate for clusters like تئو / تی / تن)
    glyphs.append(_g("teh", w_bi, union([b_isol, dots.double(268, 412)]), 0x062A))
    glyphs.append(_g("teh.init", w_bn, union([b_init, dots.double(164, 434, width_scale=0.86)])))
    glyphs.append(_g("teh.init.calt", w_bnw, union([b_init_w, dots.double(206, 438, width_scale=0.86)])))
    glyphs.append(_g("teh.medi", w_bm, union([b_medi, dots.double(116, 428, width_scale=0.84)])))
    glyphs.append(_g("teh.fina", w_bf, union([b_fina, dots.double(252, 412)])))

    # THEH (3 dots above: bar + diamond)
    glyphs.append(_g("theh", w_bi, union([b_isol, dots.triple_above(268, 410)]), 0x062B))
    glyphs.append(_g("theh.init", w_bn, union([b_init, dots.triple_above(164, 432)])))
    glyphs.append(_g("theh.medi", w_bm, union([b_medi, dots.triple_above(116, 426)])))
    glyphs.append(_g("theh.fina", w_bf, union([b_fina, dots.triple_above(252, 410)])))

    return glyphs


# ---------------------------------------------------------------------------
# 3. JEEM (ج), TCHEH (چ), HAH (ح), KHAH (خ) - dual-joining
# ---------------------------------------------------------------------------

def build_hah_family(dots: DotStyle) -> List[GlyphDef]:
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
        # JEEM (1 dot nestled cleanly inside open C-belly in isol/fina, below in init/medi)
        _g("jeem", w_hi, union([h_isol, dot_single(332, 104, scale_factor=0.90)]), 0x062C),
        _g("jeem.init", w_hn, union([h_init, dot_single(212, -110)])),
        _g("jeem.medi", w_hm, union([h_medi, dot_single(206, -110)])),
        _g("jeem.fina", w_hf, union([h_fina, dot_single(332, 104, scale_factor=0.90)])),
        # TCHEH (3 dots cleanly positioned inside/below)
        _g("tcheh", w_hi, union([h_isol, dots.double(332, 156, width_scale=0.72), dot_single(332, 39, scale_factor=0.72)]), 0x0686),
        _g("tcheh.init", w_hn, union([h_init, dots.triple_below(212, -104)])),
        _g("tcheh.medi", w_hm, union([h_medi, dots.triple_below(206, -104)])),
        _g("tcheh.fina", w_hf, union([h_fina, dots.double(332, 156, width_scale=0.72), dot_single(332, 39, scale_factor=0.72)])),
        # KHAH (1 dot cleanly lifted above hood crest — zero Outline collision!)
        _g("khah", w_hi, union([h_isol, dot_single(244, 578)]), 0x062E),
        _g("khah.init", w_hn, union([h_init, dot_single(258, 576)])),
        _g("khah.medi", w_hm, union([h_medi, dot_single(248, 572)])),
        _g("khah.fina", w_hf, union([h_fina, dot_single(284, 566)])),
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

    adv_f = 456
    bridge = join_bridge(240, adv_f + JOIN_RIGHT_OVERLAP)
    spine_f = [(128, 360), (282, 294), (284, 112), (90, 92)]
    dal_f = tapered_stroke(spine_f, widths=[188, 214, 218, 186], cap_roundness=0.58, samples_per_seg=24)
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

def build_reh_family(dots: DotStyle) -> List[GlyphDef]:
    r_isol, w_ri = reh_isol_body()
    r_fina, w_rf = reh_fina_body()

    return [
        _g("reh", w_ri, r_isol, 0x0631),
        _g("reh.fina", w_rf, r_fina),
        _g("zeh", w_ri, union([r_isol, dot_single(236, 472)]), 0x0632),
        _g("zeh.fina", w_rf, union([r_fina, dot_single(244, 340)])),
        _g("jeh", w_ri, union([r_isol, dots.triple_above(236, 466)]), 0x0698),
        _g("jeh.fina", w_rf, union([r_fina, dots.triple_above(242, 344)])),
    ]


# ---------------------------------------------------------------------------
# 6. SEEN (س) & SHEEN (ش) - dual-joining
# ---------------------------------------------------------------------------

def _seen_three_teeth(connect_right: bool, connect_left: bool) -> Tuple[pathops.Path, int]:
    adv = 516 if connect_right else 486
    x_l = -JOIN_OVERLAP if connect_left else 22
    x_r = (adv + JOIN_RIGHT_OVERLAP) if connect_right else (adv - 16)
    bridge = join_bridge(x_l, x_r)

    # Graceful stepping comic waves (tallest on right, gently easing left) — smooth rounded valleys!
    t1 = ellipse_path(398, 206, 78, 140, angle_deg=0.0, squircle=0.58)
    t2 = ellipse_path(256, 198, 76, 130, angle_deg=0.0, squircle=0.58)
    t3 = ellipse_path(116, 192, 74, 122, angle_deg=0.0, squircle=0.58)
    body = union([bridge, t1, t2, t3])
    # Soft curved valleys giving crisp, unmistakable 3-tooth rhythm without harsh knife slits!
    valleys = [
        ellipse_path(327, 292, 24, 72, angle_deg=0.0, squircle=0.56),
        ellipse_path(186, 286, 24, 70, angle_deg=0.0, squircle=0.56),
    ]
    return diff(body, valleys), adv


def _seen_full(connect_right: bool) -> Tuple[pathops.Path, int]:
    bowl, _ = deep_bowl_isol_body()
    adv = 740 if connect_right else 725
    bridge = join_bridge(345, (adv + JOIN_RIGHT_OVERLAP) if connect_right else 705)
    t1 = ellipse_path(636, 206, 78, 140, angle_deg=0.0, squircle=0.58)
    t2 = ellipse_path(490, 198, 76, 130, angle_deg=0.0, squircle=0.58)
    body = union([bowl, bridge, t1, t2])
    valleys = [
        ellipse_path(563, 292, 24, 72, angle_deg=0.0, squircle=0.56),
        ellipse_path(418, 286, 24, 70, angle_deg=0.0, squircle=0.56),
    ]
    return diff(body, valleys), adv


def build_seen_family(dots: DotStyle) -> List[GlyphDef]:
    s_isol, w_so = _seen_full(False)
    s_init, w_si = _seen_three_teeth(False, True)
    s_medi, w_sm = _seen_three_teeth(True, True)
    s_fina, w_sf = _seen_full(True)

    return [
        _g("seen", w_so, s_isol, 0x0633),
        _g("seen.init", w_si, s_init),
        _g("seen.medi", w_sm, s_medi),
        _g("seen.fina", w_sf, s_fina),
        _g("sheen", w_so, union([s_isol, dots.triple_above(468, 456)]), 0x0634),
        _g("sheen.init", w_si, union([s_init, dots.triple_above(246, 456)])),
        _g("sheen.medi", w_sm, union([s_medi, dots.triple_above(246, 456)])),
        _g("sheen.fina", w_sf, union([s_fina, dots.triple_above(468, 456)])),
    ]


# ---------------------------------------------------------------------------
# 7. SAD (ص) & DAD (ض) - dual-joining (sleek Persian almond eye + crisp tooth!)
# ---------------------------------------------------------------------------

def _sad_head_unit(connect_right: bool, connect_left: bool) -> Tuple[pathops.Path, int]:
    adv = 540 if connect_right else 520
    x_l = -JOIN_OVERLAP if connect_left else 22
    x_r = (adv + JOIN_RIGHT_OVERLAP) if connect_right else (adv - 16)
    bridge = join_bridge(x_l, x_r, belly_dip=-10.0)

    loop_cx = 320 if connect_right else 310
    outer, slit = almond_loop(loop_cx, 170, rx=192, ry=138)
    tooth = ellipse_path(96, 206, 70, 134, angle_deg=0.0, squircle=0.60)
    body = diff(union([bridge, outer, tooth]), [slit])
    return body, adv


def _sad_full(connect_right: bool) -> Tuple[pathops.Path, int]:
    bowl, _ = deep_bowl_isol_body()
    adv = 790 if connect_right else 770
    bridge = join_bridge(330, (adv + JOIN_RIGHT_OVERLAP) if connect_right else 750, belly_dip=-10.0)
    loop_cx = 568 if connect_right else 558
    outer, slit = almond_loop(loop_cx, 174, rx=194, ry=140)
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
# 9. AIN (ع) & GHAIN (غ) - cleanly sculpted Persian double-C & crown!
# ---------------------------------------------------------------------------

def build_ain_family() -> List[GlyphDef]:
    # Isolated: clean open upper C-cap over sweeping deep C-belly (zero hacked blobs!)
    adv_i = 475
    cap_ai = tapered_stroke(
        [(354, 434), (192, 436), (168, 316), (344, 266)],
        widths=[146, 158, 166, 172],
        cap_roundness=0.56,
        samples_per_seg=18,
    )
    belly_ai = tapered_stroke(
        [(324, 268), (132, 144), (130, -34), (274, -78), (402, -28)],
        widths=[172, 194, 210, 218, 184],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    body_ai = union([cap_ai, belly_ai])

    # Initial (عـ): plush, unmistakable open Persian C-head flowing smoothly into unbroken baseline!
    adv_n = 408
    bridge_n = join_bridge(-JOIN_OVERLAP, 285)
    head_n = tapered_stroke(
        [(356, 408), (188, 422), (146, 266), (298, 114)],
        widths=[152, 168, 178, 188],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    body_an = union([bridge_n, head_n])

    # Medial (ـعـ): iconic Persian flat-top heart/triangle crown with clean internal slit!
    adv_m = 345
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_m + JOIN_RIGHT_OVERLAP, belly_dip=-10.0)
    crown_m = rounded_poly(
        [(85, 80), (262, 80), (312, 378), (34, 378)],
        radii=[55, 55, 76, 76],
        tension=0.64,
    )
    slit_m = slit_cut([(126, 282), (174, 240), (220, 282)], widths=[58.0, 68.0, 58.0])
    body_am = diff(union([bridge_m, crown_m]), [slit_m])

    # Final (ـع): crown connected from right sweeping smoothly into clean open C-belly!
    adv_f = 485
    bridge_f = join_bridge(280, adv_f + JOIN_RIGHT_OVERLAP, belly_dip=-6.0)
    crown_f = rounded_poly(
        [(188, 145), (344, 145), (382, 386), (132, 386)],
        radii=[55, 55, 74, 74],
        tension=0.64,
    )
    belly_f = tapered_stroke(
        [(280, 215), (128, 126), (130, -34), (274, -78), (402, -28)],
        widths=[186, 198, 212, 218, 184],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    slit_fc = slit_cut([(212, 294), (258, 254), (300, 294)], widths=[58.0, 68.0, 58.0])
    body_af = diff(union([bridge_f, crown_f, belly_f]), [slit_fc])

    return [
        _g("ain", adv_i, body_ai, 0x0639),
        _g("ain.init", adv_n, body_an),
        _g("ain.medi", adv_m, body_am),
        _g("ain.fina", adv_f, body_af),
        _g("ghain", adv_i, union([body_ai, dot_single(242, 614)]), 0x063A),
        _g("ghain.init", adv_n, union([body_an, dot_single(235, 588)])),
        _g("ghain.medi", adv_m, union([body_am, dot_single(174, 514)])),
        _g("ghain.fina", adv_f, union([body_af, dot_single(256, 522)])),
    ]


# ---------------------------------------------------------------------------
# 10. FEH (ف) & QAF (ق) - dual-joining (Feh=wide boat + 1 dot, Qaf=deep bowl + 2-dot bar!)
# ---------------------------------------------------------------------------

def build_feh_qaf(dots: DotStyle) -> List[GlyphDef]:
    # --- Shared init & medi slit-head bodies (generous join clearance so outlines NEVER stab neighbors!) ---
    adv_init = 355
    bridge_i = join_bridge(-JOIN_OVERLAP, 230)
    neck_i = rounded_poly([(80, 0), (332, 0), (338, 240), (92, 220)], radii=[48, 86, 50, 40], tension=0.62)
    head_i, slit_i = slit_head_blob(206, 272, rx=148, ry=146, slit_dx=2, slit_dy=6)
    base_init = diff(union([bridge_i, neck_i, head_i]), [slit_i])

    adv_medi = 376
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP)
    head_m, slit_m = slit_head_blob(188, 232, rx=146, ry=148, slit_dx=0, slit_dy=10)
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

    # --- QAF isol & fina (deep cozy bowl + crisp lifted 2-dot pill bar!) ---
    adv_qo = 480
    bowl_qo = tapered_stroke(
        [(368, 280), (356, 70), (228, -24), (98, 72), (92, 306)],
        widths=[190, 206, 222, 202, 176],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    head_qo, slit_qo = slit_head_blob(338, 296, rx=150, ry=146, slit_dx=2, slit_dy=6)
    qaf_isol = union([diff(union([bowl_qo, head_qo]), [slit_qo]), dots.double(336, 548, width_scale=0.94)])

    adv_qf = 542
    bridge_qf = join_bridge(340, adv_qf + JOIN_RIGHT_OVERLAP)
    bowl_qf = tapered_stroke(
        [(384, 130), (356, 52), (228, -24), (98, 72), (92, 306)],
        widths=[192, 206, 222, 202, 176],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    head_qf, slit_qf = slit_head_blob(344, 272, rx=148, ry=146, slit_dx=2, slit_dy=8)
    qaf_fina = union([diff(union([bridge_qf, bowl_qf, head_qf]), [slit_qf]), dots.double(342, 528, width_scale=0.94)])

    return [
        _g("feh", adv_fo, feh_isol, 0x0641),
        _g("feh.init", adv_init, union([base_init, dot_single(206, 516)])),
        _g("feh.medi", adv_medi, union([base_medi, dot_single(188, 484)])),
        _g("feh.fina", adv_ff, feh_fina),
        _g("qaf", adv_qo, qaf_isol, 0x0642),
        _g("qaf.init", adv_init, union([base_init, dots.double(206, 508, width_scale=0.95)])),
        _g("qaf.medi", adv_medi, union([base_medi, dots.double(188, 478, width_scale=0.92)])),
        _g("qaf.fina", adv_qf, qaf_fina),
    ]


# ---------------------------------------------------------------------------
# 11. KAF (ک) & GAF (گ) - dual-joining (bold iconic Persian serkesh & twin bars!)
# ---------------------------------------------------------------------------

def build_kaf_gaf() -> List[GlyphDef]:
    # --- Isolated & Final KAF (ک / ـک) ---
    # Classic plump Persian boat + clean upright stem + PROUD long 34-deg diagonal serkesh!
    adv_isol = 625
    boat_ki = tapered_stroke(
        [(460, 426), (456, 112), (278, 84), (100, 108), (88, 272)],
        widths=[174, 206, 218, 200, 170],
        cap_roundness=0.58,
        samples_per_seg=24,
    )
    serkesh_ki = tapered_stroke(
        [(382, 434), (612, 596)],
        widths=[132, 138],
        cap_roundness=0.58,
        samples_per_seg=16,
    )
    kaf_isol = union([boat_ki, serkesh_ki])

    # GAF isolated/final: crisp twin parallel serkesh bars with generous open channel!
    boat_gi = tapered_stroke(
        [(460, 396), (456, 112), (278, 84), (100, 108), (88, 272)],
        widths=[174, 206, 218, 200, 170],
        cap_roundness=0.58,
        samples_per_seg=24,
    )
    serkesh_gi_bot = tapered_stroke(
        [(382, 402), (608, 562)],
        widths=[122, 126],
        cap_roundness=0.58,
        samples_per_seg=16,
    )
    serkesh_gi_top = tapered_stroke(
        [(356, 574), (582, 734)],
        widths=[96, 100],
        cap_roundness=0.58,
        samples_per_seg=16,
    )
    gaf_isol = union([boat_gi, serkesh_gi_bot, serkesh_gi_top])

    # Final KAF & GAF: snug right-side baseline connection (zero extra flat gap!)
    adv_fina = 595
    bridge_f = join_bridge(390, adv_fina + JOIN_RIGHT_OVERLAP)
    kaf_fina = union([bridge_f, boat_ki, serkesh_ki])
    gaf_fina = union([bridge_f, boat_gi, serkesh_gi_bot, serkesh_gi_top])

    # --- Initial & Medial KAF (کـ / ـکـ) ---
    adv_init = 435
    bridge_i = join_bridge(-JOIN_OVERLAP, 308)
    torso_i = tapered_stroke(
        [(238, 102), (262, 224), (156, 356)],
        widths=[186, 178, 166],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    roof_ki = tapered_stroke(
        [(136, 354), (392, 542)],
        widths=[148, 142],
        cap_roundness=0.58,
        samples_per_seg=18,
    )
    kaf_init = union([bridge_i, torso_i, roof_ki])

    # GAF initial: crystal-clear twin parallel roof bars with wide breathing channel!
    torso_gi = tapered_stroke(
        [(238, 102), (260, 212), (156, 326)],
        widths=[186, 176, 160],
        cap_roundness=0.58,
        samples_per_seg=20,
    )
    roof_gi_bot = tapered_stroke(
        [(136, 322), (384, 504)],
        widths=[124, 124],
        cap_roundness=0.58,
        samples_per_seg=18,
    )
    roof_gi_top = tapered_stroke(
        [(136, 502), (384, 684)],
        widths=[96, 98],
        cap_roundness=0.58,
        samples_per_seg=18,
    )
    gaf_init = union([bridge_i, torso_gi, roof_gi_bot, roof_gi_top])

    # Medial KAF & GAF (ـکـ / ـگـ): seamless bilateral baseline ribbon + same proud roof!
    adv_medi = 430
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP)
    kaf_medi = union([bridge_m, torso_i, roof_ki])
    gaf_medi = union([bridge_m, torso_gi, roof_gi_bot, roof_gi_top])

    return [
        _g("kaf", adv_isol, kaf_isol, 0x06A9),
        _g("kaf.init", adv_init, kaf_init),
        _g("kaf.medi", adv_medi, kaf_medi),
        _g("kaf.fina", adv_fina, kaf_fina),
        _g("gaf", adv_isol, gaf_isol, 0x06AF),
        _g("gaf.init", adv_init, gaf_init),
        _g("gaf.medi", adv_medi, gaf_medi),
        _g("gaf.fina", adv_fina, gaf_fina),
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

    # Initial Lam (لـ): clean poised upright stem on razor-smooth baseline
    adv_li = 278
    bridge_li = join_bridge(-JOIN_OVERLAP, 168)
    stem_li = rounded_poly(
        [(52, 0), (264, 0), (268, ALEF_TOP), (48, ALEF_TOP)],
        radii=[48, 62, 62, 62],
        tension=0.62,
    )
    lam_init = union([bridge_li, stem_li])

    # Medial Lam (ـلـ): clean upright stem riding seamlessly on baseline
    adv_lm = 276
    bridge_lm = join_bridge(-JOIN_OVERLAP, adv_lm + JOIN_RIGHT_OVERLAP)
    stem_lm = rounded_poly(
        [(38, 0), (244, 0), (248, ALEF_TOP), (34, ALEF_TOP)],
        radii=[42, 42, 62, 62],
        tension=0.62,
    )
    lam_medi = union([bridge_lm, stem_lm])

    # Final Lam (ـل): connects from right, rises tall, sweeps into deep bowl!
    adv_lf = 502
    bridge_lf = join_bridge(340, adv_lf + JOIN_RIGHT_OVERLAP)
    lam_fina = union([bridge_lf, bowl_lo])

    # --- MANDATORY LAM-ALEF LIGATURE (لا isol & ـلا fina!) ---
    # Classic plump Persian comic crossed/cradled لا with silky curves!
    adv_la = 490
    la_left = tapered_stroke(
        [(108, 612), (202, 316), (364, 98), (96, 92)],
        widths=[180, 194, 204, 186],
        cap_roundness=0.58,
        samples_per_seg=24,
    )
    la_right = tapered_stroke(
        [(384, 620), (294, 316), (144, 102)],
        widths=[182, 194, 202],
        cap_roundness=0.58,
        samples_per_seg=24,
    )
    la_isol = union([la_left, la_right])
    # Clean centered teardrop counter inside the bottom cradle + smooth open V-valley at top
    la_slit = ellipse_path(236, 152, 45, 54, angle_deg=0.0, squircle=0.58)
    la_v = ellipse_path(246, 590, 49, 132, angle_deg=0.0, squircle=0.58)
    la_isol = diff(la_isol, [la_slit, la_v])

    adv_laf = 542
    bridge_laf = join_bridge(310, adv_laf + JOIN_RIGHT_OVERLAP)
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
        _g("lam_alefHamzaAbove", adv_la, union([la_isol, mark_hamza(116, 852, 0.8)]), 0xFEF7),
        _g("lam_alefHamzaAbove.fina", adv_laf, union([la_fina, mark_hamza(116, 852, 0.8)]), 0xFEF8),
        _g("lam_alefHamzaBelow", adv_la, union([la_isol, mark_hamza(236, -146, 0.8)]), 0xFEF9),
        _g("lam_alefHamzaBelow.fina", adv_laf, union([la_fina, mark_hamza(236, -146, 0.8)]), 0xFEFA),
        _g("lam_alefMadda", adv_la, la_madda_isol, 0xFEF5),
        _g("lam_alefMadda.fina", adv_laf, la_madda_fina, 0xFEF6),
    ]


# ---------------------------------------------------------------------------
# 13. MEEM (م) - dual-joining (clean self-contained centered counters!)
# ---------------------------------------------------------------------------

def build_meem() -> List[GlyphDef]:
    adv_isol = 405
    tail_m = tapered_stroke(
        [(296, 214), (264, 306), (166, 294), (108, 150), (88, -108)],
        widths=[190, 210, 218, 208, 188],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    dome_m = ellipse_path(232, 220, 166, 150, angle_deg=-6.0, squircle=0.60)
    eye_o = ellipse_path(232, 214, 56, 45, angle_deg=0, squircle=0.58)
    body_o = diff(union([tail_m, dome_m]), [eye_o])

    adv_init = 345
    bridge_i = join_bridge(-JOIN_OVERLAP, 210)
    dome_i = ellipse_path(196, 174, 152, 160, angle_deg=-8.0, squircle=0.60)
    eye_i = ellipse_path(202, 176, 54, 46, angle_deg=0, squircle=0.58)
    body_i = diff(union([bridge_i, dome_i]), [eye_i])

    adv_medi = 360
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP)
    lobe_m = ellipse_path(180, 114, 136, 146, angle_deg=-4.0, squircle=0.60)
    eye_m = ellipse_path(180, 108, 50, 44, angle_deg=0, squircle=0.58)
    body_m = diff(union([bridge_m, lobe_m]), [eye_m])

    adv_fina = 445
    bridge_f = join_bridge(220, adv_fina + JOIN_RIGHT_OVERLAP)
    tail_f = tapered_stroke(
        [(320, 116), (226, 204), (114, 164), (92, -112)],
        widths=[192, 212, 208, 188],
        cap_roundness=0.58,
        samples_per_seg=22,
    )
    lobe_f = ellipse_path(248, 174, 156, 146, angle_deg=-6.0, squircle=0.60)
    eye_f = ellipse_path(238, 172, 54, 44, angle_deg=0, squircle=0.58)
    body_f = diff(union([bridge_f, tail_f, lobe_f]), [eye_f])

    return [
        _g("meem", adv_isol, body_o, 0x0645),
        _g("meem.init", adv_init, body_i),
        _g("meem.medi", adv_medi, body_m),
        _g("meem.fina", adv_fina, body_f),
    ]


# ---------------------------------------------------------------------------
# 14. NOON (ن) - dual-joining (dot nestled cleanly inside wider open cradle!)
# ---------------------------------------------------------------------------

def build_noon() -> List[GlyphDef]:
    n_isol, w_ni = deep_bowl_isol_body()
    n_init, w_nn = tooth_init_body()
    n_init_w, w_nnw = tooth_init_body(extra_width=30)
    n_medi, w_nm = tooth_medi_body()
    n_fina, w_nf = deep_bowl_fina_body()

    return [
        _g("noon", w_ni, union([n_isol, dot_single(236, 286, scale_factor=0.92)]), 0x0646),
        _g("noon.init", w_nn, union([n_init, dot_single(168, 446)])),
        _g("noon.init.calt", w_nnw, union([n_init_w, dot_single(206, 448)])),
        _g("noon.medi", w_nm, union([n_medi, dot_single(116, 438)])),
        _g("noon.fina", w_nf, union([n_fina, dot_single(236, 286, scale_factor=0.92)])),
    ]


# ---------------------------------------------------------------------------
# 15. VAV (و) + VAV HAMZA (ؤ) - right-joining
# ---------------------------------------------------------------------------

def build_vav_family() -> List[GlyphDef]:
    adv_i = 355
    tail_i = tapered_stroke([(256, 272), (248, 100), (174, -16), (72, -72)], widths=[188, 216, 210, 160], cap_roundness=0.58, samples_per_seg=20)
    head_i, slit_i = slit_head_blob(206, 284, rx=154, ry=150, slit_dx=0, slit_dy=6)
    body_i = diff(union([tail_i, head_i]), [slit_i])

    adv_f = 426
    bridge_f = join_bridge(225, adv_f + JOIN_RIGHT_OVERLAP)
    tail_f = tapered_stroke([(274, 210), (254, 82), (176, -20), (72, -74)], widths=[194, 216, 210, 160], cap_roundness=0.58, samples_per_seg=22)
    head_f, slit_f = slit_head_blob(220, 268, rx=150, ry=148, slit_dx=2, slit_dy=8)
    body_f = diff(union([bridge_f, tail_f, head_f]), [slit_f])

    return [
        _g("vav", adv_i, body_i, 0x0648),
        _g("vav.fina", adv_f, body_f),
        _g("vavHamza", adv_i, union([body_i, mark_hamza(206, 574, 0.84)]), 0x0624),
        _g("vavHamza.fina", adv_f, union([body_f, mark_hamza(220, 566, 0.84)])),
    ]


# ---------------------------------------------------------------------------
# 16. HEH (ه) + TEH MARBUTA (ة) - dual-joining (refined smooth teardrop & butterfly!)
# ---------------------------------------------------------------------------

def build_heh_family(dots: DotStyle) -> List[GlyphDef]:
    # Isolated ه: plump balanced Persian oval with crisp centered teardrop counter
    adv_isol = 355
    body_o = diff(
        ellipse_path(178, 202, 160, 184, angle_deg=-5.0, squircle=0.60),
        [ellipse_path(178, 202, 56, 72, angle_deg=0, squircle=0.58)],
    )

    # Initial هـ: smooth plump Persian teardrop dome flowing onto baseline (safe left clearance!)
    adv_init = 408
    bridge_i = join_bridge(-JOIN_OVERLAP, 260)
    dome_i = ellipse_path(224, 214, 170, 200, angle_deg=-10.0, squircle=0.60)
    cushion_i = rounded_poly([(72, 0), (382, 0), (382, 206), (72, 176)], radii=[24, 92, 58, 18], tension=0.62)
    eye_i = ellipse_path(236, 224, 54, 66, angle_deg=0, squircle=0.58)
    body_i = diff(union([bridge_i, cushion_i, dome_i]), [eye_i])

    # Medial ـهـ: smooth symmetrical butterfly / figure-8 with crisp centered counters & safe join margins!
    adv_medi = 368
    bridge_m = join_bridge(-JOIN_OVERLAP, adv_medi + JOIN_RIGHT_OVERLAP)
    upper_puff = ellipse_path(186, 248, 130, 130, angle_deg=-4.0, squircle=0.60)
    lower_drop = ellipse_path(180, 28, 130, 122, angle_deg=4.0, squircle=0.60)
    body_m = diff(
        union([bridge_m, upper_puff, lower_drop]),
        [
            ellipse_path(186, 256, 46, 48, angle_deg=0, squircle=0.58),
            ellipse_path(180, 18, 46, 46, angle_deg=0, squircle=0.58),
        ],
    )

    # Final ـه: iconic Persian perched leaf/flag head rising cleanly above right baseline join!
    adv_fina = 355
    bridge_f = join_bridge(185, adv_fina + JOIN_RIGHT_OVERLAP)
    stem_f = tapered_stroke([(232, 94), (218, 260)], widths=[172, 166], cap_roundness=0.58, samples_per_seg=16)
    head_f = ellipse_path(156, 272, 148, 152, angle_deg=14.0, squircle=0.60)
    eye_f = ellipse_path(154, 274, 48, 56, angle_deg=0, squircle=0.58)
    body_f = diff(union([bridge_f, stem_f, head_f]), [eye_f])

    return [
        _g("heh", adv_isol, body_o, 0x0647),
        _g("heh.init", adv_init, body_i),
        _g("heh.medi", adv_medi, body_m),
        _g("heh.fina", adv_fina, body_f),
        _g("hehHamza", adv_isol, union([body_o, mark_hamza(178, 544, 0.82)]), 0x06C0),
        _g("hehHamza.fina", adv_fina, union([body_f, mark_hamza(182, 583, 0.82)])),
        _g("tehMarbuta", adv_isol, union([body_o, dots.double(178, 476, width_scale=0.92)]), 0x0629),
        _g("tehMarbuta.fina", adv_fina, union([body_f, dots.double(158, 514, width_scale=0.92)])),
    ]


# ---------------------------------------------------------------------------
# 17. FARSI YEH (ی) + YEH WITH HAMZA (ئ) - pure fluid Persian S-swan curves!
# ---------------------------------------------------------------------------

def build_yeh_family(dots: DotStyle) -> List[GlyphDef]:
    y_init, w_yn = tooth_init_body()
    y_init_w, w_ynw = tooth_init_body(extra_width=32)
    y_medi, w_ym = tooth_medi_body()

    # Pure fluid Persian S-curve ی — zero hacked slit notch!
    adv_isol = 505
    body_yi = tapered_stroke(
        [(402, 356), (274, 304), (394, 118), (264, -44), (102, 54), (108, 264)],
        widths=[162, 174, 198, 218, 198, 168],
        cap_roundness=0.58,
        samples_per_seg=26,
    )

    # Final ـی: graceful inward duck-neck sweep before opening into wide Persian bowl!
    adv_fina = 525
    bridge_yf = join_bridge(345, adv_fina + JOIN_RIGHT_OVERLAP)
    bowl_yf = tapered_stroke(
        [(430, 102), (336, 134), (402, 18), (254, -48), (102, 52), (108, 264)],
        widths=[184, 178, 202, 218, 198, 168],
        cap_roundness=0.58,
        samples_per_seg=26,
    )
    body_yf = union([bridge_yf, bowl_yf])

    return [
        _g("farsiYeh", adv_isol, body_yi, 0x06CC),
        _g("farsiYeh.init", w_yn, union([y_init, dots.double(162, -104, width_scale=0.82)])),
        _g("farsiYeh.init.calt", w_ynw, union([y_init_w, dots.double(204, -104, width_scale=0.80)])),
        _g("farsiYeh.medi", w_ym, union([y_medi, dots.double(116, -104, width_scale=0.80)])),
        _g("farsiYeh.fina", adv_fina, body_yf),
        # YEH WITH HAMZA (ئ — compact crisp Hamza preventing collisions in تئو / نامه‌ای!)
        _g("yehHamza", adv_isol, union([body_yi, mark_hamza(244, 434, 0.78)]), 0x0626),
        _g("yehHamza.init", w_yn, union([y_init, mark_hamza(166, 484, 0.76)])),
        _g("yehHamza.medi", w_ym, union([y_medi, mark_hamza(116, 480, 0.74)])),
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
    five_slit = slit_cut([(240, 392), (240, 212)], widths=[80.0, 84.0])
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

    q_curve = tapered_stroke([(262, 578), (140, 610), (120, 468), (226, 370), (194, 288)], widths=[134, 148, 142, 138, 128], cap_roundness=0.56, samples_per_seg=18)
    glyphs.append(_g("arabicQuestion", 395, union([q_curve, dot_single(194, 72, 1.04)]), 0x061F))

    pct_slash = tapered_stroke([(115, 74), (395, 586)], widths=[116, 116], cap_roundness=0.56, samples_per_seg=14)
    pct_dots = union([dot_single(130, 490, 1.15), dot_single(380, 170, 1.15)])
    glyphs.append(_g("arabicPercent", 510, union([pct_slash, pct_dots]), 0x066A))

    decimal = tapered_stroke([(85, 42), (178, 151)], widths=[90, 90], cap_roundness=0.6)
    glyphs.append(_g("arabicDecimal", 264, decimal, 0x066B))
    glyphs.append(_g("hamzaAbove", 0, mark_hamza(0, 102, 0.82), 0x0654, True, "top"))
    glyphs.append(_g("hamzaBelow", 0, mark_hamza(0, -102, 0.82), 0x0655, True, "bottom"))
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
    # Optical non-colliding RTL kerning: snug word clusters WITHOUT outlines cutting into neighbor fills!
    for r in right_rehs:
        for f in low_followers:
            pairs.append((r, f, -22))
        for f in tall_followers:
            pairs.append((r, f, -10))

    for d in right_dals:
        for f in low_followers:
            pairs.append((d, f, -14))

    for a in right_alefs:
        for f in ["reh", "zeh", "jeh", "dal", "thal", "vav", "meem", "meem.init", "heh", "heh.init", "noon", "noon.init", "yehHamza", "yehHamza.init"]:
            pairs.append((a, f, -8))

    return pairs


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
