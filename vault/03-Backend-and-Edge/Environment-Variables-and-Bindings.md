---
title: Environment Variables, Bindings & Storage Catalog
tags:
  - backend
  - edge
  - configuration
  - kv
  - storage
  - localstorage
---

# Environment Variables, Bindings & Storage Catalog

This document provides the definitive reference catalog of all **environment bindings**, **serverless KV namespaces**, **external network endpoints**, and **client-side storage keys** utilized across [[Home|Renegade Reader]].

---

## 1. Cloudflare Pages Edge Bindings

The serverless edge functions (`functions/api/highlights.js`) interface with Cloudflare edge resources through the `env` execution context:

| Binding Identifier | Resource Type | Target Consumer | Required in Production | Fallback Behavior when Unbound |
| :--- | :--- | :--- | :--- | :--- |
| `HIGHLIGHTS_KV` | Cloudflare KV Namespace | [[Highlights-API-Function]] | Recommended | Returns `{ status: 'local_only' }`. LocalStorage remains authoritative. |
| `ENVIRONMENT` | String Variable | Edge Functions / Build | Optional | Defaults to `"production"` in deployment, `"development"` in Wrangler. |
| `WALINE_SERVER_URL` | String Variable | Edge & Templates | Optional | Defaults to `https://waline-on-worker.anc1ent-0.workers.dev`. |

```
+-----------------------------------------------------------------------------------+
|                        EDGE BINDING RESOLUTION ARCHITECTURE                       |
+-----------------------------------------------------------------------------------+
|  Request to `/api/highlights`                                                     |
|        |                                                                          |
|        v                                                                          |
|  Inspect `env.HIGHLIGHTS_KV`                                                      |
|        |                                                                          |
|        +---> BOUND: Connects to Cloudflare Distributed KV Storage                 |
|        |     Keys: `user_hl:<user>` and `token_hl:<token[:32]>`                   |
|        |                                                                          |
|        +---> UNBOUND: Emits HTTP 200 with `{ errno: 0, status: 'local_only' }`    |
|              Client silently preserves notes in browser LocalStorage              |
+-----------------------------------------------------------------------------------+
```

---

## 2. External Network Endpoints & Third-Party CDNs

To eliminate latency and ensure security boundaries, external network communication is strictly restricted to approved endpoints:

| Endpoint URL | Protocol | Role / Functionality | Security & Privacy Protections |
| :--- | :--- | :--- | :--- |
| `https://waline-on-worker.anc1ent-0.workers.dev` | HTTPS / WSS | Live comment feeds, user auth, pageview counts | Telemetry stripped by client interceptor ([[Waline-Integration]]) |
| `https://unpkg.com/@waline/client@v3` | HTTPS | Dynamic loader for Waline client script and Twemoji | Preconnected via `<link rel="preconnect">` in document `<head>` |
| Local (`/assets/anime.min.js`) | Same-Origin | Smooth animations & 3D tilt ([[AnimeJS-Micro-Interactions]]) | Bundled locally; zero external network requests |

---

## 3. Client Storage Catalog (LocalStorage Keys)

The client maintains all user preferences and offline states within `window.localStorage` without tracking cookies. Detailed JSON schemas are documented in [[Reader-Settings-Schema]]:

| Storage Key | Data Format | Originating Component | Description |
| :--- | :--- | :--- | :--- |
| `renegade_reader_settings` | JSON Object | [[Reader-Engine]] | Typography, font size, line height, max width, active theme |
| `renegade_last_read` | JSON Object | [[Reader-Engine]] | Chapter number, title, and last read timestamp |
| `renegade_highlights` | JSON Dictionary | [[Highlight-and-Notes-Engine]] | Map of highlight IDs to annotations, colors, and notes |
| `renegade_notes_ch_<N>` | String | [[Reader-Engine]] | Free-form summary notes attached to specific chapters |
| `renegade_offline_ready` | String (`"true"`) | [[Offline-Storage-Manager]] | Flag indicating all 2,093 chapters are cached in Cache Storage |
| `renegade_user_avatar` | Base64 Data URL | [[Account-Engine]] | Custom cultivator profile avatar image |
| `WALINE_USER` | JSON Object | [[Waline-Integration]] | Waline session token, email, display name, and avatar URL |

---

## 4. Cache Storage Namespaces (Service Worker)

Under the Cache Storage API (`window.caches`), the application utilizes a single unified cache bucket:

- **Cache Namespace**: `renegade-reader-v26`
- **Managed By**: [[Service-Worker-PWA]] (`website/sw.js`) and [[Offline-Storage-Manager]] (`website/assets/offline-sync.js`).
- **Contents**:
  - 34 precached core application shell assets.
  - All 2,093 pre-compiled chapter HTML documents (cached under both `/read/ch_<N>` and `/read/ch_<N>.html`).
- **Eviction Lifecycle**: Any prior cache namespaces (e.g. `renegade-reader-v25`) are deleted automatically during the Service Worker `activate` event.

---

## 5. Security & Isolation Guarantees

1. **Zero Cookie Footprint**: The application does not set or require HTTP cookies for core reading, navigation, settings, or offline caching.
2. **Third-Party Bypass in Service Worker**: Any request whose origin does not match `self.location.origin` bypasses `sw.js` caching directly, ensuring that sensitive Waline authentication tokens and external CDN scripts are never improperly intercepted or stale-cached.
3. **Telemetry Sanitization**: The in-browser fetch interceptor strips client IP addresses (`addr`), browser types (`browser`), and operating system info (`os`) before comments are inserted into the DOM.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Edge-Architecture-MOC|Edge Architecture Master Index]]
- **Edge API Handler**: [[Highlights-API-Function|Highlights Cloudflare Pages API]]
- **Static Hosting**: [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
- **Client Settings Schema**: [[Reader-Settings-Schema|LocalStorage Schema Specification]]
- **Community Backend**: [[Waline-Integration|Waline Cloudflare Worker & Cultivator Hierarchy]]
- **PWA Service Worker**: [[Service-Worker-PWA|Service Worker v26 Routing Strategies]]
- **Vault Root**: [[Home|Vault Entry Point]]
