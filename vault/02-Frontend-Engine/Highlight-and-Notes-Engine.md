---
title: Cultivator Highlight & Notes Engine
tags:
  - frontend
  - reader
  - highlights
  - notes
  - sync
---

# Cultivator Highlight & Notes Engine

The **Cultivator Highlight & Notes Engine** (`website/assets/reader.js:148-626` and `website/assets/reader.css`) delivers in-text annotation capabilities within [[Home|Renegade Reader]]. Designed with 5 Daoist cultivation colors, the system features floating selection toolbars, cross-node DOM wrapping fallbacks, enlightenment note modals, smooth deep-linking (`#hl-<id>`), resilient `TreeWalker` DOM restoration, and bidirectional cloud synchronization with Cloudflare KV via [[Highlights-API-Function]].

---

## 1. Selection Event Flow & Floating Toolbar

Text selections within the chapter reading area are monitored through a debounced event pipeline:

```
+-----------------------------------------------------------------------------------+
|                        SELECTION & TOOLBAR EVENT PIPELINE                         |
+-----------------------------------------------------------------------------------+
|  [User Selects Text]                                                              |
|        |                                                                          |
|        v                                                                          |
|  Event Triggers: `selectionchange` (document), `mouseup` / `touchend` (.chapter-body)
|        |                                                                          |
|        v                                                                          |
|  Debounce Guard: 120ms (`handleSelectionCheck`)                                   |
|        |                                                                          |
|        +---> Text Length < 2 chars? -------------> [Hide Floating Toolbar]        |
|        +---> Selection outside .chapter-body? ----> [Hide Floating Toolbar]       |
|        v                                                                          |
|  [Show Floating Toolbar]                                                          |
|  - Clamped to viewport boundaries (`barWidth = 280px`, `scrollY` offset)          |
|  - 5 Cultivation Color Dots (Gold, Jade, Crimson, Spirit, Purple)                 |
|  - Actions: "Note", "Copy", "Dismiss"                                             |
+-----------------------------------------------------------------------------------+
```

### Viewport Boundary Clamping
To prevent floating controls from clipping off the top or right edges on mobile screens, the positioning coordinates are clamped:

```javascript
// reader.js:275-298
const rect = range.getBoundingClientRect();
const barWidth = 280;
let left = rect.left + (rect.width / 2) - (barWidth / 2);
left = Math.max(12, Math.min(window.innerWidth - barWidth - 12, left));
let top = rect.top - 54 + window.scrollY;
if (rect.top < 60) {
  top = rect.bottom + 10 + window.scrollY; // Flip below selection if too close to ceiling
}
```

---

## 2. The 5-Color Daoist Cultivation Palette

Highlights are styled with Daoist spiritual themes, utilizing semantic CSS variables declared in `themes.css` and `reader.css`:

| Color Key | Spiritual Dao Meaning | CSS Border Token | Background Fill | Semantic Usage |
| :--- | :--- | :--- | :--- | :--- |
| `gold` | Golden Core (Dan Core) | `--hl-gold-border: #f59e0b` | `rgba(245, 158, 11, 0.28)` | General insights, core realizations, breakthroughs |
| `jade` | Jade Wood (Spiritual Herbal Qi)| `--hl-jade-border: #10b981` | `rgba(16, 185, 129, 0.28)` | Romantic memories, Li Muwan, alchemy, spiritual medicine |
| `crimson` | Slaughter Red (Ji Realm) | `--hl-crimson-border: #ef4444` | `rgba(239, 68, 68, 0.28)` | Killing intent, domain clashes, Teng family vengeance |
| `spirit` | Spirit Blue (Cosmic Soul) | `--hl-spirit-border: #06b6d4` | `rgba(6, 182, 212, 0.28)` | Ancient God lineage, celestial spells, starry void |
| `purple` | Purple Mist (Cloud Sea Dao) | `--hl-purple-border: #a855f7` | `rgba(168, 85, 247, 0.28)` | Philosophical musings, karma, life & death comprehension |

---

## 3. DOM Wrapping Architecture & Fallback Strategy

Wrapping arbitrary user selections into valid DOM marks without corrupting neighboring HTML elements requires a resilient two-tier strategy:

```
+-----------------------------------------------------------------------------------+
|                        DOM WRAPPING STRATEGY DECISION TREE                        |
+-----------------------------------------------------------------------------------+
|  Active Selection Range                                                           |
|        |                                                                          |
|        v                                                                          |
|  [Primary Attempt: activeSelectionRange.surroundContents(mark)]                   |
|        |                                                                          |
|        +--- SUCCESS ---> Attach Click Listeners -> Save LocalStorage              |
|        |                                                                          |
|        +--- THROWS InvalidStateError / DOMException (cross-node boundary)?        |
|                    |                                                              |
|                    v                                                              |
|              [Fallback: wrapRangeCrossNode(range, hlObj)]                         |
|              - Extracts text fragment via `range.extractContents()`               |
|              - Appends fragment inside `<mark>` tag                               |
|              - Re-inserts `<mark>` into range via `range.insertNode(mark)`        |
+-----------------------------------------------------------------------------------+
```

Each generated highlight is represented as:
```html
<mark class="renegade-highlight color-gold has-note" 
      data-hl-id="hl_1731174000123_x7y9z" 
      data-color="gold" 
      tabindex="0" 
      title="Click to view enlightenment note">
  Wang Lin took a deep breath, his eyes radiating cold slaughter.
</mark>
```

---

## 4. Enlightenment Note Modal & Deep Linking

### Enlightenment Note Modal (`#hl-note-modal-overlay`)
Clicking any highlight or pressing `Enter` when focused opens the singleton note modal:
- **Passage Citation**: Renders the quoted novel text in a stylized blockquote (`#hl-modal-quote`).
- **Insight Textarea**: An auto-focused textarea (`#hl-modal-textarea`) for recording cultivation realizations.
- **Color Switcher**: Interactive color picker dots allowing users to recolor the highlight in place.
- **Privacy Toggle**: A checkbox (`#hl-modal-public`) controlling whether the annotation is published on the user's public cultivator profile (`/account?user=<nick>`).
- **Deletion**: Unwraps the `<mark>` tag, restores original text nodes, and deletes the record from `localStorage` and cloud KV.

### Deep Linking & Glow Animation (`handleDeepLinkAnchor`)
When a user clicks a shared quote or bookmark link containing `#hl-<id>`:
1. `handleDeepLinkAnchor()` parses the hash identifier.
2. Locates `mark[data-hl-id="<id>"]` and invokes:
   ```javascript
   mark.scrollIntoView({ behavior: 'smooth', block: 'center' });
   ```
3. Injects the `.active-pulse` CSS animation class, which executes a 3-stage pulse of brightness and glowing box-shadow for 5.5 seconds, powered by [[AnimeJS-Micro-Interactions]].

---

## 5. TreeWalker DOM Restoration on Page Load

Because chapters are served as static HTML files without server-side mark injection, highlights must be rehydrated on page load via `restoreHighlightsForChapter(chapterNum)`:

```
+-----------------------------------------------------------------------------------+
|                          HIGHLIGHT REHYDRATION LIFECYCLE                          |
+-----------------------------------------------------------------------------------+
|  1. Read stored highlights from `localStorage.getItem('renegade_highlights')`      |
|  2. Filter highlights matching current chapter number                             |
|  3. Locate target paragraph:                                                      |
|     - Primary: Cached `hl.paragraphIndex`                                         |
|     - Fallback: Full-text substring search across all `<p>` in `.chapter-body`    |
|  4. Initialize `document.createTreeWalker(targetP, NodeFilter.SHOW_TEXT, null)`   |
|  5. Match text node containing `hl.text` substring                                |
|  6. Construct `Range`, wrap into `<mark>`, and attach modal event listeners       |
|  7. Invoke `handleDeepLinkAnchor()` if URL hash matches `#hl-*`                   |
+-----------------------------------------------------------------------------------+
```

This TreeWalker-based approach ensures that DOM layouts remain pristine and never break across different browser rendering engines.

---

## 6. Cloud Persistence & Global API

When user annotations are created, edited, or deleted, `saveStoredHighlights` dispatches a cloud synchronization request via [[Highlights-API-Function]]:

```javascript
// reader.js:174-197
async function syncHighlightsToCloud(highlights) {
  const walineUserRaw = localStorage.getItem('WALINE_USER');
  let token = '';
  if (walineUserRaw) {
    try { token = JSON.parse(walineUserRaw).token || ''; } catch (_) {}
  }
  if (!token) return; // Unauthenticated guest: local-only mode

  await fetch('/api/highlights', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({ highlights })
  });
}
```

### Global Client Interface
The engine exports a global interface for use by [[Account-Engine]] and browser extensions:
```javascript
window.RenegadeHighlights = {
  getAll: getStoredHighlights,
  saveAll: saveStoredHighlights,
  sync: syncHighlightsToCloud
};
```

---

## 7. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **Reader Core Engine**: [[Reader-Engine|Reader UI & Interaction Specification]]
- **Account Dashboard**: [[Account-Engine|Cultivator Account & Profile Engine]]
- **Cloud Persistence**: [[Highlights-API-Function|Cloudflare Pages Highlights API]]
- **Storage Specification**: [[Reader-Settings-Schema|LocalStorage Schema Specification]]
- **Visual Pulse Effects**: [[AnimeJS-Micro-Interactions|Anime.js Animations & Pulses]]
- **Color Theming**: [[Themes-and-Styling|13 Xianxia Themes & Styling]]
- **Vault Root**: [[Home|Vault Entry Point]]
