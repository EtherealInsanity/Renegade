---
title: Custom Xianxia Micro-Format Markup Tags
type: markup-specification
tags:
  - markup
  - tags
  - xianxia
  - typography
  - css
created: 2026-11-09
---

# Custom Xianxia Micro-Format Markup Tags

To convey the unique narrative tropes of web novel cultivation literature — such as status panels, heavenly dao decrees, ancient spells, and killing intent — Renegade Reader defines a bespoke micro-format markup system parsed by [[html_builder.py]] and styled by [[Themes-and-Styling]].

---

## 1. Syntax & Rendering Matrix

| Raw Tag | Rendered DOM Structure | CSS Class | Xianxia Narrative Meaning | Visual Styling |
| :--- | :--- | :--- | :--- | :--- |
| `+` ... `+` | `<div class="dao_window">` | `.dao_window` | Dao Status / Breakthrough Window | Left accent border, translucent card |
| `[Title]` | `<h4 class="dao_window_title">` | `.dao_window_title` | Status Window Header | Uppercase bold accent font |
| `<!>` | `<div class="dao_divine"><p>...</p></div>` | `.dao_divine` | Divine Sense / Heavenly Decree | Sky blue border (`#38bdf8`), italic text |
| `<@>` | `<div class="dao_mantra"><p>...</p></div>` | `.dao_mantra` | Cultivation Mantra / Ancient Spell | Amber gold border (`#f59e0b`), bold text |
| `<#>` | `<div class="dao_slaughter"><p>...</p></div>` | `.dao_slaughter` | Slaughter Domain / Ji Realm Strike | Crimson border (`#ef4444`), killing glow |
| `<&>` | `<div class="dao_quote"><p>...</p></div>` | `.dao_quote` | Enlightenment / Philosophical Quote | Royal purple border (`#a855f7`) |
| `<?>` | `<div class="dao_note"><p>...</p></div>` | `.dao_note` | Translator / Author Footnote | Dim background card, muted border |
| `***` or `---` | `<hr class="dao_divider">` | `.dao_divider` | Atmospheric Scene Break | Radial gradient line fading at edges |

---

## 2. Tag Grammar & Parsing Mechanics

Parsing is performed line-by-line during static generation in `scripts/html_builder.py` (lines 57–93):

### 2.1 The Cultivation Status Window (`+` ... `+`)
Encloses multi-line status cards. Any internal line beginning with `[` is promoted to a title banner `<h4 class="dao_window_title">`, while other lines are wrapped in `<p>`:

**Input Text**:
```
+
[Soul Formation Breakthrough]
Domain: Life and Death
Origin Soul: Incarnate
Status: Ascending to Suzaku Heaven
+
```

**Compiled HTML**:
```html
<div class="dao_window">
  <h4 class="dao_window_title">[Soul Formation Breakthrough]</h4>
  <p>Domain: Life and Death</p>
  <p>Origin Soul: Incarnate</p>
  <p>Status: Ascending to Suzaku Heaven</p>
</div>
```

### 2.2 Divine Technique & Consciousness (`<!>`)
Prefixes a line of text representing an omniscient decree, heavenly tribulation warning, or divine consciousness scan:

**Input Text**:
```
<!> The Heavenly Dao cannot be defied. Those who step into the realm of Death must yield their mortal lifespan!
```

**Compiled HTML**:
```html
<div class="dao_divine">
  <p>The Heavenly Dao cannot be defied. Those who step into the realm of Death must yield their mortal lifespan!</p>
</div>
```

### 2.3 Cultivation Mantra & Chant (`<@>`)
Prefixes ancient Daoist chants, hand seal incantations, or alchemical formulas:

**Input Text**:
```
<@> "Borrowing the power of the yellow springs, soul return to the body, life and death reverse!"
```

**Compiled HTML**:
```html
<div class="dao_mantra">
  <p>"Borrowing the power of the yellow springs, soul return to the body, life and death reverse!"</p>
</div>
```

### 2.4 Slaughter Domain & Ji Realm Lightning (`<#>`)
Prefixes moments of extreme killing intent, Ji Realm red lightning discharge, or Wang Lin's vengeance strikes:

**Input Text**:
```
<#> A bolt of red lightning flashed across Wang Lin's eyes. Ji Realm!
```

**Compiled HTML**:
```html
<div class="dao_slaughter">
  <p>A bolt of red lightning flashed across Wang Lin's eyes. Ji Realm!</p>
</div>
```

### 2.5 Enlightenment Reflections & Quotes (`<&>`)
Prefixes profound philosophical epiphanies on the nature of dao, karma, and mortality:

**Input Text**:
```
<&> "Life is like a dream. When one wakes, the mountains remain, but the traveler has grown old."
```

**Compiled HTML**:
```html
<div class="dao_quote">
  <p>"Life is like a dream. When one wakes, the mountains remain, but the traveler has grown old."</p>
</div>
```

### 2.6 Translator & Lore Footnotes (`<?>`)
Prefixes cultural explanations, pinyin puns, or translation context:

**Input Text**:
```
<?> Note: "Tieshu" (铁柱) literally translates to "Iron Pillar", Wang Lin's childhood nickname given by his parents.
```

**Compiled HTML**:
```html
<div class="dao_note">
  <p>Note: "Tieshu" (铁柱) literally translates to "Iron Pillar", Wang Lin's childhood nickname given by his parents.</p>
</div>
```

### 2.7 Dao Divider (`***` or `---`)
Emits a stylized horizontal rule styled with CSS radial gradient transparency:
```html
<hr class="dao_divider">
```

---

## 3. Theme System Integration (`themes.css`)

All callout blocks inherit CSS custom properties defined in `website/assets/themes.css`, guaranteeing seamless visual harmony across all 13 themes in [[Themes-and-Styling]]:

```css
.dao_window {
  margin: 1.75em 0;
  padding: 1.25em 1.5em;
  border-left: 4px solid var(--theme-accent);
  background: var(--card-bg);
  border-radius: 0 8px 8px 0;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
}

.dao_slaughter {
  margin: 1.5em 0;
  padding: 1em 1.25em;
  border-left: 3px solid #ef4444;
  background: rgba(239, 68, 68, 0.08);
  border-radius: 0 6px 6px 0;
  color: #fca5a5;
  font-weight: 500;
}

.dao_divine {
  margin: 1.5em 0;
  padding: 1em 1.25em;
  border-left: 3px solid #38bdf8;
  background: rgba(56, 189, 248, 0.08);
  font-style: italic;
  border-radius: 0 6px 6px 0;
}

.dao_divider {
  border: 0;
  height: 1px;
  background-image: radial-gradient(circle, var(--theme-accent) 0%, transparent 80%);
  margin: 2.5em 0;
  opacity: 0.4;
}
```

When switching themes (e.g. from `slaughter` to `bamboo` or `ancient-god`), the CSS custom properties adapt automatically without re-compiling HTML files.

---

## Navigation
- Return to Build MOC: [[Build-Pipeline-MOC]]
- Compiler Implementation: [[html_builder.py]]
- Theme Tokens & Colors: [[Themes-and-Styling]]
- Client Reader UI: [[Reader-Engine]]
- Glossary Definitions: [[Glossary]]
- Cultivation Lore Model: [[Cultivation-Realms-Model]]
