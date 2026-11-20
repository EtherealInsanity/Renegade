---
title: Novel Metadata JSON Schemas
type: schema-specification
tags:
  - schema
  - json
  - metadata
  - chapters
  - books
  - stats
created: 2026-11-09
---

# Novel Metadata JSON Schemas

The Renegade Reader data architecture is anchored by three standardized metadata contracts emitted by [[build_chapters.py]] into `website/meta/`: `chapters.json`, `books.json`, and `stats.json`. These schemas decouple the static compilation tools from client-side reading engines and offline managers.

---

## 1. Chapter Metadata Schema (`website/meta/chapters.json`)

Contains the master sequential list of all **2,093 chapters**.

### TypeScript Interface
```typescript
interface ChapterMetadata {
  chapter: number;        // Canonical chapter integer index (1 – 2093)
  title: string;          // Normalized title (e.g. "Chapter 1 – Leaving Home")
  book: number;           // Canonical volume number (1 – 13)
  book_title: string;     // Canonical volume title
  word_count: number;     // Total words in chapter body
  read_time: number;      // Estimated reading duration in minutes (250 WPM)
  file: string;           // Normalized source text filename (e.g. "1.txt")
}

type ChaptersIndex = ChapterMetadata[];
```

### JSON Example Snippet
```json
[
  {
    "chapter": 1,
    "title": "Chapter 1 – Leaving Home",
    "book": 1,
    "book_title": "The Mediocre Youth",
    "word_count": 2145,
    "read_time": 9,
    "file": "1.txt"
  },
  {
    "chapter": 2,
    "title": "Chapter 2 – Heng Yue Sect",
    "book": 1,
    "book_title": "The Mediocre Youth",
    "word_count": 1820,
    "read_time": 8,
    "file": "2.txt"
  }
]
```

### Primary Consumers
- [[html_builder.py]]: Iterates through all items to generate navigation buttons (`prev_href`, `next_href`) and replace `{{WORD_COUNT}}` and `{{READ_TIME}}`.
- [[Offline-Storage-Manager]]: Populates the 16-worker download task queue.
- [[Reader-Engine]]: Powers live chapter search filtering within the reader navigation drawer.

---

## 2. Books Metadata Schema (`website/meta/books.json`)

Contains aggregated metrics and chapter listings for each of the **13 canonical volumes** defined in [[Canonical-Volumes]].

### TypeScript Interface
```typescript
interface BookChapterSummary {
  chapter: number;
  title: string;
  word_count: number;
}

interface BookMetadata {
  book: number;                       // Volume index (1 – 13)
  title: string;                      // Volume title (e.g. "The Mediocre Youth")
  start: number;                      // Starting chapter number
  end: number;                        // Ending chapter number
  chs: number;                        // Chapter count in volume
  words: number;                      // Aggregated word count in volume
  total_chapters: number;             // Duplicate field for schema resilience
  total_words: number;                // Duplicate field for schema resilience
  chapters: BookChapterSummary[];     // Nested chapter index
}

type BooksIndex = BookMetadata[];
```

### JSON Example Snippet
```json
[
  {
    "book": 1,
    "title": "The Mediocre Youth",
    "start": 1,
    "end": 64,
    "chs": 64,
    "words": 118520,
    "total_chapters": 64,
    "total_words": 118520,
    "chapters": [
      {
        "chapter": 1,
        "title": "Chapter 1 – Leaving Home",
        "word_count": 2145
      }
    ]
  }
]
```

### Primary Consumers
- [[build_landing.py]]: Compiles the collapsible `<details>` volume accordions on `website/chapters.html`.
- [[Reader-Engine]]: Renders the "Volumes" tab in the slide-out navigation drawer.

---

## 3. Novel Statistics Schema (`website/meta/stats.json`)

Encapsulates global novel-wide metadata and publication statistics.

### TypeScript Interface
```typescript
interface BookStatSummary {
  book: number;
  title: string;
  chs: number;
  words: number;
}

interface NovelStats {
  title: string;                      // "Renegade Immortal"
  author: string;                     // "Er Gen (耳根)"
  total_chapters: number;             // 2093
  total_words: number;                // 3960189
  total_books: number;                // 13
  source: string;                     // "Official Web Novel Translation"
  default_theme: string;              // "slaughter"
  books: BookStatSummary[];           // Summarized volume array
}
```

### JSON Example Snippet
```json
{
  "title": "Renegade Immortal",
  "author": "Er Gen (耳根)",
  "total_chapters": 2093,
  "total_words": 3960189,
  "total_books": 13,
  "source": "Official Web Novel Translation",
  "default_theme": "slaughter",
  "books": [
    {
      "book": 1,
      "title": "The Mediocre Youth",
      "chs": 64,
      "words": 118520
    },
    {
      "book": 2,
      "title": "The Bloody Image of Cultivation",
      "chs": 76,
      "words": 146890
    }
  ]
}
```

### Primary Consumers
- [[build_landing.py]]: Injects novel author, chapter counts, and total word counts into `website/index.html` hero headers.
- [[Account-Engine]]: Computes novel completion percentages.
- `website/sw.js`: Precaches `stats.json` in the Service Worker app shell bundle.

---

## 4. Contract Stability & Schema Versioning

All three schemas are generated deterministically by `scripts/build_chapters.py`. Changes to volume definitions in `CANONICAL_BOOKS` automatically propagate across all three JSON artifacts, preserving contract consistency across the application.

---

## Navigation
- Return to Novel Structure MOC: [[Novel-Structure-MOC]]
- Volume Breakdown: [[Canonical-Volumes]]
- Cultivation Progression: [[Cultivation-Realms-Model]]
- Extraction Engine: [[build_chapters.py]]
- Static HTML Compiler: [[html_builder.py]]
- Landing & Catalog Builder: [[build_landing.py]]
- Client Offline Manager: [[Offline-Storage-Manager]]
- Reader UI Engine: [[Reader-Engine]]
