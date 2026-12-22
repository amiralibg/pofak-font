# Contributing to Pofaki

Contributions are welcome — whether you are fixing a curve, adding kerning pairs, expanding script coverage, or improving the build pipeline.

## Editing Glyphs

You have two ways to improve letterforms:

1. **Parametric source (`src/`) — recommended**:
   - Shared Persian components live in `src/components.py`.
   - Individual Persian letters, diacritics, and digits live in `src/glyphs_farsi.py`.
   - Latin letters, Western digits, and punctuation live in `src/glyphs_latin.py`.
   - After editing, run `make all` and inspect `proofs/farsi_full_proof.png`, `proofs/bilingual_proof.png`, and `preview/index.html`.
2. **Direct UFO editing (`dist/ufo/`)**:
   - Open `dist/ufo/Pofaki-Regular.ufo` in Glyphs, RoboFont, or FontForge to hand-inspect contours or test optical tweaks before porting coordinates back to `src/`.

## Checking Your Changes

Before opening a pull request:
- Run `make all` and verify zero build errors.
- Run `make test`. It measures the space between every pair of letters and fails if any of them touch.
- Shared dimensions such as the baseline bar, corner radius and letter gap are in `src/config.py`.
- Test both `Pofaki-Regular` (Black display) and `Pofaki-Bold` (body text cut) in `preview/index.html`.
- Keep all contributions compatible with the **SIL Open Font License 1.1**.
