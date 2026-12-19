# Pofak (پُفَک) — Open-Source Bilingual Farsi & Latin Comic Display Font

Pofak is an open-source, chunky cartoon-pop display typeface built from scratch in Python (`skia-pathops`, `ufoLib2`, `ufo2ft`) under the **SIL Open Font License 1.1**.

It ships as a **4-font family** covering **247 glyphs**: full 32-letter Farsi, English (`A–Z`, `a–z`), Persian & Western digits (`۰–۹`, `0–9`), `لا` ligatures, stretchable Kashida (`ـ`), Persian diacritics (`َ ِ ُ ّ ْ ً ٍ ٌ ٰ`), and contextual dot-clearance alternates (`calt`).

![Farsi Specimen](proofs/farsi_full_proof.png)
![English & Numbers Specimen](proofs/bilingual_proof.png)

## Family & Layers

| Font | Role | Formats |
| --- | --- | --- |
| `Pofak-Regular` | Ultra-heavy Black display headline fill with sculpted internal slit counters | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Bold` | Slimmer, wider-counter companion cut tuned for captions and multi-line text | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Outline` | Uniform dilated comic ink backplate (stack behind `Pofak-Regular`) | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Shadow` | Offset 3D extruded drop shadow (stack behind `Pofak-Outline`) | `.otf`, `.ttf`, `.woff2`, `.ufo` |

All three display layers (`Pofak-Regular`, `Pofak-Outline`, `Pofak-Shadow`) share identical glyph widths, vertical metrics, and OpenType tables so stacking them aligns cleanly in Figma, Illustrator, Photoshop, and CSS.

## OpenType Features

- `isol`, `init`, `medi`, `fina` — complete Persian contextual joining across all 32 letters + `آ، أ، إ، ئ، ؤ، ة`
- `rlig` — mandatory Lam-Alef ligatures (`لا`, `ـلا`, `لآ`, `ـلآ`)
- `calt` — automatic dot-clearance alternates for crowded tooth clusters (`تئو`, `تایپ`, `ببین`, `شیرینی`, `پشتیبانی`)
- `mark`, `mkmk` — automatic top/bottom diacritic attachment and Shadda stacking (`پُفَک`, `مَحَبَّت`)
- `kern` — separate RTL Persian and LTR Latin kerning lookups
- Stretchable Kashida (`ـ` U+0640) for poster lettering (`ســلام`, `تــهران`)

## Web Usage (Stacked Comic Effect)

```css
@font-face { font-family: 'Pofak'; src: url('dist/fonts/Pofak-Regular.woff2') format('woff2'); }
@font-face { font-family: 'Pofak Outline'; src: url('dist/fonts/Pofak-Outline.woff2') format('woff2'); }
@font-face { font-family: 'Pofak Shadow'; src: url('dist/fonts/Pofak-Shadow.woff2') format('woff2'); }

.pofak-stack {
  display: inline-grid;
  font-feature-settings: "kern" 1, "calt" 1;
}
.pofak-stack > span { grid-area: 1 / 1; }
.pofak-stack .shadow  { font-family: 'Pofak Shadow', sans-serif; color: #111118; }
.pofak-stack .outline { font-family: 'Pofak Outline', sans-serif; color: #111118; }
.pofak-stack .fill    { font-family: 'Pofak', sans-serif; color: #38F2B0; }
```

> Do **not** put `"isol" 1, "init" 1, "medi" 1, "fina" 1` in CSS `font-feature-settings`; browsers manage Arabic/Persian positional shaping automatically.

## Build From Source

Requires Python 3.12+ and [`uv`](https://docs.astral.sh/uv/) (plus ImageMagick `magick` if rendering PNG proofs).

```bash
uv venv .venv
uv pip install --python .venv/bin/python -e .
make all
```

Or run individual targets:

```bash
make build    # Compile UFO, OTF, TTF, WOFF2, and per-glyph SVGs into dist/
make proof    # Render HarfBuzz PNG specimens into proofs/
make preview  # Generate self-contained interactive browser studio in preview/index.html
```

## Repository Layout

- `src/config.py` — family metrics, weight erosion, outline/shadow constants
- `src/geometry.py` — cubic Bézier constructors, slit cutters, dilation, erosion, and 3D shadow extrusion
- `src/components.py` — shared Persian letterform primitives (dots, bridges, teeth, bowls, hoods, loops)
- `src/glyphs_farsi.py` — 32 Farsi letters, `لا` ligatures, Kashida, diacritics, `calt` alternates, Persian digits
- `src/glyphs_latin.py` — English `A–Z`, `a–z`, `0–9`, and punctuation
- `src/opentype.py` — Adobe FEA generator (`GSUB`, `GPOS`, `GDEF`)
- `dist/fonts/` — ready-to-install `.otf`, `.ttf`, `.woff2` binaries
- `dist/ufo/` — editable UFO3 masters for Glyphs, RoboFont, or FontForge
- `preview/index.html` — standalone interactive font tester (double-click to open locally)

## License

Licensed under the [SIL Open Font License 1.1](OFL.txt). Free for personal and commercial use, modification, and redistribution.
