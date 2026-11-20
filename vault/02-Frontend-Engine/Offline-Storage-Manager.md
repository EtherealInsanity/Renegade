---
title: Offline Storage Manager Specification
tags:
  - frontend
  - offline
  - storage
  - pwa
  - sync
---

# Offline Storage Manager Specification

The **Offline Storage Manager** (`website/assets/offline-sync.js`) is an active client-side synchronization engine exposed globally as `window.OfflineManager`. Working alongside the passive PWA service worker ([[Service-Worker-PWA]]), it coordinates the bulk downloading, background prefetching, and eviction protection of all **2,093 chapters** (~57 MB total footprint) into the browser's Cache Storage API (`renegade-reader-v26`).

---

## 1. Persistent Storage Protection (`navigator.storage.persist`)

Modern mobile browsers (particularly Chromium and WebKit on iOS/Android) operate aggressive cache eviction algorithms that delete website caches during storage pressure. To ensure the novel remains permanently available offline, `OfflineManager` requests persistent storage permission:

```javascript
// offline-sync.js:32-41
requestPersistence: async function () {
  if (navigator.storage && navigator.storage.persist) {
    try {
      return await navigator.storage.persist();
    } catch (e) {
      return false;
    }
  }
  return false;
}
```

When granted by the operating system, the browser guarantees that cache data will not be purged automatically without explicit user intervention. Storage state can be queried anytime via `navigator.storage.persisted()`.

---

## 2. 16-Worker Concurrent Batch Download Pool

The bulk downloader (`OfflineManager.downloadAll`) employs a high-throughput, non-blocking asynchronous worker pool to download the entire library:

```
+-----------------------------------------------------------------------------------+
|                        OFFLINE BATCH DOWNLOAD ARCHITECTURE                        |
+-----------------------------------------------------------------------------------+
|  Total Chapters: 2,093 (~57 MB total HTML payload)                                |
|        |                                                                          |
|        v                                                                          |
|  Fetch `/meta/chapters.json` -> Identify Missing Uncached Chapters                |
|        |                                                                          |
|        v                                                                          |
|  Initialize 16 Concurrent Worker Tasks (`concurrency = 16`)                       |
|        |                                                                          |
|        +---> Worker 01 ---> Fetch & Cache /read/ch_1 & /read/ch_1.html            |
|        +---> Worker 02 ---> Fetch & Cache /read/ch_2 & /read/ch_2.html            |
|        +---> ...                                                                  |
|        +---> Worker 16 ---> Fetch & Cache /read/ch_16 & /read/ch_16.html          |
|        |                                                                          |
|        v                                                                          |
|  Throttled UI Progress Dispatch: Every 4 chapters (keeps main thread responsive)  |
|        |                                                                          |
|        v                                                                          |
|  Completion: Set `localStorage.setItem('renegade_offline_ready', 'true')`         |
+-----------------------------------------------------------------------------------+
```

### Dual-URL Normalization Caching
To support both clean extensionless URLs (configured via [[Clean-URL-Routing]]) and traditional `.html` file paths without triggering cache misses, each worker inserts two identical responses into the cache for every chapter:

```javascript
// offline-sync.js:154-164
const url = `/read/ch_${chNum}.html`;
const cleanUrl = `/read/ch_${chNum}`;

const res = await fetch(url, { signal: abortController.signal });
if (res.ok) {
  const text = await res.text();
  const headers = { 'Content-Type': 'text/html; charset=utf-8' };
  await cache.put(url, new Response(text, { headers }));
  await cache.put(cleanUrl, new Response(text, { headers }));
}
```

### Instant Cancellation & Resume
The download loop accepts an `AbortController` instance. Invoking `OfflineManager.cancelDownload()` aborts all active HTTP requests immediately. Because completed chapters remain safely stored in Cache Storage, subsequent download attempts automatically resume from where they stopped without re-fetching existing chapters.

---

## 3. Predictive Background Prefetching (`prefetchUpcoming`)

When a reader advances through the novel, the reader engine invokes `OfflineManager.prefetchUpcoming(currentNum, 8)`.

```
+-----------------------------------------------------------------------------------+
|                       PREDICTIVE 8-CHAPTER LOOKAHEAD CACHING                      |
+-----------------------------------------------------------------------------------+
|  Reader Location: Chapter N (e.g. Ch. 418)                                        |
|        |                                                                          |
|        v                                                                          |
|  Inspect Cache Storage for Chapters [N + 1] through [N + 8] (Ch. 419 .. 426)      |
|        |                                                                          |
|        +---> Already in Cache? ------> Skip (0 network overhead)                  |
|        +---> Missing from Cache? ----> Background fetch & dual-URL cache put      |
|        |                                                                          |
|        v                                                                          |
|  Silent Error Suppression: Ignores failures if network drops; disabled offline    |
+-----------------------------------------------------------------------------------+
```

This predictive lookahead ensures that readers experience **0ms chapter transitions** even if they have not triggered a full offline library download.

---

## 4. PWA Standalone Auto-Sync

When Renegade Reader is installed to a user's mobile home screen or desktop operating system as a standalone PWA (as declared in [[Web-App-Manifest]]):
1. `isStandalone()` checks `window.matchMedia('(display-mode: standalone)').matches` or `window.navigator.standalone === true`.
2. Inspects network conditions: if `navigator.connection?.saveData !== true` (Data Saver is off), it triggers `autoSyncIfInstalled()`.
3. Quietly launches background batch caching so the user's library is completely offline-ready before their next commute or flight.

---

## 5. Storage Management & Cache Deletion

To respect device storage constraints, `OfflineManager.clearOfflineData()`:
1. Iterates through all cache keys in `renegade-reader-v26`.
2. Selectively deletes any URL containing `/read/ch_`.
3. Preserves the core app shell assets (CSS, JS, icons, fonts).
4. Clears `renegade_offline_ready` from `localStorage`.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **PWA Service Worker**: [[Service-Worker-PWA|Service Worker v26 & Caching Strategies]]
- **Clean Routing**: [[Clean-URL-Routing|Clean URL Routing & Redirects]]
- **Download Page UI**: [[build_landing.py|EPUB Download & Offline UI Generation]]
- **PWA Manifest**: [[Web-App-Manifest|Web App Manifest Specification]]
- **Account Dashboard Card**: [[Account-Engine|Cultivator Account Offline Controls]]
- **Vault Root**: [[Home|Vault Entry Point]]
