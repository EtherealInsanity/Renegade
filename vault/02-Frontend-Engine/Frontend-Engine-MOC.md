---
title: Frontend Engine Map of Content
tags:
  - moc
  - frontend
  - architecture
  - pwa
  - ui
---

# Frontend Engine Map of Content

The **Frontend Engine** of [[Home|Renegade Reader]] is a zero-latency, framework-less Progressive Web Application (PWA) client engineered specifically for reading the 2,093 chapters, 13 canonical volumes, and 3,960,189 words of *Renegade Immortal (仙逆)* by Er Gen. It is architected entirely in vanilla ES6+ JavaScript, CSS custom properties, and [[AnimeJS-Micro-Interactions|Anime.js]], completely omitting client-side frameworks such as React, Vue, or Angular to maintain sub-millisecond render times, instant DOM hydration, and full offline autonomy.

---

## Architectural Philosophy & Core Pillars

The frontend architecture is organized around four foundational principles:

```
+-----------------------------------------------------------------------------------+
|                           RENEGADE READER CLIENT ENGINE                           |
+-----------------------------------------------------------------------------------+
|  1. Framework-Free Core       2. Dual Offline Engine      3. Cultivator UI        |
|  - Vanilla ES6+ Execution     - PWA Service Worker (v26)  - 13 Xianxia Themes     |
|  - Zero Bundle Bloat          - 16-Worker Cache Storage   - 5-Color Dao Highlights|
|  - Sub-millisecond Rendering  - 8-Chapter Lookahead       - Enlightenment Notes   |
+-------------------------------+---------------------------+-----------------------+
|  4. Edge Serverless Sync      5. Community & Discussion   6. State Engine         |
|  - Cloudflare KV Persistence  - Waline Cloudflare Worker  - Pure LocalStorage     |
|  - Bearer Token Verification  - 5-Tier Dao Hierarchy      - Portable JSON Backup  |
|  - Graceful Local Fallback    - Client Telemetry Stripping- Zero Cookies Required |
+-----------------------------------------------------------------------------------+
```

1. **Zero-Latency Static Hydration**: Reader HTML files are pre-compiled offline by [[html_builder.py]] and served directly from edge caches. The client JavaScript (`reader.js`) enhances the static DOM progressively without rewriting or re-rendering chapter paragraphs.
2. **Dual-Tier Offline Durability**: Combines passive caching via the PWA Service Worker ([[Service-Worker-PWA]]) with active, concurrent multi-worker batch downloading via the Offline Storage Manager ([[Offline-Storage-Manager]]), backing all 2,093 chapters into the browser's Cache Storage API.
3. **Immersive Xianxia User Experience**: Employs 13 atmospheric color palettes rooted in the novel's core cultivation domains ([[Themes-and-Styling]]), a 5-color Daoist text selection and note system ([[Highlight-and-Notes-Engine]]), smooth Anime.js micro-interactions ([[AnimeJS-Micro-Interactions]]), and a 4-tier / 24-realm Daoist progress ladder ([[Account-Engine]]).
4. **Privacy-Preserving Edge Integrations**: Integrates with Cloudflare serverless KV storage for cloud highlights sync ([[Highlights-API-Function]]) and a dedicated Cloudflare Worker for community discussions ([[Waline-Integration]]), actively stripping client IP, browser, and OS telemetry at the browser network boundary.

---

## Component Inventory & Documentation Index

| Component Document | Primary Source File(s) | Architectural Role | Core Technical Focus |
| :--- | :--- | :--- | :--- |
| [[Reader-Engine]] | `website/assets/reader.js`<br>`website/assets/reader.css` | Reader UI State & Interaction Engine | Typography custom properties, drawer navigation, live search, touch gestures, keyboard shortcuts |
| [[Themes-and-Styling]] | `website/assets/themes.css` | Xianxia Theming & Typography | 13 cultivation palettes, CSS variables, ORV-style callout blocks, responsive geometries |
| [[Account-Engine]] | `website/assets/account.js`<br>`website/assets/account.css` | Cultivator Account & Dao Progression | 4-Step/24-Realm ladder, reading progress aggregator, avatar manager, JSON backup/restore |
| [[Highlight-and-Notes-Engine]] | `website/assets/reader.js`<br>`website/assets/reader.css` | In-Reader Highlighting & Notes | 5 Daoist color tokens, cross-node DOM wrapping fallback, note modal, `#hl-<id>` deep linking |
| [[Offline-Storage-Manager]] | `website/assets/offline-sync.js` | Full-Library Offline Downloader | 16-worker pool, Cache Storage API, persistent storage mode, 8-chapter predictive prefetch |
| [[Service-Worker-PWA]] | `website/sw.js` | PWA Engine v26 & Caching Layer | 34 precached assets, Cache-First chapter strategy, Network-First shell, offline fallback page |
| [[AnimeJS-Micro-Interactions]] | `website/assets/anime.min.js`<br>`website/assets/landing.css` | Micro-Interactions & Transitions | Progress bar interpolation, 3D landing cover tilt, drawer sliding, active pulse highlights |
| [[Waline-Integration]] | `website/assets/waline-config.js`<br>`website/assets/waline.css` | Cloudflare Worker Discussions | 5-tier cultivator role resolver, fetch privacy interceptor, SQLite null ID patch, profile preview |

---

## Inter-System Data Flow & State Lifecycle

```
+-----------------------------------------------------------------------------------+
|                              CLIENT STATE ARCHITECTURE                            |
+-----------------------------------------------------------------------------------+
                                        |
       +--------------------------------+-------------------------------+
       |                                |                               |
       v                                v                               v
+------------------+          +-------------------+           +-------------------+
|  localStorage    |          |   Cache Storage   |           |  Cloudflare Edge  |
|  - Settings      |          |   (v26 Engine)    |           |  - /api/highlights|
|  - Highlights    |          |  - 34 Shell Assets|           |  - Waline Worker  |
|  - Last Read     |          |  - 2,093 Chapters |           |  - Static Assets  |
|  - Waline Token  |          |  - Dual Clean URLs|           |                   |
+------------------+          +-------------------+           +-------------------+
       ^                                ^                               ^
       |                                |                               |
       +================================+===============================+
                                        |
                             +--------------------+
                             | [[Reader-Engine]]  |
                             | DOM & Event Router |
                             +--------------------+
```

All persistent client settings and reading states are governed strictly by schema contracts documented in [[Reader-Settings-Schema]], ensuring complete compatibility with exportable JSON archives and future edge synchronization.

---

## Cross-Section Connectivity & Architectural Links

- **Parent Index**: [[Home|Vault Master Index]]
- **Edge Backend Tier**:
  - [[Edge-Architecture-MOC|Edge Compute & Hosting Architecture]]
  - [[Highlights-API-Function|Serverless Highlights KV Function]]
  - [[Clean-URL-Routing|Edge URL Normalization & Redirects]]
  - [[Environment-Variables-and-Bindings|Environment Variables, Bindings & Storage Catalog]]
- **Python Build Pipeline Tier**:
  - [[Build-Pipeline-MOC|Build Pipelines Master MOC]]
  - [[html_builder.py|Static HTML Chapter Compiler & Tag Parser]]
  - [[build_landing.py|Homepage, Catalog & Clean Route Generator]]
  - [[Custom-Markup-Tags|Cultivation Markup Language Specification]]
- **Novel Metadata & Lore**:
  - [[Novel-Structure-MOC|Novel Structure & Canonical Volumes MOC]]
  - [[Canonical-Volumes|13 Canonical Books Breakdown]]
  - [[Cultivation-Realms-Model|The 4-Step Dao Cultivation Ladder]]
- **System Configuration**:
  - [[Configuration-MOC|Configuration Master MOC]]
  - [[Web-App-Manifest|PWA Web App Manifest Specification]]
  - [[package.json|Monorepo Build & Deployment Scripts]]
