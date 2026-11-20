---
title: Edge Architecture & Serverless Backend Map of Content
tags:
  - moc
  - backend
  - edge
  - cloudflare
  - architecture
---

# Edge Architecture & Serverless Backend Map of Content

The **Edge Architecture & Backend Tier** of [[Home|Renegade Reader]] is a decentralized, serverless platform built on the Cloudflare ecosystem. It combines zero-maintenance static edge publishing on Cloudflare Pages, serverless edge compute via Cloudflare Pages Functions (`functions/`), high-performance distributed key-value storage (`HIGHLIGHTS_KV`), and an independent Cloudflare Worker running Waline discussions.

---

## High-Level Edge Topology

```
+-----------------------------------------------------------------------------------+
|                        CLOUDFLARE EDGE & SERVERLESS TOPOLOGY                      |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|                                [ Client Browser ]                                 |
|                                         |                                         |
|                 +-----------------------+-----------------------+                 |
|                 |                                               |                 |
|       (Static Assets & HTML)                          (API & Annotations)         |
|                 v                                               v                 |
|    +-------------------------+                     +-------------------------+    |
|    | Cloudflare Pages Edge   |                     | Cloudflare Pages        |    |
|    | Global Anycast CDN      |                     | Functions API           |    |
|    | - Static website/ files |                     | `/api/highlights`       |    |
|    | - `_redirects` 301 Rules|                     +-------------------------+    |
|    | - Dual Index Clean URLs |                                  |                 |
|    +-------------------------+                                  v                 |
|                                                    +-------------------------+    |
|                 +--------------------------------- | `HIGHLIGHTS_KV`         |    |
|                 |                                  | Global Distributed KV   |    |
|                 v                                  +-------------------------+    |
|    +-------------------------+                                                    |
|    | External Waline Worker  |                                                    |
|    | `waline-on-worker`      |                                                    |
|    | Cloudflare D1 / SQLite  |                                                    |
|    +-------------------------+                                                    |
+-----------------------------------------------------------------------------------+
```

---

## Edge Architectural Principles

1. **Static Pre-Compilation**: The novel's 2,093 chapters, 13 volumes, and catalog pages are fully pre-compiled into static HTML, CSS, JavaScript, and JSON metadata by the Python build pipelines ([[build_chapters.py]], [[html_builder.py]], [[build_landing.py]]). Cloudflare Pages serves these assets directly from edge nodes with sub-50ms Time to First Byte (TTFB).
2. **Serverless Functions Without Cold Starts**: High-frequency user features (such as annotation synchronization) run on V8 isolates via Cloudflare Pages Functions ([[Highlights-API-Function]]), eliminating container spin-up latencies.
3. **Graceful Degradation by Design**: If serverless KV bindings are absent (e.g. during local testing or static previews), the edge API returns clean 200 OK responses with `status: 'local_only'`, allowing the client's `localStorage` engine to maintain full functionality without runtime exceptions.
4. **Clean Extensionless Routing**: Built-in 301 edge redirects ([[Clean-URL-Routing]]) and dual directory-index HTML mirroring guarantee clean, canonical URLs (`/chapters`, `/download`, `/account`, `/read/ch_<N>`) across browsers and search crawlers.

---

## Component Inventory & Documentation Index

| Component Note | Target Source Path | Architectural Role | Core Technical Focus |
| :--- | :--- | :--- | :--- |
| [[Highlights-API-Function]] | `functions/api/highlights.js` | Cloudflare Pages Function | GET/POST handlers, KV namespace binding, Bearer auth, local fallback |
| [[Cloudflare-Pages-Hosting]] | `website/`, `package.json` | Global Edge Hosting | Static asset deployment, Wrangler CLI, caching headers, `wrangler.toml` |
| [[Clean-URL-Routing]] | `website/_redirects` | Edge URL Normalization | 301 redirect rules, dual directory generation, route collision cleanup |
| [[Environment-Variables-and-Bindings]] | Project Configuration | Configuration Catalog | KV bindings, Waline Worker endpoint, localStorage keys, fallback contracts |

---

## Inter-System Connectivity & Cross-References

- **Parent Index**: [[Home|Vault Master Index]]
- **Frontend Clients**:
  - [[Frontend-Engine-MOC|Frontend Engine Master MOC]]
  - [[Highlight-and-Notes-Engine|In-Reader Highlights & Cloud Sync]]
  - [[Waline-Integration|Waline Comments Worker & Privacy Interceptor]]
  - [[Service-Worker-PWA|PWA Service Worker Engine v26]]
  - [[Account-Engine|Cultivator Account & Profile Engine]]
- **Build Pipelines**:
  - [[Build-Pipeline-MOC|Build Pipelines Master MOC]]
  - [[build_landing.py|Landing Page & Redirects Generator]]
  - [[html_builder.py|Static HTML Chapter Compiler]]
- **Configuration & Deployment**:
  - [[Configuration-MOC|Configuration Master MOC]]
  - [[package.json|NPM Scripts & Monorepo Build Pipeline]]
  - [[Web-App-Manifest|PWA Web App Manifest]]
