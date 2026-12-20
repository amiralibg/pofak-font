<p align="center">
  <img src="assets/hero-banner.png" alt="Pofak — Open-Source Bilingual Farsi & Latin Comic Display Font" width="100%" />
</p>

# Pofak (پُفَک)

**Live Demo & Download Website:** [https://pofak.amiralibg.xyz](https://pofak.amiralibg.xyz)

**Pofak** is an open-source, chunky cartoon-pop bilingual typeface for **Farsi & English**, engineered from scratch in Python (`skia-pathops`, `ufoLib2`, `ufo2ft`) and released under the **SIL Open Font License 1.1**.

It ships as a **4-font family** with **248 glyphs**: full 32-letter Farsi, English (`A–Z`, `a–z`), Persian & Western digits (`۰–۹`, `0–9`), mandatory `لا` ligatures, stretchable Kashida (`ـ`), all 9 Persian diacritics (`َ ِ ُ ّ ْ ً ٍ ٌ ٰ`), and automatic contextual dot-clearance alternates (`calt`).

---

## Stacked 3D Comic Layers

<p align="center">
  <img src="assets/poster-layers.png" alt="How Pofak's 3 stackable font layers combine" width="100%" />
</p>

| Font | Role | Formats |
| --- | --- | --- |
| `Pofak-Regular` | Ultra-heavy display headline fill with sculpted internal slit counters | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Bold` | Slimmer, wider-counter companion weight tuned for captions and multi-line text | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Outline` | Uniform dilated comic ink backplate (stack behind `Pofak-Regular`) | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Shadow` | Offset 3D extruded drop shadow (stack behind `Pofak-Outline`) | `.otf`, `.ttf`, `.woff2`, `.ufo` |

All three display layers (`Pofak-Regular`, `Pofak-Outline`, `Pofak-Shadow`) share identical glyph advance widths, vertical metrics, and OpenType tables so stacking them aligns to the subpixel in Figma, Illustrator, Photoshop, and CSS.

---

## Posters & Specimens

<p align="center">
  <img src="assets/poster-farsi.png" alt="Pofak Farsi Typography Poster" width="48%" />
  <img src="assets/poster-bilingual.png" alt="Pofak Bilingual Specimen Poster" width="48%" />
</p>

---

## OpenType Features

- **`isol`, `init`, `medi`, `fina`** — full Persian contextual joining across all 32 letters + `آ، أ، إ، ئ، ؤ، ة`
- **`rlig`** — mandatory Lam-Alef ligatures (`لا`, `ـلا`, `لآ`, `ـلآ`)
- **`calt`** — automatic dot-clearance alternates for crowded Persian tooth pairs (`تئو`, `تایپ`, `ببین`, `شیرینی`, `پشتیبانی`)
- **`mark`, `mkmk`** — automatic top/bottom diacritic positioning and Shadda stacking (`پُفَک`, `مَحَبَّت`, `چراغِ`)
- **`kern`** — separate RTL Persian and LTR Latin kerning lookups
- **Kashida (`ـ` U+0640)** — seamless stretchable baseline bar for display lettering (`ســلام`, `تــهران`)

---

## Quick Web Usage (CSS Stacked Layers)

```css
@font-face { font-family: 'Pofak'; src: url('dist/fonts/Pofak-Regular.woff2') format('woff2'); }
@font-face { font-family: 'Pofak Outline'; src: url('dist/fonts/Pofak-Outline.woff2') format('woff2'); }
@font-face { font-family: 'Pofak Shadow'; src: url('dist/fonts/Pofak-Shadow.woff2') format('woff2'); }

.pofak-stack {
  display: inline-grid;
  font-feature-settings: "kern" 1, "calt" 1;
}
.pofak-stack > span { grid-area: 1 / 1; }
.pofak-stack .shadow  { font-family: 'Pofak Shadow', sans-serif; color: #141414; }
.pofak-stack .outline { font-family: 'Pofak Outline', sans-serif; color: #141414; }
.pofak-stack .fill    { font-family: 'Pofak', sans-serif; color: #E8312A; }
```

> Do **not** include `"isol" 1, "init" 1, "medi" 1, "fina" 1` in CSS `font-feature-settings`; browsers handle Arabic/Persian positional shaping automatically.

---

## Build From Source

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/) (plus ImageMagick `magick` to render PNG posters).

```bash
uv venv .venv
uv pip install --python .venv/bin/python -e .
make all
```

```bash
make build    # Compile UFO3, OTF, TTF, WOFF2, and per-glyph SVGs into dist/
make posters  # Render promotional posters into assets/
make preview  # Build standalone interactive tester at preview/index.html
```

Open [`preview/index.html`](preview/index.html) directly in any browser to test live Farsi/English typing, theme palettes, and layer toggles offline.

---

## Repository Structure

- `src/config.py` — family metrics, palette tokens, weight erosion, outline/shadow constants
- `src/geometry.py` — cubic Bézier constructors, Chaikin curve smoother, dilation, erosion, and 3D shadow extrusion
- `src/components.py` — shared Persian letterform primitives
- `src/glyphs_farsi.py` — 32 Farsi letters, `لا` ligatures, Kashida, diacritics, `calt` alternates, Persian digits
- `src/glyphs_latin.py` — English `A–Z`, `a–z`, `0–9`, and punctuation
- `src/opentype.py` — Adobe FEA generator (`GSUB`, `GPOS`, `GDEF`)
- `dist/fonts/` — ready-to-install `.otf`, `.ttf`, `.woff2` binaries
- `dist/ufo/` — editable UFO3 masters for Glyphs, RoboFont, or FontForge
- `assets/` — showcase posters, layer diagram, and mascot artwork

## License

Released under the [SIL Open Font License 1.1](OFL.txt). Free for personal and commercial use, modification, and redistribution.
