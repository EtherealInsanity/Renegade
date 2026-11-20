#!/usr/bin/env python3
"""
tests/test_verify_vault.py
Unit and integration test suite for scripts/verify_vault.py.

Uses 100% Python standard library (unittest, tempfile, subprocess, pathlib).
Covers:
- Line-preserving masking (code blocks, comments, inline code)
- Regex extraction across all 8 Obsidian wikilink variants
- Multi-tier shortest-path resolution and dotted filenames
- Non-markdown attachments vs markdown nodes
- Positive valid vault topologies (bidirectional links, 6 canonical sections)
- Broken wikilink detection with accurate line numbers
- Orphan detection (isolated, inbound orphans, outbound dead-ends)
- Subpath verification (headings, block anchors)
- Case-insensitivity vs strict mode
- Weakly Connected Components (WCC) and Island clusters
- Self-loops exclusion from graph connectivity
- CLI arguments, exit codes (0, 1, 2), and JSON output schema compliance
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

# Ensure scripts directory is in sys.path for direct unit testing of classes
REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_vault import (
    CANONICAL_SECTIONS,
    ParsedWikilink,
    ResolutionResult,
    VaultGraph,
    VaultIndex,
    VaultLinkExtractor,
    VaultLinkResolver,
    VaultVerifier,
)


class VaultBaseTestCase(unittest.TestCase):
    """Base test case providing temporary directory vault scaffolding and CLI runner."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="vault_test_")
        self.vault_path = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def populate_vault(self, files: dict[str, str]) -> Path:
        """Create files with given relative paths and text content in the temporary vault."""
        for rel_path, content in files.items():
            full_path = self.vault_path / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")
        return self.vault_path

    def run_verifier(self, args: list[str]) -> subprocess.CompletedProcess:
        """Execute scripts/verify_vault.py as a subprocess with provided CLI arguments."""
        cmd = [sys.executable, str(SCRIPTS_DIR / "verify_vault.py")] + args
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
        )


class TestVaultParserAndMasking(VaultBaseTestCase):
    """Unit tests for VaultLinkExtractor masking and regex parsing."""

    def test_mask_code_blocks_preserves_newlines(self):
        content = (
            "Line 1: # Title\n"
            "Line 2: [[ValidNote1]]\n"
            "```python\n"
            "# Code line 1\n"
            "link = '[[FakeLinkInCode]]'\n"
            "```\n"
            "Line 7: [[ValidNote2]]\n"
        )
        masked, ignored_cnt = VaultLinkExtractor.mask_content(content)
        lines = masked.splitlines()

        # The line count should be identical
        self.assertEqual(len(lines), 7)
        self.assertIn("[[ValidNote1]]", lines[1])
        # Line 4 and 5 in code block must not contain wikilinks
        self.assertNotIn("[[FakeLinkInCode]]", masked)
        self.assertIn("[[ValidNote2]]", lines[6])
        self.assertEqual(ignored_cnt, 1)

    def test_mask_comments_and_inline_code(self):
        content = (
            "Text with `[[InlineCodeLink]]` and normal text.\n"
            "<!-- HTML comment [[CommentLink1]] -->\n"
            "%% Obsidian comment [[CommentLink2]] %%\n"
            "Final line [[ActiveLink]]\n"
        )
        masked, ignored_cnt = VaultLinkExtractor.mask_content(content)
        self.assertNotIn("[[InlineCodeLink]]", masked)
        self.assertNotIn("[[CommentLink1]]", masked)
        self.assertNotIn("[[CommentLink2]]", masked)
        self.assertIn("[[ActiveLink]]", masked)
        self.assertEqual(ignored_cnt, 3)

    def test_wikilink_regex_variants(self):
        self.populate_vault({
            "Source.md": (
                "[[StandardTarget]]\n"
                "[[AliasedTarget|Custom Alias]]\n"
                "[[HeadingTarget#Section 1]]\n"
                "[[HeadingAliased#Section 2|Alias 2]]\n"
                "[[BlockTarget#^custom-block-id]]\n"
                "[[BlockAliased#^block-id-2|Alias 3]]\n"
                "[[#LocalHeading]]\n"
                "![[EmbeddedImage.png]]\n"
                "![[EmbeddedResized.png|300x200]]\n"
            )
        })
        source_path = self.vault_path / "Source.md"
        links, _ = VaultLinkExtractor.extract_links(source_path, self.vault_path)

        self.assertEqual(len(links), 9)

        # 1. Standard
        self.assertEqual(links[0].target, "StandardTarget")
        self.assertIsNone(links[0].subpath)
        self.assertIsNone(links[0].alias)
        self.assertFalse(links[0].is_embed)

        # 2. Aliased
        self.assertEqual(links[1].target, "AliasedTarget")
        self.assertEqual(links[1].alias, "Custom Alias")

        # 3. Heading
        self.assertEqual(links[2].target, "HeadingTarget")
        self.assertEqual(links[2].subpath, "Section 1")
        self.assertEqual(links[2].subpath_type, "heading")

        # 4. Heading Aliased
        self.assertEqual(links[3].target, "HeadingAliased")
        self.assertEqual(links[3].subpath, "Section 2")
        self.assertEqual(links[3].alias, "Alias 2")

        # 5. Block
        self.assertEqual(links[4].target, "BlockTarget")
        self.assertEqual(links[4].subpath, "^custom-block-id")
        self.assertEqual(links[4].subpath_type, "block")

        # 6. Block Aliased
        self.assertEqual(links[5].target, "BlockAliased")
        self.assertEqual(links[5].subpath, "^block-id-2")
        self.assertEqual(links[5].alias, "Alias 3")

        # 7. Intra-note heading
        self.assertEqual(links[6].target, "")
        self.assertEqual(links[6].subpath, "LocalHeading")
        self.assertEqual(links[6].subpath_type, "heading")

        # 8. Embedded Image
        self.assertEqual(links[7].target, "EmbeddedImage.png")
        self.assertTrue(links[7].is_embed)

        # 9. Resized Embedded Image
        self.assertEqual(links[8].target, "EmbeddedResized.png")
        self.assertEqual(links[8].alias, "300x200")
        self.assertTrue(links[8].is_embed)


class TestVaultResolutionAndIndexing(VaultBaseTestCase):
    """Unit tests for shortest path, dotted filenames, and subpath validation."""

    def test_shortest_path_resolution_across_subdirectories(self):
        self.populate_vault({
            "00-Meta/Home.md": "# Home\nSee [[Reader-Engine]] for details.",
            "02-Frontend-Engine/Reader-Engine.md": "# Reader Engine\nBack to [[Home]].",
        })
        index = VaultIndex(self.vault_path)
        resolver = VaultLinkResolver(index, strict=True)

        home_file = self.vault_path / "00-Meta/Home.md"
        links, _ = VaultLinkExtractor.extract_links(home_file, self.vault_path)
        self.assertEqual(len(links), 1)

        res = resolver.resolve(links[0])
        self.assertTrue(res.is_valid)
        self.assertEqual(res.resolved_rel_path, "02-Frontend-Engine/Reader-Engine.md")

    def test_dotted_filename_resolution(self):
        self.populate_vault({
            "00-Meta/Home.md": "# Home\nSee [[build_chapters.py]] script.",
            "01-Build-Pipelines/build_chapters.py.md": "# Build Chapters\nBack to [[Home]].",
        })
        index = VaultIndex(self.vault_path)
        resolver = VaultLinkResolver(index, strict=True)

        home_file = self.vault_path / "00-Meta/Home.md"
        links, _ = VaultLinkExtractor.extract_links(home_file, self.vault_path)
        res = resolver.resolve(links[0])

        self.assertTrue(res.is_valid)
        self.assertEqual(res.resolved_rel_path, "01-Build-Pipelines/build_chapters.py.md")

    def test_attachment_handling(self):
        self.populate_vault({
            "00-Meta/Home.md": "# Home\n![[cover.jpg]]\n[[Architecture]]",
            "00-Meta/Architecture.md": "# Architecture\n[[Home]]",
            "cover.jpg": "FAKE_BINARY_CONTENT",
        })
        index = VaultIndex(self.vault_path)
        resolver = VaultLinkResolver(index, strict=True)

        home_file = self.vault_path / "00-Meta/Home.md"
        links, _ = VaultLinkExtractor.extract_links(home_file, self.vault_path)

        # Link 0 is ![[cover.jpg]]
        res_attach = resolver.resolve(links[0])
        self.assertTrue(res_attach.is_valid)
        self.assertTrue(res_attach.is_attachment)
        self.assertEqual(res_attach.resolved_rel_path, "cover.jpg")

        # Verify that cover.jpg is NOT treated as a markdown content note
        self.assertNotIn("cover.jpg", index.note_rel_paths)


class TestPositiveScenarios(VaultBaseTestCase):
    """End-to-end tests for valid vaults passing verification with exit code 0."""

    def test_minimal_valid_vault(self):
        self.populate_vault({
            "Home.md": "# Home\nWelcome. See [[Architecture]].",
            "Architecture.md": "# Architecture\nBack to [[Home]].",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("VERIFICATION PASSED", proc.stdout)

    def test_six_canonical_sections_vault(self):
        self.populate_vault({
            "00-Meta/Home.md": (
                "# Home\n"
                "- [[Architecture]]\n"
                "- [[build_chapters.py]]\n"
                "- [[Reader-Engine]]\n"
                "- [[Highlights-API]]\n"
                "- [[Volumes]]\n"
                "- [[Package-Config]]\n"
            ),
            "00-Meta/Architecture.md": "# Architecture\n[[Home]] and [[Reader-Engine]].",
            "01-Build-Pipelines/build_chapters.py.md": "# Build Chapters\n[[Home]] and [[Volumes]].",
            "02-Frontend-Engine/Reader-Engine.md": "# Reader Engine\n[[Home]] and [[Architecture]].",
            "03-Backend-and-Edge/Highlights-API.md": "# Highlights API\n[[Home]] and [[Reader-Engine]].",
            "04-Novel-Structure/Volumes.md": "# Volumes\n[[Home]] and [[build_chapters.py]].",
            "05-Configuration/Package-Config.md": "# Config\n[[Home]] and [[Highlights-API]].",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("Canonical Section Coverage", proc.stdout)
        self.assertIn("6/6", proc.stdout)
        self.assertIn("VERIFICATION PASSED", proc.stdout)

    def test_valid_heading_and_block_links_in_strict_mode(self):
        self.populate_vault({
            "Home.md": (
                "# Home\n"
                "Check out [[Guide#Installation]] and [[Guide#^anchor-1|Anchor 1]].\n"
            ),
            "Guide.md": (
                "# Guide\n"
                "## Installation\n"
                "Install steps here.\n"
                "Important block text ^anchor-1\n"
                "Return to [[Home]].\n"
            ),
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("VERIFICATION PASSED", proc.stdout)

    def test_case_insensitive_resolution_standard_mode(self):
        self.populate_vault({
            "Home.md": "# Home\nSee [[reader-engine]].",
            "02-Frontend/Reader-Engine.md": "# Reader Engine\nBack to [[home]].",
        })
        # Standard mode allows case-insensitive resolution
        proc = self.run_verifier(["--vault-dir", str(self.vault_path)])
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("VERIFICATION PASSED", proc.stdout)


class TestNegativeScenarios(VaultBaseTestCase):
    """End-to-end tests for invalid vaults returning exit code 1."""

    def test_broken_wikilink_missing_file(self):
        self.populate_vault({
            "Home.md": "# Home\nLine 2 has a broken link to [[NonExistentNote]].",
            "About.md": "# About\n[[Home]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("BROKEN WIKILINKS DETECTED", proc.stdout)
        self.assertIn("Home.md:2", proc.stdout)
        self.assertIn("NonExistentNote.md", proc.stdout)

    def test_strict_isolated_orphan(self):
        self.populate_vault({
            "Home.md": "# Home\nWelcome to [[About]].",
            "About.md": "# About\nBack to [[Home]].",
            "Isolated.md": "# Isolated\nNo one links here and I link to nothing.",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("STRICT ISOLATED NOTES DETECTED", proc.stdout)
        self.assertIn("Isolated.md", proc.stdout)

    def test_dead_end_outbound_orphan_in_strict_mode(self):
        self.populate_vault({
            "Home.md": "# Home\nWelcome to [[Leaf]].",
            "Leaf.md": "# Leaf Note\nI have incoming links, but no outgoing links.",
        })
        # Standard mode allows dead-ends (since in + out >= 1)
        proc_std = self.run_verifier(["--vault-dir", str(self.vault_path)])
        self.assertEqual(proc_std.returncode, 0)

        # Strict mode forbids dead ends
        proc_strict = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc_strict.returncode, 1)
        self.assertIn("DEAD-END LEAF NOTES", proc_strict.stdout)
        self.assertIn("Leaf.md", proc_strict.stdout)

    def test_inbound_orphan_in_strict_mode(self):
        self.populate_vault({
            "Home.md": "# Home\n[[About]]",
            "About.md": "# About\n[[Home]]",
            "UnreachableSource.md": "# Source Only\nI link to [[Home]], but no one links to me.",
        })
        # Standard mode allows this (in + out >= 1, but note is unreachable from Home)
        # Note: Unreachable from Home fails reachability in standard mode too!
        proc_strict = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc_strict.returncode, 1)
        self.assertIn("INBOUND ORPHAN NOTES", proc_strict.stdout)
        self.assertIn("UnreachableSource.md", proc_strict.stdout)

    def test_missing_heading_in_strict_mode(self):
        self.populate_vault({
            "Home.md": "# Home\n[[Target#MissingSection]]",
            "Target.md": "# Target\n## ActualSection\n[[Home]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("BROKEN WIKILINKS DETECTED", proc.stdout)
        self.assertIn("Heading 'MissingSection' not found", proc.stdout)

    def test_missing_block_id_in_strict_mode(self):
        self.populate_vault({
            "Home.md": "# Home\n[[Target#^missing-block]]",
            "Target.md": "# Target\nText without block anchor.\n[[Home]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("BROKEN WIKILINKS DETECTED", proc.stdout)
        self.assertIn("Block reference '^missing-block' not found", proc.stdout)

    def test_case_mismatch_strict_mode(self):
        self.populate_vault({
            "Home.md": "# Home\n[[reader-engine]]",
            "Reader-Engine.md": "# Reader Engine\n[[Home]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("Strict case mismatch", proc.stdout)

    def test_disconnected_island_clusters(self):
        self.populate_vault({
            # Component 1 (Main vault)
            "Home.md": "# Home\n[[Meta]]",
            "Meta.md": "# Meta\n[[Home]]",
            # Component 2 (Disconnected island)
            "IslandA.md": "# Island A\n[[IslandB]]",
            "IslandB.md": "# Island B\n[[IslandA]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path)])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("UNREACHABLE NOTES FROM ENTRY POINT", proc.stdout)
        self.assertIn("IslandA.md", proc.stdout)
        self.assertIn("IslandB.md", proc.stdout)

    def test_self_loop_not_counted_as_bidirectional(self):
        self.populate_vault({
            # Home links to LeafWithSelfLoop, LeafWithSelfLoop links to itself only
            "Home.md": "# Home\nWelcome to [[LeafWithSelfLoop]].",
            "LeafWithSelfLoop.md": "# Leaf\nI link to myself: [[LeafWithSelfLoop]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--strict"])
        self.assertEqual(proc.returncode, 1)
        # Self loop should not grant out-degree; therefore LeafWithSelfLoop is a dead end (out=0)
        self.assertIn("DEAD-END LEAF NOTES", proc.stdout)
        self.assertIn("LeafWithSelfLoop.md", proc.stdout)


class TestOperationalAndCLIScenarios(VaultBaseTestCase):
    """Operational tests for CLI flags, missing directories (exit code 2), and JSON output."""

    def test_missing_vault_directory_exit_code_2(self):
        bogus_path = self.vault_path / "does_not_exist_xyz"
        proc = self.run_verifier(["--vault-dir", str(bogus_path)])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("Vault directory does not exist", proc.stderr)

    def test_vault_path_is_file_exit_code_2(self):
        dummy_file = self.vault_path / "file.txt"
        dummy_file.write_text("Hello", encoding="utf-8")
        proc = self.run_verifier(["--vault-dir", str(dummy_file)])
        self.assertEqual(proc.returncode, 2)
        self.assertIn("is not a directory", proc.stderr)

    def test_json_output_on_pass(self):
        self.populate_vault({
            "Home.md": "# Home\n[[Architecture]]",
            "Architecture.md": "# Architecture\n[[Home]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--json"])
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "passed")
        self.assertEqual(data["exit_code"], 0)
        self.assertEqual(data["summary"]["total_notes"], 2)
        self.assertEqual(data["summary"]["broken_links_count"], 0)
        self.assertEqual(data["summary"]["isolated_notes_count"], 0)
        self.assertEqual(data["summary"]["connected_components_count"], 1)

    def test_json_output_on_failure(self):
        self.populate_vault({
            "Home.md": "# Home\n[[NonExistentTarget]]",
        })
        proc = self.run_verifier(["--vault-dir", str(self.vault_path), "--json"])
        self.assertEqual(proc.returncode, 1)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "failed")
        self.assertEqual(data["exit_code"], 1)
        self.assertEqual(data["summary"]["broken_links_count"], 1)
        self.assertEqual(len(data["broken_links"]), 1)
        self.assertEqual(data["broken_links"][0]["target_note"], "NonExistentTarget")

    def test_json_output_on_error_exit_2(self):
        bogus_path = self.vault_path / "bogus_dir"
        proc = self.run_verifier(["--vault-dir", str(bogus_path), "--json"])
        self.assertEqual(proc.returncode, 2)
        data = json.loads(proc.stdout)
        self.assertEqual(data["status"], "error")
        self.assertEqual(data["exit_code"], 2)
        self.assertIn("Vault directory does not exist", data["errors"][0])

    def test_entry_point_override(self):
        self.populate_vault({
            "RootIndex.md": "# Root Index\n[[Chapter1]]",
            "Chapter1.md": "# Chapter 1\n[[RootIndex]]",
        })
        proc = self.run_verifier([
            "--vault-dir",
            str(self.vault_path),
            "--entry-point",
            "RootIndex.md",
            "--strict",
        ])
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertIn("Entry Point: RootIndex.md", proc.stdout)


if __name__ == "__main__":
    unittest.main()
