# Graph Report - Renegade Reader  (2026-11-20)

## Corpus Check
- 58 files · ~10,800,170 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: .epub 13, .css 6, (none) 2)

## Summary
- 741 nodes · 1320 edges · 42 communities (35 shown, 7 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 78 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `34749b15`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- anime.min.js
- account.js
- verify_vault.py
- scripts
- .populate_vault
- reader.js
- TestMasterEPUBCompliance
- .verify
- waline-config.js
- 2. In-Depth Volume Breakdown & Narrative Arcs
- 00-Meta/Home.md
- Highlights API Cloudflare Pages Function
- README.md
- Edge-Architecture-MOC.md
- .populate
- `build_chapters.py`: Chapter Extraction and Normalization Pipeline
- Novel Metadata JSON Schemas
- `build_landing.py`: Landing Page, Catalog & Download Builder
- 2. Tag Grammar & Parsing Mechanics
- 1. Selection Event Flow & Floating Toolbar
- 2. Core Architectural Design Decisions
- 2. Detailed Stage Breakdown
- Chapter-Index-Nuances.md
- getCachedResponse
- Vault Architecture & Maps of Content (MOCs)
- 2. Technical Architecture Terminology
- 2. Compilation Architecture
- 2. 16-Worker Concurrent Batch Download Pool
- Themes-and-Styling.md
- Waline Comments & Cultivator Hierarchy Integration
- Build-Pipeline-MOC.md
- vault/Home.md
- Meta Knowledge Map
- Architecture-Overview.md
- Frontend Engine Map of Content
- 3. Python Build Pipeline Verification
- Reader UI Engine Specification
- Account-Engine.md
- Progressive Web App Web Manifest Specification
- TEST_READY Manifest: Automated Vault Verification Suite

## God Nodes (most connected - your core abstractions)
1. `L()` - 15 edges
2. `2. In-Depth Volume Breakdown & Narrative Arcs` - 14 edges
3. `VaultIndex` - 13 edges
4. `VaultGraph` - 13 edges
5. `TestNegativeScenarios` - 12 edges
6. `r()` - 12 edges
7. `VaultLinkResolver` - 11 edges
8. `VaultBaseTestCase` - 11 edges
9. `scripts` - 10 edges
10. `k()` - 10 edges

## Surprising Connections (you probably didn't know these)
- `3. GET Endpoint Specification (`onRequestGet`)` --references--> `onRequestGet()`  [INFERRED]
  vault/03-Backend-and-Edge/Highlights-API-Function.md → functions/api/highlights.js
- `1.3 Resolution Hierarchy (`VaultLinkResolver`)` --references--> `VaultLinkResolver`  [INFERRED]
  vault/00-Meta/Verification-Methodology.md → scripts/verify_vault.py
- `1.4 Topological Graph Analysis (`VaultGraph`)` --references--> `VaultGraph`  [INFERRED]
  vault/00-Meta/Verification-Methodology.md → scripts/verify_vault.py
- `Keyboard Shortcuts (`initKeyboardNav`)` --references--> `C()`  [INFERRED]
  vault/02-Frontend-Engine/Reader-Engine.md → website/assets/anime.min.js
- `Keyboard Shortcuts (`initKeyboardNav`)` --references--> `c()`  [INFERRED]
  vault/02-Frontend-Engine/Reader-Engine.md → website/assets/anime.min.js

## Import Cycles
- None detected.

## Communities (42 total, 7 thin omitted)

### Community 0 - "anime.min.js"
Cohesion: 0.12
Nodes (40): a(), B(), C(), cn(), d(), E(), en(), f() (+32 more)

### Community 1 - "account.js"
Cohesion: 0.13
Nodes (23): 1. Canonical 4-Tier Cultivation Dao Progression Model, Dynamic Realm Progression Algorithm (`getDaoProgression`), Interactive Roadmap Card, deleteHighlightItem(), escapeHtml(), getDaoProgression(), getHighlights(), getLastRead() (+15 more)

### Community 2 - "verify_vault.py"
Cohesion: 0.05
Nodes (18): clean_text(), get_book_info(), main(), build_master_epub(), build_volume_epubs(), compute_sha256(), main(), sanitize_filename() (+10 more)

### Community 3 - "scripts"
Cohesion: 0.13
Nodes (14): description, name, private, scripts, build, build:chapters, build:epub, build:landing (+6 more)

### Community 4 - ".populate_vault"
Cohesion: 0.12
Nodes (4): TestNegativeScenarios, TestOperationalAndCLIScenarios, TestPositiveScenarios, VaultBaseTestCase

### Community 5 - "reader.js"
Cohesion: 0.07
Nodes (41): 4. Enlightenment Note Modal & Deep Linking, 6. Cloud Persistence & Global API, Deep Linking & Glow Animation (`handleDeepLinkAnchor`), Enlightenment Note Modal (`#hl-note-modal-overlay`), Global Client Interface, 4. Touch Gestures & Keyboard Navigation, 5. Discussions & Deep Link Anchoring, Deep Linking to Highlight Passages (`handleDeepLinkAnchor`) (+33 more)

### Community 7 - ".verify"
Cohesion: 0.06
Nodes (15): LinkRecord, ParsedWikilink, ResolutionResult, VaultGraph, VaultIndex, VaultLinkExtractor, VaultLinkResolver, VaultVerifier (+7 more)

### Community 9 - "2. In-Depth Volume Breakdown & Narrative Arcs"
Cohesion: 0.14
Nodes (14): 2. In-Depth Volume Breakdown & Narrative Arcs, Book 10: Rampage Through the Inner Realm (Ch. 1479 – 1613), Book 11: Mysteries of the Ancient Era (Ch. 1614 – 1793), Book 12: Tenth Sun of the Immortal Astral Continent (Ch. 1794 – 2002), Book 13: Light of the Coming End (Ch. 2003 – 2088 + Ch. 2093), Book 1: The Mediocre Youth (Ch. 1 – 64), Book 2: The Bloody Image of Cultivation (Ch. 65 – 140), Book 3: Famous in the Sea of Devils (Ch. 141 – 200) (+6 more)

### Community 10 - "00-Meta/Home.md"
Cohesion: 0.08
Nodes (31): 1. Pipeline Architecture Overview, 3. Data Transformation Matrix, End-to-End Data Flow Pipeline, Navigation, Navigation, System & Xianxia Universe Glossary, 00-Meta: System Specifications & Architecture Index, Architectural Principles (+23 more)

### Community 11 - "Highlights API Cloudflare Pages Function"
Cohesion: 0.20
Nodes (9): onRequestGet(), onRequestPost(), 3. GET Endpoint Specification (`onRequestGet`), 4. POST Endpoint Specification (`onRequestPost`), Authentication & Authorization, Key Resolution Logic, Privacy Filtering, Query Parameters & Key Resolution (+1 more)

### Community 13 - "Edge-Architecture-MOC.md"
Cohesion: 0.08
Nodes (24): 1. Precache Asset Inventory (`renegade-reader-v26`), 2. Multi-Tier Request Routing Architecture, 4. Offline Fallback Document (`OFFLINE_PAGE_HTML`), 5. Lifecycle Management & Cache Eviction, 6. Connectivity & Cross-References, Installation Fault Tolerance (`Promise.allSettled`), Service Worker & PWA Caching Engine, 1. Cloudflare Pages 301 Redirect Rules (`_redirects`) (+16 more)

### Community 16 - ".populate"
Cohesion: 0.09
Nodes (4): AdversarialVaultTestCase, TestAdversarialFalseNegatives, TestAdversarialFalsePositives, TestScaleAndPerformance

### Community 17 - "`build_chapters.py`: Chapter Extraction and Normalization Pipeline"
Cohesion: 0.15
Nodes (11): 2.1 Canonical Volume Definitions (`CANONICAL_BOOKS`), 2.2 Missing Title Restoration Dictionary (`MISSING_TITLES`), 2.3 Regular Expression Typo Scrubbing (`TYPO_REPLACEMENTS`), 2. Core Data Structures & Constants, 3.1 Chapter Indexing & Title Sanitization, 3.2 Paragraph Cleaning & Deduplication, 3.3 Word Count & Reading Time Formula, 3. Extraction & Processing Logic (+3 more)

### Community 18 - "Novel Metadata JSON Schemas"
Cohesion: 0.14
Nodes (12): 1. Chapter Metadata Schema (`website/meta/chapters.json`), 2. Books Metadata Schema (`website/meta/books.json`), 3. Novel Statistics Schema (`website/meta/stats.json`), JSON Example Snippet, JSON Example Snippet, JSON Example Snippet, Primary Consumers, Primary Consumers (+4 more)

### Community 19 - "`build_landing.py`: Landing Page, Catalog & Download Builder"
Cohesion: 0.21
Nodes (8): 4.1 Homepage (`website/index.html`), 4.2 Chapters Catalog (`website/chapters.html` and `website/chapters/index.html`), 4.3 EPUB Download Page (`website/download.html` and `website/download/index.html`), 4.4 Account Clean Route (`website/account/index.html`), 4. Generated Web Pages & Clean Route Mirrors, 5.1 Cloudflare Pages `_redirects` File, 5.2 Routing Collision Cleanup, 5. Edge Routing & Collision Prevention

### Community 20 - "2. Tag Grammar & Parsing Mechanics"
Cohesion: 0.25
Nodes (8): 2.1 The Cultivation Status Window (`+` ... `+`), 2.2 Divine Technique & Consciousness (`<!>`), 2.3 Cultivation Mantra & Chant (`<@>`), 2.4 Slaughter Domain & Ji Realm Lightning (`<#>`), 2.5 Enlightenment Reflections & Quotes (`<&>`), 2.6 Translator & Lore Footnotes (`<?>`), 2.7 Dao Divider (`***` or `---`), 2. Tag Grammar & Parsing Mechanics

### Community 22 - "2. Core Architectural Design Decisions"
Cohesion: 0.33
Nodes (6): 2.1 Static Site Generation (SSG) over Server-Side Rendering (SSR), 2.2 Framework-Less Vanilla Frontend (No React/Vue/Svelte), 2.3 Dual-Tier Offline Architecture (Service Worker + Active Downloader), 2.4 Bespoke Xianxia Markup Parser, 2.5 Hybrid Serverless Edge Synchronization, 2. Core Architectural Design Decisions

### Community 23 - "2. Detailed Stage Breakdown"
Cohesion: 0.29
Nodes (7): 2. Detailed Stage Breakdown, Stage 1: EPUB Unzipping and Archive Parsing, Stage 2: Normalization and Metadata Generation ([[build_chapters.py]]), Stage 3: Static Reader HTML Compilation ([[html_builder.py]]), Stage 4: Catalog & Landing Compilation ([[build_landing.py]]), Stage 5: Client Caching & Offline Ingestion, Stage 6: Edge State Synchronization

### Community 24 - "Chapter-Index-Nuances.md"
Cohesion: 0.08
Nodes (23): 1. The Duplicate Chapter Numbers (717, 975, 1022, 1740), 2. Disk Overwrite vs. Metadata Accounting, 3.1 The Canonical Ending (Chapter 2088), 3.2 The Numerical Gap, 3.3 Postscript (Chapter 2093), 3. Sequence Gap (2089–2092) & Postscript (Chapter 2093), 4. Architectural Safeguards, Chapter Index Nuances & Translation Anomalies (+15 more)

### Community 25 - "getCachedResponse"
Cohesion: 0.33
Nodes (5): 3. URL Normalization Resolver (`getCachedResponse`), 3. Chapter Routing & URL Standardization, Service Worker Normalization (`getCachedResponse`), getCachedResponse(), PRECACHE_ASSETS

### Community 26 - "Vault Architecture & Maps of Content (MOCs)"
Cohesion: 0.29
Nodes (7): 1. [[00-Meta/Home|00-Meta: System Specifications & Philosophy]], 2. [[Build-Pipeline-MOC|01-Build-Pipelines: Static Compilation Engine]], 3. [[Frontend-Engine-MOC|02-Frontend-Engine: Client Reader & PWA]], 4. [[Edge-Architecture-MOC|03-Backend-and-Edge: Cloudflare Serverless]], 5. [[Novel-Structure-MOC|04-Novel-Structure: Canonical Lore & Schemas]], 6. [[Configuration-MOC|05-Configuration: Project Manifests]], Vault Architecture & Maps of Content (MOCs)

### Community 27 - "2. Technical Architecture Terminology"
Cohesion: 0.21
Nodes (8): 1. Xianxia & Novel Lore Terminology, 2. Technical Architecture Terminology, Build Pipelines & Static Compilation, Core Lore Entities & Concepts, Cultivation Steps (修真境界步), Edge Compute & Hosting, Frontend & Offline Engine, Knowledge Graph & Verification

### Community 28 - "2. Compilation Architecture"
Cohesion: 0.30
Nodes (5): 2.1 Inputs, 2.2 Template Token Replacement, 2. Compilation Architecture, 3. Micro-Format Xianxia Tag Parser, Tag Specification Summary

### Community 29 - "2. 16-Worker Concurrent Batch Download Pool"
Cohesion: 0.67
Nodes (3): 2. 16-Worker Concurrent Batch Download Pool, Dual-URL Normalization Caching, Instant Cancellation & Resume

### Community 30 - "Themes-and-Styling.md"
Cohesion: 0.11
Nodes (16): 1. Architectural Role & Execution Boundary, 2. Reading Progress Bar Interpolation (`reader.js`), 3. Homepage 3D Book Cover Tilt & Glare Dynamics (`build_landing.py`), 4. Staggered Entrance Orchestration, 5. Active Highlight Deep-Link Pulse (`active-pulse`), 6. Connectivity & Cross-References, Anime.js Micro-Interactions & Animation Specification, 1. The 13 Canonical Cultivation Palettes (+8 more)

### Community 31 - "Waline Comments & Cultivator Hierarchy Integration"
Cohesion: 0.20
Nodes (9): 1. Cloudflare Worker Backend & Client Configuration, 2. 5-Tier Cultivator Hierarchy Resolver (`getCultivatorRole`), 3. Fetch Interceptor: Privacy Sanitization & D1 SQLite Fix, 4. Dynamic UI Enhancement & Quick-Preview Modal, 5. Backward Compatibility Shim (`giscus-config.js`), 6. Connectivity & Cross-References, Cultivator Role Specification Table, Preconnect Latency Optimization (+1 more)

### Community 32 - "Build-Pipeline-MOC.md"
Cohesion: 0.11
Nodes (16): 01-Build-Pipelines: Static Compilation & Tooling Engine, Build Pipeline Map of Content, Dependency Chain, Documents in this Layer, Inter-Domain Architectural Links, Monorepo Build Execution, Navigation, 1. Persistent Storage Protection (`navigator.storage.persist`) (+8 more)

### Community 35 - "vault/Home.md"
Cohesion: 0.12
Nodes (15): 1. Syntax & Rendering Matrix, 3. Theme System Integration (`themes.css`), Custom Xianxia Micro-Format Markup Tags, Navigation, 1. The 4 Universal Cultivation Steps, 2. Complete Realm Progression Matrix, 3. Account Engine Progression Algorithm (`account.js`), 4. Thematic & Markup Symbiosis (+7 more)

### Community 37 - "Architecture-Overview.md"
Cohesion: 0.12
Nodes (14): 1. Multi-Tier Architectural Topology, 3. Security, Privacy & Integrity Boundaries, 4. Performance Profile & Resource Budget, Architecture Overview, Navigation, 1. Master Volume Statistics Table, Navigation, The 13 Canonical Volumes of Renegade Immortal (+6 more)

### Community 38 - "Frontend Engine Map of Content"
Cohesion: 0.33
Nodes (5): Architectural Philosophy & Core Pillars, Component Inventory & Documentation Index, Cross-Section Connectivity & Architectural Links, Frontend Engine Map of Content, Inter-System Data Flow & State Lifecycle

### Community 40 - "3. Python Build Pipeline Verification"
Cohesion: 0.17
Nodes (9): 2. Executing the Automated Verification Suite, 3.1 Pipeline Step Execution, 3.2 Metadata Assertions, 3.3 Translation Nuances & Duplicate Chapter Audit, 3. Python Build Pipeline Verification, Running the Unit Test Suite, Running the Vault Validator, 2. Script Catalog & Pipeline Sequencing (+1 more)

### Community 44 - "Reader UI Engine Specification"
Cohesion: 0.20
Nodes (9): 1. State Management & Typography Custom Properties, 2. Reading Progress & Animated Scroll Tracking, 3. Responsive Drawers & Navigation Architecture, 6. Connectivity & Cross-References, Chapters Drawer (`#chapters-drawer`), Dynamic CSS Variable Injection, Reader UI Engine Specification, Settings Drawer (`#settings-drawer`) (+1 more)

### Community 45 - "Account-Engine.md"
Cohesion: 0.06
Nodes (33): 2. Personal Dashboard vs Public Cultivator Profile, 3. In-Reader Highlights & Notes Management, 4. Cultivator Avatar & Waline Integration, 5. Data Portability, Backup & Migration, 6. Offline Storage Integration, 7. Connectivity & Cross-References, Cultivator Account & Dao Progression Engine, 2. The 5-Color Daoist Cultivation Palette (+25 more)

### Community 46 - "Progressive Web App Web Manifest Specification"
Cohesion: 0.14
Nodes (12): Architectural Role & Scope, Component Inventory & Documentation Index, Configuration & System Schemas Map of Content, Connectivity & Cross-References, 1. Full Web App Manifest Payload, 2. PWA Display Mode & Operating System Theming, 3. High-Resolution & Maskable App Icons, 4. App Shortcuts (Quick-Action Launcher) (+4 more)

### Community 48 - "TEST_READY Manifest: Automated Vault Verification Suite"
Cohesion: 0.22
Nodes (8): 1. Executive Summary, 2. Test Execution Commands, 3. Quality Gate Thresholds, 4. Contract for Milestone 2 Vault Deliverables, 5. Gate Review Checklist, Primary Vault Verification (Milestone 2 & 3 Target), Self-Verification Test Suite (36 Tests), TEST_READY Manifest: Automated Vault Verification Suite

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Verification Methodology & Automated Testing Suite` connect `00-Meta/Home.md` to `3. Python Build Pipeline Verification`, `.verify`?**
  _High betweenness centrality (0.321) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `VaultIndex` (e.g. with `TestVaultResolutionAndIndexing` and `.test_attachment_handling()`) actually correct?**
  _`VaultIndex` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `anime.min.js` be split into smaller, more focused modules?**
  _Cohesion score 0.11839323467230443 - nodes in this community are weakly interconnected._
- **Why does `1. Vault Knowledge Graph Verification Engine (`scripts/verify_vault.py`)` connect `.verify` to `00-Meta/Home.md`?**
  _High betweenness centrality (0.304) - this node is a cross-community bridge._
- **Should `account.js` be split into smaller, more focused modules?**
  _Cohesion score 0.1349206349206349 - nodes in this community are weakly interconnected._
- **Why does `Reader UI Engine Specification` connect `Reader UI Engine Specification` to `reader.js`?**
  _High betweenness centrality (0.166) - this node is a cross-community bridge._
- **Should `verify_vault.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05146242132543503 - nodes in this community are weakly interconnected._