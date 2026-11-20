---
title: Chapter Extraction and Normalization Pipeline (build_chapters.py)
type: script-specification
tags:
  - build-script
  - python
  - extraction
  - normalization
  - regex
created: 2026-11-09
---

# `build_chapters.py`: Chapter Extraction and Normalization Pipeline

The script `scripts/build_chapters.py` (229 lines) is the first stage in the Renegade Reader build pipeline. It extracts raw XHTML chapter texts from the unzipped EPUB container, performs automated regex typo scrubbing and missing title injection, computes linguistic metrics, and emits normalized text files and JSON metadata schemas.

---

## 1. Pipeline Position & Execution

```
[Raw EPUB Extraction]
        │
        ▼ (2,093 files)
  epub_extracted/EPUB/chapter_*.xhtml
        │
        ▼
┌────────────────────────────────────────────────────────┐
│               scripts/build_chapters.py                │
│                                                        │
│  - Parse <h1> titles & extract chapter numbers         │
│  - Inject missing titles from MISSING_TITLES dict      │
│  - Scrub translation typos via TYPO_REPLACEMENTS regex │
│  - Tokenize words & compute reading duration (250 WPM) │
│  - Associate chapters with CANONICAL_BOOKS volumes     │
└────────────────────────────────────────────────────────┘
        │
        ├─────────────────────────────┬─────────────────────────────┐
        ▼                             ▼                             ▼
  chapters/{n}.txt         website/meta/chapters.json    website/meta/books.json
  (Normalized Text)        (2,093 Chapter Objects)       website/meta/stats.json
```

Execution via npm or direct Python:
```bash
npm run build:chapters
# Equivalent to: python3 scripts/build_chapters.py
```

---

## 2. Core Data Structures & Constants

### 2.1 Canonical Volume Definitions (`CANONICAL_BOOKS`)
Lines 12–26 define the 13 canonical volumes that partition the 2,088 narrative chapters:

```python
CANONICAL_BOOKS = [
    {"book": 1, "title": "The Mediocre Youth", "start": 1, "end": 64},
    {"book": 2, "title": "The Bloody Image of Cultivation", "start": 65, "end": 140},
    {"book": 3, "title": "Famous in the Sea of Devils", "start": 141, "end": 200},
    {"book": 4, "title": "Clean Sweep", "start": 201, "end": 395},
    {"book": 5, "title": "Cultivation Planet Crystal", "start": 396, "end": 473},
    {"book": 6, "title": "Arriving on Tian Yun", "start": 474, "end": 658},
    {"book": 7, "title": "Fame Shakes Allheaven Star System", "start": 659, "end": 920},
    {"book": 8, "title": "Alliance's Secret", "start": 921, "end": 1140},
    {"book": 9, "title": "Peak of the Cloud Sea", "start": 1141, "end": 1478},
    {"book": 10, "title": "Rampage Through the Inner Realm", "start": 1479, "end": 1613},
    {"book": 11, "title": "Mysteries of the Ancient Era", "start": 1614, "end": 1793},
    {"book": 12, "title": "Tenth Sun of the Immortal Astral Continent", "start": 1794, "end": 2002},
    {"book": 13, "title": "Light of the Coming End", "start": 2003, "end": 2088}
]
```
For narrative breakdowns of each volume, see [[Canonical-Volumes]].

### 2.2 Missing Title Restoration Dictionary (`MISSING_TITLES`)
Lines 28–64 define a lookup dictionary for 34 chapters where the original translation omitted, truncated, or designated the chapter as "untitled":

```python
MISSING_TITLES = {
    66: "Chapter 66 – Forced Relocation",
    67: "Chapter 67 – Leaving Heng Yue Sect",
    68: "Chapter 68 – Dealing With Trouble",
    69: "Chapter 69 – Puppet Technique",
    109: "Chapter 109 – Killing a Pseudo Core Formation",
    111: "Chapter 111 – Sorting Loot",
    112: "Chapter 112 – Two Months (1)",
    113: "Chapter 113 – Two Months (2)",
    114: "Chapter 114 – Waiting for Wang Lin",
    115: "Chapter 115 – Do You Dare to Fight With Me?",
    116: "Chapter 116 – Incomplete Soul Flag",
    359: "Chapter 359 – War Chariot's Wrath",
    537: "Chapter 537 – Lifting the Tribe",
    538: "Chapter 538 – You Are Not Qualified!",
    939: "Chapter 939 – Ji Xiantian",
    1056: "Chapter 1056 – Prelude to Tuo Sen's Chaos",
    1057: "Chapter 1057 – Broken Sword",
    1058: "Chapter 1058 – Outsider",
    1059: "Chapter 1059 – Can You See Through It?",
    1060: "Chapter 1060 – Fleeing the Crisis",
    1061: "Chapter 1061 – Awakening",
    1066: "Chapter 1066 – Escape",
    1067: "Chapter 1067 – Clashing",
    1068: "Chapter 1068 – Fusion",
    1069: "Chapter 1069 – Conjecture",
    1070: "Chapter 1070 – Loosening the Seal",
    1082: "Chapter 1082 – Vermilion Bird Divine Emperor",
    1101: "Chapter 1101 – Trembling",
    1102: "Chapter 1102 – You Are Seeking Death!",
    1113: "Chapter 1113 – Self-Destruction",
    1114: "Chapter 1114 – Sent Back",
    1115: "Chapter 1115 – Consecutive Slashes",
    1116: "Chapter 1116 – Leaving the Vortex",
    1117: "Chapter 1117 – One Loss, Two Tribulations",
    1131: "Chapter 1131 – One Against Three"
}
```

### 2.3 Regular Expression Typo Scrubbing (`TYPO_REPLACEMENTS`)
Lines 66–73 specify regex substitution tuples targeting character name corruptions and translation artifacts:

```python
TYPO_REPLACEMENTS = [
    (r"\bWang lin\b", "Wang Lin"),
    (r"\bTeng Hua Yuan\b", "Teng Huayuan"),
    (r"\bLi Mu Wan\b", "Li Muwan"),
    (r"\bQing shui\b", "Qing Shui"),
    (r"\bTa Sen\b", "Tuo Sen"),
    (r"([A-Za-z]+)[’']S\b", r"\1's"),  # Fix uppercase possessive 'S typos (e.g. Lin’S -> Lin's)
]
```
The possessive pattern `r"([A-Za-z]+)[’']S\b"` corrects an artifact common to early web novel translation scrapers where curly apostrophes converted into uppercase `'S`.

---

## 3. Extraction & Processing Logic

### 3.1 Chapter Indexing & Title Sanitization
For each file in `epub_extracted/EPUB/chapter_*.xhtml`:
1. **Title Extraction**:
   `re.search(r"<h1>(.*?)</h1>", content)` extracts raw title text.
2. **Chapter Number Resolution**:
   `re.search(r"Chapter\s+(\d+)", raw_title, re.IGNORECASE)` captures the chapter ID.
   If unmatchable in the header, falls back to parsing the filename regex `r"chapter_(\d+)"`.
3. **Missing Title Override**:
   If `ch_num in MISSING_TITLES`, the authoritative title replaces the header.
   If title is generic or blank (e.g. `Chapter 500 -`), normalizes to `Chapter {ch_num}`.
4. **Dash Normalization**:
   Replaces hyphens and em-dashes with standard en-dashes: `re.sub(r"\s*[-–—]\s*", " – ", title, count=1)`.

### 3.2 Paragraph Cleaning & Deduplication
1. **HTML Tag Stripping**:
   Iterates over all `<p>(.*?)</p>` blocks, stripping nested tags via `re.sub(r"<.*?>", "", p)`.
2. **Duplicate Title Elimination**:
   Early chapters frequently duplicate the chapter title as the first body paragraph. The script normalizes whitespace and lowercase strings, dropping paragraphs identical to the title or containing "untitled".
3. **Typo Sanitization**:
   Passes each paragraph through `clean_text(p)`.

### 3.3 Word Count & Reading Time Formula
- **Word Tokenizer**:
  Uses regex word boundary matching: `len(re.findall(r"[\w'-]+", " ".join(clean_paragraphs)))`.
- **Reading Time Benchmark**:
  Assumes an average reading speed of 250 words per minute (WPM), applying an integer ceiling calculation:
  $$\text{read\_time} = \max\left(1, \left\lfloor \frac{\text{word\_count} + 249}{250} \right\rfloor\right)$$

---

## 4. Pipeline Outputs

### 4.1 Plain-Text Chapter Files (`chapters/{ch_num}.txt`)
- Line 1: `<title>{sanitized_title}`
- Lines 2+: Clean paragraph text lines.
- Example (`chapters/1.txt`):
  ```
  <title>Chapter 1 – Leaving Home
  Wang Lin was sitting by the village road, looking at the distant mountains with a gaze full of longing...
  ```

### 4.2 Metadata JSON Artifacts (`website/meta/`)
1. **`website/meta/chapters.json`**:
   JSON array of 2,093 items containing `chapter`, `title`, `book`, `book_title`, `word_count`, `read_time`, and `file`.
2. **`website/meta/books.json`**:
   Array of 13 canonical volumes with chapter counts, word totals, and nested chapter summaries.
3. **`website/meta/stats.json`**:
   Novel-wide metadata summary:
   ```json
   {
     "title": "Renegade Immortal",
     "author": "Er Gen (耳根)",
     "total_chapters": 2093,
     "total_words": 3960189,
     "total_books": 13,
     "source": "Official Web Novel Translation",
     "default_theme": "slaughter"
   }
   ```
For complete JSON schemas, see [[Novel-Metadata-Schemas]].

---

## 5. Discovered Translation Nuances

The source translation features duplicate chapter numbers for four split chapters:
- Chapter 717 (Part 1 and Part 2)
- Chapter 975 (975 and 975.1)
- Chapter 1022 (1022 and 1022.1)
- Chapter 1740 (Part 1 and Part 2)
- Postscript indexed as Chapter 2093 (while numerical chapters end at 2088).

Because `build_chapters.py` writes to `chapters/{ch_num}.txt`, disk writes for the second part overwrite the first part, resulting in 2,089 physical `.txt` files while `chapters.json` records 2,093 metadata entries. For a complete audit of this behavior, see [[Chapter-Index-Nuances]].

---

## Navigation
- Return to Build MOC: [[Build-Pipeline-MOC]]
- Next Pipeline Stage: [[html_builder.py]]
- Source Ingestion: [[EPUB-Extraction-Pipeline]]
- Discovered Nuances: [[Chapter-Index-Nuances]]
- Metadata Schemas: [[Novel-Metadata-Schemas]]
- Canonical Volumes: [[Canonical-Volumes]]
- End-to-End Pipeline: [[Data-Flow-Pipeline]]
