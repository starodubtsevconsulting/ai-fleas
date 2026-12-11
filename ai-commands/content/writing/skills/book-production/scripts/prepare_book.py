"""Build and verify a text-first book package."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image, ImageDraw
from pypdf import PdfReader

from build_book import chapter_body


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalized(text):
    return re.sub(r"\s+", " ", text).strip()


def check_size(page, inches, message):
    expected = [dimension * 72 for dimension in inches]
    actual = [float(page.mediabox.width), float(page.mediabox.height)]
    require(all(abs(a - b) < .02 for a, b in zip(actual, expected)), message)


def check_fonts(pdf):
    for page in pdf.pages:
        fonts = page["/Resources"].get("/Font", {})
        for reference in fonts.values():
            font = reference.get_object()
            descriptor = font.get("/FontDescriptor")
            require(descriptor and any(name in descriptor.get_object()
                                       for name in ("/FontFile", "/FontFile2", "/FontFile3")),
                    f"Unembedded print font: {font.get('/BaseFont')}")


def verify(series, package):
    meta = json.loads((package / "source/metadata.json").read_text())
    dist = package / "dist"
    reports = package / "reports"
    slug = re.sub(r"[^a-z0-9]+", "-", meta["title"].lower()).strip("-")
    public = json.loads((dist / "publishing-metadata.json").read_text())
    inventory = json.loads((reports / "build-inventory.json").read_text())
    interior_path = dist / f"{slug}-interior.pdf"
    wrap_path = dist / f"{slug}-paperback-cover.pdf"
    interior = PdfReader(interior_path)
    digital = PdfReader(dist / f"{slug}-digital.pdf")
    wrap = PdfReader(wrap_path)
    pages = len(interior.pages)
    trim_width, trim_height = meta["print"]["trim"]
    bleed = meta["print"]["bleed"]
    spine = pages * meta["print"]["spine_per_page"]
    cover = (2 * trim_width + spine + 2 * bleed, trim_height + 2 * bleed)
    require(pages == public["interior_pages"] and len(digital.pages) == pages + 1,
            "Unexpected interior or digital page count")
    require(len(wrap.pages) == 1, "Expected one paperback cover spread")
    check_size(wrap.pages[0], cover, "Wrap size differs from final page count and paper settings")
    for index, page in enumerate(interior.pages, 1):
        check_size(page, meta["print"]["trim"], f"Wrong paperback trim on page {index}")
        require(not page.images, f"Unexpected illustration on paperback page {index}")
        require(page.extract_text() == digital.pages[index].extract_text(),
                f"Digital PDF differs from paperback page {index}")
    check_fonts(interior)
    check_fonts(wrap)
    with Image.open(dist / f"{slug}-ebook-cover.jpg") as image:
        require(image.size == (1600, 2560) and image.mode == "RGB", "Unexpected ebook cover dimensions or color")
    order = [item.title for item in interior.outline]
    expected = [chapter[0] for chapter in meta["chapters"]]
    require(order[4:-2] == expected, "Paperback outline does not match approved chapter order")
    starts = [interior.get_destination_page_number(item) for item in interior.outline[4:]]
    require(all(start < end for start, end in zip(starts, starts[1:])), "Paperback outline is out of order")
    require(len(inventory) == len(expected), "Incomplete build inventory")
    report = []
    epub_path = dist / f"{slug}.epub"
    ns = {"x": "http://www.w3.org/1999/xhtml"}
    with ZipFile(epub_path) as epub:
        nav = ElementTree.fromstring(epub.read("EPUB/nav.xhtml"))
        chapter_links = [(link.get("href"), link.text) for link in nav.findall(".//x:a", ns)
                         if link.get("href", "").startswith("chapter-")]
        require(chapter_links == [(f"chapter-{i}.xhtml", title) for i, title in enumerate(expected, 1)],
                "EPUB navigation does not match approved chapter order")
        for index, (title, file) in enumerate(meta["chapters"]):
            canonical = series / file
            recorded_hash = inventory[index]["source_sha256"]
            require(recorded_hash == hashlib.sha256(canonical.read_bytes()).hexdigest(),
                    f"{file} changed since the last build. Rebuild the package.")
            _, blocks = chapter_body(canonical)
            xhtml = ElementTree.fromstring(epub.read(f"EPUB/chapter-{index + 1}.xhtml"))
            section = xhtml.find(".//x:section", ns)
            require(section[0].text == title, f"Unexpected EPUB chapter heading for {title}")
            markup = [(node.tag.split("}")[-1], node.text, normalized(node.tail or ""))
                      for block in list(section)[1:] for node in block.iter()]
            source_markup = [(node.tag, node.text, normalized(node.tail or ""))
                             for block in blocks for node in block.iter()]
            require(markup == source_markup, f"EPUB text or emphasis differs for {title}")
            story = []
            for page_index in range(starts[index], starts[index + 1]):
                lines = interior.pages[page_index].extract_text().splitlines()
                require(lines and lines.pop(0).strip() == str(page_index + 1),
                        f"Missing or incorrect folio on page {page_index + 1}")
                if page_index == starts[index]:
                    require(lines and lines.pop(0).strip() == title, f"Paperback heading differs for {title}")
                story.extend(lines)
            prose = " ".join("".join(block.itertext()) for block in blocks)
            require(normalized(" ".join(story)) == normalized(prose),
                    f"Paperback text differs for {title}, starting on page {starts[index] + 1}")
            report.append(f"- {title} matches the source in the EPUB and both PDFs.")
    report.extend([
        f"- {public['words']:,} words, {pages} text-only paperback pages, and {pages + 1} digital PDF pages.",
        f"- Paperback wrap measures {cover[0]:.3f} × {cover[1]:.3f} inches with a {spine:.3f}-inch spine.",
        "- Paperback fonts are embedded. The ebook cover is 1600 × 2560 RGB.",
    ])
    return epub_path, interior_path, wrap_path, pages, report


def render_proofs(interior, wrap, pages, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for first in range(1, pages + 1, 12):
        last = min(first + 11, pages)
        sheet = Image.new("RGB", (6 * 234, 2 * 360), "#dddddd")
        labels = ImageDraw.Draw(sheet)
        for page_number in range(first, last + 1):
            raster = subprocess.check_output([
                "pdftoppm", "-f", str(page_number), "-l", str(page_number), "-singlefile",
                "-scale-to", "325", "-png", str(interior),
            ])
            with Image.open(io.BytesIO(raster)) as tile:
                row, col = divmod(page_number - first, 6)
                x = col * 234 + (234 - tile.width) // 2
                y = row * 360 + 6
                sheet.paste(tile, (x, y))
                labels.text((col * 234 + 8, row * 360 + 337), str(page_number), fill="black")
        sheet.save(folder / f"pages-{first:03}-{last:03}.jpg")
    subprocess.run(["pdftoppm", "-singlefile", "-scale-to", "1200", "-png",
                    str(wrap), str(folder / "wrap")], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", type=Path)
    parser.add_argument("package", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--proofs", type=Path, help="Write contact sheets and a cover preview using Poppler")
    parser.add_argument("--epubcheck-jar", type=Path, help="Run EPUBCheck using this local JAR")
    parser.add_argument("--java", default="java", help="Java executable for EPUBCheck")
    args = parser.parse_args()
    report_path = args.package / "reports/automated-checks.md"
    report_path.unlink(missing_ok=True)
    if not args.verify_only:
        subprocess.run([sys.executable, str(Path(__file__).with_name("build_book.py")),
                        str(args.series), str(args.package)], check=True)
    epub, interior, wrap, pages, report = verify(args.series, args.package)
    log = args.package / "reports/epubcheck.log"
    if args.epubcheck_jar:
        result = subprocess.run([args.java, "-jar", str(args.epubcheck_jar), str(epub)],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        log.write_text(result.stdout)
        require(result.returncode == 0, f"EPUBCheck failed. See {log}")
        report.append("- EPUBCheck returned success. [Full output](epubcheck.log)")
    else:
        report.append("- EPUBCheck was skipped. Run it before retailer submission.")
    if args.proofs:
        render_proofs(interior, wrap, pages, args.proofs)
        report.append(f"- Rendered proof sheets to `{args.proofs}` for visual review.")
    report.append("- Visual review and retailer acceptance require separate verification.")
    report_path.write_text("# Automated book checks\n\n" + "\n".join(report) + "\n")
    print(report_path)


if __name__ == "__main__":
    main()
