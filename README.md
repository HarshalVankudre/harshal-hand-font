<div align="center">

# ✍️ Harshal Hand

<img src="https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/main/preview.png" alt="Harshal Hand font preview" width="800">

**My personal handwriting, digitized - a warm, natural cursive font for the web and desktop**

![TTF](https://img.shields.io/badge/format-TTF-blue?style=flat-square)
![WOFF2](https://img.shields.io/badge/format-WOFF2-blue?style=flat-square)
![Version](https://img.shields.io/badge/version-1.301-success?style=flat-square)
![License](https://img.shields.io/badge/license-Personal-lightgrey?style=flat-square)
![GitHub last commit](https://img.shields.io/github/last-commit/HarshalVankudre/harshal-hand-font?style=flat-square)

---

</div>

## Download

| File | Link |
|------|------|
| **HarshalHand-Regular.ttf** | [Download](https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/main/HarshalHand-Regular.ttf) |
| **HarshalHand-Regular.woff2** | [Download web font](https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/main/HarshalHand-Regular.woff2) |
| **Complete package** | [Download ZIP](https://github.com/HarshalVankudre/harshal-hand-font/archive/refs/heads/main.zip) including [nine editable SVG strokes](strokes/) |
| Preview | [preview.png](https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/main/preview.png) |

## Handwritten math and pen variations

![Math symbols, repeated words and fourteen variations of a](math-and-pens.svg)

Both fonts include 14 pen variations, handwritten math symbols and drawing strokes. The new integral sign has a long, curved stroke so **∫ f(x) dx** stays easy to read. Replace any previous installation and restart your app to see version 1.301.

Copy and paste **θ γ χ Φ X̄ x̄ θ̂ p̂ ƶ**. The bars and hats use standard combining marks. Apps that support contextual alternates (`calt`) vary the handwriting automatically and cross an isolated **z**. Use **ƶ** to request a crossbar anywhere.

To pick one pen in an OpenType-aware editor, turn off contextual alternates and select a stylistic set from **Pen 01** to **Pen 14**. The equivalent CSS for Pen 07 is `font-feature-settings: "calt" 0, "ss07" 1;`. With all alternates off, the original letter shapes remain available.

### Drawing strokes and shortcuts

Use the [SVG files](strokes/) for resizing or layering. The same shapes are in the font's Unicode private use area. Insert the code in a character picker, or type the four hex digits in Word for Windows and press **Alt+X**. Keep Harshal Hand selected for these characters.

| Code | Shape |
|------|-------|
| U+E001 to U+E004 | X̄, x̄, θ̂, p̂ in order, for apps without combining mark support |
| U+E005 | Crossed z |
| U+E006 | Square root hook for a custom bar. Use √ for the complete symbol. |
| U+E007, U+E008 | [Horizontal rule](strokes/rule.svg), [vertical line](strokes/vertical.svg) |
| U+E009, U+E00A | [Underline](strokes/underline.svg), [fraction bar](strokes/fraction-bar.svg) |
| U+E00B | [Highlighter](strokes/highlighter.svg) in yellow as SVG, in the text color as a glyph |
| U+E00C, U+E00D | [Box](strokes/box.svg), [table](strokes/table.svg) |
| U+E00E, U+E00F | [Curve](strokes/curve.svg), [extended square root](strokes/radical.svg) |

---

## Usage

### Web (CSS @font-face)

Place the web font next to your stylesheet and add this CSS.

```css
@font-face {
  font-family: 'Harshal Hand';
  src: url('./HarshalHand-Regular.woff2') format('woff2');
  font-display: swap;
  font-weight: normal;
  font-style: normal;
}

h1, .handwriting {
  font-family: 'Harshal Hand', cursive;
}
```

**HTML:**

```html
<h1 style="font-family: 'Harshal Hand', cursive;">Welcome to my site</h1>
```

### Desktop Install

1. **Download** `HarshalHand-Regular.ttf`
2. **Double-click** the file - click **Install**
3. **Select** from any app font menu (Word, Photoshop, etc.)

### Canva / Design Tools

| Platform | How |
|----------|-----|
| Canva | Upload, Brand Kit, Upload a font |
| Adobe Creative Cloud | Install locally - appears in font list |
| Figma | Install locally - select from font picker |
| Google Docs | Use Chrome extension |

---

## Character Set

```
ABCDEFGHIJKLMNOPQRSTUVWXYZ
abcdefghijklmnopqrstuvwxyz
0123456789  ⁰¹²³⁴⁵⁶⁷⁸⁹  ₀₁₂₃₄₅₆₇₈₉  ½ ¼ ¾ ⅓ ⅔

Punctuation   . , ; : ! ? ¡ ¿ ' " ‘ ’ “ ” ‚ „ … · « » ‹ ›
Lines/dashes  - ‐ – — _ | ¦ ‾ / \ ⁄
Brackets      ( ) [ ] { } < >
Symbols       @ # & * % ‰ § ¶ † № © ® ™ ° µ ☺
Currency      $ € ₹ £ ¥ ¢
Math          + − × ÷ = ≠ ± ≈ ∼ ≤ ≥ ∞ ∝ √ ∂ ∫ ∑ ∏ ¬ ∧ ∨ ∀ ∃ ⇔ ⇐
Sets          ∩ ∪ ∈ ∉ ⊂ ⊃ ⊆ ⊇ ∅ ∖
Greek         Σ Δ Π Φ Ω α γ ε θ λ μ π σ χ ω
Math accents  X̄ x̄ θ̂ p̂ ƶ
Sub/sup       ₐₑₒₓᵢⱼₖₘₙₚₛₜ ⁱⁿ ⁺⁻, combining accents/overbars (x̄, Ā, B̄)
Bullets       • ◦ ‣ ·
Arrows        → ← ↑ ↓ ↔ ↕ ↗ ↘ ⇒
Checklists    ✓ ✔ ✗ ✘ ☐ ☑ ☒ ★
Accents       à á â ã ä å ā æ ç è é ê ë ē ì í î ï ī ñ ò ó ô õ ö ø ō œ ß ù ú û ü ū ý ÿ
              À Á Â Ã Ä Å Ā Æ Ç È É Ê Ë Ē Ì Í Î Ï Ī Ñ Ò Ó Ô Õ Ö Ø Ō Œ Ù Ú Û Ü Ū Ý Ÿ
Box drawing   ─ │ ┌ ┐ └ ┘ ├ ┤ ┬ ┴ ┼
```

Underline and strikethrough positions are set, so both draw correctly in Word, Google Docs and browsers.

---

## Preview

<img src="https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/main/banner.png" alt="Harshal Hand banner" width="600">

---

## Build and check

Run these commands in a full Git clone with Python 3.13.

```sh
python -m pip install -r tools/requirements.txt
python tools/build.py
python tools/check.py
```

The build reads version 1.200 from Git history and recreates both fonts, the specimen and the strokes. For a ZIP or shallow clone, save the [original master](https://raw.githubusercontent.com/HarshalVankudre/harshal-hand-font/8f8a717b1ea9346aedabda353608bba1becff6fb/HarshalHand-Regular.ttf) as `master.ttf` and pass `--base master.ttf` to both scripts.

## About

This font was created from **Harshal Vankudre's** actual handwriting - every letter digitized to preserve the natural, human feel of pen on paper.

---

## License

Personal use. Use for personal projects, websites, and documents. Don't redistribute as your own.
