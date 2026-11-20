---
title: Cultivator Account & Dao Progression Engine
tags:
  - frontend
  - account
  - profile
  - progression
  - dao
---

# Cultivator Account & Dao Progression Engine

The **Cultivator Account Engine** (`website/assets/account.js` and `website/assets/account.css`) provides personal dashboards, cloud data synchronization, and gamified cultivation progression for [[Home|Renegade Reader]]. It bridges local reader state with external services like [[Waline-Integration]] and [[Highlights-API-Function]], mapping every reader's chapter progress to the canonical 4-tier Daoist cultivation ladder of *Renegade Immortal*.

---

## 1. Canonical 4-Tier Cultivation Dao Progression Model

The core of the account engine is the `DAO_STEPS` data structure (`account.js:16-84`). It maps all 2,088 narrative chapters to 4 major cultivation steps and 24 granular cultivation realms, Heavenly Deva Blights, Void Tribulation Trials, and Heaven Trampling Bridges:

```
+-----------------------------------------------------------------------------------+
|                        4-TIER CULTIVATION DAO PROGRESSION                         |
+-----------------------------------------------------------------------------------+
|  1st Step: Mortal to Immortal (Ch. 1 - 880)                                       |
|  - Qi Condensation -> Foundation Establishment -> Core Formation -> Nascent Soul  |
|  - Soul Formation -> Soul Transformation -> Ascendant -> Half-Step Yin-Yang       |
+-----------------------------------------------------------------------------------+
|  2nd Step: Domain & Nirvana (Ch. 881 - 1660)                                      |
|  - Nirvana Scryer -> Nirvana Cleanser -> Nirvana Shatterer                        |
|  - The 5 Heavenly Deva Blights (Flesh & Blood, Origin, Soul, Dao Heart, Decline)  |
+-----------------------------------------------------------------------------------+
|  3rd Step: Void & Essences (Ch. 1661 - 2060)                                      |
|  - Nirvana Void -> Spirit Void -> Arcane Void (9 Dao Essences)                    |
|  - 9 Void Tribulant Trials (Earth & Heaven, Great Empyrean, Heavenly Will)        |
|  - Half-Step Heaven Trampling (Ascendant Empyrean)                                |
+-----------------------------------------------------------------------------------+
|  4th Step: Heaven Trampling Sovereign (Ch. 2061 - 2088)                           |
|  - 1st-3rd Bridge -> 4th-6th Bridge -> 7th-9th Bridge                             |
|  - Heaven Trampling Sovereign ("I am Wang Lin, Sovereign of Heaven Trampling!")   |
+-----------------------------------------------------------------------------------+
```

### Dynamic Realm Progression Algorithm (`getDaoProgression`)
The engine inspects the current reading chapter from `localStorage.getItem('renegade_last_read')`:

```javascript
// account.js:86-100
function getDaoProgression(chapter) {
  const ch = Math.max(1, chapter || 1);
  let activeStep = DAO_STEPS[0];
  let activeRealm = activeStep.realms[0];

  for (const step of DAO_STEPS) {
    if (ch >= step.minChapter) {
      activeStep = step;
      for (const realm of step.realms) {
        if (ch >= realm.startChapter) {
          activeRealm = realm;
        }
      }
    }
  }
  ...
}
```

The algorithm evaluates intra-realm progress:
$$\text{Progress}_{\text{Realm}} = \min\left(100, \max\left(0, \frac{\text{chapter} - \text{startChapter}}{\text{endChapter} - \text{startChapter} + 1} \times 100\right)\right)$$

### Interactive Roadmap Card
The roadmap interface renders a hero card featuring:
- Current step and realm title with a glowing cultivation emblem.
- Realm description and remaining chapters to breakthrough.
- Four collapsible accordion cards representing the 4 Steps, styled as `Conquered` (completed), `Cultivating` (with an Anime.js glowing pulse indicator), or `Locked` (future realms).

Detailed realm lore and boundary definitions are documented in [[Cultivation-Realms-Model]].

---

## 2. Personal Dashboard vs Public Cultivator Profile

The engine supports dual operating modes based on URL query parameters:

```
+-----------------------------------------------------------------------------------+
|                        ACCOUNT VIEWPORT DUAL MODES                                |
+-----------------------------------------------------------------------------------+
|  MODE A: Personal Dashboard (/account)    MODE B: Public Profile (/account?user=X)|
|  -------------------------------------    ----------------------------------------|
|  - Authenticated user / local reader      - Read-only public cultivation dossier  |
|  - Edit avatar, settings, and notes       - Displays user rank, avatar, & badges  |
|  - Manage full highlight library          - Fetches cloud highlights (?public=true)|
|  - JSON backup, export, & restore         - Lists public enlightenment reflections|
|  - Offline Storage Manager control card   - Recent comments from Waline Worker    |
+-----------------------------------------------------------------------------------+
```

When visiting `/account?user=<nick>`, the engine:
1. Queries the edge function: `fetch('/api/highlights?user=' + encodeURIComponent(nick) + '&public=true')` (see [[Highlights-API-Function]]).
2. Hides private account controls (backup, restore, settings sliders).
3. Renders the cultivator's public enlightenment insights with deep links (`#hl-<id>`) directing back into chapters.

---

## 3. In-Reader Highlights & Notes Management

The account page embeds a comprehensive management console for user annotations created via the [[Highlight-and-Notes-Engine]]:
- **Multi-Vector Search**: Instant text filtering across highlighted passages, chapter titles, and attached notes.
- **5-Color Filter Chips**: Filters entries by Golden Core (`gold`), Jade Wood (`jade`), Slaughter Red (`crimson`), Spirit Blue (`spirit`), and Purple Mist (`purple`).
- **Privacy Toggling**: Allows switching individual notes between public (visible on cultivator profile) and private (local-only).
- **Direct Chapter Navigation**: Every highlight item includes a deep-link anchor (`/read/ch_<N>#hl-<id>`) that opens the chapter and centers the glowing marked passage.

---

## 4. Cultivator Avatar & Waline Integration

- **Client File Upload**: Accepts local image files (`image/*`) with a strict client-side 2 MB validation limit. Images are read via `FileReader.readAsDataURL()` and stored in `localStorage.getItem('renegade_user_avatar')`.
- **Waline Synchronization**: When user logs into discussions, the engine extracts user token, email, and nickname from `WALINE_USER`.
- **Activity Aggregation**: Queries Waline's API (`/api/comment?type=recent&count=100`) to render a timeline of the user's community contributions.

---

## 5. Data Portability, Backup & Migration

To ensure users never lose years of reading progress and annotations, the account engine provides complete data portability:

```
+-----------------------------------------------------------------------------------+
|                               BACKUP JSON PAYLOAD                                 |
+-----------------------------------------------------------------------------------+
{
  "version": 1,
  "exportedAt": "2026-11-09T22:30:00.000Z",
  "highlights": { "hl_1731174000_abc12": { ... } },
  "settings": { "theme": "slaughter", "fontSize": 19, ... },
  "lastRead": { "chapter": 418, "title": "Chapter 418", ... }
}
+-----------------------------------------------------------------------------------+
```

- **JSON Export**: Serializes all settings, progress, and highlights into a timestamped file: `renegade_reader_backup_<timestamp>.json`.
- **JSON Import**: Validates uploaded JSON schemas, merges incoming highlights with existing records, and instantly reloads settings.
- **Factory Reset**: A two-step confirmed action that completely clears local storage while providing an automatic backup download before erasure.

---

## 6. Offline Storage Integration

The account page hosts the **Offline Dao Library** management card, directly communicating with `window.OfflineManager` ([[Offline-Storage-Manager]]):
- Live cached chapter counter ($N / 2,093$ chapters).
- Storage quota indicator and `navigator.storage.persist()` status.
- Single-click triggers for full batch download, pause/resume, and cache purge.

---

## 7. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **Cultivation Hierarchy Lore**: [[Cultivation-Realms-Model|4-Step Dao Progression Specification]]
- **Discussion Backend**: [[Waline-Integration|Waline Cloudflare Worker & Cultivator Hierarchy]]
- **Text Selection Engine**: [[Highlight-and-Notes-Engine|5-Color Highlighter & Note Modals]]
- **Cache Storage Engine**: [[Offline-Storage-Manager|16-Worker Offline Download Manager]]
- **Serverless Persistence**: [[Highlights-API-Function|Cloudflare Pages Highlights API]]
- **Schema Contracts**: [[Reader-Settings-Schema|LocalStorage Schema Specification]]
- **Vault Root**: [[Home|Vault Entry Point]]
