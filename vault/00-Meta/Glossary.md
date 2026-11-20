---
title: System & Xianxia Universe Glossary
type: glossary
tags:
  - glossary
  - terminology
  - xianxia
  - architecture
created: 2026-11-09
---

# System & Xianxia Universe Glossary

This glossary provides definitions for both the domain lore of Er Gen's *Renegade Immortal* (*仙逆*) and the technical architecture supporting the Renegade Reader application.

---

## 1. Xianxia & Novel Lore Terminology

### Cultivation Steps (修真境界步)
The universal progression model governing immortals in the novel, detailed in [[Cultivation-Realms-Model]]:
- **1st Step: Mortal to Immortal (第一步)**: Spans chapters 1 through 880 across Books 1 through 6. The transition from a mortal human to an immortal being possessing domain enlightenment. Sub-realms: Qi Condensation, Foundation Establishment, Core Formation, Nascent Soul, Soul Formation, Soul Transformation, Ascendant, and Half-Step Yin-Yang.
- **2nd Step: Domain & Nirvana (第二步)**: Spans chapters 881 through 1660 across Books 7 through 10. The mastery of domains, origin energy, and surviving heavenly decay. Sub-realms: Nirvana Scryer, Nirvana Cleanser, Nirvana Shatterer, and the Five Heavenly Deva Blights.
- **3rd Step: Void & Essences (第三步)**: Spans chapters 1661 through 2060 across Books 11 through 12. Cultivating esoteric Dao Essences and surviving universal tribulations. Sub-realms: Nirvana Void, Spirit Void, Arcane Void, Void Tribulant (9 Calamity Trials), and Half-Step Heaven Trampling.
- **4th Step: Heaven Trampling (第四步)**: Spans chapters 2061 through 2088 in Book 13. Breaking beyond the boundaries of heaven and earth by walking the Nine Bridges of Heaven Trampling to become a Heaven Trampling Sovereign.

### Core Lore Entities & Concepts
- **Wang Lin (王林)**: The protagonist of *Renegade Immortal*. Known by many titles: Tieshu (Iron Pillar), Slaughter Star, Vermilion Bird Divine Emperor, White-Haired Daoist, and Sovereign of Heaven Trampling.
- **Ji Realm (极境)**: A rare, terrifying mutation of divine sense obtained by surviving the limits of a realm. Possesses absolute instant-kill power against cultivators of equal or lower cultivation, but prevents standard realm breakthrough unless severed. Inspires the default `slaughter` theme in [[Themes-and-Styling]].
- **Heaven Defying Bead (天逆珠)**: The supreme treasure found by Wang Lin in Chapter 1. Provides a time-dilated spiritual cultivation space and requires elemental essence (Water, Fire, Earth, Wood, Metal) to awaken. Inspires the `bead` theme.
- **Slaughter Domain (杀戮意境)**: Wang Lin's primary domain formed from karmic slaughter, crystallized through millions of slain foes and symbolized by the crimson slaughter lightning tag `<#>` in [[Custom-Markup-Tags]].
- **Royal Ancient God (皇族古神)**: An ancient celestial race of immense physical might. Wang Lin inherits the royal bloodline of the 8-star Ancient God Tu Si, unlocking ancient god stars on his glabella. Inspires the `ancient-god` theme.
- **Tuo Sen (拓森)**: The primal malevolent avatar of Tu Si that battles Wang Lin for control of the Ancient God inheritance. Typo normalized in [[build_chapters.py]].
- **Li Muwan (李慕婉)**: Wang Lin's beloved alchemy master and wife, whose soul Wang Lin spends thousands of years defying heaven to resurrect. Inspires the `medicine-pavilion` theme.
- **Heavenly Deva Blights (天人五衰)**: Five physical, spiritual, and dao decay tribulations suffered by 2nd Step cultivators: Flesh & Blood Decline, Origin & Bones Decline, Origin Soul Decline, Dao Heart Decline, and Life Decline. Documented in [[Cultivation-Realms-Model]].

---

## 2. Technical Architecture Terminology

### Build Pipelines & Static Compilation
- **Static Site Generator (SSG)**: The compilation pattern employed by [[build_chapters.py]], [[html_builder.py]], and [[build_landing.py]] to emit pre-rendered HTML files into `website/`, eliminating server-side rendering latency.
- **Micro-Format Xianxia Markup**: A lightweight inline syntax parsed by [[html_builder.py]] that compiles plain-text tags (`+`, `<!>`, `<@>`, `<#>`, `<&>`, `<?>`, `***`) into semantic DOM elements. Documented in [[Custom-Markup-Tags]].
- **Reading Time Benchmark (250 WPM)**: The standard reading speed formula calculated by [[build_chapters.py]] using integer ceiling division: $\max(1, \lfloor(\text{word\_count} + 249) / 250\rfloor)$.
- **Duplicate Chapter IDs**: A source translation anomaly where four chapter numbers (717, 975, 1022, 1740) were split into sub-parts, resolved in [[Chapter-Index-Nuances]].
- **Volume Mappings (`CANONICAL_BOOKS`)**: The 13 canonical volumes defining the novel's arc in [[Canonical-Volumes]].

### Frontend & Offline Engine
- **Progressive Web App (PWA)**: Web applications leveraging modern browser APIs to deliver native app-like capabilities, configured via [[Web-App-Manifest]].
- **Service Worker (v26)**: A background worker script (`website/sw.js`) operating as a network proxy. Employs a **Cache-First** strategy for chapter documents and precaches 34 core assets. Documented in [[Service-Worker-PWA]].
- **Offline Storage Manager (`OfflineManager`)**: The client-side orchestration engine in `website/assets/offline-sync.js` that manages a 16-worker download pool to store all 2,093 chapters (~57 MB) locally. Documented in [[Offline-Storage-Manager]].
- **Storage Persistence (`navigator.storage.persist()`)**: A browser API call requesting permission to bypass automated cache eviction algorithms under disk pressure.
- **Daoist Highlighting Engine**: In-reader DOM text selection and wrapping supporting 5 cultivation colors (`gold`, `jade`, `crimson`, `spirit`, `purple`) with deep linking `#hl-<id>`. Documented in [[Highlight-and-Notes-Engine]].
- **CSS Custom Properties Engine**: Dynamic theming engine in [[Themes-and-Styling]] supporting 13 Xianxia palettes via `[data-theme="..."]` attributes.

### Edge Compute & Hosting
- **Cloudflare Pages**: Static edge hosting providing global CDN delivery and automated git deployments. Documented in [[Cloudflare-Pages-Hosting]].
- **Cloudflare Pages Functions**: Serverless edge compute runtime mounted at `functions/api/highlights.js` handling highlight retrieval and persistence. Documented in [[Highlights-API-Function]].
- **KV Namespace Binding (`HIGHLIGHTS_KV`)**: Cloudflare's globally distributed key-value storage used by `/api/highlights`.
- **Graceful Local-Only Degradation**: The architecture whereby `/api/highlights` returns HTTP 200 `{ status: "local_only" }` when KV bindings are absent, allowing `localStorage` to function as the sole store without runtime errors.
- **Clean URL Architecture**: Serving extensionless paths (`/chapters`, `/download`, `/account`) using `website/_redirects` 301 mappings and directory `index.html` mirrors. Documented in [[Clean-URL-Routing]].
- **Waline Cultivator Hierarchy**: A 5-tier role resolver (`Heavenly Dao`, `Guardian`, `Elder`, `Daoist`, `Wandering Cultivator`) mapped in [[Waline-Integration]].

### Knowledge Graph & Verification
- **Obsidian Wikilink (`[[TargetNote]]`)**: Markdown syntax for bidirectional note linkage, supporting aliases (`[[TargetNote|Alias]]`) and section anchors (`[[TargetNote#Heading]]`).
- **In-Degree / Out-Degree**: The count of incoming and outgoing links to a note. The vault requires $\text{In-Degree} \ge 1$ and $\text{Out-Degree} \ge 1$ for all content notes.
- **Orphan Note**: A note lacking either inbound or outbound connections.
- **Weakly Connected Components (WCC)**: Connected subgraphs when treating directed links as bidirectional edges. The vault must have exactly 1 WCC.
- **Strongly Connected Components (SCC)**: Subgraphs where every note can reach every other note via directed links, computed via Tarjan's algorithm in [[Verification-Methodology]].

---

## Navigation
- Return to Vault Root: [[Home]]
- Back to Meta Index: [[00-Meta/Home]]
- Previous: [[Data-Flow-Pipeline]]
- Next: [[Verification-Methodology]]
- Related Deep Dives:
  - Xianxia Realms: [[Cultivation-Realms-Model]]
  - Canonical Volumes: [[Canonical-Volumes]]
  - Custom Tags: [[Custom-Markup-Tags]]
  - Themes & Styling: [[Themes-and-Styling]]
  - Offline Engine: [[Offline-Storage-Manager]]
  - Edge APIs: [[Highlights-API-Function]]
