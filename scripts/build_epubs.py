#!/usr/bin/env python3
"""
Renegade Reader - EPUB Compiler & Multi-Volume Generator
Builds a 100% IDPF EPUB 3.0 / 2.0.1 and OCF compliant master novel EPUB
and individual volume EPUBs for all 13 canonical books.
"""

import os
import re
import glob
import json
import hashlib
import zipfile
import datetime

SOURCE_EPUB_DIR = "epub_extracted/EPUB"
BOOKS_META_PATH = "website/meta/books.json"
CHAPTERS_META_PATH = "website/meta/chapters.json"
MASTER_EPUB_OUT = "website/download/Renegade_Immortal.epub"
VOLUME_EPUBS_DIR = "website/download/books"


def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def write_ocf_epub(output_path, files_dict):
    """
    Writes files to output_path adhering strictly to the EPUB OCF specification:
    1. First entry MUST be named 'mimetype'
    2. 'mimetype' MUST be ZIP_STORED (uncompressed) with no extra field headers
    3. Content of 'mimetype' MUST be exact b'application/epub+zip'
    4. All other entries compressed with ZIP_DEFLATED
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with zipfile.ZipFile(output_path, "w") as zf:
        # Write mimetype first, uncompressed
        mimetype_info = zipfile.ZipInfo("mimetype")
        mimetype_info.compress_type = zipfile.ZIP_STORED
        mimetype_info.extra = b""
        zf.writestr(mimetype_info, b"application/epub+zip")

        # Write container.xml second
        if "META-INF/container.xml" in files_dict:
            zf.writestr("META-INF/container.xml", files_dict["META-INF/container.xml"], compress_type=zipfile.ZIP_DEFLATED)

        # Write remaining entries
        for arcname, data in files_dict.items():
            if arcname in ("mimetype", "META-INF/container.xml"):
                continue
            if isinstance(data, str):
                data = data.encode("utf-8")
            zf.writestr(arcname, data, compress_type=zipfile.ZIP_DEFLATED)


CONTAINER_XML = """<?xml version="1.0" encoding="utf-8"?>
<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0">
  <rootfiles>
    <rootfile media-type="application/oebps-package+xml" full-path="EPUB/content.opf"/>
  </rootfiles>
</container>
"""


def sanitize_filename(name):
    clean = re.sub(r"[^\w\s-]", "", name).strip()
    return re.sub(r"[-\s]+", "_", clean)


def build_master_epub(books_meta, chapters_meta, chapter_files):
    print("\n--- Compiling Master EPUB: website/download/Renegade_Immortal.epub ---")
    files_to_pack = {}
    files_to_pack["META-INF/container.xml"] = CONTAINER_XML

    # Core static assets
    for static_file in ["style.css", "cover.jpg", "cover.xhtml", "front.xhtml", "intro.xhtml"]:
        src_path = os.path.join(SOURCE_EPUB_DIR, static_file)
        if os.path.exists(src_path):
            with open(src_path, "rb") as f:
                files_to_pack[f"EPUB/{static_file}"] = f.read()

    # Map each chapter index to file
    file_by_idx = {i: os.path.basename(fpath) for i, fpath in enumerate(chapter_files)}

    # Read chapter contents and add to pack
    for fpath in chapter_files:
        fname = os.path.basename(fpath)
        with open(fpath, "rb") as f:
            files_to_pack[f"EPUB/{fname}"] = f.read()

    # Create 13 canonical volume divider pages
    manifest_items = [
        '<item id="style" href="style.css" media-type="text/css"/>',
        '<item id="cover-img" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>',
        '<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>',
        '<item id="front" href="front.xhtml" media-type="application/xhtml+xml"/>',
        '<item id="intro" href="intro.xhtml" media-type="application/xhtml+xml"/>',
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
    ]

    spine_items = [
        '<itemref idref="cover" linear="no"/>',
        '<itemref idref="front"/>',
        '<itemref idref="intro"/>',
        '<itemref idref="nav"/>'
    ]

    nav_ol_items = [
        '<li><a href="cover.xhtml">Cover</a></li>',
        '<li><a href="front.xhtml">Front Page</a></li>',
        '<li><a href="intro.xhtml">Introduction</a></li>'
    ]

    ncx_navpoints = [
        '  <navPoint id="np-cover" playOrder="1"><navLabel><text>Cover</text></navLabel><content src="cover.xhtml"/></navPoint>',
        '  <navPoint id="np-front" playOrder="2"><navLabel><text>Front Page</text></navLabel><content src="front.xhtml"/></navPoint>',
        '  <navPoint id="np-intro" playOrder="3"><navLabel><text>Introduction</text></navLabel><content src="intro.xhtml"/></navPoint>'
    ]

    play_order = 4
    ch_offset = 0

    for book in books_meta:
        b_num = book["book"]
        b_title = book["title"]
        b_chs = book["chs"]
        b_words = book["words"]
        vol_file = f"volume_{b_num:03d}.xhtml"
        vol_id = f"volume_{b_num:03d}"

        # Volume divider XHTML
        vol_html = f"""<?xml version='1.0' encoding='utf-8'?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
  <head>
    <title>Book {b_num}: {b_title}</title>
    <link href="style.css" rel="stylesheet" type="text/css"/>
  </head>
  <body>
    <div id="volume">
      <h1>Book {b_num}: {b_title}</h1>
      <p style="color: #888; font-size: 1.1em; margin-top: 12px;">Chapters {book['start']} – {book['end']} · {b_chs} Chapters · {b_words:,} Words</p>
    </div>
  </body>
</html>
"""
        files_to_pack[f"EPUB/{vol_file}"] = vol_html.encode("utf-8")
        manifest_items.append(f'<item id="{vol_id}" href="{vol_file}" media-type="application/xhtml+xml"/>')
        spine_items.append(f'<itemref idref="{vol_id}"/>')

        # Add book entry in Nav and NCX
        book_nav_chs = []
        book_ncx_chs = []
        book_np_id = f"np-book-{b_num}"
        ncx_navpoints.append(f'  <navPoint id="{book_np_id}" playOrder="{play_order}">')
        ncx_navpoints.append(f'    <navLabel><text>Book {b_num}: {b_title} ({b_chs} chs · {b_words:,} words)</text></navLabel>')
        ncx_navpoints.append(f'    <content src="{vol_file}"/>')
        play_order += 1

        for c_idx in range(ch_offset, ch_offset + b_chs):
            ch = chapters_meta[c_idx]
            fname = file_by_idx[c_idx]
            item_id = f"ch_{ch['chapter']}_{c_idx}"

            manifest_items.append(f'<item id="{item_id}" href="{fname}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'<itemref idref="{item_id}"/>')

            ch_title_clean = ch["title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            book_nav_chs.append(f'      <li><a href="{fname}">{ch_title_clean}</a></li>')

            ch_np_id = f"np-ch-{ch['chapter']}-{c_idx}"
            book_ncx_chs.append(f'    <navPoint id="{ch_np_id}" playOrder="{play_order}"><navLabel><text>{ch_title_clean}</text></navLabel><content src="{fname}"/></navPoint>')
            play_order += 1

        ch_offset += b_chs

        nav_ol_items.append(f"""  <li>
    <a href="{vol_file}">Book {b_num}: {b_title} ({b_chs} chs · {b_words:,} words)</a>
    <ol>
{chr(10).join(book_nav_chs)}
    </ol>
  </li>""")

        ncx_navpoints.extend(book_ncx_chs)
        ncx_navpoints.append('  </navPoint>')

    # Generate nav.xhtml
    nav_html = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
  <head>
    <title>Renegade Immortal (仙逆) - Complete Novel</title>
    <link href="style.css" rel="stylesheet" type="text/css"/>
  </head>
  <body>
    <nav epub:type="toc" id="toc" role="doc-toc">
      <h2>Renegade Immortal (仙逆) - 13 Canonical Books</h2>
      <ol>
{chr(10).join(nav_ol_items)}
      </ol>
    </nav>
  </body>
</html>
"""
    files_to_pack["EPUB/nav.xhtml"] = nav_html.encode("utf-8")

    # Generate toc.ncx
    ncx_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta content="urn:uuid:renegade-immortal-er-gen" name="dtb:uid"/>
    <meta content="2" name="dtb:depth"/>
    <meta content="0" name="dtb:totalPageCount"/>
    <meta content="0" name="dtb:maxPageNumber"/>
  </head>
  <docTitle><text>Renegade Immortal (仙逆)</text></docTitle>
  <docAuthor><text>Er Gen (耳根)</text></docAuthor>
  <navMap>
{chr(10).join(ncx_navpoints)}
  </navMap>
</ncx>
"""
    files_to_pack["EPUB/toc.ncx"] = ncx_xml.encode("utf-8")

    # Generate content.opf
    now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="pub-id" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
    <dc:identifier id="pub-id">urn:uuid:renegade-immortal-er-gen</dc:identifier>
    <dc:title>Renegade Immortal (仙逆)</dc:title>
    <dc:creator id="creator">Er Gen (耳根)</dc:creator>
    <dc:language>en</dc:language>
    <dc:description>Wang Lin is a very smart boy with loving parents. Although him and his parents are shunned by the rest of their relatives, his parents always held high hopes that he will one day become someone great. One day, Wang Lin suddenly gained the chance to walk the path of an immortal, but found that he only had mediocre talent at best. Watch Wang Lin as he breaks through his lack of talent and walks the path towards becoming a real immortal!</dc:description>
    <meta property="dcterms:modified">{now_iso}</meta>
    <meta name="cover" content="cover-img"/>
  </metadata>
  <manifest>
{chr(10).join('    ' + item for item in manifest_items)}
  </manifest>
  <spine toc="ncx">
{chr(10).join('    ' + item for item in spine_items)}
  </spine>
  <guide>
    <reference type="cover" title="Cover" href="cover.xhtml"/>
    <reference type="toc" title="Table of Contents" href="nav.xhtml"/>
    <reference type="text" title="Beginning" href="{file_by_idx[0]}"/>
  </guide>
</package>
"""
    files_to_pack["EPUB/content.opf"] = opf_xml.encode("utf-8")

    write_ocf_epub(MASTER_EPUB_OUT, files_to_pack)
    size_mb = os.path.getsize(MASTER_EPUB_OUT) / (1024 * 1024)
    sha256 = compute_sha256(MASTER_EPUB_OUT)
    print(f"Master EPUB created: {MASTER_EPUB_OUT}")
    print(f"Size: {size_mb:.2f} MB | SHA-256: {sha256}")
    print(f"Total manifest entries: {len(manifest_items)} | Spine entries: {len(spine_items)}")
    return {"size_mb": size_mb, "sha256": sha256}


def build_volume_epubs(books_meta, chapters_meta, chapter_files):
    print(f"\n--- Compiling 13 Canonical Volume EPUBs in {VOLUME_EPUBS_DIR} ---")
    os.makedirs(VOLUME_EPUBS_DIR, exist_ok=True)
    file_by_idx = {i: os.path.basename(fpath) for i, fpath in enumerate(chapter_files)}

    ch_offset = 0
    vol_results = []

    # Read base static files
    static_bytes = {}
    for static_file in ["style.css", "cover.jpg", "cover.xhtml"]:
        src_path = os.path.join(SOURCE_EPUB_DIR, static_file)
        if os.path.exists(src_path):
            with open(src_path, "rb") as f:
                static_bytes[static_file] = f.read()

    for book in books_meta:
        b_num = book["book"]
        b_title = book["title"]
        b_chs = book["chs"]
        b_words = book["words"]
        clean_title = sanitize_filename(b_title)
        out_fn = f"Book_{b_num:02d}_{clean_title}.epub"
        out_path = os.path.join(VOLUME_EPUBS_DIR, out_fn)

        vol_pack = {}
        vol_pack["META-INF/container.xml"] = CONTAINER_XML
        for sf, sdata in static_bytes.items():
            vol_pack[f"EPUB/{sf}"] = sdata

        # Volume divider / intro page
        vol_html = f"""<?xml version='1.0' encoding='utf-8'?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
  <head>
    <title>Book {b_num}: {b_title}</title>
    <link href="style.css" rel="stylesheet" type="text/css"/>
  </head>
  <body>
    <div id="volume">
      <h1>Book {b_num}: {b_title}</h1>
      <p style="color: #888; font-size: 1.1em; margin-top: 12px;">Renegade Immortal (仙逆) · Er Gen (耳根)</p>
      <p style="color: #aaa; font-size: 0.95em;">Chapters {book['start']} – {book['end']} · {b_chs} Chapters · {b_words:,} Words</p>
    </div>
  </body>
</html>
"""
        vol_pack["EPUB/volume.xhtml"] = vol_html.encode("utf-8")

        manifest_items = [
            '<item id="style" href="style.css" media-type="text/css"/>',
            '<item id="cover-img" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>',
            '<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>',
            '<item id="volume" href="volume.xhtml" media-type="application/xhtml+xml"/>',
            '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
            '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
        ]

        spine_items = [
            '<itemref idref="cover" linear="no"/>',
            '<itemref idref="volume"/>'
        ]

        nav_ol_items = [
            '<li><a href="cover.xhtml">Cover</a></li>',
            f'<li><a href="volume.xhtml">Book {b_num}: {b_title}</a></li>'
        ]

        ncx_navpoints = [
            '  <navPoint id="np-cover" playOrder="1"><navLabel><text>Cover</text></navLabel><content src="cover.xhtml"/></navPoint>',
            f'  <navPoint id="np-vol" playOrder="2"><navLabel><text>Book {b_num}: {b_title}</text></navLabel><content src="volume.xhtml"/></navPoint>'
        ]

        play_order = 3
        first_ch_file = None

        for c_idx in range(ch_offset, ch_offset + b_chs):
            ch = chapters_meta[c_idx]
            fname = file_by_idx[c_idx]
            if first_ch_file is None:
                first_ch_file = fname
            src_file = os.path.join(SOURCE_EPUB_DIR, fname)
            with open(src_file, "rb") as f:
                vol_pack[f"EPUB/{fname}"] = f.read()

            item_id = f"ch_{ch['chapter']}_{c_idx}"
            manifest_items.append(f'<item id="{item_id}" href="{fname}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'<itemref idref="{item_id}"/>')

            ch_title_clean = ch["title"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            nav_ol_items.append(f'<li><a href="{fname}">{ch_title_clean}</a></li>')
            ncx_navpoints.append(f'  <navPoint id="np-ch-{c_idx}" playOrder="{play_order}"><navLabel><text>{ch_title_clean}</text></navLabel><content src="{fname}"/></navPoint>')
            play_order += 1

        ch_offset += b_chs

        # Nav & NCX
        nav_html = f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
  <head>
    <title>Book {b_num}: {b_title}</title>
    <link href="style.css" rel="stylesheet" type="text/css"/>
  </head>
  <body>
    <nav epub:type="toc" id="toc" role="doc-toc">
      <h2>Book {b_num}: {b_title}</h2>
      <ol>
{chr(10).join('        ' + item for item in nav_ol_items)}
      </ol>
    </nav>
  </body>
</html>
"""
        vol_pack["EPUB/nav.xhtml"] = nav_html.encode("utf-8")

        ncx_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta content="urn:uuid:renegade-immortal-book-{b_num}" name="dtb:uid"/>
    <meta content="1" name="dtb:depth"/>
    <meta content="0" name="dtb:totalPageCount"/>
    <meta content="0" name="dtb:maxPageNumber"/>
  </head>
  <docTitle><text>Book {b_num}: {b_title} - Renegade Immortal</text></docTitle>
  <docAuthor><text>Er Gen (耳根)</text></docAuthor>
  <navMap>
{chr(10).join(ncx_navpoints)}
  </navMap>
</ncx>
"""
        vol_pack["EPUB/toc.ncx"] = ncx_xml.encode("utf-8")

        now_iso = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        opf_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="pub-id" version="3.0">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:opf="http://www.idpf.org/2007/opf">
    <dc:identifier id="pub-id">urn:uuid:renegade-immortal-book-{b_num}</dc:identifier>
    <dc:title>Book {b_num}: {b_title} (Renegade Immortal)</dc:title>
    <dc:creator id="creator">Er Gen (耳根)</dc:creator>
    <dc:language>en</dc:language>
    <dc:description>Book {b_num} of Renegade Immortal: {b_title}. Chapters {book['start']} to {book['end']}.</dc:description>
    <meta property="dcterms:modified">{now_iso}</meta>
    <meta name="cover" content="cover-img"/>
  </metadata>
  <manifest>
{chr(10).join('    ' + item for item in manifest_items)}
  </manifest>
  <spine toc="ncx">
{chr(10).join('    ' + item for item in spine_items)}
  </spine>
  <guide>
    <reference type="cover" title="Cover" href="cover.xhtml"/>
    <reference type="toc" title="Table of Contents" href="nav.xhtml"/>
    <reference type="text" title="Beginning" href="{first_ch_file}"/>
  </guide>
</package>
"""
        vol_pack["EPUB/content.opf"] = opf_xml.encode("utf-8")

        write_ocf_epub(out_path, vol_pack)
        size_kb = os.path.getsize(out_path) / 1024
        sha = compute_sha256(out_path)
        print(f"  ✓ Book {b_num:02d}: {out_fn:<45} ({size_kb:6.1f} KB, {b_chs:3d} chs)")
        vol_results.append({
            "book": b_num,
            "title": b_title,
            "filename": out_fn,
            "path": f"/download/books/{out_fn}",
            "size_kb": round(size_kb, 1),
            "sha256": sha,
            "chapters": b_chs,
            "words": b_words
        })

    # Save volume manifest
    manifest_path = os.path.join(VOLUME_EPUBS_DIR, "volumes.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(vol_results, f, indent=2)
    print(f"Saved volume index to {manifest_path}")
    return vol_results


def main():
    if not os.path.exists(SOURCE_EPUB_DIR):
        print(f"Error: Source directory {SOURCE_EPUB_DIR} not found!")
        return

    with open(BOOKS_META_PATH, "r", encoding="utf-8") as f:
        books_meta = json.load(f)

    with open(CHAPTERS_META_PATH, "r", encoding="utf-8") as f:
        chapters_meta = json.load(f)

    chapter_files = sorted(glob.glob(os.path.join(SOURCE_EPUB_DIR, "chapter_*.xhtml")))
    if not chapter_files:
        print(f"Error: No chapter files found in {SOURCE_EPUB_DIR}!")
        return

    print(f"Discovered {len(chapter_files)} chapter source documents across {len(books_meta)} canonical books.")
    master_info = build_master_epub(books_meta, chapters_meta, chapter_files)
    vol_results = build_volume_epubs(books_meta, chapters_meta, chapter_files)
    print("\n[+] EPUB compilation completed successfully!")


if __name__ == "__main__":
    main()
