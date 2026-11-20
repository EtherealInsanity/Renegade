---
title: Novel Structure & Canonical Lore Map of Content
type: moc
tags:
  - moc
  - novel-structure
  - volumes
  - cultivation
  - lore
created: 2026-11-09
---

# 04-Novel-Structure: Canonical Lore, Volumes & Schemas

The **04-Novel-Structure** domain provides the definitive reference architecture for the narrative, volume boundaries, cultivation realm ladder, and metadata schemas that structure the 2,093 chapters of Er Gen's *Renegade Immortal* (*仙逆*).

---

## Novel Structure Knowledge Map

```
                           [[Home]] (Vault Root)
                                     │
                                     ▼
                        [[Novel-Structure-MOC]]
                                     │
    ┌────────────────────────────────┼────────────────────────────────┐
    ▼                                ▼                                ▼
[[Canonical-Volumes]]   [[Cultivation-Realms-Model]]    [[Novel-Metadata-Schemas]]
(13 Canonical Books)    (4 Steps / 24 Sub-Realms)       (chapters, books, stats JSON)
```

### Documents in this Layer

1. **[[Canonical-Volumes]]**
   The authoritative catalog of the 13 canonical books:
   - Numerical chapter boundaries (start chapter to end chapter).
   - Word count metrics and percentage of total novel volume.
   - Narrative arcs from Wang Lin's mortal departure in Zhao to his transcendence as a Heaven Trampling Sovereign.

2. **[[Cultivation-Realms-Model]]**
   The formal 4-Step cultivation hierarchy mapping reader progress to Daoist realms:
   - 1st Step (Ch. 1–880): Qi Condensation to Half-Step Yin-Yang.
   - 2nd Step (Ch. 881–1660): Nirvana Scryer to the 5 Heavenly Deva Blights.
   - 3rd Step (Ch. 1661–2060): Nirvana Void to the 9 Void Tribulant Trials.
   - 4th Step (Ch. 2061–2088): The 9 Heaven Trampling Bridges to Sovereign.
   - Integration with [[Account-Engine]] progress bars and [[Themes-and-Styling]].

3. **[[Novel-Metadata-Schemas]]**
   The JSON schema specifications for novel metadata emitted by [[build_chapters.py]]:
   - `website/meta/chapters.json` (2,093 chapter objects).
   - `website/meta/books.json` (13 canonical book objects).
   - `website/meta/stats.json` (Novel aggregate statistics).

---

## Novel Summary Metrics

| Metric | Value | Reference / Schema |
| :--- | :--- | :--- |
| **Title** | *Renegade Immortal* (*仙逆*) | [[Novel-Metadata-Schemas]] (`stats.json`) |
| **Author** | Er Gen (耳根) | [[Novel-Metadata-Schemas]] (`stats.json`) |
| **Total Chapters** | 2,093 chapters | `website/meta/chapters.json` |
| **Total Canonical Books** | 13 volumes | [[Canonical-Volumes]] |
| **Total Word Count** | 3,960,189 words | [[build_chapters.py]] word counter |
| **Estimated Reading Duration** | 15,841 minutes (~264 hours) | 250 WPM benchmark |
| **Cultivation Progression Steps** | 4 universal steps | [[Cultivation-Realms-Model]] |
| **Distinct Cultivation Realms** | 24 major realms | [[Cultivation-Realms-Model]] |

---

## Inter-Domain Architectural Links

- **Compilation Pipelines**: Emitted by [[build_chapters.py]] and rendered by [[html_builder.py]] and [[build_landing.py]].
- **Data Life Cycle**: Follows the transformations outlined in [[Data-Flow-Pipeline]].
- **Client Presentation**: Renders the Dao progression roadmap in [[Account-Engine]] and volume accordions in the catalog.
- **Visual Design**: The 13 themes in [[Themes-and-Styling]] directly correlate with the narrative arcs of these volumes.
- **Anomalies**: Accounts for translation nuances detailed in [[Chapter-Index-Nuances]].

---

## Navigation
- Return to Vault Root: [[Home]]
- Next: [[Canonical-Volumes]]
- Related Notes:
  - Cultivation Ladder: [[Cultivation-Realms-Model]]
  - Data Schemas: [[Novel-Metadata-Schemas]]
  - Translation Nuances: [[Chapter-Index-Nuances]]
  - Extract & Normalize: [[build_chapters.py]]
  - Account Dashboard: [[Account-Engine]]
