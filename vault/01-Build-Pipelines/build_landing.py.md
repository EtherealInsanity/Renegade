---
title: Landing Page, Catalog & Download Builder (build_landing.py)
type: script-specification
tags:
  - build-script
  - python
  - landing-page
  - catalog
  - clean-urls
  - cryptography
created: 2026-11-09
---

# `build_landing.py`: Landing Page, Catalog & Download Builder

The script `scripts/build_landing.py` (1,158 lines) is the final assembly stage of the Renegade Reader build pipeline. It synthesizes metadata JSONs, computes cryptographic EPUB checksums, builds the 13-volume interactive catalog, and generates clean-routing web pages and edge redirect rules.

---

## 1. Pipeline Position & Architecture

```
  website/meta/chapters.json ──┐
  website/meta/books.json ─────┼──▶ [scripts/build_landing.py]
  website/meta/stats.json ─────┤            │
  Renegade_Immortal.epub ──────┘            ├──▶ website/index.html (Homepage)
                                            ├──▶ website/chapters.html + /chapters/index.html
                                            ├──▶ website/download.html + /download/index.html
                                            ├──▶ website/account/index.html
                                            ├──▶ website/_redirects (301 rules)
                                            └──▶ Purge website/read/{index.html,read.html}
```

Invocation via npm or Python:
```bash
npm run build:landing
# Equivalent to: python3 scripts/build_landing.py
```

---

## 2. Cryptographic Checksum & Asset Verification

Lines 26–38 calculate the cryptographic SHA-256 fingerprint of the bundled EPUB archive using a memory-efficient 64 KB chunk buffer:

```python
epub_path = "website/download/Renegade_Immortal.epub"
if os.path.exists(epub_path):
    hasher = hashlib.sha256()
    with open(epub_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    sha256_hash = hasher.hexdigest()
    file_size_mb = f"{os.path.getsize(epub_path) / (1024*1024):.1f} MB"
else:
    sha256_hash = "N/A"
    file_size_mb = "~9.3 MB"
```

- **Computed Digest**: `f6fa17a672955c1a27dce4c58a9043243cccd96aca47565dae207875e15b139d`
- **Output Size**: `9.3 MB` (9,761,280 bytes)
- **Security Purpose**: Embedded into `website/download.html` to allow readers to verify file integrity against transmission corruption or unauthorized tampering.

---

## 3. 13-Volume Catalog & Accordion Compilation

Lines 39–96 construct the interactive table of contents (TOC) categorized across the 13 canonical volumes defined in [[Canonical-Volumes]]:

1. **Chapter Grouping**:
   Groups the 2,093 chapter records by their assigned `book` identifier:
   `chapters_by_book = {b["book"]: [] for b in books}`.
2. **Quick-Jump Pill Navigation**:
   Renders anchor pills `<a href="#book-{b_num}" class="book-pill">` allowing users to quickly jump down the long catalog.
3. **Collapsible Volume Accordions**:
   Generates semantic HTML `<details id="book-{b_num}" class="book-accordion">` blocks. Book 1 is opened by default (`open_attr = "open"`), while Books 2–13 remain collapsed to optimize initial mobile DOM rendering.
4. **Grid Chapter Item Links**:
   Inside each accordion, chapter links are rendered in a CSS grid:
   ```html
   <a href="/read/ch_1" class="chapter-item-link" data-title="chapter 1 – leaving home">
     Chapter 1 – Leaving Home
   </a>
   ```
   The `data-title` attribute facilitates instant client-side substring search filtering without DOM re-renders.

---

## 4. Generated Web Pages & Clean Route Mirrors

### 4.1 Homepage (`website/index.html`)
The clean novel landing page featuring:
- **3D Cover Tilt & Dynamic Glare**: Interactive perspective tilt powered by Anime.js (see [[AnimeJS-Micro-Interactions]]).
- **Dual Wallpaper Atmosphere Switcher**: Allows toggling between the starry Daoist background (`bg-desktop.webp`) and Wan Er's memory wallpaper (`bg-waner.webp`).
- **Dynamic Last-Read Resume Dock**: Reads `localStorage.getItem('renegade_last_read')` on DOM load and updates the primary CTA button to "Resume Chapter N".
- **Waline Community Reviews**: Live community discussion stream dynamically loaded via [[Waline-Integration]].

### 4.2 Chapters Catalog (`website/chapters.html` and `website/chapters/index.html`)
- Dedicated full-screen catalog with real-time text input filtering.
- "Expand All" and "Collapse All" accordion control toggles.
- Floating back-to-top button with smooth scroll behavior.

### 4.3 EPUB Download Page (`website/download.html` and `website/download/index.html`)
- Displays the verified SHA-256 checksum and direct download link.
- Recommends calibrated e-reader applications:
  - Apple Books (macOS / iOS)
  - Moon+ Reader (Android)
  - Calibre / KOReader (Desktop & E-Ink)
  - Lithium (Android)
- Embeds the **PWA Offline Storage Engine Card** allowing one-click download of all 2,093 HTML chapters into browser Cache Storage via [[Offline-Storage-Manager]].

### 4.4 Account Clean Route (`website/account/index.html`)
Copies `website/account.html` to `website/account/index.html` ensuring extensionless clean routing for cultivator dashboards.

---

## 5. Edge Routing & Collision Prevention

Lines 752–758 and 1145–1155 implement Cloudflare edge routing safeguards:

### 5.1 Cloudflare Pages `_redirects` File
Emits HTTP 301 permanent redirects mapping legacy `.html` requests to clean URLs:
```
# Cloudflare Pages 301 Redirects for Clean URLs
/index.html       /            301
/chapters.html    /chapters    301
/download.html    /download    301
/account.html     /account     301
```
For routing mechanics, see [[Clean-URL-Routing]].

### 5.2 Routing Collision Cleanup
Cloudflare Pages routing matches directory names before file extensions. If `website/read/index.html` or `website/read.html` were present, requests to `/read/ch_1` would trigger circular redirect loops. `build_landing.py` explicitly deletes them:
```python
if os.path.exists("website/read/index.html"):
    os.remove("website/read/index.html")
if os.path.exists("website/read.html"):
    os.remove("website/read.html")
```

---

## Navigation
- Return to Build MOC: [[Build-Pipeline-MOC]]
- Previous Pipeline Stage: [[html_builder.py]]
- Ingestion Stage: [[build_chapters.py]]
- Routing Architecture: [[Clean-URL-Routing]]
- Offline Sync Integration: [[Offline-Storage-Manager]]
- Animations Engine: [[AnimeJS-Micro-Interactions]]
- Community Reviews: [[Waline-Integration]]
- Canonical Volumes: [[Canonical-Volumes]]
