---
title: Reader Settings & Client Storage Schema Specification
tags:
  - configuration
  - schemas
  - localstorage
  - json
  - state
---

# Reader Settings & Client Storage Schema Specification

This document defines the formal data contracts, type schemas, validation constraints, and serialization specifications for all client-side state persisted within `window.localStorage` by [[Home|Renegade Reader]].

---

## 1. Reader Display Settings Schema (`renegade_reader_settings`)

Governs typography, reader geometries, and visual theme selection. Applied to `document.documentElement` via [[Reader-Engine]] and [[Themes-and-Styling]].

### JSON Schema Contract
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "RenegadeReaderSettings",
  "type": "object",
  "required": ["theme", "fontSize", "lineHeight", "maxWidth", "fontFamily"],
  "properties": {
    "theme": {
      "type": "string",
      "enum": [
        "slaughter", "bead", "ancient-god", "life-death", "karma",
        "true-false", "yellow-springs", "suzaku", "allheaven",
        "cloud-sea", "astral", "bamboo", "medicine-pavilion"
      ],
      "default": "slaughter"
    },
    "fontSize": {
      "type": "integer",
      "minimum": 15,
      "maximum": 28,
      "default": 19
    },
    "lineHeight": {
      "type": "number",
      "minimum": 1.4,
      "maximum": 2.4,
      "default": 1.8
    },
    "maxWidth": {
      "type": "integer",
      "minimum": 550,
      "maximum": 1100,
      "default": 780
    },
    "fontFamily": {
      "type": "string",
      "enum": [
        "'Merriweather', Georgia, serif",
        "'Georgia', serif",
        "'Inter', -apple-system, sans-serif",
        "system-ui, -apple-system, sans-serif",
        "'Courier New', monospace"
      ],
      "default": "'Merriweather', Georgia, serif"
    }
  }
}
```

---

## 2. Reading Position Schema (`renegade_last_read`)

Maintains the user's latest reading progress for instant resume banners across the homepage and chapters catalog.

```json
{
  "chapter": 418,
  "title": "Chapter 418 - Soul Formation Realm",
  "timestamp": 1731174000000
}
```

- `chapter`: Integer representing the canonical chapter index ($1 \le N \le 2093$).
- `title`: Sanitized chapter heading string extracted during compilation by [[build_chapters.py]].
- `timestamp`: Integer epoch millisecond timestamp of last access.

---

## 3. Highlighting & Annotations Schema (`renegade_highlights`)

Serialized dictionary of all user highlights, enlightenment notes, and public sharing flags created in [[Highlight-and-Notes-Engine]] and managed in [[Account-Engine]]:

```json
{
  "hl_1731174000123_a9b8c": {
    "id": "hl_1731174000123_a9b8c",
    "chapter": 418,
    "text": "Wang Lin took a deep breath, his eyes radiating cold slaughter.",
    "color": "crimson",
    "note": "Ji realm awakening in the Zhao country.",
    "isPublic": true,
    "timestamp": 1731174000123,
    "paragraphIndex": 14
  }
}
```

### Field Definitions

| Field Name | Type | Allowed Values / Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | String | `^hl_\d+_[a-z0-9]+$` | Unique identifier generated from epoch time and random string |
| `chapter` | Integer | $1 \le \text{chapter} \le 2093$ | Chapter number where annotation exists |
| `text` | String | Minimum length 2 | Exact text passage wrapped by `<mark>` |
| `color` | String | `"gold"`, `"jade"`, `"crimson"`, `"spirit"`, `"purple"` | Daoist spiritual color token |
| `note` | String | Any text | User enlightenment note / insight reflection |
| `isPublic` | Boolean | `true` or `false` | Controls visibility on public cultivator profile |
| `timestamp` | Integer | Epoch milliseconds | Creation or last modification timestamp |
| `paragraphIndex` | Integer | $\ge 0$ or $-1$ | Fast-lookup paragraph index inside `.chapter-body` |

---

## 4. Waline User Session Schema (`WALINE_USER`)

Populated by Waline authentication when the reader logs into the discussion board:

```json
{
  "id": 1,
  "nick": "EtherealInsanity",
  "mail": "ancient.0@renegade.dev",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "type": "administrator",
  "label": "Heavenly Dao (Owner)",
  "avatar": "https://gravatar.com/avatar/..."
}
```

The `token` field is extracted as a Bearer authorization token by `reader.js` and transmitted to [[Highlights-API-Function]] for cloud KV synchronization.

---

## 5. Cultivator Data Backup Archive Schema

When the user exports their data from [[Account-Engine]], the resulting `renegade_reader_backup_<timestamp>.json` encapsulates all local reading state into a portable, versioned archive:

```json
{
  "version": 1,
  "exportedAt": "2026-11-09T22:30:00.000Z",
  "highlights": {
    "hl_1731174000123_a9b8c": { ... }
  },
  "settings": {
    "theme": "slaughter",
    "fontSize": 19,
    "lineHeight": 1.8,
    "maxWidth": 780,
    "fontFamily": "'Merriweather', Georgia, serif"
  },
  "lastRead": {
    "chapter": 418,
    "title": "Chapter 418 - Soul Formation Realm",
    "timestamp": 1731174000000
  }
}
```

Upon JSON import, the engine verifies the `version === 1` signature and merges new highlights into existing dictionaries, resolving conflicts via the newest `timestamp`.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Configuration-MOC|Configuration Master Index]]
- **Reader Engine**: [[Reader-Engine|Reader UI Typography & Interaction State]]
- **Highlight Engine**: [[Highlight-and-Notes-Engine|In-Reader Highlights & Cloud Sync]]
- **Account Dashboard**: [[Account-Engine|Cultivator Account & Backup Importer]]
- **Storage Catalog**: [[Environment-Variables-and-Bindings|Environment Variables, Bindings & Storage Catalog]]
- **Vault Root**: [[Home|Vault Entry Point]]
