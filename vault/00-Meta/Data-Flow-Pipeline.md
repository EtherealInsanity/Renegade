---
title: End-to-End Data Flow Pipeline
type: pipeline-specification
tags:
  - data-flow
  - pipeline
  - compilation
  - extraction
  - caching
created: 2026-11-09
---

# End-to-End Data Flow Pipeline

The Renegade Reader data flow pipeline describes the deterministic path through which raw source text transforms into normalized metadata, compiled static HTML reading pages, cached offline assets, and edge-synchronized user state.

---

## 1. Pipeline Architecture Overview

The pipeline operates in six distinct stages across build-time compilation, edge serving, and client execution:

```
[Stage 1: Source Extraction]
  Raw EPUB Archive (Renegade_Immortal.epub)
       │
       ▼ (unzip)
  epub_extracted/EPUB/chapter_*.xhtml (2,093 XHTML files)
       │
       ▼
[Stage 2: Extraction & Normalization — [[build_chapters.py]]]
  Regex Typo Scrubbing + Missing Title Patching + WPM Benchmark
       │
       ├──────────────────────────────┬──────────────────────────────┐
       ▼                              ▼                              ▼
  chapters/*.txt             website/meta/chapters.json     website/meta/books.json
  (Normalized raw text)      (2,093 Chapter Objects)        (13 Canonical Volumes)
       │                              │                              │
       ▼                              │                              │
[Stage 3: Static Compilation — [[html_builder.py]]]                  │
  Xianxia Tag Parser (Custom-Markup-Tags) + website/template.html    │
       │                                                             │
       ▼                                                             │
  website/read/ch_*.html (2,093 Standalone Static Pages)             │
       │                                                             │
       ▼                                                             │
[Stage 4: Landing & Catalog Generation — [[build_landing.py]]] ◀─────┘
  EPUB SHA-256 Hasher + 13-Volume Accordions + Clean Route Mirrored Indexes
       │
       ├──────────────────────────────┬──────────────────────────────┐
       ▼                              ▼                              ▼
  website/index.html          website/chapters/index.html    website/_redirects
  (Clean Homepage)            (Volume Catalog & Search)      (301 Clean URLs)
       │
       ▼
[Stage 5: Edge Deployment & Client Caching]
  Cloudflare Pages Edge ──▶ [[Service-Worker-PWA]] (Cache-First)
                          └──▶ [[Offline-Storage-Manager]] (16-Worker Pool)
       │
       ▼
[Stage 6: User State & Edge Synchronization]
  In-Reader Highlighter ──▶ localStorage ──▶ [[Highlights-API-Function]] (KV)
```

---

## 2. Detailed Stage Breakdown

### Stage 1: EPUB Unzipping and Archive Parsing
- **Inputs**: `website/download/Renegade_Immortal.epub` (9.76 MB raw EPUB3/ZIP container).
- **Extraction Path**: `epub_extracted/EPUB/chapter_*.xhtml`.
- **Archive Anatomy**: The EPUB container contains an XML package manifest (`content.opf`), navigation table of contents (`toc.ncx`), and individual chapter XHTML files numbered from `chapter_1.xhtml` to `chapter_2093.xhtml`.
- **Documentation**: See [[EPUB-Extraction-Pipeline]] for XML schemas and extraction mechanics.

### Stage 2: Normalization and Metadata Generation ([[build_chapters.py]])
Execution command: `python3 scripts/build_chapters.py`

```
  chapter_X.xhtml
        │
        ├── 1. Title Regex: re.search(r"<h1>(.*?)</h1>", content)
        ├── 2. Number Parsing: re.search(r"Chapter\s+(\d+)", raw_title)
        ├── 3. Missing Title Injection: check MISSING_TITLES dict (34 titles)
        ├── 4. Typo Replacement: regex scrub (TYPO_REPLACEMENTS)
        ├── 5. Paragraph Extraction: re.findall(r"<p>(.*?)</p>", content)
        ├── 6. Word Tokenizer: re.findall(r"[\w'-]+", text)
        └── 7. Reading Time Formula: max(1, (word_count + 249) // 250)
```

1. **Missing Title Recovery**: The raw translation had 34 untitled or corrupt chapter headers (e.g., Ch. 66 "Forced Relocation", Ch. 1082 "Vermilion Bird Divine Emperor"). The script patches these from an authoritative dictionary.
2. **Translation Typo Scrubbing**: Cleans common OCR and translation inconsistencies:
   - `Wang lin` $\rightarrow$ `Wang Lin`
   - `Teng Hua Yuan` $\rightarrow$ `Teng Huayuan`
   - `Li Mu Wan` $\rightarrow$ `Li Muwan`
   - `Qing shui` $\rightarrow$ `Qing Shui`
   - `Ta Sen` $\rightarrow$ `Tuo Sen`
   - Possessive uppercase `'S` artifact: `([A-Za-z]+)[’']S\b` $\rightarrow$ `\1's` (e.g. `Lin’S` $\rightarrow$ `Lin's`).
3. **Word Counting Benchmark**: Applies standard English tokenization. Reading time is computed with an integer ceiling formula at 250 words per minute (WPM):
   $$\text{read\_time} = \max\left(1, \left\lfloor \frac{\text{word\_count} + 249}{250} \right\rfloor\right)$$
4. **Outputs**:
   - `chapters/{ch_num}.txt`: Normalized plain text (line 1 `<title>{title}`, lines 2+ clean paragraphs).
   - `website/meta/chapters.json`: 2,093 chapter metadata records.
   - `website/meta/books.json`: Aggregated 13 canonical books metadata.
   - `website/meta/stats.json`: Novel-wide totals (2,093 chapters, 3,960,189 words).
   - See [[Novel-Metadata-Schemas]] for full JSON data structures.

### Stage 3: Static Reader HTML Compilation ([[html_builder.py]])
Execution command: `python3 scripts/html_builder.py`

- **Inputs**: `chapters/{ch_num}.txt`, `website/meta/chapters.json`, and `website/template.html`.
- **Parsing Stream**:
  Iterates line-by-line over each chapter text file and evaluates micro-format tags:
  ```
  "+" (status block start)  ──▶ <div class="dao_window"><h4 class="dao_window_title">...</h4>...</div>
  "<!>" (divine technique)  ──▶ <div class="dao_divine"><p>...</p></div>
  "<@>" (cultivation chant) ──▶ <div class="dao_mantra"><p>...</p></div>
  "<#>" (slaughter intent)  ──▶ <div class="dao_slaughter"><p>...</p></div>
  "<&>" (daoist quote)      ──▶ <div class="dao_quote"><p>...</p></div>
  "<?>" (translator note)   ──▶ <div class="dao_note"><p>...</p></div>
  "***" or "---" (break)    ──▶ <hr class="dao_divider">
  Normal text               ──▶ <p>...</p>
  ```
  See [[Custom-Markup-Tags]] for detailed syntax specifications and DOM rendering rules.
- **Navigation Computation**:
  - Chapter 1: `prev_href = "#"`, `prev_label = "First Chapter"`, `prev_disabled = "disabled"`.
  - Chapter $N$: `prev_href = "/read/ch_{N-1}"`, `next_href = "/read/ch_{N+1}"`.
  - Chapter 2093: `next_href = "#"`, `next_label = "Final Chapter"`, `next_disabled = "disabled"`.
- **Placeholder Injection**:
  Replaces 12 mustache-style tokens in `template.html`: `{{TITLE}}`, `{{CHAPTER_NUM}}`, `{{BOOK_TITLE}}`, `{{WORD_COUNT}}`, `{{READ_TIME}}`, `{{CONTENT}}`, `{{PREV_HREF}}`, `{{PREV_LABEL}}`, `{{PREV_DISABLED}}`, `{{NEXT_HREF}}`, `{{NEXT_LABEL}}`, `{{NEXT_DISABLED}}`.
- **Output**: 2,093 standalone files in `website/read/ch_{ch_num}.html`.

### Stage 4: Catalog & Landing Compilation ([[build_landing.py]])
Execution command: `python3 scripts/build_landing.py`

1. **Checksum Verification**:
   Reads `website/download/Renegade_Immortal.epub` in 64 KB binary blocks, computing SHA-256 hash `f6fa17a672955c1a27dce4c58a9043243cccd96aca47565dae207875e15b139d` and file size `9.3 MB`.
2. **HTML Generation**:
   - `website/index.html`: Clean novel cover homepage, reading resume button, Waline comment widget.
   - `website/chapters.html` and `website/chapters/index.html`: 13 collapsible `<details>` volume accordions with chapter search filter.
   - `website/download.html` and `website/download/index.html`: SHA-256 hash table and offline downloader controls.
   - `website/account/index.html`: Clean route duplicate of `website/account.html`.
3. **Routing Configuration**:
   Emits `website/_redirects` to configure Cloudflare Pages 301 clean URL redirects:
   ```
   /index.html       /            301
   /chapters.html    /chapters    301
   /download.html    /download    301
   /account.html     /account     301
   ```
4. **Collision Prevention**:
   Automatically deletes `website/read/index.html` and `website/read.html` to eliminate directory-file routing conflicts on Cloudflare. See [[Clean-URL-Routing]].

### Stage 5: Client Caching & Offline Ingestion
- **Service Worker Lifecycle**: On first site visit, [[Service-Worker-PWA]] registers `renegade-reader-v26` and precaches 34 application shell files.
- **Cache-First Ingestion**:
  ```
  Browser Fetch -> /read/ch_100
        │
        ├── caches.match(request) [Cache Hit] ──▶ 0ms Local Disk Return
        │
        └── [Cache Miss] ──▶ Fetch from Edge CDN
                                  │
                                  ├── Return Response to Browser
                                  └── caches.put('/read/ch_100', clone)
  ```
- **Active Downloader Engine**:
  [[Offline-Storage-Manager]] (`window.OfflineManager`) coordinates 16 asynchronous worker queues to download and cache all 2,093 chapters (~57 MB total).

### Stage 6: Edge State Synchronization
- **Client Highlighting Flow**:
  1. User selects text in `.chapter-body`.
  2. [[Reader-Engine]] triggers selection toolbar, user selects one of 5 Daoist colors.
  3. [[Highlight-and-Notes-Engine]] creates highlight record with ID `hl_<timestamp>_<random>` and writes to `localStorage.getItem('renegade_highlights')`.
  4. If user is logged into Waline, reader dispatches `POST /api/highlights` with `Authorization: Bearer <token>`.
  5. [[Highlights-API-Function]] writes JSON payload to Cloudflare KV under `token_hl:<prefix>`.
  6. On profile visits (`/account`), [[Account-Engine]] queries `GET /api/highlights?user=<name>&public=true` to populate public notes.

---

## 3. Data Transformation Matrix

| Source Stage | Source Format | Transformer | Target Format | Target Destination |
| :--- | :--- | :--- | :--- | :--- |
| EPUB Archive | ZIP / XHTML | `unzip` | XHTML files | `epub_extracted/EPUB/` |
| XHTML Files | Raw XML | [[build_chapters.py]] | Plain Text + Tags | `chapters/*.txt` |
| Canonical Books | Python Array | [[build_chapters.py]] | JSON Array | `website/meta/books.json` |
| Chapter Texts | Tagged Text | [[html_builder.py]] | Standalone HTML | `website/read/ch_*.html` |
| Metadata JSONs | JSON Data | [[build_landing.py]] | Static Webpages | `website/*.html` |
| User Highlights| DOM Selections | [[Highlight-and-Notes-Engine]] | JSON Dictionary | `localStorage` + Cloudflare KV |

---

## Navigation
- Return to Vault Root: [[Home]]
- Back to Meta Index: [[00-Meta/Home]]
- Previous: [[Architecture-Overview]]
- Next: [[Glossary]]
- Related Pipelines:
  - Build Pipeline MOC: [[Build-Pipeline-MOC]]
  - Extract & Normalize: [[build_chapters.py]]
  - HTML Static Compiler: [[html_builder.py]]
  - Landing & Catalog: [[build_landing.py]]
  - Offline Engine: [[Offline-Storage-Manager]]
  - Cloud KV Sync: [[Highlights-API-Function]]
