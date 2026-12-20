"""Full Bilingual OpenType GSUB (isol/init/medi/fina/rlig/calt) & GPOS (mark/mkmk/kern) + GDEF."""

from __future__ import annotations

from typing import Dict, Iterable, List, Tuple


PERSIAN_LETTERS: Dict[str, Tuple[int, str]] = {
    "alef": (0x0627, "right"),
    "alefMadda": (0x0622, "right"),
    "alefHamzaAbove": (0x0623, "right"),
    "alefHamzaBelow": (0x0625, "right"),
    "beh": (0x0628, "dual"),
    "peh": (0x067E, "dual"),
    "teh": (0x062A, "dual"),
    "theh": (0x062B, "dual"),
    "jeem": (0x062C, "dual"),
    "tcheh": (0x0686, "dual"),
    "hah": (0x062D, "dual"),
    "khah": (0x062E, "dual"),
    "dal": (0x062F, "right"),
    "thal": (0x0630, "right"),
    "reh": (0x0631, "right"),
    "zeh": (0x0632, "right"),
    "jeh": (0x0698, "right"),
    "seen": (0x0633, "dual"),
    "sheen": (0x0634, "dual"),
    "sad": (0x0635, "dual"),
    "dad": (0x0636, "dual"),
    "tah": (0x0637, "dual"),
    "zah": (0x0638, "dual"),
    "ain": (0x0639, "dual"),
    "ghain": (0x063A, "dual"),
    "feh": (0x0641, "dual"),
    "qaf": (0x0642, "dual"),
    "kaf": (0x06A9, "dual"),
    "gaf": (0x06AF, "dual"),
    "lam": (0x0644, "dual"),
    "meem": (0x0645, "dual"),
    "noon": (0x0646, "dual"),
    "vav": (0x0648, "right"),
    "vavHamza": (0x0624, "right"),
    "heh": (0x0647, "dual"),
    "hehHamza": (0x06C0, "right"),
    "tehMarbuta": (0x0629, "right"),
    "farsiYeh": (0x06CC, "dual"),
    "yehHamza": (0x0626, "dual"),
}

UNICODE_ALIASES: Dict[int, str] = {
    0x064A: "farsiYeh",
    0x0649: "farsiYeh",
    0x0643: "kaf",
    0x00A0: "space",
    0x06C1: "heh",
    0x06BE: "heh",
    0x0660: "zeroPersian",
    0x0661: "onePersian",
    0x0662: "twoPersian",
    0x0663: "threePersian",
    0x0664: "fourPersian",
    0x0665: "fivePersian",
    0x0666: "sixPersian",
    0x0667: "sevenPersian",
    0x0668: "eightPersian",
    0x0669: "ninePersian",
}


def build_features_fea(
    available_glyphs: Iterable[str],
    rtl_kern_pairs: List[Tuple[str, str, int]] | None = None,
    ltr_kern_pairs: List[Tuple[str, str, int]] | None = None,
    mark_glyphs: Dict[str, str] | None = None,
    base_anchors: Dict[str, Tuple[Tuple[int, int], Tuple[int, int]]] | None = None,
) -> str:
    """Generate Adobe FEA for Persian GSUB (isol/init/medi/fina/rlig/calt) & GPOS (mark/mkmk/kern)."""
    gset = set(available_glyphs)

    init_rules: List[str] = []
    medi_rules: List[str] = []
    fina_rules: List[str] = []
    isol_rules: List[str] = []

    for base, (_cp, join_type) in PERSIAN_LETTERS.items():
        if base not in gset:
            continue
        if f"{base}.isol" in gset:
            isol_rules.append(f"    sub {base} by {base}.isol;")
        if f"{base}.fina" in gset:
            fina_rules.append(f"    sub {base} by {base}.fina;")
        if join_type == "dual":
            if f"{base}.init" in gset:
                init_rules.append(f"    sub {base} by {base}.init;")
            if f"{base}.medi" in gset:
                medi_rules.append(f"    sub {base} by {base}.medi;")

    lines: List[str] = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "languagesystem arab dflt;",
        "languagesystem arab FAR ;",
        "",
    ]

    # Mark classes & GDEF
    top_marks = sorted([m for m, anchor in (mark_glyphs or {}).items() if anchor == "top" and m in gset])
    bot_marks = sorted([m for m, anchor in (mark_glyphs or {}).items() if anchor == "bottom" and m in gset])
    all_marks = top_marks + bot_marks

    if top_marks:
        for m in top_marks:
            lines.append(f"markClass {m} <anchor 0 0> @MARK_TOP;")
    if bot_marks:
        for m in bot_marks:
            lines.append(f"markClass {m} <anchor 0 0> @MARK_BOT;")
    if all_marks:
        lines.append("")

    if isol_rules:
        lines += ["feature isol {", *isol_rules, "} isol;", ""]
    if init_rules:
        lines += ["feature init {", *init_rules, "} init;", ""]
    if medi_rules:
        lines += ["feature medi {", *medi_rules, "} medi;", ""]
    if fina_rules:
        lines += ["feature fina {", *fina_rules, "} fina;", ""]

    # Mandatory Lam-Alef ligatures
    rlig_rules: List[str] = []
    for alef in ("alef", "alefMadda", "alefHamzaAbove", "alefHamzaBelow"):
        for form, suffix in (("init", ""), ("medi", ".fina")):
            first, second, result = f"lam.{form}", f"{alef}.fina", f"lam_{alef}{suffix}"
            if {first, second, result} <= gset:
                rlig_rules.append(f"    sub {first} {second} by {result};")

    if rlig_rules:
        lines += [
            "feature rlig {",
            "    lookupflag IgnoreMarks;",
            *rlig_rules,
            "} rlig;",
            "",
        ]

    # Smart Contextual Alternates (calt) — automatic dot-collision avoidance!
    upper_dot_followers = [
        g for g in [
            "teh.medi", "theh.medi", "noon.medi", "yehHamza.medi",
            "feh.medi", "qaf.medi", "khah.medi", "sheen.medi", "dad.medi",
            "teh.fina", "theh.fina", "noon.fina", "qaf.fina", "feh.fina",
        ]
        if g in gset
    ]
    lower_dot_followers = [
        g for g in [
            "beh.medi", "peh.medi", "farsiYeh.medi", "jeem.medi", "tcheh.medi",
            "beh.fina", "peh.fina",
        ]
        if g in gset
    ]

    calt_rules: List[str] = []
    if upper_dot_followers:
        u_cls = "[" + " ".join(upper_dot_followers) + "]"
        if "teh.init.calt" in gset:
            calt_rules.append(f"    sub teh.init' {u_cls} by teh.init.calt;")
        if "noon.init.calt" in gset:
            calt_rules.append(f"    sub noon.init' {u_cls} by noon.init.calt;")
    if lower_dot_followers:
        l_cls = "[" + " ".join(lower_dot_followers) + "]"
        if "farsiYeh.init.calt" in gset:
            calt_rules.append(f"    sub farsiYeh.init' {l_cls} by farsiYeh.init.calt;")
        if "beh.init.calt" in gset:
            calt_rules.append(f"    sub beh.init' {l_cls} by beh.init.calt;")
        if "peh.init.calt" in gset:
            calt_rules.append(f"    sub peh.init' {l_cls} by peh.init.calt;")

    if calt_rules:
        lines += [
            "feature calt {",
            "    lookupflag IgnoreMarks;",
            *calt_rules,
            "} calt;",
            "",
        ]

    # Apply dot choices after joining and contextual clearance substitutions.
    for tag in ("ss01", "tnum"):
        suffix = "." + tag
        alternates = sorted(n for n in gset if n.endswith(suffix))
        if alternates:
            lines.append(f"feature {tag} {{")
            for alt in alternates:
                lines.append(f"    sub {alt.removesuffix(suffix)} by {alt};")
            lines.append(f"}} {tag};")

    # OpenType GPOS mark positioning (Persian diacritics َ ِ ُ ّ ْ ً ٍ ٌ ٰ)
    if base_anchors and (top_marks or bot_marks):
        lines.append("feature mark {")
        if top_marks:
            lines.append("    lookup mark_top {")
            for bname, ((tx, ty), _bot) in sorted(base_anchors.items()):
                if bname in gset:
                    lines.append(f"        pos base {bname} <anchor {tx} {ty}> mark @MARK_TOP;")
            lines.append("    } mark_top;")
        if bot_marks:
            lines.append("    lookup mark_bot {")
            for bname, (_top, (bx, by)) in sorted(base_anchors.items()):
                if bname in gset:
                    lines.append(f"        pos base {bname} <anchor {bx} {by}> mark @MARK_BOT;")
            lines.append("    } mark_bot;")
        lines.append("} mark;")
        lines.append("")

        # Mark-to-mark stacking (e.g. Shadda + Fatha / Damma)
        if "shadda" in gset and top_marks:
            lines += [
                "feature mkmk {",
                "    lookup mkmk_top {",
                "        pos mark shadda <anchor 0 185> mark @MARK_TOP;",
                "    } mkmk_top;",
                "} mkmk;",
                "",
            ]

    # Bilingual GPOS kerning
    valid_rtl = [(a, b, v) for (a, b, v) in (rtl_kern_pairs or []) if a in gset and b in gset and v != 0]
    valid_ltr = [(a, b, v) for (a, b, v) in (ltr_kern_pairs or []) if a in gset and b in gset and v != 0]

    if valid_rtl or valid_ltr:
        lines.append("feature kern {")
        if valid_rtl:
            lines.append("    lookup kern_rtl {")
            lines.append("        lookupflag RightToLeft IgnoreMarks;")
            for a, b, val in valid_rtl:
                for left in (a, a + ".ss01"):
                    for right in (b, b + ".ss01"):
                        if left in gset and right in gset:
                            lines.append(f"        pos {left} {right} {val};")
            lines.append("    } kern_rtl;")
        if valid_ltr:
            lines.append("    lookup kern_ltr {")
            lines.append("        lookupflag IgnoreMarks;")
            for a, b, val in valid_ltr:
                lines.append(f"        pos {a} {b} {val};")
            lines.append("    } kern_ltr;")
        lines.append("} kern;")
        lines.append("")

    # Explicit GDEF table classifying base glyphs vs combining marks
    if all_marks:
        base_list = sorted([g for g in gset if g not in all_marks and g != ".notdef"])
        lines += [
            "table GDEF {",
            f"    GlyphClassDef [{' '.join(base_list)}], [], [{' '.join(all_marks)}], [];",
            "} GDEF;",
            "",
        ]

    return "\n".join(lines)
