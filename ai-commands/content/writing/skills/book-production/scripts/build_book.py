"""Build a reading edition and paperback from canonical Markdown chapters."""
import argparse
import hashlib
from html import escape
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from fontTools.ttLib import TTFont as VariableFont
from fontTools.varLib.instancer import instantiateVariableFont
from markdown_it import MarkdownIt
from PIL import Image, ImageCms, ImageOps
from pypdf import PdfReader, PdfWriter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

MARKDOWN = MarkdownIt("commonmark", {"html": False})
FOLIO = 8
POINTS = 72


def chapter_body(path):
    source = path.read_text()
    source = re.split(r"(?im)^#{1,6}\s+\**Editorial assessment\b", source, maxsplit=1)[0]
    source = re.sub(r"%%voice:\s*[^%]*%%[ \t]*", "", source)
    source = re.sub(r"(?m)^!?\[\[.*?\]\][ \t]*$|^>.*!\[\[.*?\]\].*$", "", source)
    source = re.sub(r"(?im)^>\s*\[!note\]\s*Narration.*$|^\s*(?:\*|_)*To be continued[.!…]*(?:\*|_)*\s*$", "", source)
    source = re.sub(r"(?im)^\s*#\s+\**Chapter [IVXLCDM\d]+\b[^\n]*\n", "", source, count=1)
    assert "%%voice:" not in source and "![[" not in source, path
    rendered = MARKDOWN.render(source.strip()).replace("<br>\n", "<br/>")
    parsed = ElementTree.fromstring("<root>" + rendered + "</root>")
    for block in parsed:
        if block.tag not in {"p", "hr"} or any(
            node.tag not in {"p", "em", "strong", "br", "hr", "a"} for node in block.iter()
        ):
            raise ValueError(f"Review unsupported book markup in {path}: {block.tag}")
    for link in parsed.iter("a"):
        raise ValueError(f"Resolve web link deliberately before exporting {path}: {link.get('href')}")
    return rendered, parsed


def cover_jpeg(source, destination):
    artwork = Image.open(source).convert("RGB")
    target = (1600, 2560)
    # Preserve every pixel of the artwork and add dark margins if needed.
    resized = ImageOps.contain(artwork, target, Image.Resampling.LANCZOS)
    field = Image.new("RGB", target, "#100f0d")
    field.paste(resized, ((target[0] - resized.width) // 2, (target[1] - resized.height) // 2))
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    field.save(destination, quality=93, subsampling=0, dpi=(300, 300), icc_profile=srgb)
    return artwork


def make_epub(path, meta, sections, jpg, css):
    lang = escape(meta["language"], quote=True)

    def xhtml(title, body, css_class=""):
        return (f'<?xml version="1.0" encoding="utf-8"?>\n'
                f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
                f'lang="{lang}" xml:lang="{lang}"><head><title>{escape(title)}</title>'
                f'<link rel="stylesheet" type="text/css" href="ebook.css"/>'
                f'</head><body class="{css_class}">{body}</body></html>')

    cover = xhtml(meta["title"], '<section epub:type="cover"><img src="cover.jpg" alt="' +
                  escape(meta["title"] + " — " + meta["author"], quote=True) + '"/></section>', "cover")
    files = [("cover", cover)]
    nav = []
    for key, title, html, kind in sections:
        if key == "toc":
            continue
        files.append((key, xhtml(title, f'<section epub:type="{kind}"><h1>{escape(title)}</h1>{html}</section>',
                                 "chapter" if kind == "chapter" else "front")))
        nav.append(f'<li><a href="{key}.xhtml">{escape(title)}</a></li>')
    files.insert(4, ("nav", xhtml("Contents", '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>' +
                                  "".join(nav) + '</ol></nav>')))
    manifest = "".join(f'<item id="{key}" href="{key}.xhtml" media-type="application/xhtml+xml"'
                       + (' properties="nav"' if key == "nav" else '') + '/>' for key, _ in files)
    spine = "".join(f'<itemref idref="{key}"/>' for key, _ in files)
    package = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="pub-id">{escape(meta['isbn'] or meta['identifier'])}</dc:identifier>
<dc:title>{escape(meta['title'])}</dc:title>
<dc:creator>{escape(meta['author'])}</dc:creator>
<dc:publisher>{escape(meta['imprint'])}</dc:publisher>
<dc:language>{lang}</dc:language>
<dc:subject>{escape(meta['genre'])}</dc:subject>
<dc:description>{escape(' '.join(meta['description']))}</dc:description>
<meta property="dcterms:modified">{meta['modified']}</meta>
</metadata><manifest>{manifest}
<item id="css" href="ebook.css" media-type="text/css"/>
<item id="cover-image" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>
</manifest><spine>{spine}</spine></package>"""
    with ZipFile(path, "w", compression=ZIP_DEFLATED) as epub:
        epub.writestr("mimetype", "application/epub+zip", compress_type=ZIP_STORED)
        epub.writestr("META-INF/container.xml",
                     '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                     '<rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/>'
                     '</rootfiles></container>')
        epub.writestr("EPUB/package.opf", package)
        epub.write(jpg, "EPUB/cover.jpg")
        epub.write(css, "EPUB/ebook.css")
        for key, document in files:
            epub.writestr(f"EPUB/{key}.xhtml", document)


def embed_fonts(source, config):
    for role, name, weight in (("regular", "Book", 400), ("italic", "BookItalic", 400),
                               ("regular", "BookBold", 700), ("italic", "BookBoldItalic", 700)):
        font = VariableFont(source / config[role])
        if "fvar" in font:
            font = instantiateVariableFont(font, {"wght": weight}, inplace=True)
        buffer = io.BytesIO()
        font.save(buffer)
        buffer.seek(0)
        pdfmetrics.registerFont(TTFont(name, buffer))
    pdfmetrics.registerFontFamily("Book", normal="Book", italic="BookItalic",
                                  bold="BookBold", boldItalic="BookBoldItalic")


def make_interior(path, meta, sections, toc_pages=None):
    settings = meta["print"]
    width, height = [value * POINTS for value in settings["trim"]]
    top, bottom = settings["top"] * POINTS, settings["bottom"] * POINTS
    inside, outside = settings["inside"] * POINTS, settings["outside"] * POINTS
    avail = width - inside - outside
    body_style = ParagraphStyle("body", fontName="Book", fontSize=settings["font_size"],
                                leading=settings["leading"], firstLineIndent=settings["indent"] * POINTS,
                                allowWidows=0, allowOrphans=0)
    opening_style = ParagraphStyle("opening", parent=body_style, firstLineIndent=0)
    centered = ParagraphStyle("centered", parent=opening_style, alignment=1, spaceAfter=8)
    canvas = Canvas(str(path), pagesize=(width, height), pageCompression=1, initialFontName="Book")
    canvas.setTitle(meta["title"])
    canvas.setAuthor(meta["author"])
    page = 0
    starts = {}
    folios = False
    y = height - top

    def new_page():
        nonlocal page, y
        if page:
            canvas.showPage()
        page += 1
        y = height - top
        if folios:
            canvas.setFont("Book", FOLIO)
            canvas.drawCentredString(width / 2, bottom * .51, str(page))

    def paragraph(text, style):
        nonlocal y
        part = Paragraph(text, style)
        while True:
            _, used = part.wrap(avail, y - bottom)
            if used <= y - bottom + .01:
                part.drawOn(canvas, inside if page % 2 else outside, y - used)
                y -= used + style.spaceAfter
                return
            split = part.split(avail, y - bottom)
            if len(split) >= 2:
                _, used = split[0].wrap(avail, y - bottom)
                split[0].drawOn(canvas, inside if page % 2 else outside, y - used)
                part = split[1]
            new_page()

    for key, title, html, kind in sections:
        if key.startswith("chapter-"):
            folios = True
        new_page()
        starts[key] = page
        canvas.bookmarkPage(key)
        canvas.addOutlineEntry(title, key, level=0)
        if key in {"title", "copyright", "dedication"}:
            y = height * (0.62 if key != "copyright" else 0.40)
        elif kind == "chapter":
            y -= 29
        size = 27 if key == "title" else 19
        size = min(size, avail / pdfmetrics.stringWidth(title, "Book", 1))
        canvas.setFont("Book", size)
        canvas.drawCentredString(width / 2, y - 23, title)
        y -= 57 if kind == "chapter" else 49
        if key == "toc":
            for chapter_key, chapter_title, _, _ in sections:
                if chapter_key.startswith("chapter-"):
                    loc = str(toc_pages[chapter_key]) if toc_pages else " "
                    canvas.setFont("Book", 12)
                    canvas.drawString(inside if page % 2 else outside, y, chapter_title)
                    canvas.drawRightString(width - (outside if page % 2 else inside), y, loc)
                    canvas.linkRect("", chapter_key,
                                    (inside if page % 2 else outside, y - 3,
                                     width - (outside if page % 2 else inside), y + 12),
                                    relative=0, thickness=0)
                    y -= 22
            continue
        first = True
        elements = list(ElementTree.fromstring("<root>" + html + "</root>"))
        for index, element in enumerate(elements):
            if element.tag == "hr":
                y -= 21
                if y < bottom:
                    new_page()
                first = True
                continue
            content = ElementTree.tostring(element, encoding="unicode")
            content = re.sub(r"^<p>|</p>$", "", content.strip())
            content = content.replace("<em>", "<i>").replace("</em>", "</i>")
            content = content.replace("<strong>", "<b>").replace("</strong>", "</b>")
            style = centered if kind != "chapter" else (opening_style if first else body_style)
            if kind == "chapter" and index == len(elements) - 4:
                tail = elements[index:]
                if all(node.tag == "p" for node in tail):
                    height_needed = sum(
                        Paragraph(ElementTree.tostring(node, encoding="unicode"), style)
                        .wrap(avail, height - top - bottom)[1] for node in tail
                    )
                    if y - bottom < height_needed <= 8 * settings["leading"]:
                        new_page()
            paragraph(content, style)
            first = False
    if page % 2:
        folios = False
        new_page()  # KDP rounds an odd interior to an even number of pages.
    canvas.save()
    return starts, page


def make_wrap(path, meta, art, pages):
    p = meta["print"]
    trim_w, trim_h = p["trim"]
    bleed = p["bleed"]
    spine = pages * p["spine_per_page"]
    width, height = 2 * trim_w + spine + 2 * bleed, trim_h + 2 * bleed
    front = (bleed + trim_w + spine) * POINTS
    c = Canvas(str(path), pagesize=(width * POINTS, height * POINTS), initialFontName="Book")
    c.setTitle(meta["title"] + " — Paperback cover")
    c.setAuthor(meta["author"])
    c.setFillColor("#100f0d")
    c.rect(0, 0, width * POINTS, height * POINTS, fill=1, stroke=0)
    safe_w = trim_w - .52
    safe_h = trim_h - .52
    art_w = min(safe_w, safe_h * art.width / art.height)
    art_h = art_w * art.height / art.width
    pixels = (round(art_w * 300), round(art_h * 300))
    art = art.resize(pixels, Image.Resampling.LANCZOS)
    c.drawImage(ImageReader(art), front + (trim_w - art_w) * POINTS / 2,
                (bleed + (trim_h - art_h) / 2) * POINTS, art_w * POINTS, art_h * POINTS)
    c.setFillColor("#f0e6d4")
    c.setFont("Book", 24)
    c.drawString((bleed + .48) * POINTS, (height - bleed - 1.15) * POINTS, meta["title"])
    y = (height - bleed - 1.64) * POINTS
    style = ParagraphStyle("back", fontName="Book", fontSize=12, leading=15.6, textColor="#f0e6d4")
    for text in meta["description"]:
        para = Paragraph(escape(text), style)
        _, used = para.wrap((trim_w - .96) * POINTS, 400)
        para.drawOn(c, (bleed + .48) * POINTS, y - used)
        y -= used + 11
    assert y > (bleed + 1.55) * POINTS, "Back-cover copy enters the barcode area."
    c.setFont("Book", 11)
    c.drawString((bleed + .48) * POINTS, (bleed + .8) * POINTS, meta["imprint"])
    c.showPage()
    c.save()
    return spine, width, height


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series", type=Path)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    source = args.package / "source"
    dist = args.package / "dist"
    reports = args.package / "reports"
    for directory in (dist, reports):
        directory.mkdir(parents=True, exist_ok=True)
    meta = json.loads((source / "metadata.json").read_text())
    slug = re.sub(r"[^a-z0-9]+", "-", meta["title"].lower()).strip("-")
    p = lambda s: f"<p>{escape(s)}</p>"
    copyright_html = "".join(p(x) for x in (
        f"Copyright © {meta['year']} {meta['copyright_holder']}.",
        "All rights reserved.", f"Published by {meta['imprint']}.", meta["edition"]))
    if meta["isbn"]:
        copyright_html += p("ISBN " + meta["isbn"])
    sections = [
        ("title", meta["title"], p(meta["author"]) + p(meta["imprint"]), "titlepage"),
        ("copyright", "Copyright", copyright_html, "copyright-page"),
        ("dedication", "Dedication", "".join(p(s) for s in meta["dedication"]), "dedication"),
        ("toc", "Contents", "", "toc"),
    ]
    checks = []
    all_words = []
    for index, (title, file) in enumerate(meta["chapters"], 1):
        canonical = args.series / file
        rendered, blocks = chapter_body(canonical)
        text = " ".join("".join(node.itertext()) for node in blocks)
        words = re.findall(r"\b[\w]+(?:[’'-][\w]+)*\b", text)
        all_words.extend(words)
        checks.append({"chapter": title, "paragraphs": sum(b.tag == "p" for b in blocks),
                       "words": len(words), "source_sha256": hashlib.sha256(canonical.read_bytes()).hexdigest()})
        sections.append((f"chapter-{index}", title, rendered, "chapter"))
    sections.extend([
        ("production", "Production note", p(meta["production_note"]), "afterword"),
        ("about", "About the author and publisher", p(meta["about"]), "about-the-author"),
    ])
    jpg = dist / f"{slug}-ebook-cover.jpg"
    art = cover_jpeg(source / "cover-master.png", jpg)
    make_epub(dist / f"{slug}.epub", meta, sections, jpg, source / "ebook.css")
    embed_fonts(source, meta["fonts"])
    interior = dist / f"{slug}-interior.pdf"
    first_pass, _ = make_interior(interior, meta, sections)
    pages_by_section, pages = make_interior(interior, meta, sections, first_pass)
    assert pages_by_section == first_pass
    assert pages >= 24
    wrap = dist / f"{slug}-paperback-cover.pdf"
    spine, cover_w, cover_h = make_wrap(wrap, meta, art, pages)
    width, height = [v * POINTS for v in meta["print"]["trim"]]
    digital_cover = io.BytesIO()
    c = Canvas(digital_cover, pagesize=(width, height), initialFontName="Book")
    c.drawImage(str(jpg), 0, 0, width, height)
    c.showPage()
    c.save()
    pdf = PdfWriter()
    pdf.append(PdfReader(digital_cover))
    pdf.append(str(interior))
    pdf.add_metadata({"/Title": meta["title"], "/Author": meta["author"]})
    pdf.write(dist / f"{slug}-digital.pdf")
    (dist / "book-description.txt").write_text("\n\n".join(meta["description"]) + "\n")
    public_meta = {k: meta[k] for k in ("title", "author", "imprint", "language", "year", "edition",
                                        "copyright_holder", "isbn", "genre", "ai_use")}
    public_meta.update({"words": len(all_words), "interior_pages": pages, "trim_inches": meta["print"]["trim"],
                        "paper": meta["print"]["paper"], "spine_inches": spine,
                        "cover_inches": [cover_w, cover_h]})
    (dist / "publishing-metadata.json").write_text(json.dumps(public_meta, indent=2, ensure_ascii=False) + "\n")
    (reports / "build-inventory.json").write_text(json.dumps(checks, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(all_words)} story words • {pages} paperback pages • {cover_w:.3f} × {cover_h:.3f} in wrap")


if __name__ == "__main__":
    main()
