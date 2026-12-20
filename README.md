<p align="center">
  <a href="https://pofak.amiralibg.xyz/#tester">
    <img src="assets/pofak-social-1.5.png" alt="پفک، فونت آزاد فارسی و انگلیسی • Pofak 1.5" width="100%">
  </a>
</p>

<h1 align="center">پُفَک · Pofak</h1>

<p align="center">
  <a href="https://github.com/amiralibg/pofak-font/releases/latest"><img alt="Latest GitHub release" src="https://img.shields.io/github/v/release/amiralibg/pofak-font?label=release&amp;color=FFD63C&amp;labelColor=141414"></a>
  <a href="https://github.com/amiralibg/pofak-font/releases"><img alt="Total GitHub release downloads" src="https://img.shields.io/github/downloads/amiralibg/pofak-font/total?label=downloads&amp;color=E8312A&amp;labelColor=141414"></a>
  <a href="OFL.txt"><img alt="SIL Open Font License 1.1" src="https://img.shields.io/badge/license-OFL%201.1-FEF6E9?labelColor=141414"></a>
</p>

<p align="center" dir="rtl">
  <a href="https://pofak.amiralibg.xyz/#tester"><strong>پفک رو امتحان کنید</strong></a> ·
  <a href="https://pofak.amiralibg.xyz/downloads/pofak-font-v1.5.zip"><strong>دانلود هر ۶ فونت</strong></a> ·
  <a href="https://pofak.amiralibg.xyz/#showcase">گالری</a>
</p>

<p dir="rtl">
  هر از گاهی یه ایده میاد تو ذهنم و می‌رم می‌سازمش. پفک هم یکی از همون ایده‌ها بود :)
</p>
<p dir="rtl">
  دلم یه فونت تپل و بامزه می‌خواست که وقتی فارسی و انگلیسی رو کنار هم می‌نویسم، به هم بیان. چیزی که تو ذهنم بود پیدا نکردم، گفتم بذار خودم امتحان کنم. کارم طراحی فونت نیست، ولی انقدر از ساختن پفک لذت بردم که حیفم اومد فقط برای خودم نگهش دارم.
</p>
<p dir="rtl">
  پفک آزاده و رایگان. توی سایت می‌تونید اسمتون رو باهاش بنویسید، رنگ‌ها رو عوض کنید و حتی بدون نصب فونت، خروجی PNG بگیرید. اگه جایی حرفی بد نشسته یا نقطه‌ای گم شده، <a href="https://github.com/amiralibg/pofak-font/issues/new">همون کلمه رو با یه اسکرین‌شات برام بفرستید</a>. خیلی کمک می‌کنه!
</p>

## Try Pofak

Pofak is a free, open-source display typeface for Persian and English. I made it because I wanted the two scripts to feel at home together on the same poster.

**[Try it in your browser](https://pofak.amiralibg.xyz/#tester)** · **[Download v1.5 (ZIP)](https://pofak.amiralibg.xyz/downloads/pofak-font-v1.5.zip)** · [Browse the glyphs](https://pofak.amiralibg.xyz/#glyphs)

Type a name or pick a sample, choose a style and a palette, then save a **1600 × 900 PNG**. The tester can export a transparent background. Hover over the wordmark or tap it to see how the layers fit together.

<p align="center">
  <img src="assets/mockup-vinyl.jpg" alt="Persian lettering on a yellow record sleeve" width="48%">
  <img src="assets/mockup-cup.jpg" alt="Pofak lettering on a takeaway coffee cup" width="48%">
</p>

## Which file should I use?

[GitHub Releases](https://github.com/amiralibg/pofak-font/releases/latest) offers the complete family and separate downloads for each format.

Install a **TTF** for desktop use or use **WOFF2** on the web. The ZIP also includes **OTF** files for the five monochrome styles.

| Style | Best for |
| --- | --- |
| [Color](dist/fonts/Pofak-Color.ttf) | Ready-made 3D lettering in apps that support COLR/CPAL color fonts |
| [3D](dist/fonts/Pofak-3D.ttf) | A hollow, single-color version with a built-in shadow |
| [Regular](dist/fonts/Pofak-Regular.ttf) | The heaviest solid lettering, for titles and posters |
| [Bold](dist/fonts/Pofak-Bold.ttf) | A lighter cut with more spacing, for smaller headings and short captions |
| [Outline](dist/fonts/Pofak-Outline.ttf) | Hollow letters or a separately colored border |
| [Shadow](dist/fonts/Pofak-Shadow.ttf) | The bottom layer of a custom 3D design |

To build your own palette in a design app, duplicate the same text twice. Align all three copies at the same size and position, with **Shadow** at the back, **Outline** in the middle and **Regular** on top.

![Regular, Outline, 3D and Color shown side by side](assets/poster-layers.png)

## What changed in 1.5?

I opened up the spaces inside letters like **م** and **ه**, gave the dots in **ج** and **چ** more room, and redrew Latin shapes including **G** and **N**. Both spellings of **خانهٔ** and **خانۀ** now work, as do decimal values like **۱۲٫۵٪**.

Pofak covers all 32 Persian letters, English upper- and lowercase letters, common accented Latin characters, Persian and Western digits, punctuation and 11 combining marks.

| OpenType feature | What it does |
| --- | --- |
| `ss01` | Switches joined dot bars to separate diamonds. Try **پفک** or **شیرینی**. |
| `tnum` | Gives digits equal widths so columns of prices line up. |
| `calt` | Adjusts spacing around crowded dots in words like **ببین**. |
| `rlig` | Forms **لا، لآ، لأ، لإ** and their connected forms. |
| `mark`, `mkmk` | Positions vowel marks and stacked marks in words like **پُفَک**. |
| `kern` | Adjusts spacing between Persian and Latin letter pairs within each script. |

The first two options are available under **تنظیمات بیشتر** in the tester. Persian joining is automatic. To stretch a connection, insert a kashida (`ـ`), as in **ســلام**.

## Use Pofak on the web

Copy [Pofak-Color.woff2](dist/fonts/Pofak-Color.woff2) into your site's `/fonts/` directory.

```css
@font-face {
  font-family: "Pofak Color";
  src: url("/fonts/Pofak-Color.woff2") format("woff2");
  font-weight: 900;
  font-display: swap;
}

.headline {
  font-family: "Pofak Color", sans-serif;
  font-weight: 900;
  font-feature-settings: "ss01" 1;
}
```

```html
<h1 class="headline" lang="fa" dir="rtl">سلام، تهران!</h1>
```

<details>
<summary>Customize the colors or stack three monochrome fonts</summary>

Pofak Color includes three palettes. To choose your own colors, override palette entries 0 (fill), 1 (outline) and 2 (shadow).

```css
@font-palette-values --cream {
  font-family: "Pofak Color";
  override-colors: 0 #fef6e9, 1 #141414, 2 #e8312a;
}

.headline { font-palette: --cream; }
```

For independent layers, copy the following three WOFF2 files into `/fonts/`. Keep the decorative copies hidden from screen readers.

```css
@font-face { font-family: "Pofak"; src: url("/fonts/Pofak-Regular.woff2") format("woff2"); }
@font-face { font-family: "Pofak Outline"; src: url("/fonts/Pofak-Outline.woff2") format("woff2"); }
@font-face { font-family: "Pofak Shadow"; src: url("/fonts/Pofak-Shadow.woff2") format("woff2"); }

.pofak-stack { display: inline-grid; font-weight: normal; }
.pofak-stack > span { grid-area: 1 / 1; }
.pofak-stack .shadow  { font-family: "Pofak Shadow"; color: #141414; }
.pofak-stack .outline { font-family: "Pofak Outline"; color: #141414; }
.pofak-stack .fill    { font-family: "Pofak"; color: #e8312a; }
```

```html
<span class="pofak-stack" lang="fa" dir="rtl">
  <span class="shadow" aria-hidden="true">پفک</span>
  <span class="outline" aria-hidden="true">پفک</span>
  <span class="fill">پفک</span>
</span>
```

</details>

## Build and test

The font generator uses Python 3.11+, [uv](https://docs.astral.sh/uv/) and Make. Start in the repository root.

```sh
uv sync --no-install-project
make build
make test
make preview
```

Open [preview/index.html](preview/index.html) locally to try the embedded fonts. To regenerate the artwork, install ImageMagick with the `magick` command and run `make posters`. Run `.venv/bin/python src/render_mockups.py` for the photographic mockups.

The [Persian](src/glyphs_farsi.py) and [Latin](src/glyphs_latin.py) drawings use [shared components](src/components.py) and [geometry routines](src/geometry.py). The [OpenType rules](src/opentype.py) handle shaping. The [build script](src/build.py) generates [font files](dist/fonts/), [editable UFOs](dist/ufo/) and [SVGs](dist/svg/).

## Feedback and license

If a letter looks off, [open an issue](https://github.com/amiralibg/pofak-font/issues/new) with the exact text, font style, app and a screenshot. For source changes, see [CONTRIBUTING.md](CONTRIBUTING.md).

Pofak is released under the [SIL Open Font License 1.1](OFL.txt).
