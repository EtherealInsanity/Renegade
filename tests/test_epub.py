#!/usr/bin/env python3
"""
Automated EPUB Verification Test Suite
Verifies OCF container compliance, spine completeness, manifest integrity,
TOC chapter alignment, multi-volume EPUBs, and download checksum consistency.
"""

import os
import re
import json
import hashlib
import zipfile
import unittest
import xml.etree.ElementTree as ET

MASTER_EPUB = "website/download/Renegade_Immortal.epub"
VOLUMES_DIR = "website/download/books"
VOLUMES_JSON = "website/download/books/volumes.json"
DOWNLOAD_HTML = "website/download.html"


def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


class TestMasterEPUBCompliance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.path.exists(MASTER_EPUB):
            raise unittest.SkipTest(f"{MASTER_EPUB} does not exist.")
        cls.zip = zipfile.ZipFile(MASTER_EPUB, "r")
        cls.infolist = cls.zip.infolist()
        cls.namelist = cls.zip.namelist()

        cls.opf_bytes = cls.zip.read("EPUB/content.opf")
        cls.opf_root = ET.fromstring(cls.opf_bytes)
        cls.manifest = cls.opf_root.find("{http://www.idpf.org/2007/opf}manifest")
        cls.spine = cls.opf_root.find("{http://www.idpf.org/2007/opf}spine")

    @classmethod
    def tearDownClass(cls):
        cls.zip.close()

    def test_ocf_container_mimetype(self):
        """EPUB OCF: mimetype must be first entry, uncompressed (STORED), exact 20 bytes."""
        first_entry = self.infolist[0]
        self.assertEqual(first_entry.filename, "mimetype", "First entry in ZIP must be 'mimetype'")
        self.assertEqual(first_entry.compress_type, zipfile.ZIP_STORED, "mimetype must be stored uncompressed (ZIP_STORED)")
        self.assertEqual(len(first_entry.extra), 0, "mimetype entry must not have extra field header bytes")
        content = self.zip.read("mimetype")
        self.assertEqual(content, b"application/epub+zip", "mimetype content must be exact 'application/epub+zip'")

    def test_ocf_container_xml(self):
        """EPUB OCF: META-INF/container.xml must exist and declare rootfile EPUB/content.opf."""
        self.assertIn("META-INF/container.xml", self.namelist)
        container_bytes = self.zip.read("META-INF/container.xml")
        root = ET.fromstring(container_bytes)
        rootfiles = root.findall(".//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile")
        self.assertTrue(len(rootfiles) >= 1)
        self.assertEqual(rootfiles[0].get("full-path"), "EPUB/content.opf")

    def test_spine_completeness(self):
        """Spine must contain all 2,093 chapters, 13 volume dividers, front matter (total 2,110)."""
        itemrefs = self.spine.findall("{http://www.idpf.org/2007/opf}itemref")
        self.assertGreaterEqual(len(itemrefs), 2100, f"Spine has only {len(itemrefs)} items! Must have >= 2100.")
        self.assertEqual(len(itemrefs), 2110, f"Expected exactly 2110 spine items (1 cover + 1 front + 1 intro + 1 nav + 13 vols + 2093 chs), got {len(itemrefs)}")

        # Every spine idref must exist in manifest
        manifest_ids = {it.get("id") for it in self.manifest.findall("{http://www.idpf.org/2007/opf}item")}
        for ir in itemrefs:
            idref = ir.get("idref")
            self.assertIn(idref, manifest_ids, f"Spine idref '{idref}' not found in manifest!")

    def test_manifest_integrity(self):
        """Every item in manifest must exist in archive, and all EPUB/ files must be declared."""
        items = self.manifest.findall("{http://www.idpf.org/2007/opf}item")
        for it in items:
            href = it.get("href")
            arcname = f"EPUB/{href}"
            self.assertIn(arcname, self.namelist, f"Manifest item '{href}' not in ZIP archive!")

        # Check cover image declaration
        cover_items = [it for it in items if "cover-image" in it.get("properties", "")]
        self.assertEqual(len(cover_items), 1, "Manifest must declare exactly one cover-image property")

    def test_toc_alignment_and_no_missing_chapters(self):
        """TOC must correctly link all chapters without dropping chapters 2085-2088."""
        toc_bytes = self.zip.read("EPUB/toc.ncx")
        toc_root = ET.fromstring(toc_bytes)
        navpoints = toc_root.findall(".//{http://www.daisy.org/z3986/2005/ncx/}navPoint")
        self.assertEqual(len(navpoints), 2109, f"Expected 2109 TOC nav points, got {len(navpoints)}")

        # Check last 6 chapters
        end_map = {}
        for np in navpoints[-6:]:
            lbl = np.find("{http://www.daisy.org/z3986/2005/ncx/}navLabel/{http://www.daisy.org/z3986/2005/ncx/}text").text
            src = np.find("{http://www.daisy.org/z3986/2005/ncx/}content").get("src")
            end_map[src] = lbl

        self.assertIn("chapter_02088.xhtml", end_map)
        self.assertIn("chapter_02089.xhtml", end_map)
        self.assertIn("chapter_02090.xhtml", end_map)
        self.assertIn("chapter_02091.xhtml", end_map)
        self.assertIn("chapter_02092.xhtml", end_map)
        self.assertIn("chapter_02093.xhtml", end_map)

        self.assertIn("Chapter 2084", end_map["chapter_02088.xhtml"])
        self.assertIn("Chapter 2085", end_map["chapter_02089.xhtml"])
        self.assertIn("Chapter 2086", end_map["chapter_02090.xhtml"])
        self.assertIn("Chapter 2087", end_map["chapter_02091.xhtml"])
        self.assertIn("Chapter 2088", end_map["chapter_02092.xhtml"])
        self.assertIn("Postscript", end_map["chapter_02093.xhtml"])


class TestVolumeEPUBs(unittest.TestCase):
    def test_all_13_volume_epubs_exist(self):
        """All 13 canonical volume EPUBs must exist and match volumes.json."""
        self.assertTrue(os.path.exists(VOLUMES_JSON), f"{VOLUMES_JSON} missing")
        with open(VOLUMES_JSON, "r", encoding="utf-8") as f:
            v_list = json.load(f)
        self.assertEqual(len(v_list), 13, "Must have exactly 13 canonical volumes")

        for v in v_list:
            v_path = os.path.join(VOLUMES_DIR, v["filename"])
            self.assertTrue(os.path.exists(v_path), f"Volume EPUB {v_path} missing")
            self.assertGreater(os.path.getsize(v_path), 100 * 1024, f"Volume EPUB {v_path} suspiciously small")

            with zipfile.ZipFile(v_path, "r") as z:
                first = z.infolist()[0]
                self.assertEqual(first.filename, "mimetype", f"{v_path} first entry not mimetype")
                self.assertEqual(first.compress_type, zipfile.ZIP_STORED, f"{v_path} mimetype not stored uncompressed")
                self.assertEqual(z.read("mimetype"), b"application/epub+zip")

                opf = z.read("EPUB/content.opf").decode("utf-8")
                root = ET.fromstring(opf)
                spine = root.find("{http://www.idpf.org/2007/opf}spine")
                itemrefs = spine.findall("{http://www.idpf.org/2007/opf}itemref")
                # Expected: cover + volume + chapters count
                self.assertEqual(len(itemrefs), v["chapters"] + 2, f"Spine count mismatch for {v['filename']}")


class TestWebIntegration(unittest.TestCase):
    def test_download_page_sha256_checksum_match(self):
        """SHA-256 checksum published in website/download.html must match the actual file."""
        if not os.path.exists(DOWNLOAD_HTML) or not os.path.exists(MASTER_EPUB):
            raise unittest.SkipTest("Files missing for checksum test")

        actual_sha = compute_sha256(MASTER_EPUB)
        with open(DOWNLOAD_HTML, "r", encoding="utf-8") as f:
            html = f.read()

        m = re.search(r'<span class="checksum-code">([a-f0-9]{64})</span>', html)
        self.assertIsNotNone(m, "Checksum span not found in download.html")
        published_sha = m.group(1)
        self.assertEqual(actual_sha, published_sha, f"Checksum mismatch! File has {actual_sha}, download.html displays {published_sha}")


if __name__ == "__main__":
    unittest.main()
