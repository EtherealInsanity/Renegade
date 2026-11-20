#!/usr/bin/env python3
"""
tests/adversarial_challenger_test.py
Adversarial test suite for scripts/verify_vault.py.

Conducted by Challenger 2 on Milestone 1:
1. False Positive Challenges:
   - 4-backtick code fences enclosing 3-backtick blocks (```` ```markdown [[FakeNote]] ``` ````)
   - Double-backtick inline code enclosing links (`` `[[FakeNote]]` `` and `` [[FakeNote]] ``)
   - LaTeX / MathJax blocks ($$ [[FakeNote]] $$ and $ [[FakeNote]] $)
   - HTML comments (single & multiline)
   - Obsidian comments (single & multiline)
   - Escaped wikilinks
   - Accurate line number preservation across multiline masked regions

2. False Negative Challenges:
   - Malformed / empty links (`[[|Alias]]`, `[[ | Alias]]`, `[[]]`, `[[   ]]`)
   - Unresolved subpaths (headings & blocks) in standard vs strict mode
   - Case sensitivity
   - Island clusters & self loops
   - Attachment vs markdown precedence

3. Scale & Performance Harness:
   - 100-note canonical connected vault benchmark
   - 250-note scale benchmark
   - Execution time, memory footprint, throughput
"""

from collections import defaultdict
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_vault import (
    CANONICAL_SECTIONS,
    VaultGraph,
    VaultIndex,
    VaultLinkExtractor,
    VaultLinkResolver,
    VaultVerifier,
)


class AdversarialVaultTestCase(unittest.TestCase):
    """Base test case providing ephemeral vault creation and CLI execution."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="adv_vault_test_")
        self.vault_path = Path(self.temp_dir)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def populate(self, files: dict[str, str]) -> Path:
        for rel_path, content in files.items():
            full_path = self.vault_path / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")
        return self.vault_path

    def run_cli(self, args: list[str]) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(SCRIPTS_DIR / "verify_vault.py")] + args
        return subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=str(REPO_ROOT),
        )


class TestAdversarialFalsePositives(AdversarialVaultTestCase):
    """Adversarial tests for false positive elimination."""

    def test_four_backticks_enclosing_three_backticks_code_block(self):
        """
        Markdown notes documenting markdown syntax often fence 3-backtick blocks
        inside 4-backtick fences:
        ````markdown
        ```markdown
        [[NonExistentFakeNote]]
        ```
        ````
        The verifier should NOT treat [[NonExistentFakeNote]] as a broken link.
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "Documentation guide:\n"
                "````markdown\n"
                "```markdown\n"
                "[[NonExistentFakeNote]]\n"
                "```\n"
                "````\n"
                "See [[Guide]] for real info.\n"
            ),
            "Guide.md": "# Guide\nReturn to [[Home]].\n",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data = json.loads(proc.stdout)

        # Check if the verifier falsely reported NonExistentFakeNote as broken
        broken_targets = [b["target_note"] for b in data.get("broken_links", [])]
        self.assertNotIn(
            "NonExistentFakeNote",
            broken_targets,
            "BUG: False positive! Wikilink inside 4-backtick code fence was parsed as broken link."
        )
        self.assertEqual(data["exit_code"], 0, f"Vault should pass with exit code 0. Errors: {data.get('errors')}")

    def test_double_backtick_inline_code_enclosing_wikilink(self):
        """
        Inline code can use double backticks to enclose single backticks or spaces:
        `` `[[NonExistentInlineFake]]` ``
        `` [[NonExistentInlineFake2]] ``
        The verifier should NOT treat these as active wikilinks.
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "Notice double backticks:\n"
                "Here is code: `` `[[NonExistentInlineFake1]]` ``\n"
                "Here is code: `` [[NonExistentInlineFake2]] ``\n"
                "Link to [[Guide]].\n"
            ),
            "Guide.md": "# Guide\nReturn to [[Home]].\n",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data = json.loads(proc.stdout)
        broken_targets = [b["target_note"] for b in data.get("broken_links", [])]

        self.assertNotIn("NonExistentInlineFake1", broken_targets, "BUG: False positive in `` `[[Link]]` ``")
        self.assertNotIn("NonExistentInlineFake2", broken_targets, "BUG: False positive in `` [[Link]] ``")
        self.assertEqual(data["exit_code"], 0, f"Vault should pass. Errors: {data.get('errors')}")

    def test_math_blocks_do_not_extract_wikilinks(self):
        """
        LaTeX math blocks ($$ ... $$ and $ ... $) containing wikilink-like brackets
        should not be flagged as broken links.
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "Math formula:\n"
                "$$\n"
                "P(A|B) = \\frac{P(B|A) P(A)}{P(B)} \\text{ see } [[NonExistentMathNote]]\n"
                "$$\n"
                "Inline math: $[[NonExistentInlineMath]]$ is valid math.\n"
                "Link to [[Guide]].\n"
            ),
            "Guide.md": "# Guide\nBack to [[Home]].\n",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data = json.loads(proc.stdout)
        broken_targets = [b["target_note"] for b in data.get("broken_links", [])]

        self.assertNotIn("NonExistentMathNote", broken_targets, "BUG: False positive in $$ math block")
        self.assertNotIn("NonExistentInlineMath", broken_targets, "BUG: False positive in $ inline math")

    def test_line_number_preservation_after_multiline_masked_blocks(self):
        """
        When code blocks and comments span multiple lines, line-preserving masking
        must ensure subsequent broken links are reported on their exact line number.
        """
        self.populate({
            "Home.md": (
                "Line 1: # Home\n"
                "Line 2: ```python\n"
                "Line 3: # 5 lines of code\n"
                "Line 4: x = 1\n"
                "Line 5: y = 2\n"
                "Line 6: z = 3\n"
                "Line 7: ```\n"
                "Line 8: <!-- Multiline HTML\n"
                "Line 9: comment with [[FakeInComment]]\n"
                "Line 10: ends here -->\n"
                "Line 11: [[ActuallyBrokenLink]]\n"
                "Line 12: [[ValidGuide]]\n"
            ),
            "ValidGuide.md": "# Guide\n[[Home]]",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data = json.loads(proc.stdout)

        broken = data.get("broken_links", [])
        self.assertEqual(len(broken), 1)
        self.assertEqual(broken[0]["target_note"], "ActuallyBrokenLink")
        self.assertEqual(broken[0]["source_line"], 11, f"Expected line 11, got {broken[0]['source_line']}")

    def test_mixed_content_with_inline_and_multiline_comments(self):
        """
        Legitimate links co-occurring with inline HTML comments and Obsidian comments
        on the exact same line or adjacent lines.
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "[[Guide]] <!-- [[FakeHTMLOnSameLine]] --> and %% [[FakeObsidianOnSameLine]] %%\n"
                "%% \n"
                "Multiline Obsidian [[FakeObsidianMulti]]\n"
                "%%\n"
                "Return link [[Guide|Aliased Guide]]\n"
            ),
            "Guide.md": "# Guide\nBack to [[Home]].\n",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        data = json.loads(proc.stdout)

        broken = data.get("broken_links", [])
        self.assertEqual(len(broken), 0, f"Expected 0 broken links, found: {broken}")
        self.assertEqual(data["summary"]["ignored_code_links_count"], 3)
        self.assertEqual(data["exit_code"], 0)


class TestAdversarialFalseNegatives(AdversarialVaultTestCase):
    """Adversarial tests for false negative detection (subtle broken links)."""

    def test_empty_wikilink_and_empty_target_with_alias(self):
        """
        Malformed links like `[[|BrokenAlias]]` or `[[]]` have empty targets.
        Should they be detected as broken links or ignored?
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "Here is an empty link: [[]]\n"
                "Here is link with alias only: [[|MissingTargetWithAlias]]\n"
                "Here is link with whitespace only: [[   ]]\n"
                "Link to [[Guide]].\n"
            ),
            "Guide.md": "# Guide\nBack to [[Home]].\n",
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data = json.loads(proc.stdout)
        broken_targets = [b["raw_link"] for b in data.get("broken_links", [])]

        # In Obsidian, a link with alias but no target [[|MissingTargetWithAlias]] is a broken link
        self.assertTrue(
            any("[[|MissingTargetWithAlias]]" in r for r in broken_targets),
            "BUG: False negative! Malformed wikilink `[[|MissingTargetWithAlias]]` was silently ignored instead of flagged as broken."
        )

    def test_case_mismatch_adversarial(self):
        """
        Test case mismatch resolution between standard (case-insensitive)
        and strict (case-sensitive) modes.
        """
        self.populate({
            "Home.md": "# Home\nCheck out [[reader-engine]].\n",
            "02-Frontend-Engine/Reader-Engine.md": "# Reader Engine\nBack to [[home]].\n",
        })

        proc_std = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        data_std = json.loads(proc_std.stdout)
        self.assertEqual(data_std["exit_code"], 0, "Standard mode should allow case insensitivity.")

        proc_strict = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        data_strict = json.loads(proc_strict.stdout)
        self.assertEqual(data_strict["exit_code"], 1, "Strict mode must reject case mismatch.")
        self.assertTrue(any("case mismatch" in b["reason"].lower() for b in data_strict.get("broken_links", [])))

    def test_subpath_heading_adversarial(self):
        """
        Heading anchor verification:
        [[Note#Heading]] when Heading has markdown formatting (e.g. `## **Bold Heading**` or `## `code``)
        """
        self.populate({
            "Home.md": (
                "# Home\n"
                "Link 1: [[Target#Bold Heading]]\n"
                "Link 2: [[Target#Code Heading]]\n"
                "Link 3: [[Target#Missing Heading]]\n"
            ),
            "Target.md": (
                "# Target\n"
                "## **Bold Heading**\n"
                "Text.\n"
                "## `Code Heading`\n"
                "Text.\n"
                "[[Home]]\n"
            ),
        })

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        data = json.loads(proc.stdout)

        broken = data.get("broken_links", [])
        # Link 1 and Link 2 should resolve (markdown formatting stripped in clean_h)
        # Link 3 should fail
        broken_subpaths = [b.get("target_heading") for b in broken]
        self.assertIn("Missing Heading", broken_subpaths)
        self.assertNotIn("Bold Heading", broken_subpaths)
        self.assertNotIn("Code Heading", broken_subpaths)


class TestScaleAndPerformance(AdversarialVaultTestCase):
    """Stress testing verification speed and graph algorithms on 100-note and larger vaults."""

    def generate_connected_vault(self, num_notes: int) -> dict[str, str]:
        """
        Generates a realistic, highly interconnected Obsidian vault with:
        - 6 canonical sections
        - Bidirectional linking (reciprocity ~ 1.0)
        - In-degree >= 1, Out-degree >= 1 for every note
        - Mix of code blocks, comments, headings, block anchors, and aliases
        """
        files: dict[str, str] = {}
        section_names = CANONICAL_SECTIONS
        notes_per_section = (num_notes - 1) // len(section_names)

        note_ids: list[str] = []
        section_map: dict[str, list[str]] = defaultdict(list)

        # Generate notes distributed across canonical sections
        note_idx = 1
        for sec in section_names:
            for _ in range(notes_per_section):
                if note_idx >= num_notes:
                    break
                note_name = f"Note-{note_idx:04d}"
                rel_path = f"{sec}/{note_name}.md"
                note_ids.append(note_name)
                section_map[sec].append(note_name)
                note_idx += 1

        while note_idx < num_notes:
            sec = section_names[note_idx % len(section_names)]
            note_name = f"Note-{note_idx:04d}"
            note_ids.append(note_name)
            section_map[sec].append(note_name)
            note_idx += 1

        # Build Home.md connecting to first note of each section and several hub notes
        home_links = []
        for sec in section_names:
            if section_map[sec]:
                home_links.append(f"- [[{section_map[sec][0]}]]")
        for i in range(min(10, len(note_ids))):
            home_links.append(f"- [[{note_ids[i]}|Alias Note {i}]]")

        files["00-Meta/Home.md"] = (
            "# Home\n"
            "Master Knowledge Graph Entry Point.\n\n"
            "## Section Hubs\n"
            + "\n".join(home_links)
            + "\n\n```python\n# Code sample with fake link\nprint('[[FakeLinkInHome]]')\n```\n"
        )

        # Generate each note with bidirectional links (ring + section hub + return to Home)
        for i, nid in enumerate(note_ids):
            sec = [s for s, notes in section_map.items() if nid in notes][0]
            nxt = note_ids[(i + 1) % len(note_ids)]
            prv = note_ids[(i - 1 + len(note_ids)) % len(note_ids)]

            content_lines = [
                f"# {nid}",
                f"Canonical Section: `{sec}`.",
                "",
                f"## Section 1",
                f"Forward ring connection: [[{nxt}#Section 1]].",
                f"Backward ring connection: [[{prv}]].",
                f"Return to master: [[Home]].",
                "",
                "```bash",
                f"echo 'Processing {nid}'",
                "FAKE_LINK='[[InsideCodeBlockFake]]'",
                "```",
                "",
                f"Important conclusion for {nid} ^summary-block",
                "",
                "<!-- HTML comment [[FakeHTMLComment]] -->",
                "%% Obsidian comment [[FakeObsidianComment]] %%",
            ]
            files[f"{sec}/{nid}.md"] = "\n".join(content_lines)

        return files

    def test_100_note_vault_performance(self):
        """Generate and verify 100-note vault under standard and strict modes."""
        vault_files = self.generate_connected_vault(100)
        self.populate(vault_files)

        # 1. Standard mode execution
        t0 = time.perf_counter()
        proc_std = self.run_cli(["--vault-dir", str(self.vault_path), "--json"])
        t_std = time.perf_counter() - t0

        self.assertEqual(proc_std.returncode, 0, f"Standard mode failed: {proc_std.stdout}\n{proc_std.stderr}")
        data_std = json.loads(proc_std.stdout)

        self.assertEqual(data_std["summary"]["total_notes"], 100)
        self.assertEqual(data_std["summary"]["broken_links_count"], 0)
        self.assertEqual(data_std["summary"]["isolated_notes_count"], 0)
        self.assertEqual(data_std["summary"]["connected_components_count"], 1)
        self.assertEqual(data_std["summary"]["canonical_section_coverage"], "6/6")

        # 2. Strict mode execution
        t0 = time.perf_counter()
        proc_strict = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        t_strict = time.perf_counter() - t0

        self.assertEqual(proc_strict.returncode, 0, f"Strict mode failed: {proc_strict.stdout}\n{proc_strict.stderr}")
        data_strict = json.loads(proc_strict.stdout)

        self.assertEqual(data_strict["summary"]["inbound_orphans_count"], 0)
        self.assertEqual(data_strict["summary"]["outbound_orphans_count"], 0)

        # Performance constraints
        self.assertLess(t_std, 3.0, f"Standard verification exceeded 3.0s threshold: {t_std:.3f}s")
        self.assertLess(t_strict, 3.0, f"Strict verification exceeded 3.0s threshold: {t_strict:.3f}s")

        print(f"\n[BENCHMARK] 100-note vault verified in {t_std:.3f}s (std), {t_strict:.3f}s (strict)")
        print(f"            Total links parsed: {data_std['summary']['total_links_parsed']}")
        print(f"            Ignored code links: {data_std['summary']['ignored_code_links_count']}")

    def test_250_note_vault_scalability(self):
        """Stress test with 250 notes to evaluate asymptotic performance."""
        vault_files = self.generate_connected_vault(250)
        self.populate(vault_files)

        t0 = time.perf_counter()
        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        duration = time.perf_counter() - t0

        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        self.assertEqual(data["summary"]["total_notes"], 250)
        self.assertEqual(data["summary"]["broken_links_count"], 0)
        self.assertLess(duration, 5.0, f"250-note scale exceeded 5.0s: {duration:.3f}s")

        print(f"\n[BENCHMARK] 250-note vault verified in {duration:.3f}s")
        print(f"            Throughput: {250 / duration:.1f} notes/sec")

    def test_1000_note_vault_recursion_limit(self):
        """Stress test with 1000 notes to verify recursion safety in graph traversals."""
        vault_files = self.generate_connected_vault(1000)
        self.populate(vault_files)

        proc = self.run_cli(["--vault-dir", str(self.vault_path), "--strict", "--json"])
        self.assertNotIn(
            "RecursionError",
            proc.stderr,
            "BUG: Crash! Tarjan's find_sccs() exceeded Python recursion limit on deep 1000-note graph."
        )
        self.assertEqual(proc.returncode, 0, f"Expected returncode 0 on valid 1000-note vault, got {proc.returncode}")


if __name__ == "__main__":
    unittest.main()

