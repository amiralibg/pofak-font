"""Generate self-contained bilingual interactive studio (Pofak Black + Bold + Outline + 3D Shadow)."""

from __future__ import annotations

import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "dist" / "fonts"
PREVIEW_DIR = ROOT / "preview"


def _b64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def _build_html(
    b64_reg: str,
    b64_bold: str,
    b64_out: str,
    b64_shd: str,
    embed: bool = False,
) -> str:
    body_css = (
        """
  html, body { margin: 0; padding: 0; background: transparent; }
  .wrap { width: 100%; display: grid; gap: 14px; }
"""
        if embed
        else """
  html, body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    background: #10111A;
    color: #F4F5FA;
    padding: 28px 20px 60px;
  }
  .wrap { max-width: 1080px; margin: 0 auto; display: grid; gap: 20px; }
"""
    )

    ctrl_bg = "var(--card, #181926)" if embed else "#181926"
    ctrl_border = "var(--border, #2a2c40)" if embed else "#2A2C40"
    ctrl_fg = "var(--foreground, #f4f5fa)" if embed else "#F4F5FA"
    muted_fg = "var(--muted-foreground, #9da2bc)" if embed else "#9DA2BC"
    sec_bg = "var(--secondary, #232538)" if embed else "#232538"
    radius = "var(--radius, 14px)" if embed else "16px"
    hero_size = "72px" if embed else "102px"

    return f"""<!DOCTYPE html>
<html lang="fa">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Pofak Open-Source Typeface v1.1 — Farsi + English + Numbers</title>
<style>
  @font-face {{
    font-family: 'Pofak';
    src: url('data:font/woff2;base64,{b64_reg}') format('woff2');
    font-weight: 900;
    font-style: normal;
  }}
  @font-face {{
    font-family: 'Pofak Text';
    src: url('data:font/woff2;base64,{b64_bold}') format('woff2');
    font-weight: 700;
    font-style: normal;
  }}
  @font-face {{
    font-family: 'Pofak Outline';
    src: url('data:font/woff2;base64,{b64_out}') format('woff2');
    font-weight: 900;
    font-style: normal;
  }}
  @font-face {{
    font-family: 'Pofak Shadow';
    src: url('data:font/woff2;base64,{b64_shd}') format('woff2');
    font-weight: 900;
    font-style: normal;
  }}

  :root {{
    --fill: #38F2B0;
    --outline: #111118;
    --shadow: #111118;
    --poster-bg: #2B34F5;
    --poster-card: #F8F7F2;
    --size: {hero_size};
  }}

  * {{ box-sizing: border-box; }}
  {body_css}

  .controls {{
    direction: ltr;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    background: {ctrl_bg};
    border: 1px solid {ctrl_border};
    border-radius: {radius};
    padding: 11px 13px;
    color: {ctrl_fg};
    font-size: 12px;
  }}

  .ctrl-group {{
    display: flex;
    align-items: center;
    gap: 5px;
  }}

  .ctrl-group input[type="color"] {{
    width: 24px;
    height: 24px;
    border: none;
    border-radius: 6px;
    background: transparent;
    cursor: pointer;
    padding: 0;
  }}

  .ctrl-group input[type="range"] {{
    width: 78px;
    accent-color: #38F2B0;
  }}

  .chip-btn {{
    background: {sec_bg};
    color: {ctrl_fg};
    border: 1px solid {ctrl_border};
    border-radius: 9px;
    padding: 5px 10px;
    font-size: 12px;
    cursor: pointer;
    transition: 0.14s ease;
  }}
  .chip-btn:hover {{ filter: brightness(1.08); }}
  .chip-btn.active {{
    background: #38F2B0;
    color: #111118;
    border-color: #111118;
    font-weight: 700;
  }}

  .editor-input {{
    width: 100%;
    background: {ctrl_bg};
    color: {ctrl_fg};
    border: 1.5px solid {ctrl_border};
    border-radius: {radius};
    padding: 11px 16px;
    font-size: 18px;
    text-align: center;
    outline: none;
  }}
  .editor-input:focus {{ border-color: #38F2B0; }}

  .presets {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 7px;
  }}

  .poster-stage {{
    background: var(--poster-bg);
    border: 5px solid #111118;
    border-radius: 26px;
    padding: 20px 16px 24px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
  }}

  .pill-banner {{
    background: #FF5C77;
    border: 4px solid #111118;
    border-radius: 999px;
    padding: 8px 26px 12px;
    max-width: 100%;
  }}

  .live-card {{
    background: var(--poster-card);
    border: 4px solid #111118;
    border-radius: 22px;
    padding: 24px 18px 28px;
    width: 100%;
    min-height: 190px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }}

  .stacked-text {{
    position: relative;
    display: inline-grid;
    place-items: center;
    unicode-bidi: plaintext;
    font-size: var(--size);
    line-height: 1.45;
    text-align: center;
    font-feature-settings: "kern" 1, "calt" 1;
  }}

  .stacked-text .layer {{
    grid-area: 1 / 1;
    white-space: pre-wrap;
    word-break: break-word;
    user-select: none;
  }}
  .stacked-text .layer-shadow {{
    font-family: 'Pofak Shadow', sans-serif;
    color: var(--shadow);
  }}
  .stacked-text .layer-outline {{
    font-family: 'Pofak Outline', sans-serif;
    color: var(--outline);
  }}
  .stacked-text .layer-fill {{
    font-family: 'Pofak', sans-serif;
    color: var(--fill);
    user-select: text;
  }}
  .use-bold .layer-fill {{
    font-family: 'Pofak Text', sans-serif;
  }}
  .hide-shadow .layer-shadow {{ opacity: 0; }}
  .hide-outline .layer-outline {{ opacity: 0; }}
  .hide-fill .layer-fill {{ opacity: 0; }}

  .specimen-grid {{
    display: grid;
    gap: 12px;
    grid-template-columns: 1fr;
  }}

  .solid-specimen {{
    background: #FFFFFF;
    color: #111118;
    border-radius: 18px;
    border: 4px solid #111118;
    padding: 15px 18px 18px;
    text-align: center;
    display: grid;
    gap: 8px;
    overflow: hidden;
  }}
  .solid-specimen .label {{
    direction: ltr;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #475569;
    font-weight: 700;
  }}
  .solid-line {{
    font-family: 'Pofak', sans-serif;
    font-size: 27px;
    line-height: 1.6;
    color: #111118;
    overflow-wrap: anywhere;
    font-feature-settings: "kern" 1, "calt" 1;
  }}
  .solid-line.bold-cut {{
    font-family: 'Pofak Text', sans-serif;
    color: #2B34F5;
  }}

  .alphabet-note {{
    direction: ltr;
    text-align: center;
    font-size: 12px;
    color: {muted_fg};
    padding-bottom: 6px;
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="poster-stage">
    <div class="pill-banner">
      <div class="stacked-text" dir="rtl" style="font-size: 32px;">
        <span class="layer layer-shadow">«فونت آزاد پُفَک!»</span>
        <span class="layer layer-outline">«فونت آزاد پُفَک!»</span>
        <span class="layer layer-fill">«فونت آزاد پُفَک!»</span>
      </div>
    </div>

    <div class="live-card">
      <div class="stacked-text" id="liveStack" dir="auto">
        <span class="layer layer-shadow" id="lShadow">«تایپوگرافی» و «گرافیک»!
POFAK 2026</span>
        <span class="layer layer-outline" id="lOutline">«تایپوگرافی» و «گرافیک»!
POFAK 2026</span>
        <span class="layer layer-fill" id="lFill">«تایپوگرافی» و «گرافیک»!
POFAK 2026</span>
      </div>
    </div>
  </div>

  <input id="textInput" class="editor-input" dir="auto" type="text" value="«تایپوگرافی» و «گرافیک»! POFAK 2026" placeholder="فارسی، اعراب، کشیده (ـ)، English و اعداد بنویسید..." />

  <div class="presets">
    <button class="chip-btn active" data-text="«تایپوگرافی» و «گرافیک»!&#10;POFAK 2026">گیومه + انگلیسی</button>
    <button class="chip-btn" data-text="ســلام، تــهران و پــفکِ مَحَبَّت!">کشیده + اعراب</button>
    <button class="chip-btn" data-text="«تئو» گفت: ببین، شیرینی و پشتیبانی!">چیدمان نقطه‌ها (calt)</button>
    <button class="chip-btn" data-text="عشق، آرامش و خوشحالی!&#10;چراغِ صبح و شب">همه حروف فارسی</button>
    <button class="chip-btn" data-text="open source 2026!&#10;Mint &amp; Cobalt">English + 2026</button>
    <button class="chip-btn" data-text="۰۱۲۳۴۵۶۷۸۹ ٪&#10;0123456789 %">اعداد فارسی و انگلیسی</button>
  </div>

  <div class="controls">
    <div class="ctrl-group">
      <span>Size</span>
      <input id="sizeRange" type="range" min="34" max="126" value="72" />
      <span id="sizeVal">72px</span>
    </div>
    <div class="ctrl-group">
      <span>Fill</span>
      <input id="fillColor" type="color" value="#38F2B0" />
    </div>
    <div class="ctrl-group">
      <span>Outline</span>
      <input id="outlineColor" type="color" value="#111118" />
    </div>
    <div class="ctrl-group">
      <span>Shadow</span>
      <input id="shadowColor" type="color" value="#111118" />
    </div>
    <div class="ctrl-group">
      <span>BG</span>
      <input id="bgColor" type="color" value="#2B34F5" />
    </div>
    <button class="chip-btn active" id="btnFill">Fill</button>
    <button class="chip-btn active" id="btnOutline">Outline</button>
    <button class="chip-btn active" id="btnShadow">3D Shadow</button>
    <button class="chip-btn" id="btnBold">Bold Text Cut</button>
  </div>

  <div class="specimen-grid">
    <div class="solid-specimen">
      <div class="label">Pofak Black (Headline) vs Pofak Bold (Readable Body Companion)</div>
      <div class="solid-line" dir="rtl">پفک بلک: «طراحی پوستر، تیتر و هویت بصری» ۱۴۰۵ · ۰۱۲۳۴۵۶۷۸۹</div>
      <div class="solid-line bold-cut" dir="rtl">پفک بولد: «طراحی پوستر، تیتر و هویت بصری» ۱۴۰۵ · آ ب پ ت ث ج چ ح خ د ذ ر ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ه ی لا</div>
    </div>
    <div class="solid-specimen">
      <div class="label">English Full Set (A–Z, a–z, 0–9) · SIL OFL 1.1 Open Source</div>
      <div class="solid-line" dir="ltr">POFAK DISPLAY 2026! &nbsp; 0123456789</div>
      <div class="solid-line bold-cut" dir="ltr">A B C D E F G H I J K L M N O P Q R S T U V W X Y Z<br>a b c d e f g h i j k l m n o p q r s t u v w x y z</div>
    </div>
  </div>

  <div class="alphabet-note">
    247 Glyphs · 4 Fonts (Black, Bold Text, Outline, 3D Shadow) · calt + rlig + Kashida + Persian Diacritics · SIL OFL 1.1
  </div>
</div>

<script>
  const input = document.getElementById('textInput');
  const lFill = document.getElementById('lFill');
  const lOutline = document.getElementById('lOutline');
  const lShadow = document.getElementById('lShadow');
  const liveStack = document.getElementById('liveStack');
  const sizeRange = document.getElementById('sizeRange');
  const sizeVal = document.getElementById('sizeVal');
  const root = document.documentElement;

  function syncText(val) {{
    lFill.textContent = val;
    lOutline.textContent = val;
    lShadow.textContent = val;
  }}

  input.addEventListener('input', (e) => {{
    document.querySelectorAll('[data-text]').forEach((b) => b.classList.remove('active'));
    syncText(e.target.value);
  }});
  sizeRange.addEventListener('input', (e) => {{
    const v = e.target.value + 'px';
    root.style.setProperty('--size', v);
    sizeVal.textContent = v;
  }});

  document.getElementById('fillColor').addEventListener('input', (e) => root.style.setProperty('--fill', e.target.value));
  document.getElementById('outlineColor').addEventListener('input', (e) => root.style.setProperty('--outline', e.target.value));
  document.getElementById('shadowColor').addEventListener('input', (e) => root.style.setProperty('--shadow', e.target.value));
  document.getElementById('bgColor').addEventListener('input', (e) => root.style.setProperty('--poster-bg', e.target.value));

  function bindToggle(btnId, cls) {{
    const btn = document.getElementById(btnId);
    btn.addEventListener('click', () => {{
      btn.classList.toggle('active');
      liveStack.classList.toggle(cls, !btn.classList.contains('active'));
    }});
  }}
  bindToggle('btnFill', 'hide-fill');
  bindToggle('btnOutline', 'hide-outline');
  bindToggle('btnShadow', 'hide-shadow');

  const btnBold = document.getElementById('btnBold');
  btnBold.addEventListener('click', () => {{
    btnBold.classList.toggle('active');
    const isBold = btnBold.classList.contains('active');
    liveStack.classList.toggle('use-bold', isBold);
    // Bold text cut is designed as standalone readable cut (hide Black outline/shadow automatically when toggled on)
    if (isBold) {{
      document.getElementById('btnOutline').classList.remove('active');
      document.getElementById('btnShadow').classList.remove('active');
      liveStack.classList.add('hide-outline', 'hide-shadow');
    }} else {{
      document.getElementById('btnOutline').classList.add('active');
      document.getElementById('btnShadow').classList.add('active');
      liveStack.classList.remove('hide-outline', 'hide-shadow');
    }}
  }});

  document.querySelectorAll('[data-text]').forEach((btn) => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('[data-text]').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      const t = btn.getAttribute('data-text');
      input.value = t.replace(/\\n/g, ' ');
      syncText(t);
    }});
  }});
</script>
</body>
</html>
"""


def main() -> None:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    b64_reg = _b64(FONT_DIR / "Pofak-Regular.woff2")
    b64_bold = _b64(FONT_DIR / "Pofak-Bold.woff2")
    b64_out = _b64(FONT_DIR / "Pofak-Outline.woff2")
    b64_shd = _b64(FONT_DIR / "Pofak-Shadow.woff2")

    p_full = PREVIEW_DIR / "index.html"
    p_embed = PREVIEW_DIR / "embed.html"
    p_full.write_text(_build_html(b64_reg, b64_bold, b64_out, b64_shd, embed=False), encoding="utf-8")
    p_embed.write_text(_build_html(b64_reg, b64_bold, b64_out, b64_shd, embed=True), encoding="utf-8")
    print("Generated:", p_full, f"({p_full.stat().st_size // 1024} KB)")
    print("Generated:", p_embed, f"({p_embed.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
