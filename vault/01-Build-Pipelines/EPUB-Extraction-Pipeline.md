---
title: EPUB Extraction & Source Ingestion Pipeline
type: extraction-specification
tags:
  - epub
  - extraction
  - opf
  - ncx
  - xml
  - ingestion
created: 2026-11-09
---

# EPUB Extraction & Source Ingestion Pipeline

The initial ingestion stage of the Renegade Reader data flow unbundles the official publication EPUB container into structured XHTML chapter files, manifest descriptors, and navigation maps.

---

## 1. EPUB Container Architecture

The source novel is packaged as a standard EPUB 3 / Open Container Format (OCF) archive located at `website/download/Renegade_Immortal.epub` (9.76 MB). When uncompressed, it unpacks into the `epub_extracted/` scratch workspace:

```
epub_extracted/
├── mimetype                                  # application/epub+zip
├── META-INF/
│   └── container.xml                         # Points to EPUB/content.opf
└── EPUB/
    ├── content.opf                           # OPF package manifest & spine
    ├── toc.ncx                               # NCX navigation table of contents
    ├── styles/                               # Original EPUB CSS styling
    ├── images/                               # Cover artwork & illustrations
    └── chapter_*.xhtml                       # 2,093 Chapter XHTML files
        ├── chapter_1.xhtml
        ├── chapter_2.xhtml
        └── ...
        └── chapter_2093.xhtml
```

---

## 2. Ingestion & Scratch Directory Lifecycle

### 2.1 Git Environment Isolation
Because the unzipped EPUB consists of 2,093 individual XHTML files and over 60 MB of transient data, `epub_extracted/` is explicitly excluded from version control in `.gitignore`:
```
# .gitignore:25
epub_extracted/
```

### 2.2 Extraction Reproduction Workflow
To populate or refresh the source files from the packaged EPUB archive:
```bash
# Ensure target scratch directory exists
mkdir -p epub_extracted

# Unzip container into scratch directory
unzip -q "website/download/Renegade_Immortal.epub" -d "epub_extracted"

# Verify that all 2,093 chapter files were extracted
ls -1 epub_extracted/EPUB/chapter_*.xhtml | wc -l
# Expected output: 2093
```

---

## 3. Package Manifest (`content.opf`) & Spine

The `EPUB/content.opf` file defines the authoritative inventory and presentation sequence of the novel:

### 3.1 Metadata Header
```xml
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
  <dc:title>Renegade Immortal</dc:title>
  <dc:creator opf:role="aut">Er Gen (耳根)</dc:creator>
  <dc:language>en</dc:language>
  <dc:identifier id="pub-id">urn:uuid:renegade-immortal-er-gen</dc:identifier>
</metadata>
```

### 3.2 Manifest & Spine
The manifest declares all 2,093 chapter items with unique ID tags:
```xml
<manifest>
  <item id="chapter_1" href="chapter_1.xhtml" media-type="application/xhtml+xml"/>
  <item id="chapter_2" href="chapter_2.xhtml" media-type="application/xhtml+xml"/>
  ...
  <item id="chapter_2093" href="chapter_2093.xhtml" media-type="application/xhtml+xml"/>
</manifest>

<spine toc="ncx">
  <itemref idref="chapter_1"/>
  <itemref idref="chapter_2"/>
  ...
  <itemref idref="chapter_2093"/>
</spine>
```

---

## 4. Chapter XHTML Structure

Each extracted chapter document follows standard XHTML strict formatting:

```html
<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">
<head>
  <title>Chapter 1: Leaving Home</title>
  <link rel="stylesheet" type="text/css" href="styles/stylesheet.css"/>
</head>
<body>
  <div class="chapter-content">
    <h1>Chapter 1: Leaving Home</h1>
    <p>Wang Lin was sitting by the village road...</p>
    <p>Looking at the distant mountains with a gaze full of longing...</p>
  </div>
</body>
</html>
```

---

## 5. Build Pipeline Handshake (`build_chapters.py`)

In `scripts/build_chapters.py` (lines 97–103), the extraction pipeline hands off to the normalization engine:

```python
epub_dir = "epub_extracted/EPUB"
chapter_files = sorted(glob.glob(os.path.join(epub_dir, "chapter_*.xhtml")))
print(f"Discovered {len(chapter_files)} chapter xhtml files in {epub_dir}")

if not chapter_files:
    print(f"No EPUB source files in {epub_dir}; keeping existing metadata in {meta_out}")
    return
```

- **Graceful Skip**: If `epub_extracted/` has not been extracted, `build_chapters.py` exits gracefully without deleting or corrupting existing metadata files in `website/meta/`.
- **Lexicographical vs Numerical Sorting**: Because filenames are formatted as `chapter_1.xhtml`, `chapter_2.xhtml`, etc., python `glob` returns them in alphabetical order. `build_chapters.py` parses the internal `Chapter <N>` regex or filename number to sort chapters numerically before generating metadata.

---

## 6. EPUB Compilation & Multi-Volume Generation (`build_epubs.py`)

The reverse pipeline in `scripts/build_epubs.py` packages the extracted and normalized novel content back into standards-compliant EPUB containers:

1. **OCF ZIP Specifications**:
   - `mimetype` is stored as the absolute first entry in the ZIP container.
   - `mimetype` is stored uncompressed (`ZIP_STORED`), contains exactly `application/epub+zip`, and omits extra field headers.
   - All subsequent documents (`content.opf`, `toc.ncx`, `nav.xhtml`, `.xhtml`, `.css`, `.jpg`) are compressed using standard Deflate.
2. **Complete Reading Spine**:
   - `<spine>` in `content.opf` includes all 2,093 chapters, cover, front matter, introduction, navigation map, and 13 volume dividers (2,110 items total).
3. **Canonical Multi-Volume EPUBs**:
   - Compiles 13 standalone volume EPUB archives in `website/download/books/` (e.g. `Book_01_The_Mediocre_Youth.epub`).
   - Enables lightweight reading on e-ink and mobile readers without memory exhaustion.
4. **Verification**:
   - Verified automatically via `tests/test_epub.py` and `npm run test:epub`.

---

## Navigation
- Return to Build MOC: [[Build-Pipeline-MOC]]
- Next Stage: [[build_chapters.py]]
- Downstream HTML Compiler: [[html_builder.py]]
- Downstream Landing Page Assembler: [[build_landing.py]]
- Translation Nuances & Duplicates: [[Chapter-Index-Nuances]]
- Canonical Volumes: [[Canonical-Volumes]]
- End-to-End Pipeline: [[Data-Flow-Pipeline]]
- End-to-End Pipeline: [[Data-Flow-Pipeline]]
