---
title: System Architecture Overview
type: architectural-specification
tags:
  - architecture
  - topology
  - static-site-generator
  - pwa
  - cloudflare-pages
created: 2026-11-09
---

# Architecture Overview

Renegade Reader is an offline-first, static Progressive Web Application (PWA) engineered to deliver an uninterrupted, zero-latency reading experience for *Renegade Immortal* (*仙逆*) across **2,093 chapters** and **3,960,189 words**. The system couples offline Python build pipelines with Cloudflare edge hosting and a vanilla client runtime.

---

## 1. Multi-Tier Architectural Topology

The overall system is partitioned into three decoupled operational tiers:

```
+-------------------------------------------------------------------------+
|                  TIER 1: OFFLINE PYTHON BUILD PIPELINE                  |
|                                                                         |
|  [Raw EPUB Source]                                                      |
|         │                                                               |
|         ▼                                                               |
|  [[build_chapters.py]] ──▶ chapters/*.txt + website/meta/*.json         |
|         │                                                               |
|         ▼                                                               |
|  [[html_builder.py]]   ──▶ website/read/ch_*.html (2,093 pages)         |
|         │                                                               |
|         ▼                                                               |
|  [[build_landing.py]]  ──▶ website/{index,chapters,download}.html       |
|                            website/_redirects                           |
+-------------------------------------------------------------------------+
                                    │
                         wrangler pages deploy
                                    │
                                    ▼
+-------------------------------------------------------------------------+
|             TIER 2: CLOUDFLARE EDGE HOSTING & SERVERLESS               |
|                                                                         |
|  - Cloudflare Pages Global Anycast CDN (sub-50ms TTFB)                  |
|  - Edge Routing Engine: [[Clean-URL-Routing]] & website/_redirects      |
|  - Edge API Function: [[Highlights-API-Function]] (/api/highlights)     |
|      └── Bound to Cloudflare KV: env.HIGHLIGHTS_KV                      |
|  - Edge Comment Backend: Waline on Cloudflare Worker (external)         |
+-------------------------------------------------------------------------+
                                    │
                                HTTPS / SW
                                    │
                                    ▼
+-------------------------------------------------------------------------+
|               TIER 3: CLIENT BROWSER RUNTIME & PWA                      |
|                                                                         |
|  ┌────────────────────────┐         ┌────────────────────────┐          |
|  │ [[Service-Worker-PWA]] │◀───────▶│[[Offline-Storage-Manager|Offline-Storage-Mgr]]│  |
|  │ (Cache v26 Engine)     │         │ (16-Worker Pool, 57MB) │          |
|  └────────────────────────┘         └────────────────────────┘          |
|  ┌────────────────────────┐         ┌────────────────────────┐          |
|  │   [[Reader-Engine]]    │◀───────▶│  [[Themes-and-Styling]]│          |
|  │ (Typography, Drawers)  │         │  (13 Xianxia Palettes) │          |
|  └────────────────────────┘         └────────────────────────┘          |
|  ┌────────────────────────┐         ┌────────────────────────┐          |
|  │[[Highlight-and-Notes-Engine|Highlight-and-Notes]]│──▶│  [[Account-Engine]]    │          |
|  │ (5 Daoist Colors, DOM) │         │  (Dao Ladder, Profile) │          |
|  └────────────────────────┘         └────────────────────────┘          |
+-------------------------------------------------------------------------+
```

---

## 2. Core Architectural Design Decisions

### 2.1 Static Site Generation (SSG) over Server-Side Rendering (SSR)
- **Rationale**: Web novel reading is read-heavy and immutable. Once published, chapter text does not change. Pre-rendering all 2,093 chapters via [[html_builder.py]] completely eliminates origin application servers, runtime database queries, and server maintenance costs.
- **Serving Performance**: Static HTML chapters are delivered from Cloudflare Pages edge nodes with zero compute overhead, achieving Time to First Byte (TTFB) under 50ms worldwide.
- **Data Model**: Metadata contracts (`chapters.json`, `books.json`, `stats.json`) are compiled once by [[build_chapters.py]] and shared across both the build pipelines and client-side navigation drawers.

### 2.2 Framework-Less Vanilla Frontend (No React/Vue/Svelte)
- **Rationale**: Eliminating single-page application (SPA) runtime frameworks removes hundreds of kilobytes of JavaScript bundle overhead and complex virtual DOM reconciliation.
- **Implementation**: The reader UI in [[Reader-Engine]] and profile engine in [[Account-Engine]] use native ES6+, standard DOM APIs, CSS Custom Properties (`--font-size`, `--theme-accent`), and Anime.js for lightweight hardware-accelerated animations.
- **Latency Impact**: Initial script execution is near-instantaneous (under 15ms), even on low-end mobile hardware.

### 2.3 Dual-Tier Offline Architecture (Service Worker + Active Downloader)
Renegade Reader employs a complementary two-part offline caching strategy:
1. **Passive Edge Caching via [[Service-Worker-PWA]]**:
   - Implements Cache Storage version `renegade-reader-v26`.
   - Precaches 34 critical application shell files (`PRECACHE_ASSETS`).
   - Employs a strict **Cache-First** strategy for all `/read/ch_*` paths: once a chapter has been viewed or downloaded, subsequent visits are served from local disk in 0ms with zero network traffic.
   - Provides a custom offline fallback document (`OFFLINE_PAGE_HTML`) when uncached pages are requested without an internet connection.
2. **Active Batch Downloading via [[Offline-Storage-Manager]]**:
   - `window.OfflineManager` utilizes an asynchronous 16-worker pool to download all 2,093 chapters concurrently.
   - Requests browser persistence via `navigator.storage.persist()`, protecting the local library from browser cache eviction algorithms.
   - Includes predictive 8-chapter background prefetching (`prefetchUpcoming(currentNum, 8)`) as readers advance through the novel.

### 2.4 Bespoke Xianxia Markup Parser
- Standard Markdown lacks semantics for web novel tropes such as cultivation realm status windows, divine consciousness sweeps, and ancient dao chants.
- [[html_builder.py]] implements a lightweight streaming micro-parser that translates plain text tags into semantic HTML elements styled by [[Themes-and-Styling]]:
  - `+` ... `+` $\rightarrow$ `<div class="dao_window">` (Status notification)
  - `<!>` $\rightarrow$ `<div class="dao_divine">` (Heavenly dao decree)
  - `<@>` $\rightarrow$ `<div class="dao_mantra">` (Daoist mantra)
  - `<#>` $\rightarrow$ `<div class="dao_slaughter">` (Killing intent / Ji Realm strike)
  - `<&>` $\rightarrow$ `<div class="dao_quote">` (Philosophical enlightenment quote)
  - `<?>` $\rightarrow$ `<div class="dao_note">` (Translator/author footnote)
  - `***` or `---` $\rightarrow$ `<hr class="dao_divider">` (Atmospheric scene break)
- See [[Custom-Markup-Tags]] for the complete specification.

### 2.5 Hybrid Serverless Edge Synchronization
- User highlights and personal enlightenment notes are authored in the client via [[Highlight-and-Notes-Engine]].
- Storage follows a local-first pattern:
  - **Local Source of Truth**: All highlights and reading positions are saved synchronously to `localStorage` (`renegade_highlights` and `renegade_last_read`).
  - **Edge Persistence**: If authenticated via Waline, highlights sync asynchronously to Cloudflare KV through [[Highlights-API-Function]].
  - **Fault Tolerance**: When running locally or when `env.HIGHLIGHTS_KV` is unbound, the endpoint returns `{ status: "local_only" }` with HTTP 200, preventing UI errors and allowing the application to function autonomously without cloud infrastructure.

---

## 3. Security, Privacy & Integrity Boundaries

1. **Telemetry Sanitization**:
   The Waline discussion integration in [[Waline-Integration]] monkey-patches `window.fetch` to strip commenter IP addresses (`addr`), operating systems (`os`), and browser versions (`browser`) from comment responses before rendering them in the DOM.
2. **Bearer Authentication**:
   Cloud highlight updates to `/api/highlights` require an active Waline session Bearer token, preventing unauthorized writes.
3. **Private Note Protection**:
   The GET endpoint supports a `?public=true` filter that automatically omits notes where `isPublic === false`, preserving reader privacy on public profile pages.
4. **Link & Graph Integrity**:
   The entire system specification and documentation graph is audited using [[Verification-Methodology]] (`scripts/verify_vault.py`), guaranteeing zero broken links and 100% graph connectivity.

---

## 4. Performance Profile & Resource Budget

| Subsystem | Metric | Target | Realized |
| :--- | :--- | :--- | :--- |
| **Edge TTFB** | Cloudflare Pages CDN | < 100 ms | ~35 ms |
| **Local Cache Read** | Service Worker Cache-First | < 5 ms | 0 ms (memory/disk) |
| **Full Novel Download** | 2,093 HTML Chapters | < 100 MB | ~57 MB total |
| **Worker Concurrency** | Offline Download Pool | 16 workers | 16 parallel tasks |
| **CSS Footprint** | Complete 13 Themes | < 50 KB | 28 KB (`themes.css`) |
| **JavaScript Runtime**| Reader Core Engine | < 100 KB | 42 KB (`reader.js`) |

---

## Navigation
- Return to Root Entry Point: [[Home]]
- Back to Meta Index: [[00-Meta/Home]]
- Next in Meta: [[Data-Flow-Pipeline]]
- Related Specifications:
  - Build Tier: [[Build-Pipeline-MOC]] | [[build_chapters.py]] | [[html_builder.py]]
  - Frontend Tier: [[Frontend-Engine-MOC]] | [[Reader-Engine]] | [[Service-Worker-PWA]]
  - Edge Tier: [[Edge-Architecture-MOC]] | [[Highlights-API-Function]] | [[Clean-URL-Routing]]
  - Novel Canon: [[Novel-Structure-MOC]] | [[Canonical-Volumes]] | [[Cultivation-Realms-Model]]
  - Manifests: [[Configuration-MOC]] | [[package.json]] | [[Web-App-Manifest]]
