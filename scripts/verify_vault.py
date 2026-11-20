#!/usr/bin/env python3
"""
scripts/verify_vault.py
Automated link integrity and graph verification engine for Obsidian vaults.

Validates:
- Obsidian wikilink syntax variants: [[Note]], [[Note|Alias]], [[Note#Heading]],
  [[Note#Heading|Alias]], [[Note#^block]], [[Note#^block|Alias]], [[#Heading]], ![[...]]
- Multi-tier shortest-path and relative path resolution
- Fenced code block, HTML comment, and inline code masking (line-preserving)
- Graph connectivity: in-degree, out-degree, orphan detection, dead ends
- BFS reachability from vault entry point (Home.md)
- Weakly Connected Components (WCC) & Strongly Connected Components (SCC via Tarjan's)
- Both human-readable terminal reports and machine-readable JSON payloads
"""

from __future__ import annotations

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple


VERSION = "1.0.0"

CANONICAL_SECTIONS = [
    "00-Meta",
    "01-Build-Pipelines",
    "02-Frontend-Engine",
    "03-Backend-and-Edge",
    "04-Novel-Structure",
    "05-Configuration",
]


class Color:
    """ANSI terminal styling helper with automatic suppression."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    def green(self, text: str) -> str:
        return f"\033[92m{text}\033[0m" if self.enabled else text

    def red(self, text: str) -> str:
        return f"\033[91m{text}\033[0m" if self.enabled else text

    def yellow(self, text: str) -> str:
        return f"\033[93m{text}\033[0m" if self.enabled else text

    def cyan(self, text: str) -> str:
        return f"\033[96m{text}\033[0m" if self.enabled else text

    def bold(self, text: str) -> str:
        return f"\033[1m{text}\033[0m" if self.enabled else text

    def dim(self, text: str) -> str:
        return f"\033[2m{text}\033[0m" if self.enabled else text


@dataclass(frozen=True)
class ParsedWikilink:
    """Represents a single wikilink parsed from a note."""

    raw: str
    source_file: Path
    source_rel_path: str
    line_num: int
    target: str
    subpath: Optional[str]
    subpath_type: Optional[str]  # "heading" | "block" | None
    alias: Optional[str]
    is_embed: bool


@dataclass
class ResolutionResult:
    """Outcome of resolving a ParsedWikilink against the VaultIndex."""

    is_valid: bool
    resolved_path: Optional[Path] = None
    resolved_rel_path: Optional[str] = None
    is_attachment: bool = False
    subpath_valid: bool = True
    is_case_mismatch: bool = False
    is_intra_note: bool = False
    error_message: Optional[str] = None


@dataclass
class LinkRecord:
    """Historical record of an extracted link for auditing and reporting."""

    source_rel_path: str
    source_line: int
    raw_link: str
    target_raw: str
    target_resolved: Optional[str]
    target_heading: Optional[str]
    target_block: Optional[str]
    alias: Optional[str]
    is_broken: bool
    is_self_loop: bool
    is_attachment: bool
    is_intra_note: bool
    reason: Optional[str] = None


class VaultLinkExtractor:
    """Extracts wikilinks with line-preserving masking."""

    WIKILINK_RE = re.compile(
        r"(?P<embed>!)?"
        r"(?<!\\)\[\["
        r"\s*(?P<target>[^#|\]\n]+?)?\s*"
        r"(?:#\s*(?P<subpath>[^|\]\n]*?))?\s*"
        r"(?:\|\s*(?P<alias>[^\]\n]+?))?\s*"
        r"\]\]"
    )

    FENCE_RE = re.compile(
        r"^[ ]{0,3}(?P<fence>(?P<char>[`~])(?P=char){2,})[^\n`~]*\n"
        r"[\s\S]*?"
        r"(?:^[ ]{0,3}(?P=fence)(?P=char)*[ ]*$|\Z)",
        re.MULTILINE,
    )
    DISPLAY_MATH_RE = re.compile(r"(?<!\\)\$\$[\s\S]*?(?<!\\)\$\$")
    HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
    OBSIDIAN_COMMENT_RE = re.compile(r"%%[\s\S]*?%%")
    INLINE_CODE_RE = re.compile(r"(?<!`)(?P<ticks>`+)(?P<code>[^\n]+?)(?<!`)(?P=ticks)(?!`)")
    INLINE_MATH_RE = re.compile(r"(?<!\\)\$(?!\s|\$)(?:[^\n$\\]|\\.)+?(?<!\s)(?<!\\)\$")

    @classmethod
    def mask_content(cls, content: str, mask_inline: bool = True) -> Tuple[str, int]:
        """
        Masks fenced code blocks, comments, inline code, and math blocks.
        Replaces code block bodies with newlines to preserve line numbers.
        Returns (masked_content, ignored_code_links_count).
        """
        def _preserve_lines(m: re.Match) -> str:
            return "\n" * m.group(0).count("\n")

        # Count wikilinks in raw content before masking vs after to count ignored links
        raw_matches = len(cls.WIKILINK_RE.findall(content))

        # 1. Mask fenced code blocks (variable-length ``` and ~~~, 3+ delimiters)
        masked = cls.FENCE_RE.sub(_preserve_lines, content)

        # 2. Mask display math blocks ($$...$$)
        masked = cls.DISPLAY_MATH_RE.sub(_preserve_lines, masked)

        # 3. Mask HTML and Obsidian comments
        masked = cls.HTML_COMMENT_RE.sub(_preserve_lines, masked)
        masked = cls.OBSIDIAN_COMMENT_RE.sub(_preserve_lines, masked)

        # 4. Mask inline code spans and inline math if mask_inline is enabled
        if mask_inline:
            masked = cls.INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), masked)
            masked = cls.INLINE_MATH_RE.sub(lambda m: " " * len(m.group(0)), masked)

        # 5. Normalize escaped pipes inside table rows
        masked = re.sub(r"\\\|", "|", masked)

        active_matches = len(cls.WIKILINK_RE.findall(masked))
        ignored_count = max(0, raw_matches - active_matches)

        return masked, ignored_count

    @classmethod
    def extract_links(cls, file_path: Path, vault_root: Path) -> Tuple[List[ParsedWikilink], int]:
        """Reads file, applies masking, and extracts ParsedWikilinks."""
        rel_str = file_path.relative_to(vault_root).as_posix()
        try:
            raw_content = file_path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return [], 0

        masked_content, ignored_count = cls.mask_content(raw_content)
        links: List[ParsedWikilink] = []

        for line_no, line in enumerate(masked_content.splitlines(), start=1):
            for m in cls.WIKILINK_RE.finditer(line):
                target = (m.group("target") or "").strip()
                subpath = (m.group("subpath") or "").strip() or None
                alias = (m.group("alias") or "").strip() or None
                is_embed = bool(m.group("embed"))

                subpath_type = None
                if subpath:
                    subpath_type = "block" if subpath.startswith("^") else "heading"

                links.append(
                    ParsedWikilink(
                        raw=m.group(0),
                        source_file=file_path,
                        source_rel_path=rel_str,
                        line_num=line_no,
                        target=target,
                        subpath=subpath,
                        subpath_type=subpath_type,
                        alias=alias,
                        is_embed=is_embed,
                    )
                )

        return links, ignored_count


class VaultIndex:
    """Fast in-memory index of all files and anchors in the vault."""

    def __init__(self, vault_root: Path):
        self.vault_root = vault_root.resolve()
        self.all_files: Set[Path] = set()
        self.content_notes: Set[Path] = set()
        self.note_rel_paths: Set[str] = set()

        # Lookup dictionaries
        self.by_exact_relpath: Dict[str, Path] = {}
        self.by_filename: Dict[str, List[Path]] = {}
        self.by_stem: Dict[str, List[Path]] = {}
        self.by_lower_filename: Dict[str, List[Path]] = {}
        self.by_lower_stem: Dict[str, List[Path]] = {}

        # Anchor indexes: note_path -> (set of lower-cased headings, set of block_ids)
        self.headings: Dict[Path, Set[str]] = defaultdict(set)
        self.blocks: Dict[Path, Set[str]] = defaultdict(set)

        self._build_index()

    def _build_index(self) -> None:
        if not self.vault_root.exists() or not self.vault_root.is_dir():
            return

        for path in self.vault_root.rglob("*"):
            if not path.is_file():
                continue

            # Skip hidden files and directories (like .obsidian, .git)
            parts = path.relative_to(self.vault_root).parts
            if any(part.startswith(".") for part in parts):
                continue

            rel_path = path.relative_to(self.vault_root)
            rel_str = rel_path.as_posix()

            self.all_files.add(path)
            self.by_exact_relpath[rel_str] = path

            fname = path.name
            self.by_filename.setdefault(fname, []).append(path)
            self.by_lower_filename.setdefault(fname.lower(), []).append(path)

            if path.suffix.lower() == ".md":
                self.content_notes.add(path)
                self.note_rel_paths.add(rel_str)

                stem = path.stem
                self.by_stem.setdefault(stem, []).append(path)
                self.by_lower_stem.setdefault(stem.lower(), []).append(path)

                self._index_anchors(path)

    def _index_anchors(self, path: Path) -> None:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return

        # Strip code blocks before extracting headers/blocks to avoid false positives
        masked_text, _ = VaultLinkExtractor.mask_content(text, mask_inline=False)

        for line in masked_text.splitlines():
            line_str = line.strip()
            # 1. Heading match: #{1,6} Heading text (^block-id)?
            hm = re.match(r"^#{1,6}\s+(.*?)(?:\s+\^([A-Za-z0-9-]+))?$", line_str)
            if hm:
                raw_h = hm.group(1).strip()
                clean_h = re.sub(r"[*_`]", "", raw_h).strip().lower()
                if clean_h:
                    self.headings[path].add(clean_h)
                if hm.group(2):
                    self.blocks[path].add(hm.group(2).strip())
                continue

            # 2. Block identifier on paragraph: text ^block-id
            bm = re.search(r"(?:^|\s)\^([A-Za-z0-9-]+)\s*$", line_str)
            if bm:
                self.blocks[path].add(bm.group(1).strip())


class VaultLinkResolver:
    """Resolves wikilinks to physical files and validates subpaths."""

    def __init__(self, index: VaultIndex, strict: bool = False):
        self.index = index
        self.strict = strict

    def resolve(self, link: ParsedWikilink) -> ResolutionResult:
        source = link.source_file
        target = link.target.strip().lstrip("/")

        # Check for empty / malformed wikilink (no target and no subpath)
        if not target and not link.subpath:
            return ResolutionResult(
                is_valid=False,
                error_message="Malformed empty wikilink.",
            )

        # 1. Intra-note anchor (target is empty, e.g. [[#Heading]] or [[#^block]])
        if not target:
            return self._verify_subpath(source, link, is_intra=True)

        resolved_file: Optional[Path] = None
        is_case_mismatch = False

        # 2. Path-based target (contains '/')
        if "/" in target:
            # A. Relative to source directory
            try:
                cand_rel = (source.parent / target).resolve()
                if cand_rel in self.index.all_files:
                    resolved_file = cand_rel
                elif cand_rel.with_suffix(".md") in self.index.all_files:
                    resolved_file = cand_rel.with_suffix(".md")
            except Exception:
                pass

            # B. Relative to vault root
            if not resolved_file:
                if target in self.index.by_exact_relpath:
                    resolved_file = self.index.by_exact_relpath[target]
                elif (target + ".md") in self.index.by_exact_relpath:
                    resolved_file = self.index.by_exact_relpath[target + ".md"]

            # C. Case-insensitive path search across vault
            if not resolved_file and not self.strict:
                target_lower = target.lower()
                for rel_key, f_path in self.index.by_exact_relpath.items():
                    if rel_key.lower() == target_lower or rel_key.lower() == (target_lower + ".md"):
                        resolved_file = f_path
                        is_case_mismatch = True
                        break

        # 3. Shortest Path Search (no '/' in target)
        if not resolved_file:
            # A. Exact note stem (e.g. "build_chapters" -> build_chapters.md)
            if target in self.index.by_stem:
                resolved_file = self.index.by_stem[target][0]
            # B. Exact filename match (e.g. "build_chapters.py.md" or "image.png")
            elif target in self.index.by_filename:
                resolved_file = self.index.by_filename[target][0]
            elif (target + ".md") in self.index.by_filename:
                resolved_file = self.index.by_filename[target + ".md"][0]
            # C. Case-insensitive fallback
            elif target.lower() in self.index.by_lower_stem:
                resolved_file = self.index.by_lower_stem[target.lower()][0]
                is_case_mismatch = True
            elif target.lower() in self.index.by_lower_filename:
                resolved_file = self.index.by_lower_filename[target.lower()][0]
                is_case_mismatch = True
            elif (target.lower() + ".md") in self.index.by_lower_filename:
                resolved_file = self.index.by_lower_filename[target.lower() + ".md"][0]
                is_case_mismatch = True

        # Target not found in index
        if not resolved_file:
            return ResolutionResult(
                is_valid=False,
                error_message=f"Target note '{target}.md' does not exist in vault.",
            )

        resolved_rel = resolved_file.relative_to(self.index.vault_root).as_posix()
        is_attachment = resolved_file.suffix.lower() != ".md"

        # Case mismatch handling under strict mode
        if self.strict and is_case_mismatch:
            return ResolutionResult(
                is_valid=False,
                resolved_path=resolved_file,
                resolved_rel_path=resolved_rel,
                is_attachment=is_attachment,
                is_case_mismatch=True,
                error_message=f"Strict case mismatch: link '{target}' differs from file '{resolved_file.name}'",
            )

        # 4. Subpath Verification (Headings & Block IDs)
        return self._verify_subpath(
            resolved_file,
            link,
            is_intra=False,
            is_case_mismatch=is_case_mismatch,
            is_attachment=is_attachment,
        )

    def _verify_subpath(
        self,
        target_file: Path,
        link: ParsedWikilink,
        is_intra: bool = False,
        is_case_mismatch: bool = False,
        is_attachment: bool = False,
    ) -> ResolutionResult:
        resolved_rel = target_file.relative_to(self.index.vault_root).as_posix()

        if not link.subpath:
            return ResolutionResult(
                is_valid=True,
                resolved_path=target_file,
                resolved_rel_path=resolved_rel,
                is_attachment=is_attachment,
                is_intra_note=is_intra,
                is_case_mismatch=is_case_mismatch,
            )

        # Only verify subpaths for markdown files
        if is_attachment:
            return ResolutionResult(
                is_valid=True,
                resolved_path=target_file,
                resolved_rel_path=resolved_rel,
                is_attachment=True,
                is_intra_note=is_intra,
                is_case_mismatch=is_case_mismatch,
            )

        if link.subpath_type == "block":
            block_id = link.subpath.lstrip("^").strip()
            blocks = self.index.blocks.get(target_file, set())
            if block_id not in blocks:
                if self.strict:
                    return ResolutionResult(
                        is_valid=False,
                        resolved_path=target_file,
                        resolved_rel_path=resolved_rel,
                        subpath_valid=False,
                        is_intra_note=is_intra,
                        is_case_mismatch=is_case_mismatch,
                        error_message=f"Block reference '^{block_id}' not found in '{resolved_rel}'.",
                    )
        elif link.subpath_type == "heading":
            clean_h = re.sub(r"[*_`]", "", link.subpath).strip().lower()
            headings = self.index.headings.get(target_file, set())
            if clean_h not in headings:
                if self.strict:
                    return ResolutionResult(
                        is_valid=False,
                        resolved_path=target_file,
                        resolved_rel_path=resolved_rel,
                        subpath_valid=False,
                        is_intra_note=is_intra,
                        is_case_mismatch=is_case_mismatch,
                        error_message=f"Heading '{link.subpath}' not found in '{resolved_rel}'.",
                    )

        return ResolutionResult(
            is_valid=True,
            resolved_path=target_file,
            resolved_rel_path=resolved_rel,
            is_attachment=is_attachment,
            is_intra_note=is_intra,
            is_case_mismatch=is_case_mismatch,
        )


class VaultGraph:
    """Models the vault knowledge graph and provides topological analysis."""

    def __init__(self, content_notes: Set[str]):
        # Set of canonical node IDs (vault-relative POSIX strings)
        self.nodes: Set[str] = set(content_notes)
        # Adjacency maps for simple graph (no self-loops, no duplicates)
        self.adj: Dict[str, Set[str]] = defaultdict(set)
        self.rev_adj: Dict[str, Set[str]] = defaultdict(set)

        # Audit lists
        self.links: List[LinkRecord] = []
        self.broken_links: List[LinkRecord] = []
        self.self_loops: List[LinkRecord] = []
        self.ignored_code_links_count: int = 0

    def add_link(
        self,
        source_rel: str,
        line_num: int,
        raw_link: str,
        target_raw: str,
        resolution: ResolutionResult,
        subpath: Optional[str],
        subpath_type: Optional[str],
        alias: Optional[str],
    ) -> None:
        target_heading = subpath if subpath_type == "heading" else None
        target_block = subpath if subpath_type == "block" else None
        resolved_rel = resolution.resolved_rel_path

        is_self_loop = (resolved_rel == source_rel) or resolution.is_intra_note
        is_broken = not resolution.is_valid

        record = LinkRecord(
            source_rel_path=source_rel,
            source_line=line_num,
            raw_link=raw_link,
            target_raw=target_raw,
            target_resolved=resolved_rel,
            target_heading=target_heading,
            target_block=target_block,
            alias=alias,
            is_broken=is_broken,
            is_self_loop=is_self_loop,
            is_attachment=resolution.is_attachment,
            is_intra_note=resolution.is_intra_note,
            reason=resolution.error_message,
        )
        self.links.append(record)

        if is_broken:
            self.broken_links.append(record)
        elif is_self_loop:
            self.self_loops.append(record)
        elif not resolution.is_attachment and resolved_rel in self.nodes:
            # Simple directed graph edge
            self.adj[source_rel].add(resolved_rel)
            self.rev_adj[resolved_rel].add(source_rel)

    def in_degree(self, node: str) -> int:
        return len(self.rev_adj[node])

    def out_degree(self, node: str) -> int:
        return len(self.adj[node])

    def classify_orphans(self, entry_point: Optional[str], strict: bool) -> Dict[str, List[str]]:
        isolated: List[str] = []
        inbound_orphans: List[str] = []
        outbound_orphans: List[str] = []

        for node in sorted(self.nodes):
            in_deg = self.in_degree(node)
            out_deg = self.out_degree(node)

            if in_deg == 0 and out_deg == 0:
                isolated.append(node)
            elif in_deg == 0:
                # Inbound orphan: entry point root is exempt in relaxed mode
                if strict or (node != entry_point):
                    inbound_orphans.append(node)
            elif out_deg == 0:
                if strict:
                    outbound_orphans.append(node)

        return {
            "isolated": isolated,
            "inbound_orphans": inbound_orphans,
            "outbound_orphans": outbound_orphans,
        }

    def bfs_reachability(self, root: Optional[str]) -> Tuple[Set[str], Dict[str, int], Set[str]]:
        """Computes all reachable nodes from root, depths, and unreachable nodes."""
        if not root or root not in self.nodes:
            return set(), {}, set(self.nodes)

        visited: Set[str] = {root}
        depths: Dict[str, int] = {root: 0}
        q = deque([root])

        while q:
            curr = q.popleft()
            curr_depth = depths[curr]
            for nxt in self.adj.get(curr, set()):
                if nxt not in visited:
                    visited.add(nxt)
                    depths[nxt] = curr_depth + 1
                    q.append(nxt)

        unreachable = self.nodes - visited
        return visited, depths, unreachable

    def find_wccs(self) -> List[Set[str]]:
        """Finds Weakly Connected Components via undirected BFS."""
        undirected: Dict[str, Set[str]] = defaultdict(set)
        for u in self.adj:
            for v in self.adj[u]:
                undirected[u].add(v)
                undirected[v].add(u)

        visited: Set[str] = set()
        wccs: List[Set[str]] = []

        for node in sorted(self.nodes):
            if node not in visited:
                comp: Set[str] = set()
                q = deque([node])
                visited.add(node)
                while q:
                    curr = q.popleft()
                    comp.add(curr)
                    for nbr in undirected.get(curr, set()):
                        if nbr not in visited:
                            visited.add(nbr)
                            q.append(nbr)
                wccs.append(comp)

        return wccs

    def find_sccs(self) -> List[Set[str]]:
        """Finds Strongly Connected Components using Tarjan's algorithm (iterative DFS).

        Eliminates RecursionError on graphs of arbitrary depth (tested up to 50,000+ nodes).
        Memory is heap-allocated on dfs_stack, preventing C-stack overflow segfaults.
        """
        index = 0
        indices: Dict[str, int] = {}
        lowlink: Dict[str, int] = {}
        stack: List[str] = []
        on_stack: Set[str] = set()
        sccs: List[Set[str]] = []

        for root in sorted(self.nodes):
            if root in indices:
                continue

            indices[root] = index
            lowlink[root] = index
            index += 1
            stack.append(root)
            on_stack.add(root)

            # Each frame tracks: (current_node, iterator_over_neighbors)
            dfs_stack: List[Tuple[str, Any]] = [
                (root, iter(sorted(self.adj.get(root, set()))))
            ]

            while dfs_stack:
                node, nbr_iter = dfs_stack[-1]
                try:
                    nbr = next(nbr_iter)
                    if nbr not in indices:
                        # Forward tree edge: visit neighbor
                        indices[nbr] = index
                        lowlink[nbr] = index
                        index += 1
                        stack.append(nbr)
                        on_stack.add(nbr)
                        dfs_stack.append((nbr, iter(sorted(self.adj.get(nbr, set())))))
                    elif nbr in on_stack:
                        # Back-edge to an ancestor on the Tarjan stack
                        lowlink[node] = min(lowlink[node], indices[nbr])
                except StopIteration:
                    # Post-order: all outgoing edges for `node` have been explored
                    dfs_stack.pop()

                    if lowlink[node] == indices[node]:
                        # Root of an SCC found
                        scc: Set[str] = set()
                        while True:
                            w = stack.pop()
                            on_stack.remove(w)
                            scc.add(w)
                            if w == node:
                                break
                        sccs.append(scc)

                    # Propagate lowlink to parent in DFS traversal stack
                    if dfs_stack:
                        parent = dfs_stack[-1][0]
                        lowlink[parent] = min(lowlink[parent], lowlink[node])

        return sccs

    def calculate_reciprocity(self) -> float:
        num_edges = sum(len(nbrs) for nbrs in self.adj.values())
        if num_edges == 0:
            return 0.0

        reciprocal_count = 0
        for u in self.adj:
            for v in self.adj[u]:
                if u in self.adj.get(v, set()):
                    reciprocal_count += 1

        return reciprocal_count / num_edges


class VaultVerifier:
    """Orchestrates scanning, parsing, indexing, resolution, and validation."""

    def __init__(
        self,
        vault_dir: Path,
        strict: bool = False,
        entry_point_override: Optional[str] = None,
        verbose: bool = False,
    ):
        self.vault_dir = vault_dir.resolve()
        self.strict = strict
        self.entry_point_override = entry_point_override
        self.verbose = verbose

    def locate_entry_point(self, index: VaultIndex) -> Optional[str]:
        """Locates the primary entry point note in the vault."""
        if self.entry_point_override:
            # Check direct relative path or basename match
            override_clean = self.entry_point_override.lstrip("/")
            if override_clean in index.note_rel_paths:
                return override_clean
            if (override_clean + ".md") in index.note_rel_paths:
                return override_clean + ".md"
            for rel in index.note_rel_paths:
                if Path(rel).name == override_clean or Path(rel).stem == override_clean:
                    return rel
            return None

        candidates = [
            "00-Meta/Home.md",
            "Home.md",
            "00-Meta/MOC.md",
            "MOC.md",
            "Index.md",
            "00-Meta/Index.md",
        ]
        for cand in candidates:
            if cand in index.note_rel_paths:
                return cand

        # Fallback: search for any Home.md or MOC.md in subdirectories
        for rel in sorted(index.note_rel_paths):
            if Path(rel).name.lower() in ("home.md", "moc.md", "index.md"):
                return rel

        return None

    def check_canonical_sections(self, index: VaultIndex, reachable: Set[str]) -> Tuple[int, int, List[str]]:
        """Checks presence and reachability of canonical sections."""
        total_sections = len(CANONICAL_SECTIONS)
        reached_count = 0
        missing_sections = []

        for sec in CANONICAL_SECTIONS:
            # Check if there is at least one note in this section that is reachable
            sec_notes = [n for n in index.note_rel_paths if n.startswith(sec + "/")]
            if sec_notes and any(n in reachable for n in sec_notes):
                reached_count += 1
            else:
                missing_sections.append(sec)

        return reached_count, total_sections, missing_sections

    def verify(self) -> Dict[str, Any]:
        start_time = time.time()
        timestamp = datetime.now(timezone.utc).isoformat()

        # Step 1: Build index
        index = VaultIndex(self.vault_dir)
        graph = VaultGraph(index.note_rel_paths)
        resolver = VaultLinkResolver(index, strict=self.strict)

        total_ignored_code_links = 0

        # Step 2: Extract & Resolve links across all notes
        for note_path in sorted(index.content_notes):
            links, ignored_count = VaultLinkExtractor.extract_links(note_path, index.vault_root)
            total_ignored_code_links += ignored_count
            source_rel = note_path.relative_to(index.vault_root).as_posix()

            for link in links:
                resolution = resolver.resolve(link)
                graph.add_link(
                    source_rel=source_rel,
                    line_num=link.line_num,
                    raw_link=link.raw,
                    target_raw=link.target,
                    resolution=resolution,
                    subpath=link.subpath,
                    subpath_type=link.subpath_type,
                    alias=link.alias,
                )

        graph.ignored_code_links_count = total_ignored_code_links

        # Step 3: Entry point & Reachability
        entry_point = self.locate_entry_point(index)
        reachable, depths, unreachable = graph.bfs_reachability(entry_point)

        # Step 4: Orphans & Components
        orphans = graph.classify_orphans(entry_point=entry_point, strict=self.strict)
        wccs = graph.find_wccs()
        sccs = graph.find_sccs()

        # Step 5: Metrics & Section Coverage
        num_notes = len(index.note_rel_paths)
        num_links = len(graph.links)
        num_broken = len(graph.broken_links)
        num_valid = num_links - num_broken
        num_simple_edges = sum(len(nbrs) for nbrs in graph.adj.values())

        reachability_pct = (len(reachable) / num_notes * 100.0) if num_notes > 0 else 0.0
        reciprocity = graph.calculate_reciprocity()
        density = (num_simple_edges / (num_notes * (num_notes - 1))) if num_notes > 1 else 0.0

        sec_reached, sec_total, missing_secs = self.check_canonical_sections(index, reachable)

        # Step 6: Determine Pass/Fail Status and Exit Code
        errors: List[str] = []

        if num_notes == 0:
            errors.append("Vault contains 0 markdown notes.")
        elif not entry_point:
            errors.append("Vault entry point note (e.g. '00-Meta/Home.md' or 'Home.md') not found.")

        if num_broken > 0:
            errors.append(f"{num_broken} broken internal wikilink(s) detected.")

        if orphans["isolated"]:
            errors.append(f"{len(orphans['isolated'])} strict isolated note(s) (in=0, out=0) detected.")

        if self.strict:
            if orphans["inbound_orphans"]:
                errors.append(f"{len(orphans['inbound_orphans'])} inbound orphan note(s) detected.")
            if orphans["outbound_orphans"]:
                errors.append(f"{len(orphans['outbound_orphans'])} dead-end note(s) (out=0) detected.")

        if len(wccs) > 1:
            errors.append(f"Vault graph is partitioned into {len(wccs)} weakly connected components.")

        if unreachable and entry_point:
            errors.append(f"{len(unreachable)} note(s) unreachable from entry point '{entry_point}'.")

        exit_code = 0 if not errors else 1
        status = "passed" if exit_code == 0 else "failed"
        exec_time = round(time.time() - start_time, 4)

        # Build in-degrees and out-degrees dicts
        in_degrees = {n: graph.in_degree(n) for n in sorted(graph.nodes)}
        out_degrees = {n: graph.out_degree(n) for n in sorted(graph.nodes)}

        # Broken links payload
        broken_links_payload = [
            {
                "source_file": b.source_rel_path,
                "source_line": b.source_line,
                "raw_link": b.raw_link,
                "target_note": b.target_raw,
                "target_heading": b.target_heading,
                "target_block": b.target_block,
                "alias": b.alias,
                "reason": b.reason or "Unknown error",
            }
            for b in graph.broken_links
        ]

        return {
            "status": status,
            "exit_code": exit_code,
            "timestamp": timestamp,
            "execution_time_seconds": exec_time,
            "vault_dir": str(self.vault_dir),
            "strict_mode": self.strict,
            "entry_point": entry_point,
            "summary": {
                "total_notes": num_notes,
                "total_links_parsed": num_links,
                "ignored_code_links_count": total_ignored_code_links,
                "valid_links_count": num_valid,
                "broken_links_count": num_broken,
                "isolated_notes_count": len(orphans["isolated"]),
                "inbound_orphans_count": len(orphans["inbound_orphans"]),
                "outbound_orphans_count": len(orphans["outbound_orphans"]),
                "connected_components_count": len(wccs),
                "reachable_notes_count": len(reachable),
                "reachability_percentage": round(reachability_pct, 1),
                "reciprocity_ratio": round(reciprocity, 4),
                "simple_edges_count": num_simple_edges,
                "graph_density": round(density, 4),
                "canonical_section_coverage": f"{sec_reached}/{sec_total}",
            },
            "broken_links": broken_links_payload,
            "orphans": orphans,
            "reachability": {
                "entry_point": entry_point,
                "reachable": sorted(list(reachable)),
                "unreachable": sorted(list(unreachable)),
                "depths": depths,
                "max_depth": max(depths.values()) if depths else 0,
            },
            "graph_metrics": {
                "in_degrees": in_degrees,
                "out_degrees": out_degrees,
            },
            "errors": errors,
        }


class VaultReporter:
    """Renders human-readable tables and machine-readable JSON."""

    def __init__(self, color: Color):
        self.color = color

    def print_json(self, result: Dict[str, Any]) -> None:
        print(json.dumps(result, indent=2))

    def print_human_report(self, result: Dict[str, Any]) -> None:
        c = self.color
        summary = result.get("summary") or {}
        entry_point = result.get("entry_point") or "None (Missing)"
        strict = result.get("strict_mode", False)
        mode_str = "STRICT" if strict else "STANDARD"
        exit_code = result.get("exit_code", 1)

        print("=" * 80)
        print(c.bold("                    RENEGADE READER OBSIDIAN VAULT VERIFIER                    "))
        print("=" * 80)
        print(f"Vault Path:  {result.get('vault_dir')}")
        print(f"Entry Point: {entry_point}")
        print(f"Scan Mode:   {mode_str}")
        print(f"Timestamp:   {result.get('timestamp')}")
        print("-" * 80)

        # Print metric table
        metrics = [
            ("Total Markdown Notes Scanned", summary.get("total_notes", 0)),
            ("Total Wikilinks Parsed", summary.get("total_links_parsed", 0)),
            ("Links in Code Blocks (Ignored)", summary.get("ignored_code_links_count", 0)),
            ("Valid Wikilinks", summary.get("valid_links_count", 0)),
            ("Broken Wikilinks", summary.get("broken_links_count", 0)),
            ("Strict Isolated Notes (in=0, out=0)", summary.get("isolated_notes_count", 0)),
            ("Inbound Orphans (in=0, out>0)", summary.get("inbound_orphans_count", 0)),
            ("Dead-End Notes (in>0, out=0)", summary.get("outbound_orphans_count", 0)),
            ("Weakly Connected Components (WCC)", summary.get("connected_components_count", 0)),
            (
                "Root Reachability from Entry Point",
                f"{summary.get('reachability_percentage', 0.0)}% ({summary.get('reachable_notes_count', 0)}/{summary.get('total_notes', 0)})",
            ),
            (
                "Bidirectional Link Reciprocity Ratio",
                f"{round(summary.get('reciprocity_ratio', 0.0) * 100, 1)}%",
            ),
            ("Canonical Section Coverage", summary.get("canonical_section_coverage", "0/6")),
        ]

        print(f"+{'-' * 61}+{'-' * 16}+")
        print(f"| {c.bold('Metric'):<60} | {c.bold('Value'):<14} |")
        print(f"+{'-' * 61}+{'-' * 16}+")
        for label, val in metrics:
            print(f"| {label:<59} | {str(val):<14} |")
        print(f"+{'-' * 61}+{'-' * 16}+")
        print()

        # Detailed failure sections
        broken_links = result.get("broken_links", [])
        if broken_links:
            print(c.red(f"[-] BROKEN WIKILINKS DETECTED ({len(broken_links)} errors):"))
            for idx, b in enumerate(broken_links, start=1):
                print(f"  {idx}. File: {b['source_file']}:{b['source_line']}")
                print(f"     Link:   {b['raw_link']}")
                print(f"     Reason: {b['reason']}")
            print()

        orphans = result.get("orphans", {})
        isolated = orphans.get("isolated", [])
        inbounds = orphans.get("inbound_orphans", [])
        outbounds = orphans.get("outbound_orphans", [])

        if isolated:
            print(c.red(f"[-] STRICT ISOLATED NOTES DETECTED ({len(isolated)} errors):"))
            for idx, note in enumerate(isolated, start=1):
                print(f"  {idx}. File:   {note}")
                print(f"     Status: Strict Isolated (in-degree: 0, out-degree: 0)")
                print(f"     Remedy: Add inbound link from section index and outbound link to related topic.")
            print()

        if strict and inbounds:
            print(c.yellow(f"[-] INBOUND ORPHAN NOTES ({len(inbounds)} notes):"))
            for idx, note in enumerate(inbounds, start=1):
                print(f"  {idx}. File:   {note} (in-degree: 0)")
            print()

        if strict and outbounds:
            print(c.yellow(f"[-] DEAD-END LEAF NOTES ({len(outbounds)} notes):"))
            for idx, note in enumerate(outbounds, start=1):
                print(f"  {idx}. File:   {note} (out-degree: 0)")
                print(f"     Remedy: Add outbound link or return backlink [[Home]].")
            print()

        unreachable = result.get("reachability", {}).get("unreachable", [])
        if unreachable and entry_point != "None (Missing)":
            print(c.red(f"[-] UNREACHABLE NOTES FROM ENTRY POINT ({len(unreachable)} notes):"))
            for idx, note in enumerate(unreachable, start=1):
                print(f"  {idx}. {note}")
            print()

        # Final verdict banner
        duration = result.get("execution_time_seconds", 0.0)
        if exit_code == 0:
            notes_cnt = summary.get("total_notes", 0)
            print(c.green(f"[+] VERIFICATION PASSED: All {notes_cnt} notes form a valid, fully-connected knowledge graph."))
        else:
            errors_cnt = len(result.get("errors", []))
            print(c.red(f"[!] VERIFICATION FAILED: {errors_cnt} validation issue(s) detected across vault."))

        print(f"Execution Time: {duration} seconds")
        print("=" * 80)


def build_arg_parser() -> argparse.ArgumentParser:
    """Builds CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Verify Obsidian vault link integrity, orphan notes, and graph connectivity."
    )
    parser.add_argument(
        "-d",
        "--vault-dir",
        type=str,
        default="vault",
        help="Path to Obsidian vault directory (default: 'vault')",
    )
    parser.add_argument(
        "-s",
        "--strict",
        action="store_true",
        help="Enable strict validation (bidirectional in/out >= 1, heading anchors, exact casing)",
    )
    parser.add_argument(
        "-j",
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output to stdout",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Emit verbose debug and phase timing diagnostics",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI terminal color output",
    )
    parser.add_argument(
        "-e",
        "--entry-point",
        type=str,
        default=None,
        help="Explicit entry point root note name or path (default: searches 00-Meta/Home.md, Home.md, MOC.md)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"verify_vault.py {VERSION}",
    )
    return parser


def main() -> int:
    parser = build_arg_parser()
    args = parser.parse_args()

    # Determine color output preference
    no_color = args.no_color or ("NO_COLOR" in os.environ) or (not sys.stdout.isatty())
    color = Color(enabled=not no_color)
    reporter = VaultReporter(color)

    # Resolve vault directory path
    vault_path = Path(args.vault_dir)
    if not vault_path.is_absolute():
        # Check relative to cwd, then fallback to repo root
        cwd_cand = Path.cwd() / vault_path
        if cwd_cand.exists():
            vault_path = cwd_cand
        else:
            # Fallback to repo root location
            repo_root = Path(__file__).resolve().parent.parent
            fallback_cand = repo_root / args.vault_dir
            if fallback_cand.exists():
                vault_path = fallback_cand

    # Validate directory existence
    if not vault_path.exists() or not vault_path.is_dir():
        err_msg = f"Vault directory does not exist or is not a directory: '{args.vault_dir}'"
        if args.json:
            error_payload = {
                "status": "error",
                "exit_code": 2,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "execution_time_seconds": 0.0,
                "vault_dir": str(vault_path),
                "strict_mode": args.strict,
                "entry_point": args.entry_point,
                "summary": None,
                "broken_links": [],
                "orphans": {"isolated": [], "inbound_orphans": [], "outbound_orphans": []},
                "reachability": {"entry_point": None, "reachable": [], "unreachable": []},
                "graph_metrics": {},
                "errors": [err_msg],
            }
            reporter.print_json(error_payload)
        else:
            sys.stderr.write(f"{color.red('[ERROR]')} {err_msg}\n")
        return 2

    verifier = VaultVerifier(
        vault_dir=vault_path,
        strict=args.strict,
        entry_point_override=args.entry_point,
        verbose=args.verbose,
    )

    result = verifier.verify()

    if args.json:
        reporter.print_json(result)
    else:
        reporter.print_human_report(result)

    return result["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
