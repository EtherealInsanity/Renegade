---
title: Verification Methodology & Automated Testing Suite
type: verification-specification
tags:
  - testing
  - verification
  - graph-algorithms
  - links
  - ci-cd
created: 2026-11-09
---

# Verification Methodology & Automated Testing Suite

The integrity of the Renegade Reader system and its Obsidian documentation vault is guaranteed through automated programmatic verification engines, unit tests, and topological graph validation algorithms.

---

## 1. Vault Knowledge Graph Verification Engine (`scripts/verify_vault.py`)

The primary verification engine is implemented in `scripts/verify_vault.py` (1,129 lines), designed to rigorously audit link integrity, orphan notes, and graph connectivity.

```
       [Vault Directory: vault/]
                  │
                  ▼
         ┌─────────────────┐
         │   VaultIndex    │ ── Indexes all .md files, filenames, stems,
         └─────────────────┘    headings, and block anchors (^block-id)
                  │
                  ▼
         ┌─────────────────┐
         │Link Extractor   │ ── Masks fenced code blocks, comments, and
         └─────────────────┘    extracts [[Target]], [[Target|Alias]], etc.
                  │
                  ▼
         ┌─────────────────┐
         │  Link Resolver  │ ── Evaluates exact relpaths, shortest-paths,
         └─────────────────┘    heading hashes, and block anchors
                  │
                  ▼
         ┌─────────────────┐
         │   VaultGraph    │ ── Computes BFS reachability, in/out degrees,
         └─────────────────┘    orphans, WCC, and Tarjan's SCC
                  │
                  ▼
         [Exit Code: 0 on Pass / 1 on Fail]
```

### 1.1 Wikilink Syntax Support
The engine validates all valid Obsidian link formats:
- Basic note links: `[[NoteName]]`
- Aliased note links: `[[NoteName|Custom Display Label]]`
- Note heading links: `[[NoteName#Heading Title]]`
- Heading links with aliases: `[[NoteName#Heading Title|Custom Label]]`
- Block reference links: `[[NoteName#^block-id]]`
- Intra-note heading links: `[[#Local Heading]]`
- Embedded note/transclusion links: `![[NoteName]]`

### 1.2 Line-Preserving Syntax Masking (`VaultLinkExtractor`)
To prevent false-positive broken link reports from code snippets, documentation samples, and math formulas, `VaultLinkExtractor.mask_content` masks the following patterns while preserving line numbering:
1. **Fenced Code Blocks**: Matches 3+ backticks or tildes (` ``` ` or `~~~`) with arbitrary language identifiers; replaces block interior with newlines (`\n`).
2. **Display Math Blocks**: Matches `$$...$$` and replaces with newlines.
3. **HTML & Obsidian Comments**: Matches `<!-- ... -->` and `%% ... %%`.
4. **Inline Code Spans**: Matches `` `code` `` and masks with spaces.
5. **Inline Math**: Matches `$x$` and masks with spaces.
6. **Escaped Table Pipes**: Normalizes `\|` to `|` within markdown table cells.

### 1.3 Resolution Hierarchy (`VaultLinkResolver`)
When resolving a link `[[target]]`:
1. **Intra-Note Anchor**: If `target` is empty (e.g. `[[#Section]]`), resolves against the source document.
2. **Path-Based Lookup**: If `target` contains `/`, tests:
   - Relative to source document parent directory: `(source.parent / target)`.
   - Relative to vault root: `(vault_root / target)`.
3. **Shortest-Path Search**: If no `/` is present:
   - Matches against note stem index: `self.by_stem[target]`.
   - Matches against exact filename: `self.by_filename[target]`.
   - Fallback case-insensitive stem/filename matching.
4. **Subpath & Anchor Verification**:
   - For headings (`#heading`): Cleans formatting (markdown asterisks/backticks) and matches against lowercased headings indexed in `self.headings[file]`.
   - For blocks (`#^id`): Validates presence in `self.blocks[file]`.

### 1.4 Topological Graph Analysis (`VaultGraph`)
The graph model tracks nodes (markdown notes) and directed edges (resolved wikilinks):
- **Degree Constraints**:
  $$\text{In-Degree}(v) = |\text{rev\_adj}[v]| \ge 1, \quad \forall v \in \text{Vault}$$
  $$\text{Out-Degree}(v) = |\text{adj}[v]| \ge 1, \quad \forall v \in \text{Vault}$$
- **Orphan Classification**:
  - `isolated`: In-degree = 0 and Out-degree = 0.
  - `inbound_orphans`: In-degree = 0 (unreachable by any other note; root entry point is exempt in relaxed mode).
  - `outbound_orphans`: Out-degree = 0 (dead ends with no outbound links).
- **BFS Reachability**:
  Starts from the located entry point (`vault/00-Meta/Home.md` or `vault/Home.md`) and validates that all content notes are reachable ($\text{Unreachable} = \emptyset$).
- **Weakly Connected Components (WCC)**:
  Runs undirected BFS to verify the entire vault forms a single connected graph ($\text{WCC Count} = 1$).
- **Strongly Connected Components (SCC)**:
  Uses an iterative implementation of Tarjan's algorithm. Because it avoids recursive stack frames via heap-allocated `dfs_stack`, it handles arbitrarily deep note graphs without `RecursionError`.
- **Reciprocity Metric**:
  Measures the ratio of bidirectional links across the vault:
  $$\text{Reciprocity} = \frac{|\{(u, v) \in E \mid (v, u) \in E\}|}{|E|}$$

---

## 2. Executing the Automated Verification Suite

### Running the Vault Validator
```bash
# Standard validation against vault/
python3 scripts/verify_vault.py

# Strict validation (enforces heading anchors and strict case-matching)
python3 scripts/verify_vault.py --strict

# Output machine-readable JSON summary
python3 scripts/verify_vault.py --json-out vault_audit.json
```

### Running the Unit Test Suite
The project contains 36 passing unit tests in `tests/test_verify_vault.py` and `tests/adversarial_challenger_test.py`:
```bash
python3 -m unittest discover -s tests -p "*test*.py" -v
```

---

## 3. Python Build Pipeline Verification

The Python static build pipeline is verified using direct deterministic execution:

### 3.1 Pipeline Step Execution
```bash
cd "/home/dusk/Documents/Renegade Reader"

# Step 1: Chapter normalization & metadata generation
python3 scripts/build_chapters.py

# Step 2: Static HTML compilation
python3 scripts/html_builder.py

# Step 3: Landing, catalog, and clean routes generation
python3 scripts/build_landing.py
```

### 3.2 Metadata Assertions
Verify novel-wide statistics in `website/meta/stats.json`:
```python
import json

with open("website/meta/stats.json") as f:
    stats = json.load(f)

assert stats["title"] == "Renegade Immortal"
assert stats["author"] == "Er Gen (耳根)"
assert stats["total_chapters"] == 2093
assert stats["total_words"] == 3960189
assert stats["total_books"] == 13
print("✓ Metadata statistics confirmed.")
```

### 3.3 Translation Nuances & Duplicate Chapter Audit
Audit the four duplicate chapter IDs and Postscript in `website/meta/chapters.json`:
```python
from collections import Counter
import json

with open("website/meta/chapters.json") as f:
    chapters = json.load(f)

counts = Counter(c["chapter"] for c in chapters)
duplicates = sorted([ch for ch, cnt in counts.items() if cnt > 1])

# Expect exact translation split chapters
assert duplicates == [717, 975, 1022, 1740], f"Unexpected duplicates: {duplicates}"
assert any(c["chapter"] == 2093 for c in chapters), "Postscript Ch. 2093 missing"
print("✓ Translation nuances and duplicate chapter IDs confirmed.")
```
For complete technical analysis of duplicate IDs, see [[Chapter-Index-Nuances]].

---

## 4. Cloudflare & Offline Architecture Verification

1. **Service Worker Cache Identification**:
   Verify that `website/sw.js` and `website/assets/offline-sync.js` specify identical cache version identifiers:
   ```bash
   grep -n "renegade-reader-v26" website/sw.js website/assets/offline-sync.js
   ```
2. **Clean URL Redirect Verification**:
   Inspect `website/_redirects` to ensure 301 mappings exist for all primary routes:
   - `/index.html -> / 301`
   - `/chapters.html -> /chapters 301`
   - `/download.html -> /download 301`
   - `/account.html -> /account 301`
3. **EPUB Checksum Verification**:
   Verify the SHA-256 hash of `website/download/Renegade_Immortal.epub`:
   ```bash
   sha256sum website/download/Renegade_Immortal.epub
   # Expected: f6fa17a672955c1a27dce4c58a9043243cccd96aca47565dae207875e15b139d
   ```

---

## Navigation
- Return to Vault Root: [[Home]]
- Back to Meta Index: [[00-Meta/Home]]
- Previous: [[Glossary]]
- Related Verification Blueprints:
  - Architecture Overview: [[Architecture-Overview]]
  - End-to-End Pipeline: [[Data-Flow-Pipeline]]
  - Chapter Normalization: [[build_chapters.py]]
  - Static HTML Builder: [[html_builder.py]]
  - Volume Catalog Builder: [[build_landing.py]]
  - Configuration Manifest: [[package.json]]
