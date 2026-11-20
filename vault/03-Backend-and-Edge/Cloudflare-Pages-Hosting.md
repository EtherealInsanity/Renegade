---
title: Cloudflare Pages Hosting & Edge Topology
tags:
  - backend
  - edge
  - cloudflare
  - hosting
  - deployment
  - cdn
---

# Cloudflare Pages Hosting & Edge Topology

The hosting and edge distribution of [[Home|Renegade Reader]] is anchored on **Cloudflare Pages**. By combining globally distributed Anycast edge caching with serverless edge compute (`functions/`), Cloudflare Pages delivers sub-millisecond reader loads for all 2,093 chapters across 300+ data centers worldwide.

---

## 1. Hosting Topology & Build Output

The platform separates build-time pre-compilation from run-time edge delivery:

```
+-----------------------------------------------------------------------------------+
|                        CLOUDFLARE PAGES HOSTING LIFECYCLE                         |
+-----------------------------------------------------------------------------------+
|  Monorepo Repository (`git@github.com:EtherealInsanity/Renegade.git`)             |
|        |                                                                          |
|        v                                                                          |
|  Build Trigger (`npm run build`):                                                 |
|  - `python3 scripts/build_chapters.py` (Normalizes EPUB, creates metadata)         |
|  - `python3 scripts/html_builder.py`   (Compiles 2,093 chapter HTML files)        |
|  - `python3 scripts/build_landing.py`  (Builds catalog, download, & clean routes) |
|        |                                                                          |
|        v                                                                          |
|  Static Build Output Directory: `website/` (~65 MB total)                         |
|  Edge Functions Directory     : `functions/` (mounts serverless endpoints)        |
|        |                                                                          |
|        v                                                                          |
|  Deployment Command: `wrangler pages deploy website`                              |
|        |                                                                          |
|        v                                                                          |
|  Cloudflare Global Anycast Edge Network (300+ Cities Worldwide)                   |
|  - HTTP/3 (QUIC) & TLS 1.3 Termination                                            |
|  - Automatic Brotli & Gzip Compression                                            |
|  - Built-in Global DDoS Mitigation                                                |
+-----------------------------------------------------------------------------------+
```

---

## 2. Monorepo Scripts & Wrangler CLI

As declared in [[package.json]], developer workflows and deployment commands are unified through standard npm scripts:

```json
// package.json:6-14
"scripts": {
  "dev": "wrangler pages dev website",
  "deploy": "wrangler pages deploy website",
  "build:chapters": "python3 scripts/build_chapters.py",
  "build:pages": "python3 scripts/html_builder.py",
  "build:landing": "python3 scripts/build_landing.py",
  "build": "python3 scripts/build_chapters.py && python3 scripts/html_builder.py && python3 scripts/build_landing.py",
  "test:vault": "python3 scripts/verify_vault.py"
}
```

- **Local Development (`npm run dev`)**:
  Spins up the local Cloudflare Pages runtime using the Wrangler CLI:
  ```bash
  wrangler pages dev website
  ```
  This emulates edge routing rules, directory index resolution, and mounts functions from `functions/` on local port 8788.
- **Production Edge Deployment (`npm run deploy`)**:
  Pushes the static output and compiled functions to Cloudflare Pages:
  ```bash
  wrangler pages deploy website
  ```

---

## 3. Caching Policies & Edge Performance

Cloudflare Pages applies optimized caching policies based on resource mutability:

| Resource Type | Cache-Control Header | Edge Behavior | Client Behavior |
| :--- | :--- | :--- | :--- |
| **Static Chapters (`/read/ch_*`)** | `public, max-age=31536000, immutable` | Cached indefinitely on Cloudflare edge | Cached permanently via [[Service-Worker-PWA]] |
| **Media & Fonts (`/assets/*.webp`, `*.png`)** | `public, max-age=2592000` | Cached 30 days across edge PoPs | Stored in local Cache Storage |
| **App Shell & Scripts (`reader.js`, `themes.css`)** | `public, max-age=0, must-revalidate` | Evaluates ETag against origin | Revalidated with Network-First strategy |
| **Metadata JSON (`meta/chapters.json`)** | `public, max-age=3600` | Cached 1 hour at edge | Precached in Service Worker |

---

## 4. Recommended Declarative `wrangler.toml` Specification

To transition repository deployment from dashboard-only bindings to declarative Infrastructure as Code (IaC), the following `wrangler.toml` specification is established for the project:

```toml
name = "renegade-reader"
compatibility_date = "2024-09-23"
pages_build_output_dir = "website"

# Cloudflare Pages Functions KV Namespace Binding
[[kv_namespaces]]
binding = "HIGHLIGHTS_KV"
id = "<PRODUCTION_KV_NAMESPACE_ID>"
preview_id = "<PREVIEW_KV_NAMESPACE_ID>"

# Environment Variables
[vars]
ENVIRONMENT = "production"
WALINE_SERVER_URL = "https://waline-on-worker.anc1ent-0.workers.dev"
```

This configuration ensures that any deployment pipeline automatically binds the `HIGHLIGHTS_KV` storage namespace required by [[Highlights-API-Function]].

---

## 5. Security & Edge Hardening

- **Automatic TLS 1.3 Termination**: Zero-roundtrip resumption (0-RTT) over TLS 1.3 ensures encrypted transmission with zero latency penalty.
- **HTTP/3 (QUIC) Transport**: Enables multiplexed streaming over UDP, preventing head-of-line blocking on unstable mobile networks.
- **CORS Configuration**: The edge highlights API applies permissive `Access-Control-Allow-Origin: *` headers, allowing cross-subdomain embedding or standalone PWA client requests.

---

## 6. Connectivity & Cross-References

- **Parent MOC**: [[Edge-Architecture-MOC|Edge Architecture Master Index]]
- **Clean URLs**: [[Clean-URL-Routing|Clean URL Routing & Redirects]]
- **Edge API Function**: [[Highlights-API-Function|Highlights Cloudflare Pages API]]
- **NPM Scripts**: [[package.json|Monorepo Scripts & Configuration]]
- **Environment Bindings**: [[Environment-Variables-and-Bindings|Environment Variables, Bindings & Storage Catalog]]
- **PWA Service Worker**: [[Service-Worker-PWA|Service Worker v26 & Caching Strategies]]
- **Vault Root**: [[Home|Vault Entry Point]]
