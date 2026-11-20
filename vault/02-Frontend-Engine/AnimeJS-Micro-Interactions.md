---
title: Anime.js Micro-Interactions & Animation Specification
tags:
  - frontend
  - animations
  - microinteractions
  - animejs
  - ui
---

# Anime.js Micro-Interactions & Animation Specification

To achieve an immersive reading experience without sacrificing the sub-millisecond page speeds of a static site, [[Home|Renegade Reader]] integrates **Anime.js** (`website/assets/anime.min.js`, ~17 KB minified). Instead of heavy CSS frameworks or complex React animation libraries, Anime.js provides lightweight mathematical physics, spring dynamics, and smooth property interpolation across the reader and landing interfaces.

---

## 1. Architectural Role & Execution Boundary

Anime.js operates strictly as an enhancement layer. All core reader and catalog capabilities (reading, navigation, drawers, settings) remain 100% functional even if JavaScript animations are interrupted or disabled.

```
+-----------------------------------------------------------------------------------+
|                        ANIME.JS INTERACTION ENGINE ROLES                          |
+-----------------------------------------------------------------------------------+
|  1. Scroll Progress Bar        2. 3D Book Cover Physics     3. Staggered Hero     |
|  - `easeOutQuad` (120ms)       - 3D Rotational Tilt         - Landing Page Entry  |
|  - Eliminates scroll stutter   - Mouse-tracking glare       - Metric badge reveals|
+--------------------------------+----------------------------+---------------------+
|  4. Deep Link Highlight Pulse  5. Mobile Bottom-Sheet       6. Fallback Protection|
|  - Active target glow          - Touch drag spring curves   - Direct DOM fallback |
|  - 3-stage attention pulse     - Smooth backdrop fade       - Zero layout thrashing|
+-----------------------------------------------------------------------------------+
```

---

## 2. Reading Progress Bar Interpolation (`reader.js`)

When scrolling through chapters, direct DOM width mutations (`bar.style.width = ...`) produce noticeable stutter during high-speed touchpad flings or mobile scroll bounces. The [[Reader-Engine]] delegates width interpolation to Anime.js:

```javascript
// reader.js:91-98
if (window.anime) {
  if (progressAnim) progressAnim.pause();
  progressAnim = anime({
    targets: bar,
    width: clamped + '%',
    duration: 120,
    easing: 'easeOutQuad'
  });
} else {
  bar.style.width = clamped + '%';
}
```

- **Easing**: `easeOutQuad` decelerates naturally as the target scroll position is approached.
- **Duration**: 120ms provides responsive tracking without trailing behind fast user scrolls.
- **Debounce/Pause**: Prior active animations are paused (`progressAnim.pause()`) before new frames fire, preventing animation queue buildup.

---

## 3. Homepage 3D Book Cover Tilt & Glare Dynamics (`build_landing.py`)

The novel landing homepage features an interactive 3D book cover that responds physically to pointer movements:

```
+-----------------------------------------------------------------------------------+
|                         3D BOOK COVER TILT & GLARE PHYSICS                        |
+-----------------------------------------------------------------------------------+
|  Pointer Movement Over `#book-cover-container`                                    |
|        |                                                                          |
|        v                                                                          |
|  Compute Offsets Relative to Card Center:                                         |
|  $\Delta X = \frac{X - \text{center}_X}{\text{width}/2}, \quad \Delta Y = \frac{Y - \text{center}_Y}{\text{height}/2}$
|        |                                                                          |
|        v                                                                          |
|  Apply 3D Transform:                                                              |
|  - `rotateY`: $\Delta X \times 16^\circ$                                          |
|  - `rotateX`: $-\Delta Y \times 16^\circ$                                         |
|  - `transformPerspective`: $1000\text{px}$                                        |
|  - `scale`: $1.04$                                                                |
|        |                                                                          |
|        v                                                                          |
|  Shift Glare Overlay:                                                             |
|  Linear gradient angle rotates toward cursor, opacity scales with distance        |
|        |                                                                          |
|        v                                                                          |
|  On `pointerleave`: Spring Reset via `easeOutElastic(1, .6)` over 600ms           |
+-----------------------------------------------------------------------------------+
```

When the user's cursor exits the card, an elastic spring curve (`easeOutElastic(1, .6)`) simulates the natural physical snap of a real book cover settling back onto a library table.

---

## 4. Staggered Entrance Orchestration

Upon loading `website/index.html` or `website/chapters.html`, hero elements and volume cards animate into view using staggered delay timing:
```javascript
anime({
  targets: '.book-accordion, .hero-content > *',
  opacity: [0, 1],
  translateY: [24, 0],
  delay: anime.stagger(45, { start: 100 }),
  duration: 400,
  easing: 'easeOutCubic'
});
```
This staged reveal communicates visual hierarchy without delaying the Time to Interactive (TTI) metric.

---

## 5. Active Highlight Deep-Link Pulse (`active-pulse`)

When opening a chapter via a shared quote link containing `#hl-<id>` (from [[Account-Engine]]), the target highlight passage receives the `.active-pulse` class. Supported by `reader.css` and Anime.js keyframes:
1. Brightness increases to 125%.
2. Box-shadow blooms outward with the color's semantic accent glow (e.g., `rgba(245, 158, 11, 0.45)` for Golden Core).
3. Executes 3 gentle breathing cycles over 5,500ms before softly dissolving back to standard highlight opacity.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **Reader UI Engine**: [[Reader-Engine|Reader UI State & Typography Engine]]
- **Landing Page Compilation**: [[build_landing.py|Homepage, Catalog & 3D Cover Generation]]
- **Themes & Palettes**: [[Themes-and-Styling|13 Xianxia Themes & Styling]]
- **Text Selection & Modals**: [[Highlight-and-Notes-Engine|5-Color Highlighter & Deep Linking]]
- **Vault Root**: [[Home|Vault Entry Point]]
