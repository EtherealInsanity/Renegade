---
title: Renegade Reader Knowledge Vault
type: root-moc
tags:
  - moc
  - root
  - documentation
  - architecture
created: 2026-11-09
---

# Renegade Reader Knowledge Vault

Welcome to the central knowledge repository and architectural documentation for **Renegade Reader** (仙逆阅读器) — a static, zero-latency, offline-first Progressive Web Application (PWA) designed for reading the legendary xianxia web novel *Renegade Immortal* (*仙逆*) by Er Gen (耳根).

The system catalogs **2,093 chapters** across **13 canonical volumes**, encompassing **3,960,189 words** with an immersive cultivator-centric reading interface, dual-tier offline storage engine, bespoke xianxia markup renderer, and Cloudflare Edge synchronization.

---

## Vault Architecture & Maps of Content (MOCs)

This Obsidian vault forms an interconnected knowledge graph with dense bidirectional wikilinks. Navigate the system through the six primary architectural domains:

```
                                  [[Home]]
                                     |
    +---------------+----------------+---------------+---------------+
    |               |                |               |               |
[[00-Meta/Home]] [[Build-Pipeline-MOC]] [[Frontend-Engine-MOC]] [[Edge-Architecture-MOC]] [[Novel-Structure-MOC]] [[Configuration-MOC]]
    |               |                |               |               |               |
 Meta & Specs    Python Builders   Reader & PWA    Cloudflare Edge  Canon & Realms  Config & Env
```

### 1. [[00-Meta/Home|00-Meta: System Specifications & Philosophy]]
The foundational meta-layer defining system design, architectural topology, and cross-cutting standards:
- [[Architecture-Overview]] — Multi-tier static-first architecture, edge compute integration, and PWA resilience.
- [[Data-Flow-Pipeline]] — End-to-end data processing lifecycle from raw EPUB to DOM rendering and KV sync.
- [[Glossary]] — Canonical lexicon of cultivation terms (Ji Realm, Daoist ranks) and technical systems.
- [[Verification-Methodology]] — Automated test suites, graph validation engines, and link integrity verification.

### 2. [[Build-Pipeline-MOC|01-Build-Pipelines: Static Compilation Engine]]
The offline Python build chain transforming source EPUB artifacts into static web assets:
- [[build_chapters.py]] — Chapter extraction, missing title recovery, regex typo sanitization, and metadata generation.
- [[html_builder.py]] — Static reader page compiler, navigation linker, and xianxia markup parser.
- [[build_landing.py]] — Homepage generator, volume catalog builder, EPUB SHA-256 verification, and clean routes.
- [[Custom-Markup-Tags]] — Formal grammar and DOM mapping for `+`, `<!>`, `<@>`, `<#>`, `<&>`, `<?>`, and `***`.
- [[EPUB-Extraction-Pipeline]] — Raw EPUB archive structure, OPF metadata, NCX manifests, and XHTML parsing.
- [[Chapter-Index-Nuances]] — Translation anomalies: duplicate chapter IDs (717, 975, 1022, 1740) and Postscript Ch. 2093.

### 3. [[Frontend-Engine-MOC|02-Frontend-Engine: Client Reader & PWA]]
Vanilla JavaScript (ES6+), CSS custom property styling, and offline client systems:
- [[Reader-Engine]] — Typography engine, local state, responsive drawers, gestures, and keyboard navigation.
- [[Themes-and-Styling]] — 13 Xianxia themes (Slaughter, Bead, Ancient God, etc.) and CSS variable design tokens.
- [[Account-Engine]] — Cultivator profile dashboard, Dao progression ladder, avatar management, and JSON backup.
- [[Highlight-and-Notes-Engine]] — 5-color Daoist text highlighting, cross-node DOM wrapping, note modal, and deep linking (`#hl-*`).
- [[Offline-Storage-Manager]] — 16-worker concurrent batch downloader, 8-chapter predictive prefetch, and storage persistence.
- [[Service-Worker-PWA]] — Service Worker v26 engine, 34-asset precache, Cache-First chapter strategy, and offline fallback.
- [[AnimeJS-Micro-Interactions]] — 3D cover tilt, hero entrance staging, and smooth reading progress bar interpolation.
- [[Waline-Integration]] — Cloudflare Worker backend comments, 5-tier cultivator hierarchy, and privacy fetch interceptor.

### 4. [[Edge-Architecture-MOC|03-Backend-and-Edge: Cloudflare Serverless]]
Cloudflare Pages, edge functions, and routing infrastructure:
- [[Highlights-API-Function]] — `/api/highlights` serverless endpoint backed by Cloudflare KV with local-only fallback.
- [[Cloudflare-Pages-Hosting]] — Static deployment topology, edge CDN caching, and build commands.
- [[Clean-URL-Routing]] — Extensionless URLs, `_redirects` 301 mappings, and directory index patterns.
- [[Environment-Variables-and-Bindings]] — Edge KV namespace bindings (`HIGHLIGHTS_KV`) and external CDN dependencies.

### 5. [[Novel-Structure-MOC|04-Novel-Structure: Canonical Lore & Schemas]]
Novel metadata, narrative structure, and cultivation models:
- [[Canonical-Volumes]] — Comprehensive analysis of Books 1 through 13: chapter boundaries, word counts, and plot arcs.
- [[Cultivation-Realms-Model]] — 4-Step / 24-Realm ladder (Qi Condensation to Heaven Trampling Sovereign).
- [[Novel-Metadata-Schemas]] — Formal JSON specifications for `chapters.json`, `books.json`, and `stats.json`.

### 6. [[Configuration-MOC|05-Configuration: Project Manifests]]
Repository build scripts, application manifests, and client schemas:
- [[package.json]] — Monorepo orchestration scripts (`npm run build`, `npm run dev`, `npm run deploy`).
- [[Web-App-Manifest]] — PWA configuration (`manifest.webmanifest`), standalone display, icons, and shortcuts.
- [[Reader-Settings-Schema]] — LocalStorage key dictionary and client state persistence schemas.

---

## System Architecture Summary

```
[Raw EPUB / Source Texts]
          │
          ▼
┌────────────────────────────────────────────────────────┐
│               Python Build Pipelines                  │
│  ┌───────────────────────┐   ┌──────────────────────┐  │
│  │   build_chapters.py   │──▶│   html_builder.py    │  │
│  └───────────────────────┘   └──────────────────────┘  │
│             │                            │             │
│             ▼                            ▼             │
│   website/meta/*.json            website/read/ch_*.html│
│             │                                          │
│             ▼                                          │
│  ┌───────────────────────┐                             │
│  │   build_landing.py    │                             │
│  └───────────────────────┘                             │
│             │                                          │
│             ▼                                          │
│   website/{index,chapters,download}.html               │
└────────────────────────────────────────────────────────┘
          │
          ▼
┌────────────────────────────────────────────────────────┐
│              Cloudflare Pages Hosting                  │
│   - Global CDN Edge Distribution (sub-50ms TTFB)       │
│   - Clean Routing via _redirects & Directory Indexes   │
│   - Edge Function: functions/api/highlights.js         │
└────────────────────────────────────────────────────────┘
          │
          ▼
┌────────────────────────────────────────────────────────┐
│               Client Browser Runtime                   │
│  ┌───────────────────────┐   ┌──────────────────────┐  │
│  │   Service Worker v26  │◀──│   OfflineManager     │  │
│  │   (Cache-First /read/)│   │   (16 Worker Pool)   │  │
│  └───────────────────────┘   └──────────────────────┘  │
│  ┌───────────────────────┐   ┌──────────────────────┐  │
│  │     Reader Engine     │◀─▶│   13 Xianxia Themes  │  │
│  │ (Typography & Gestures)│  │   (themes.css)       │  │
│  └───────────────────────┘   └──────────────────────┘  │
│  ┌───────────────────────┐   ┌──────────────────────┐  │
│  │  Highlighter & Notes  │──▶│  Cloudflare KV Sync  │  │
│  └───────────────────────┘   └──────────────────────┘  │
└────────────────────────────────────────────────────────┘
```

---

## Key Performance & Design Metrics

| Metric | Measured Value | Architectural Enabler |
| :--- | :--- | :--- |
| **Total Chapters** | 2,093 chapters | `website/meta/chapters.json` via [[build_chapters.py]] |
| **Canonical Books** | 13 volumes | [[Canonical-Volumes]] |
| **Total Word Count** | 3,960,189 words | Word tokenizer benchmark in [[build_chapters.py]] |
| **Static Cache Latency** | 0 ms | Service Worker v26 Cache-First strategy in [[Service-Worker-PWA]] |
| **Offline Library Size** | ~57 MB (2,093 HTML files) | 16-worker batch pool in [[Offline-Storage-Manager]] |
| **Client Framework Overhead**| 0 KB (Zero Frameworks) | Vanilla ES6+ & CSS Custom Properties in [[Reader-Engine]] |
| **Thematic Palettes** | 13 Xianxia themes | Tokenized theme variables in [[Themes-and-Styling]] |
| **Verification Pass Rate** | 100% (0 broken links) | Automated graph verification via [[Verification-Methodology]] |

---

## Quick Navigation Links

- Return to Root Entry Point: [[Home]]
- Go to Meta Map of Content: [[00-Meta/Home]]
- Jump to System Architecture: [[Architecture-Overview]]
- Explore Python Build Pipelines: [[Build-Pipeline-MOC]]
- Review Canonical Novel Structure: [[Novel-Structure-MOC]]
- Inspect Client Frontend Engine: [[Frontend-Engine-MOC]]
- Check Edge Backend & Cloudflare Functions: [[Edge-Architecture-MOC]]
- Examine Configuration Manifests: [[Configuration-MOC]]
