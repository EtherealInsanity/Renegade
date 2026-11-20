---
title: Package Configuration & Build Pipeline Scripts
tags:
  - configuration
  - npm
  - build
  - scripts
  - deployment
---

# Package Configuration & Build Pipeline Scripts

The root file `package.json` defines project metadata and orchestrates development, compilation, testing, and deployment commands for [[Home|Renegade Reader]].

---

## 1. Full `package.json` Specification

```json
{
  "name": "renegade-reader",
  "version": "1.0.0",
  "description": "Static web publishing platform and reader for Renegade Immortal (仙逆) by Er Gen.",
  "private": true,
  "scripts": {
    "dev": "wrangler pages dev website",
    "deploy": "wrangler pages deploy website",
    "build:chapters": "python3 scripts/build_chapters.py",
    "build:pages": "python3 scripts/html_builder.py",
    "build:landing": "python3 scripts/build_landing.py",
    "build": "python3 scripts/build_chapters.py && python3 scripts/html_builder.py && python3 scripts/build_landing.py",
    "test:vault": "python3 scripts/verify_vault.py"
  }
}
```

---

## 2. Script Catalog & Pipeline Sequencing

```
+-----------------------------------------------------------------------------------+
|                        BUILD & DEPLOYMENT SCRIPT PIPELINE                         |
+-----------------------------------------------------------------------------------+
|  `npm run build`                                                                  |
|        |                                                                          |
|        +---> 1. `npm run build:chapters` (`python3 scripts/build_chapters.py`)     |
|        |     - Extracts 2,093 chapters from EPUB                                  |
|        |     - Normalizes titles, fixes translation typos & possessives           |
|        |     - Outputs `chapters/*.txt` and `website/meta/*.json`                 |
|        |                                                                          |
|        v (Sequential fail-fast execution via `&&`)                                |
|        +---> 2. `npm run build:pages` (`python3 scripts/html_builder.py`)         |
|        |     - Injects `template.html` placeholders                               |
|        |     - Compiles Xianxia micro-tags (+, <!>, <@>, <#>, <&>, <?>)           |
|        |     - Outputs `website/read/ch_*.html`                                   |
|        |                                                                          |
|        v (Sequential fail-fast execution via `&&`)                                |
|        +---> 3. `npm run build:landing` (`python3 scripts/build_landing.py`)       |
|              - Generates homepage, catalog accordions, & EPUB SHA-256 hash        |
|              - Builds dual directory index clean routes                           |
|              - Generates `website/_redirects`                                     |
|                                                                                   |
|  Verification: `npm run test:vault` (`python3 scripts/verify_vault.py`)           |
|  Edge Serving: `npm run dev` / `npm run deploy` (`wrangler pages ...`)            |
+-----------------------------------------------------------------------------------+
```

### Script Execution Reference

| NPM Command | Executed Shell Command | Purpose & Description |
| :--- | :--- | :--- |
| `npm run build` | `python3 scripts/build_chapters.py && python3 scripts/html_builder.py && python3 scripts/build_landing.py` | Deterministic end-to-end pipeline compilation |
| `npm run build:chapters` | `python3 scripts/build_chapters.py` | EPUB extraction & metadata generation ([[build_chapters.py]]) |
| `npm run build:pages` | `python3 scripts/html_builder.py` | Static chapter HTML compilation ([[html_builder.py]]) |
| `npm run build:landing` | `python3 scripts/build_landing.py` | Homepage, catalog, and clean routes generation ([[build_landing.py]]) |
| `npm run dev` | `wrangler pages dev website` | Local edge emulation via Cloudflare Wrangler ([[Cloudflare-Pages-Hosting]]) |
| `npm run deploy` | `wrangler pages deploy website` | Production deployment to Cloudflare Pages edge |
| `npm run test:vault` | `python3 scripts/verify_vault.py` | Obsidian knowledge graph validation ([[Verification-Methodology]]) |

---

## 3. Zero-Dependency Architectural Principle

A notable design feature of `package.json` is the **complete absence of `dependencies` and `devDependencies` dictionaries**.
- **Zero Node.js Runtime Bloat**: Eliminates `node_modules` folders containing thousands of nested packages.
- **Supply-Chain Hardening**: Eliminates risks of NPM supply-chain compromises, malicious package updates, or transitive dependency vulnerabilities.
- **Runtime Portability**: The build pipeline relies strictly on the Python standard library (Python 3.8+), while edge deployment is handled by the globally installed Cloudflare Wrangler CLI.

---

## 4. Connectivity & Cross-References

- **Parent MOC**: [[Configuration-MOC|Configuration Master Index]]
- **Python Pipeline Master**: [[Build-Pipeline-MOC|Build Pipelines Master MOC]]
- **Edge Deployment**: [[Cloudflare-Pages-Hosting|Cloudflare Pages Static Hosting]]
- **Graph Verification**: [[Verification-Methodology|Automated Vault Link Integrity Verification]]
- **Vault Root**: [[Home|Vault Entry Point]]
