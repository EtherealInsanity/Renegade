---
title: Xianxia Themes & Styling Architecture
tags:
  - frontend
  - css
  - styling
  - themes
  - typography
---

# Xianxia Themes & Styling Architecture

The visual presentation of [[Home|Renegade Reader]] is governed by `website/assets/themes.css`. Designed with an aesthetic philosophy that marries dark, minimalist reading surfaces with the esoteric Daoist mysticism of *Renegade Immortal*, the styling engine defines **13 official thematic palettes**, custom typography custom properties, and micro-format system callouts compiled from source text by [[html_builder.py]].

---

## 1. The 13 Canonical Cultivation Palettes

Each theme corresponds directly to key domains, artifacts, constellations, and emotional anchors along Wang Lin's journey from an ordinary mortal youth in the Zhao country to a supreme Sovereign:

```
+---------------------------------------------------------------------------------------+
|                         THE 13 XIANXIA CULTIVATION PALETTES                           |
+---------------------------------------------------------------------------------------+
|  DARK THEMES (11 Palettes)                            LIGHT THEMES (2 Palettes)       |
|  1. slaughter      : Ji Realm & Slaughter Domain      12. bamboo          : Mortal Slip|
|  2. bead           : Heaven Defying Bead & Qi         13. medicine-pavilion: Li Muwan |
|  3. ancient-god    : Tu Si Royal 8-Star Gold                                          |
|  4. life-death     : Yin-Yang Slate Balance                                           |
|  5. karma          : Red Threads of Cause & Effect                                    |
|  6. true-false     : Cosmic Illusory Sapphire                                         |
|  7. yellow-springs : Underworld Spectral Moss                                         |
|  8. suzaku         : Vermilion Phoenix Flame                                          |
|  9. allheaven      : Thunder Celestial Starlight                                      |
|  10. cloud-sea     : Purple Mist of the Cloud Sea                                     |
|  11. astral        : Grand Empyrean 10th Sun                                          |
+---------------------------------------------------------------------------------------+
```

### Complete Theme Specification Table

| # | Theme Token | Domain / Lore Anchor | Background (`--bg-color`) | Primary Accent (`--accent-color`) | Accent Hex & Description |
|---|:---|:---|:---|:---|:---|
| 1 | `slaughter` | Slaughter Domain / Ji Realm (Default) | `#0c0d12` | `#ef4444` | Blood Crimson; Wang Lin's terrifying killing intent |
| 2 | `bead` | Heaven Defying Bead | `#0b1518` | `#10b981` | Emerald Qi Glow; the mysterious five-element bead |
| 3 | `ancient-god` | Royal Ancient God (Tu Si) | `#090a0f` | `#f59e0b` | 8-Star Royal Gold; primordial god physical vessel |
| 4 | `life-death` | Life & Death Domain | `#13141a` | `#818cf8` | Lavender Silver; mortal comprehension in Zhao |
| 5 | `karma` | Karma Domain | `#12101b` | `#f43f5e` | Karma Red; visible threads linking all living beings |
| 6 | `true-false` | True & False Domain | `#0b1322` | `#38bdf8` | Dream Azure; cosmic illusions and astral awakening |
| 7 | `yellow-springs` | Underworld Yellow Springs | `#0a110e` | `#2dd4bf` | Ghost Cyan; spectral river of death and souls |
| 8 | `suzaku` | Planet Suzaku / Vermilion Bird | `#140d0a` | `#ea580c` | Suzaku Flame; blazing fire of the Phoenix Star |
| 9 | `allheaven` | Allheaven Star System | `#090e1c` | `#60a5fa` | Starlight Azure; thunder celestial dao domains |
| 10 | `cloud-sea` | Cloud Sea Realm | `#171c26` | `#a78bfa` | Purple Mist; endless oceanic clouds and beasts |
| 11 | `astral` | Immortal Astral Continent | `#101522` | `#fbbf24` | 10th Sun Radiant Gold; Grand Empyrean pinnacle |
| 12 | `bamboo` | Bamboo Slip / Mortal Village | `#f5eee3` | `#b91c1c` | Cinnabar Seal Red; warm traditional parchment |
| 13 | `medicine-pavilion` | Li Muwan's Medicine Pavilion | `#fbf8f2` | `#4d7c0f` | Serene Herbal Jade; soft ivory medicinal courtyard |

---

## 2. CSS Custom Property Contract

Every theme defines an identical set of CSS custom properties applied via the `[data-theme="..."]` attribute on the root `<html>` element:

```css
/* themes.css:7-18 */
:root {
  --reader-max-width: 780px;
  --font-family: 'Cinzel', 'Merriweather', Georgia, serif;
  --font-size: 19px;
  --line-height: 1.8;
  --border-radius: 8px;
  --transition: 0.25s ease;
  --shadow-sm: 0 4px 16px rgba(0, 0, 0, 0.2);
  --shadow-md: 0 10px 30px rgba(0, 0, 0, 0.35);
  --shadow-lg: 0 16px 48px rgba(0, 0, 0, 0.45);
}
```

### Color Token Hierarchy
- `--bg-color`: Canvas root background (e.g., `#0c0d12` for slaughter, `#f5eee3` for bamboo).
- `--bg-secondary`: Secondary surface for cards, floating controls, and modals (`#13151c`).
- `--bg-tertiary`: Elevated elements, hover states, and input backgrounds (`#1b1e28`).
- `--text-color`: Primary body text with optimized contrast ratios (`#e2e8f0` / `#26211a`).
- `--text-muted`: Secondary metadata, reading time, and chapter subtitles (`#94a3b8`).
- `--text-dim`: Footnotes, borders, and inactive UI icons (`#64748b`).
- `--accent-color`: Primary semantic theme hue.
- `--accent-hover`: 10-15% darker or lighter variation for active interaction states.
- `--accent-glow`: Translucent alpha mask (`rgba(..., 0.25)`) used in box-shadow glows and active highlights.
- `--border-color`: Subtle translucent borders (`rgba(255, 255, 255, 0.08)`).
- `--nav-bg`: Translucent frosted glass background for headers and sticky docks (`rgba(12, 13, 18, 0.94)` with `backdrop-filter: blur(12px)`).

---

## 3. Custom Xianxia Formatting Classes (ORV-Style System Calls)

To convey cosmic decrees, status notifications, and spiritual chants without relying on standard markdown blockquotes, [[html_builder.py]] compiles custom source tags into dedicated Xianxia DOM blocks styled in `themes.css`:

```
+-----------------------------------------------------------------------------------+
|                        XIANXIA CALLOUT BLOCK ARCHITECTURE                         |
+-----------------------------------------------------------------------------------+
|  Source Tag   CSS Class           Visual Treatment & Styling                      |
|  ----------   ---------           --------------------------                      |
|  + ... +      .dao_window         Translucent card, accent left border, bold title|
|  <!>          .dao_divine         Sky blue left border (#38bdf8), heavenly decree |
|  <@>          .dao_mantra         Gold left border (#f59e0b), italic chant text   |
|  <#>          .dao_slaughter      Blood red card & border (#ef4444), killing will |
|  <&>          .dao_quote          Muted border, philosophical memory / reflection |
|  <?>          .dao_note           Dim background card, translator/author note     |
|  *** / ---    .dao_divider        Radial gradient line fading toward screen edges |
+-----------------------------------------------------------------------------------+
```

### CSS Implementation Highlights
- **`.dao_window` & `.dao_window_title`** (`themes.css:308-327`):
  Simulates a cultivation status window (inspired by *Omniscient Reader's Viewpoint* system messages). Employs a borderless surface with an accent-colored 4px left-border, letter-spaced heading, and soft elevation:
  ```css
  .dao_window {
    background: var(--bg-secondary);
    border-left: 4px solid var(--accent-color);
    border-radius: 0 var(--border-radius) var(--border-radius) 0;
    padding: 16px 20px;
    margin: 22px 0;
    box-shadow: var(--shadow-sm);
  }
  ```
- **`.dao_slaughter`** (`themes.css:268-277`):
  Applies translucent crimson tint (`rgba(239, 68, 68, 0.09)`) and bright red text (`#ff4d4f`) for scenes depicting Ji Realm strikes or slaughter aura.
- **`.dao_divider`** (`themes.css:298-305`):
  Renders an ethereal divider line using a 5-stop linear gradient that softly vanishes into transparency at the margins:
  ```css
  background: linear-gradient(to right, transparent, var(--border-color), var(--accent-color), var(--border-color), transparent);
  ```

---

## 4. Third-Party Integration: Waline Theme Coupling

The theme engine seamlessly synchronizes with [[Waline-Integration]] by exploiting CSS selector negation:

```javascript
// waline-config.js: dark selector
dark: 'html:not([data-theme="bamboo"]):not([data-theme="medicine-pavilion"])'
```

When any of the 11 dark themes are selected, Waline automatically enables its dark interface, binding comments to the current `--bg-color` and `--accent-color`. When switching to `bamboo` or `medicine-pavilion`, Waline automatically renders light mode styling without requiring an iframe re-instantiation.

---

## 5. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **Reader UI State**: [[Reader-Engine|Reader UI Controls & Event Listeners]]
- **Markup Parser**: [[Custom-Markup-Tags|Cultivation Markup Language Specification]]
- **Source Pipeline**: [[html_builder.py|Static HTML Chapter Compiler]]
- **Lore Progression**: [[Cultivation-Realms-Model|4-Step Dao Cultivation Ladder]]
- **Community Styling**: [[Waline-Integration|Waline Cloudflare Worker Integration]]
- **Terminology**: [[Glossary|Xianxia Cultural & Cultivation Glossary]]
- **Vault Root**: [[Home|Vault Entry Point]]
