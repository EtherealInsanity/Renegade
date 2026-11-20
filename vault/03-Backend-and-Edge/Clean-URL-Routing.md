---
title: Clean URL Routing & Redirects Architecture
tags:
  - backend
  - edge
  - routing
  - redirects
  - cloudflare
  - cleanurls
---

# Clean URL Routing & Redirects Architecture

A primary architectural objective of [[Home|Renegade Reader]] is providing clean, extensionless URLs (`/chapters`, `/download`, `/account`, `/read/ch_1`) without trailing file extensions (`.html`) or directory trailing slash artifacts (`/chapters/`). This is achieved through a multi-layer routing strategy combining **Cloudflare Pages edge 301 redirects** (`website/_redirects`), **dual directory-index HTML mirroring** by [[build_landing.py]], and **Service Worker URL normalization** in [[Service-Worker-PWA]].

---

## 1. Cloudflare Pages 301 Redirect Rules (`_redirects`)

To eliminate canonicalization ambiguities and prevent broken bookmarks when users or external search engines request legacy `.html` links, `website/_redirects` configures HTTP 301 Permanent Redirects executed directly at Cloudflare's edge PoPs:

```
# website/_redirects:1-6
/index.html       /            301
/chapters.html    /chapters    301
/download.html    /download    301
/account.html     /account     301
```

```
+-----------------------------------------------------------------------------------+
|                        EDGE 301 REDIRECT DECISION TREE                            |
+-----------------------------------------------------------------------------------+
|  Incoming HTTP Request                                                            |
|        |                                                                          |
|        +---> Request equals `/chapters.html`                                      |
|        |     ---> Cloudflare Edge emits HTTP 301 Redirect to `/chapters`          |
|        |                                                                          |
|        +---> Request equals `/download.html`                                      |
|        |     ---> Cloudflare Edge emits HTTP 301 Redirect to `/download`          |
|        |                                                                          |
|        +---> Request equals `/account.html`                                       |
|        |     ---> Cloudflare Edge emits HTTP 301 Redirect to `/account`           |
|        |                                                                          |
|        +---> Request equals `/index.html`                                         |
|              ---> Cloudflare Edge emits HTTP 301 Redirect to `/`                  |
+-----------------------------------------------------------------------------------+
```

---

## 2. Dual Directory-Index HTML Mirroring Pattern

Cloudflare Pages automatically serves an `index.html` located inside a matching directory when an extensionless clean route is requested (e.g., serving `website/chapters/index.html` for a request to `/chapters`).

To ensure that both direct file paths and clean routes resolve with 100% reliability, [[build_landing.py]] executes a dual-generation compilation pattern:

```
+-----------------------------------------------------------------------------------+
|                     DUAL ROOT & DIRECTORY INDEX GENERATION                        |
+-----------------------------------------------------------------------------------+
|  Route Name       Root File Generated           Directory Index File Generated    |
|  ----------       -------------------           ------------------------------    |
|  Homepage         `website/index.html`          -                                 |
|  Chapters         `website/chapters.html`       `website/chapters/index.html`     |
|  Download         `website/download.html`       `website/download/index.html`     |
|  Account          `website/account.html`        `website/account/index.html`      |
+-----------------------------------------------------------------------------------+
```

By generating both variants, the repository ensures zero 404 errors regardless of whether the site is served via Cloudflare Pages, a local static web server, GitHub Pages, or a staging preview container.

---

## 3. Chapter Routing & URL Standardization

For all 2,093 novel chapters, [[html_builder.py]] strictly generates internal hyperlinks without `.html` extensions:
$$\text{Next / Prev Href} = \text{"/read/ch\_" } + \text{ch\_num}$$

### Service Worker Normalization (`getCachedResponse`)
When navigating between chapters, [[Service-Worker-PWA]] (`website/sw.js`) matches requests against Cache Storage across three tiers:
1. Exact match: `caches.match(request)`
2. Clean pathname: `caches.match(cleanPath)` or `caches.match(cleanPath + '/')`
3. Extension fallback: `caches.match(cleanPath + '.html')`

Similarly, the [[Offline-Storage-Manager]] stores both `/read/ch_<N>` and `/read/ch_<N>.html` during bulk downloads, ensuring instantaneous 0ms cache hits under either URL scheme.

---

## 4. Collision & Phantom Redirect Prevention

During early development iterations (commit `aaa72f9e` and commit `632d855f`), a collision issue occurred where an orphan file `website/read/index.html` or `website/read.html` caused Cloudflare Pages to attempt recursive trailing-slash redirects on chapter requests, resulting in an `ERR_FAILED` or redirect loop.

To permanently safeguard against routing collisions, `scripts/build_landing.py` automatically checks for and removes any conflicting files on every build run:

```python
# scripts/build_landing.py:1146-1153
for orphan in [
    os.path.join(WEBSITE_DIR, "read", "index.html"),
    os.path.join(WEBSITE_DIR, "read.html"),
]:
    if os.path.exists(orphan):
        os.remove(orphan)
        print(f"Removed collision orphan: {orphan}")
```

---

## 5. Connectivity & Cross-References

- **Parent MOC**: [[Edge-Architecture-MOC|Edge Architecture Master Index]]
- **Static Hosting**: [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
- **Landing Build Pipeline**: [[build_landing.py|Homepage, Catalog & Redirects Generator]]
- **Chapter HTML Compiler**: [[html_builder.py|Static HTML Chapter Compiler]]
- **PWA Service Worker**: [[Service-Worker-PWA|Service Worker v26 Routing Strategies]]
- **Offline Engine**: [[Offline-Storage-Manager|16-Worker Offline Download Manager]]
- **Vault Root**: [[Home|Vault Entry Point]]
