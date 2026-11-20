---
title: Service Worker & PWA Caching Engine
tags:
  - frontend
  - pwa
  - serviceworker
  - caching
  - offline
---

# Service Worker & PWA Caching Engine

The **Service Worker Engine** (`website/sw.js`) serves as the core networking proxy and offline runtime of [[Home|Renegade Reader]]. Operating under cache version `renegade-reader-v26`, it implements a multi-tier caching architecture combining **Cache-First** delivery for immutable novel chapters with **Network-First** freshness for dynamic application shells.

---

## 1. Precache Asset Inventory (`renegade-reader-v26`)

Upon service worker installation, the engine precaches **34 core assets** (`PRECACHE_ASSETS`, `sw.js:10-45`) required to render the full offline application shell:

```
+-----------------------------------------------------------------------------------+
|                        PRECACHE MANIFEST (34 CORE ASSETS)                         |
+-----------------------------------------------------------------------------------+
|  Navigation Routes (8)     : /, /index.html, /download, /download.html            |
|                              /chapters, /chapters.html, /account, /account.html   |
|  Metadata Documents (4)    : /manifest.webmanifest, /meta/chapters.json           |
|                              /meta/books.json, /meta/stats.json                   |
|  Stylesheets (6)           : /assets/themes.css, /assets/landing.css              |
|                              /assets/reader.css, /assets/waline.css               |
|                              /assets/account.css, /assets/giscus.css              |
|  JavaScript Engines (6)    : /assets/reader.js, /assets/offline-sync.js           |
|                              /assets/anime.min.js, /assets/waline-config.js       |
|                              /assets/account.js, /assets/giscus-config.js         |
|  Images, Covers & Icons (10): /assets/cover.webp, /assets/cover.jpg               |
|                              /assets/bg-desktop.webp, /assets/bg-desktop.jpg      |
|                              /assets/bg-waner.webp, /assets/bg-waner.jpg          |
|                              /assets/icon-192.png, /assets/icon-512.png           |
|                              /assets/apple-touch-icon.png, /assets/favicon.png    |
+-----------------------------------------------------------------------------------+
```

### Installation Fault Tolerance (`Promise.allSettled`)
To guarantee that a single transient network failure or missing secondary asset does not abort the entire PWA installation, the install event wraps caching requests in `Promise.allSettled`:

```javascript
// sw.js:101-110
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => {
      return Promise.allSettled(
        PRECACHE_ASSETS.map(url => cache.add(url))
      );
    }).then(() => self.skipWaiting())
  );
});
```

---

## 2. Multi-Tier Request Routing Architecture

Every incoming `fetch` event is routed according to its resource type, origin, and request mode:

```
+-----------------------------------------------------------------------------------+
|                          SERVICE WORKER FETCH ROUTER                              |
+-----------------------------------------------------------------------------------+
|  Incoming Request                                                                 |
|        |                                                                          |
|        +---> `url.origin !== self.location.origin`? -----> [Bypass SW: Direct Net]|
|        |     (Waline Cloudflare Worker & Unpkg CDNs)                              |
|        v                                                                          |
|  Same-Origin Request                                                              |
|        |                                                                          |
|        +---> `request.mode === 'navigate'` (HTML Documents)                       |
|        |           |                                                              |
|        |           +---> Path includes `/read/` (Chapters)                        |
|        |           |     [Strategy 1: Cache-First]                                |
|        |           |     - Check cache via `getCachedResponse`                    |
|        |           |     - On hit: Return cached HTML (0ms latency)               |
|        |           |     - On miss: Fetch network, cache clone, return response    |
|        |           |     - On total failure: Return `OFFLINE_PAGE_HTML`           |
|        |           |                                                              |
|        |           +---> App Shell Routes (`/`, `/chapters`, `/download`, etc.)   |
|        |                 [Strategy 2: Network-First when Online]                  |
|        |                 - If offline: Return cached response immediately         |
|        |                 - If online: Fetch fresh network response, update cache  |
|        |                 - On network failure: Return cached response fallback    |
|        |                                                                          |
|        +---> Static Assets (CSS, JS, Fonts, Images, Meta JSON)                    |
|              [Strategy 3: Cache-First with Runtime Caching]                       |
|              - Return cached response; on miss fetch from net & cache clone       |
+-----------------------------------------------------------------------------------+
```

---

## 3. URL Normalization Resolver (`getCachedResponse`)

Because [[Clean-URL-Routing]] produces extensionless clean URLs (e.g., `/read/ch_1` and `/account`), while static files and legacy links may reference `.html` extensions or trailing slashes, `getCachedResponse` performs a 3-tier fallback resolution:

```javascript
// sw.js:85-98
async function getCachedResponse(request, url) {
  let cached = await caches.match(request);
  if (cached) return cached;

  const cleanPath = url.pathname.replace(/\/$/, '') || '/';
  cached = await caches.match(cleanPath) || await caches.match(`${cleanPath}/`);
  if (cached) return cached;

  const htmlPath = `${cleanPath}.html`;
  cached = await caches.match(htmlPath);
  if (cached) return cached;

  return null;
}
```

This normalization guarantees that `/chapters`, `/chapters/`, and `/chapters.html` resolve identically without duplicate cache storage or broken navigations.

---

## 4. Offline Fallback Document (`OFFLINE_PAGE_HTML`)

When an uncached chapter or route is requested while the device has no network connection ("Spiritual Qi Disconnected"), the worker synthesizes an inline HTML response:

```html
<!-- sw.js:48-82 excerpt -->
<div class="offline-box">
  <h1 style="color: var(--accent-color);">Spiritual Qi Disconnected</h1>
  <p>You are currently offline. Any chapters you downloaded or opened are accessible with zero restrictions.</p>
  <div class="action-links">
    <a href="/" class="btn-primary">Library Home</a>
    <a href="/chapters" class="btn-secondary">Chapters Index</a>
    <a href="/download" class="btn-secondary">Offline Storage</a>
  </div>
</div>
```

---

## 5. Lifecycle Management & Cache Eviction

- **`install`**: Precaches the 34 app shell assets and calls `self.skipWaiting()` to activate immediately without waiting for open reader tabs to close.
- **`activate`**: Scans all cache namespaces via `caches.keys()`, purging any legacy cache buckets (e.g. `renegade-reader-v25` or earlier) and invoking `self.clients.claim()` to control all existing clients instantly.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Frontend-Engine-MOC|Frontend Engine Master Index]]
- **Bulk Downloader**: [[Offline-Storage-Manager|16-Worker Offline Download Manager]]
- **Edge URL Routing**: [[Clean-URL-Routing|Clean URL Routing & Redirects]]
- **PWA Manifest**: [[Web-App-Manifest|Web App Manifest Specification]]
- **Edge Deployment**: [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
- **Vault Root**: [[Home|Vault Entry Point]]
