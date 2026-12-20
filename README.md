<p align="center">
  <img src="assets/hero-banner.png" alt="Pofak — Open-Source Bilingual Farsi & Latin Comic Display Font" width="100%" />
</p>

# Pofak (پُفَک)

**Live Demo & Download Website:** [https://pofak.amiralibg.xyz](https://pofak.amiralibg.xyz)

**Pofak** is an open-source, ultra-smooth cartoon-pop bilingual display typeface for **Farsi & English**, engineered in Python (`skia-pathops`, `ufoLib2`, `ufo2ft`, `fontTools`) with Taubin curvature smoothing, Philip Schneider least-squares cubic Bézier fitting, and optical concave-corner filleting. Released under the **SIL Open Font License 1.1**.

It ships as a **6-font family** with **377 glyphs**: full 32-letter Farsi, English (`A–Z`, `a–z`), Persian & Western digits (`۰–۹`, `0–9`), authentic Persian comma (`،`) and thousands separator (`٬`), mandatory `لا` ligatures, stretchable Kashida (`ـ`), 11 combining marks (`َ ِ ُ ّ ْ ً ٍ ٌ ٰ ٔ ٕ`), and automatic contextual dot-clearance alternates (`calt`).

---

## Single-File Ready-to-Use & Stackable Cuts

<p align="center">
  <img src="assets/poster-layers.png" alt="Pofak Regular, Hollow Outline, Single-File 3D, and COLR Color styles" width="100%" />
</p>

| Font | Role | Formats |
| --- | --- | --- |
| **`Pofak-Color`** *(Recommended)* | **Single-file pre-stacked OpenType `COLR`/`CPAL` 3D Color Font** — Fill + Outline + 3D Shadow ready out of the box with 3 built-in palettes | `.ttf`, `.woff2`, `.ufo` |
| **`Pofak-3D`** | **Single-file monochrome Hollow 3D Sticker font** — 100% readable standalone in every app (including video editors without COLR support) | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Regular` | Ultra-heavy solid display fill with sculpted internal counters | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Bold` | Lighter, cleaner display cut for subheadings, badges, and short captions | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Outline` | Hollow comic ink outline — readable standalone and seamlessly stackable with `Pofak-Regular` | `.otf`, `.ttf`, `.woff2`, `.ufo` |
| `Pofak-Shadow` | Offset 3D extruded shadow ribbon for custom 3-color stacking | `.otf`, `.ttf`, `.woff2`, `.ufo` |

All display layers share identical glyph advance widths, vertical metrics, and OpenType shaping tables so both single-file `Pofak-Color` and custom multi-layer stacks align to the subpixel across Figma, Illustrator, Photoshop, macOS, and CSS.

---

## In the Real World & Posters

<p align="center">
  <img src="assets/mockup-wheatpaste.jpg" alt="Pofak Tehran Street Wheatpaste Poster" width="48%" />
  <img src="assets/mockup-vinyl.jpg" alt="Pofak Vinyl Record Cover" width="48%" />
</p>
<p align="center">
  <img src="assets/mockup-tote.jpg" alt="Pofak Screenprinted Canvas Tote Bag" width="48%" />
  <img src="assets/mockup-cup.jpg" alt="Pofak Cafe Takeaway Cup" width="48%" />
</p>
<p align="center">
  <img src="assets/poster-farsi.png" alt="Pofak Farsi Typography Poster" width="48%" />
  <img src="assets/poster-bilingual.png" alt="Pofak Bilingual Specimen Poster" width="48%" />
</p>

---

## OpenType Features

Version 1.5 opens the counters in Persian and Latin, separates the dots from the bowls of ج and چ, and supports both خانهٔ and خانۀ. Decimal prices such as ۱۲٫۵٪ now render directly. The family keeps its existing file names and weights.

- **`ss01`** replaces merged dot bars with separate rounded diamonds. The default bars stay clearer at small sizes.
- **`tnum`** gives Persian and Western digits equal advances for columns of numbers. Use `font-variant-numeric: tabular-nums` in CSS or combine both options with `font-feature-settings: "ss01" 1, "tnum" 1`.

- **`COLR` / `CPAL` (v0)** — pre-stacked 3D multi-color font (`Pofak-Color`) with 3 curated palettes + CSS `@font-palette-values` customization
- **`isol`, `init`, `medi`, `fina`** — full Persian contextual joining across all 32 letters + `آ، أ، إ، ئ، ؤ، ة`
- **`rlig`** — mandatory Lam-Alef ligatures (`لا`, `لآ`, `لأ`, `لإ` and connected forms)
- **`calt`** — automatic dot-clearance alternates for crowded Persian tooth pairs (`تئو`, `تایپ`, `ببین`, `شیرینی`, `پشتیبانی`)
- **`mark`, `mkmk`** — automatic top/bottom diacritic positioning and Shadda stacking (`پُفَک`, `مَحَبَّت`, `چراغِ`)
- **`kern`** — separate RTL Persian and LTR Latin kerning lookups
- **Kashida (`ـ` U+0640)** — seamless stretchable baseline bar for display lettering (`ســلام`, `تــهران`)

---

## Quick Web Usage

### Option 1 — Single-File `Pofak-Color` (Zero Stacking!)

```css
@font-face {
  font-family: 'Pofak Color';
  src: url('dist/fonts/Pofak-Color.woff2') format('woff2');
}

.headline {
  font-family: 'Pofak Color', sans-serif;
}

/* Optional: override Fill (0), Outline (1), Shadow (2) colors */
@font-palette-values --cream {
  font-family: 'Pofak Color';
  override-colors: 0 #FEF6E9, 1 #141414, 2 #141414;
}
.headline-cream { font-palette: --cream; }
```

### Option 2 — Custom 3-Layer Stack (CSS / Figma)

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
make build    # Compile UFO3, OTF, TTF, WOFF2, COLR/CPAL, and release ZIP into dist/
make posters  # Render promotional posters into assets/
make preview  # Build standalone interactive tester at preview/index.html
```

---

## Repository Structure

- `src/config.py` — family metrics, palette tokens, weight slimming, outline/shadow constants
- `src/geometry.py` — Taubin smoothing, Philip Schneider least-squares cubic Bézier fitter, optical concave filleting, hollow outline & 3D builders
- `src/components.py` — shared Persian letterform primitives
- `src/glyphs_farsi.py` — 32 Farsi letters, `لا` ligatures, Kashida, diacritics, `calt` alternates, Persian digits & punctuation
- `src/glyphs_latin.py` — English `A–Z`, `a–z`, `0–9`, and punctuation
- `src/opentype.py` — Adobe FEA generator (`GSUB`, `GPOS`, `GDEF`)
- `dist/fonts/` — ready-to-install `.otf`, `.ttf`, `.woff2` binaries (including `Pofak-Color` & `Pofak-3D`)
- `dist/ufo/` — editable UFO3 masters for Glyphs, RoboFont, or FontForge
- `web/` — live showcase & download website deployed at [pofak.amiralibg.xyz](https://pofak.amiralibg.xyz)
- `assets/` — showcase posters, font-cut diagram, and mascot artwork

## License

Released under the [SIL Open Font License 1.1](OFL.txt) — 100% free and open source.
