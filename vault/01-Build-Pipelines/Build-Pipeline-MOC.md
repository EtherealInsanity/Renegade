---
title: Build Pipelines Map of Content
type: moc
tags:
  - moc
  - build-pipeline
  - python
  - static-generator
created: 2026-11-09
---

# 01-Build-Pipelines: Static Compilation & Tooling Engine

The **01-Build-Pipelines** domain documents the offline Python build chain responsible for extracting, sanitizing, transforming, and statically compiling the entire text of *Renegade Immortal* into high-performance web assets.

---

## Build Pipeline Map of Content

```
                           [[Home]] (Vault Root)
                                     │
                                     ▼
                        [[Build-Pipeline-MOC]]
                                     │
    ┌──────────────────┬─────────────┼─────────────┬──────────────────┐
    ▼                  ▼             ▼             ▼                  ▼
[[EPUB-Extraction- [[build_      [[html_       [[build_        [[Custom-Markup-
   Pipeline]]      chapters.py]] builder.py]]  landing.py]]        Tags]]
                       │                           │
                       ▼                           ▼
               [[Chapter-Index-              [[Clean-URL-
                  Nuances]]                    Routing]]
```

### Documents in this Layer

1. **[[build_chapters.py]]**
   The extraction and normalization workhorse:
   - Ingests 2,093 XHTML chapter documents from `epub_extracted/EPUB/`.
   - Normalizes text via `TYPO_REPLACEMENTS` regex patterns.
   - Restores 34 missing titles via `MISSING_TITLES` dictionary.
   - Calculates word counts and reading durations using a 250 WPM benchmark.
   - Emits clean chapter text (`chapters/*.txt`) and metadata schemas (`chapters.json`, `books.json`, `stats.json`).

2. **[[html_builder.py]]**
   The static reader page compiler:
   - Iterates over all chapters and combines them with `website/template.html`.
   - Parses bespoke micro-format xianxia tags (`+`, `<!>`, `<@>`, `<#>`, `<&>`, `<?>`, `***`).
   - Computes sequential bidirectional chapter navigation links (`prev_href`, `next_href`).
   - Outputs 2,093 standalone HTML files into `website/read/ch_{ch_num}.html`.

3. **[[build_landing.py]]**
   The site assembler and catalog compiler (1,158 lines):
   - Computes streaming SHA-256 hash and file size for `Renegade_Immortal.epub`.
   - Builds 13 collapsible canonical volume accordions with chapter search filtering.
   - Generates `website/index.html`, `website/chapters.html`, and `website/download.html`.
   - Creates directory index clean routes (`website/chapters/index.html`, etc.) and `website/_redirects`.
   - Purges collision files (`website/read/index.html` and `website/read.html`).

4. **[[Custom-Markup-Tags]]**
   The formal grammar and rendering specification for the bespoke xianxia markup tags:
   - Dao status windows (`+` ... `+`), divine techniques (`<!>`), mantras (`<@>`), slaughter domain (`<#>`), enlightenment quotes (`<&>`), translator notes (`<?>`), and dao dividers (`***`).
   - CSS class mapping and theme rendering integration in [[Themes-and-Styling]].

5. **[[EPUB-Extraction-Pipeline]]**
   The upstream extraction mechanics:
   - Anatomy of the source EPUB container: `META-INF/container.xml`, `content.opf`, and `toc.ncx`.
   - Extraction workflow, file numbering conventions, and scratch directory lifecycle.

6. **[[Chapter-Index-Nuances]]**
   Detailed analysis of translation anomalies:
   - The four split duplicate chapter numbers: 717, 975, 1022, and 1740.
   - Missing chapter IDs 2089 through 2092 and Postscript Chapter 2093.
   - Disk file overwrites vs metadata array preservation.

---

## Monorepo Build Execution

The complete build pipeline is executed sequentially without external runtime dependencies (using Python 3 standard library modules: `os`, `re`, `glob`, `json`, `hashlib`):

```bash
# Execute full sequential build via npm
npm run build

# Or execute individual pipeline stages
npm run build:chapters  # python3 scripts/build_chapters.py
npm run build:pages     # python3 scripts/html_builder.py
npm run build:landing   # python3 scripts/build_landing.py
```

### Dependency Chain

```
[Raw EPUB] ──▶ [[build_chapters.py]] ──▶ chapters/*.txt + website/meta/*.json
                       │                                    │
                       ▼                                    ▼
              [[html_builder.py]]                  [[build_landing.py]]
                       │                                    │
                       ▼                                    ▼
             website/read/ch_*.html               website/*.html + _redirects
```

---

## Inter-Domain Architectural Links

- **Meta Framework**: Grounded in [[Data-Flow-Pipeline]] and [[Architecture-Overview]].
- **Novel Canon**: Bounded by [[Canonical-Volumes]] and the [[Cultivation-Realms-Model]].
- **Metadata Contracts**: Implements [[Novel-Metadata-Schemas]].
- **Frontend Consumption**: Feeds pre-rendered DOM to [[Reader-Engine]] and assets to [[Offline-Storage-Manager]].
- **Routing & Deployment**: Integrates with [[Clean-URL-Routing]] and [[package.json]].

---

## Navigation
- Return to Vault Root: [[Home]]
- Next: [[build_chapters.py]]
- Related Pipeline Notes:
  - [[html_builder.py]]
  - [[build_landing.py]]
  - [[Custom-Markup-Tags]]
  - [[EPUB-Extraction-Pipeline]]
  - [[Chapter-Index-Nuances]]
