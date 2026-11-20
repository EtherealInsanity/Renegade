---
title: Configuration & System Schemas Map of Content
tags:
  - moc
  - configuration
  - schemas
  - pwa
  - manifests
---

# Configuration & System Schemas Map of Content

The **Configuration Tier** of [[Home|Renegade Reader]] defines the operational metadata, packaging configurations, client storage schemas, and Progressive Web App manifests that bind the static build pipelines, frontend reader engine, and edge serverless deployment into a cohesive, production-ready system.

---

## Architectural Role & Scope

```
+-----------------------------------------------------------------------------------+
|                           PROJECT CONFIGURATION MATRIX                            |
+-----------------------------------------------------------------------------------+
|                                                                                   |
|  [ Repository & Tooling ]    [ PWA & Web Platform ]     [ Client State & Schemas] |
|  - `package.json`            - `manifest.webmanifest`   - `localStorage` Keys     |
|  - Python Build Scripts      - Standalone Mode          - Typography Properties   |
|  - Wrangler CLI Commands     - Maskable App Icons       - 5-Color Highlights      |
|  - Vault Verifier Script     - Quick-Action Shortcuts   - JSON Backup / Restore   |
|                                                                                   |
+-----------------------------------------------------------------------------------+
```

Configuration files establish strict contracts between the different architectural layers:
- **Build & Deployment Orchestration**: `package.json` specifies deterministic pipeline sequences linking the extraction, HTML compilation, and edge publishing workflows.
- **Native App Capabilities**: `manifest.webmanifest` transforms the static website into an installable, standalone mobile application on iOS, Android, and desktop operating systems.
- **Data Persistence & Integrity**: `Reader-Settings-Schema` defines the format, defaults, and validation rules for all client-side persistent storage.

---

## Component Inventory & Documentation Index

| Component Note | Primary Configuration File | Architectural Domain | Core Technical Focus |
| :--- | :--- | :--- | :--- |
| [[package.json]] | `package.json` | Monorepo Build & Deploy Scripts | NPM build chain, Wrangler deployment commands, zero-dependency philosophy |
| [[Web-App-Manifest]] | `website/manifest.webmanifest` | PWA Web App Manifest | Standalone display mode, color theming, high-res & maskable icons, shortcuts |
| [[Reader-Settings-Schema]] | LocalStorage & JSON | Client Data Contract | Schema specifications for settings, reading progress, highlights, and backups |

---

## Connectivity & Cross-References

- **Parent Index**: [[Home|Vault Master Index]]
- **Edge Architecture**:
  - [[Edge-Architecture-MOC|Edge Compute & Hosting Architecture]]
  - [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
  - [[Environment-Variables-and-Bindings|Environment Variables, Bindings & Storage Catalog]]
- **Frontend Clients**:
  - [[Frontend-Engine-MOC|Frontend Engine Master MOC]]
  - [[Reader-Engine|Reader UI & Interaction Specification]]
  - [[Service-Worker-PWA|PWA Service Worker Engine v26]]
  - [[Offline-Storage-Manager|Offline Storage & 16-Worker Sync]]
- **Build Pipelines**:
  - [[Build-Pipeline-MOC|Build Pipelines Master MOC]]
  - [[build_chapters.py|EPUB Extraction & Metadata Normalizer]]
  - [[build_landing.py|Landing Page & Catalog Builder]]
  - [[Verification-Methodology|Automated Vault Link Integrity Verification]]
