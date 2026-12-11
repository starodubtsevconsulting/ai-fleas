# Book production reference

## Inputs

Read the series spec and relevant chapter specs. Resolve chapter order from the approved manuscript. Reuse the current book release directory when it exists. Keep book inputs under `source/`, generated files under `dist/`, evidence under `reports/`, and review renders under `.build/`. Edition decisions and source paths belong in the book release spec. Start from the [metadata example](metadata.example.json) for a new edition.

| Input | Contents |
| --- | --- |
| `source/metadata.json` | Edition metadata, ordered chapter title/path pairs relative to the series, print geometry in inches, and font size and leading in points |
| `source/cover-master.png` | Approved book front, preferably native resolution sufficient at its placed print size |
| `source/ebook.css` | Reflowable typography with reader-controlled font and color. Keep chapter headings and breaks legible in narrow viewports |
| `source/fonts/` | Regular and italic print fonts plus license. Set paths relative to the source directory in the metadata |

The current builder targets short text-first books with a simple front and back matter template. For illustrated interiors, custom front matter, a different barcode position, hardcover, or a long contents list, review the renderer before reusing that layout. The ebook master and paperback wrap are separate assets.

## Run and review

1. Install Python dependencies through the command in the skill. Use [official EPUBCheck releases](https://github.com/w3c/epubcheck/releases), unpack the distribution with its `lib/` directory, and pass its JAR path. If the default Java launcher is unavailable, pass a suitable installed JVM via `--java`. Poppler's `pdftoppm` drives `--proofs`.
2. Run the package command. A nonzero exit means rebuild or fix the reported issue before relying on the output. For stale sources or unexpected markup, inspect only the named chapter. Keep the canonical manuscript and its narration annotations in Obsidian. When a tag is meaningful in the manuscript, handle it explicitly in the exporter. For a print-only text mismatch, compare text around the reported chapter start, focusing on line breaks, folios and pagination.
3. Review all proof sheets in order. Enlarge chapter openings, short chapter tails, and suspect page breaks. Look for clipping, uneven handoffs across pages, excessive whitespace and misplaced folios. Review the wrap at full size, including front lettering, back copy, spine folds and barcode space. If page composition changes, rerun the package command to regenerate both the interior and its wrap.
4. Record visual review separately from the automated report. Preview the EPUB in a target reader. If any check is unavailable, say exactly which one remains open.

## Self-publishing handoff

- Paperback submission uses the interior PDF plus the full wrap. Compare the exported wrap against the retailer's template for the exact page count, trim, stock, ink and reading direction. A published formula can confirm arithmetic while the template or preview is unavailable. Record that the template comparison remains open.
- Ebook submission uses the EPUB and separate front-cover JPEG when required. Confirm cover rendering, chapter links and reader controls in the target previewer. The cover's pixel dimensions after export do not establish its native print resolution. Record source pixels and effective native PPI at print placement if the art was resampled.
- Direct-sale PDF uses the reading PDF with the cover and linked contents. Open and test it as a reader would.
- Confirm title and author against the artwork, and verify imprint, edition, language, price and market metadata against the publisher's choices. Supply an ISBN only when assigned. Use the retailer's current AI disclosure definitions and the author's account of how text and art were made.
- Use the destination's current official requirements. For KDP, start with [paperback setup](https://kdp.amazon.com/en_US/help/topic/G201857950), [cover template](https://kdp.amazon.com/cover-templates), [Kindle cover](https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX), and [content guidelines](https://kdp.amazon.com/en_US/help/topic/G200672390). Check the submission preview and, for print, review a physical proof where available. Keep retailer actions within the user's authorization.

When using the example, generate a fresh stable ebook identifier, set the UTC modification timestamp, and replace the example metadata. Confirm trim, paper and spine factor together for the destination. The builder currently expects at least 24 print pages and lays out a single contents page.
