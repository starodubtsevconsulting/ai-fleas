---
name: book-production
description: Prepare a local, text-first book edition from an approved Markdown manuscript for paperback, reflowable EPUB, or direct-sale PDF. Use for book editions, retailer submission packages, and Amazon KDP draft or release work.
---

# Book production

1. Read the series and chapter specs. Resolve chapter order and the current canonical manuscript files. Keep imprint, edition, trim, cover choice, front and back matter, and disclosure details with the book's release record. Keep one approved front-cover master for the book edition.
2. Export story text from the canonical chapters. Preserve wording, order, paragraph breaks, intentional emphasis and scene breaks. Strip narration cues, Obsidian embeds, editorial notes, web navigation, and chapter artwork unless the book spec calls for illustrations. Verify paragraphs before and after export. Retain an existing ending exactly once.
3. Prepare separate reflowable EPUB, paperback interior and wrap, and a cover-inclusive reading PDF as requested. Use semantic XHTML and a linked table of contents for EPUB. Allow reader-controlled typography and themes. For print, use mirrored margins, readable typography, embedded fonts, single pages, deliberate chapter openings and visible folios. Size the wrap from the final interior page count and the selected paper stock. Preserve the front artwork proportions and reserve the barcode region on the back.
4. Check the current rules for each intended retailer. For KDP, use its [paperback submission guidelines](https://kdp.amazon.com/en_US/help/topic/G201857950), [cover template calculator](https://kdp.amazon.com/cover-templates), [ebook cover guidance](https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX), and [AI disclosure definitions](https://kdp.amazon.com/en_US/help/topic/G200672390). Recheck the wrap after pagination changes. Record source resolution separately from exported pixel dimensions or interpolated DPI. Use retailer identifiers only after they have been assigned.
5. Reconcile every chapter and review the rendered work. Run EPUBCheck and preview on a target reader and an independent reader when available. Inspect all print pages, folios, chapter starts, cover safe zones, and the back-cover barcode reservation. Report word count, final page count, verification evidence, and any unresolved marketplace requirements. Prepare the package locally and wait for author authorization before uploading or publishing.

## Run the package

Use [the input and troubleshooting reference](references/production.md) to prepare or reuse the edition configuration. Run one command from the series root. Set the paths to the installed skill and EPUBCheck JAR.

~~~sh
uv run --python 3.12 --no-project --with reportlab --with pillow --with pypdf --with fonttools --with markdown-it-py \
  python /path/to/book-production/scripts/prepare_book.py . releases/book \
  --proofs releases/book/.build/proofs --epubcheck-jar /path/to/epubcheck.jar
~~~

The command builds the files, compares the approved chapter text against both PDFs and the EPUB, checks geometry and embedded fonts, creates print proofs, and writes `reports/automated-checks.md`. Use `--verify-only` for existing outputs. Omit optional tools only when unavailable and record the outstanding checks. Inspect the proof sheets and cover after the scripted checks. Use the self-publishing checklist in the reference for destination-specific review. For Amazon drafts, submissions and updates, follow the [KDP runbook](references/amazon-kdp.md) and store edition-specific answers using the [release record template](references/kdp-release.template.md). For Kobo account setup, draft preparation or updates, use the [Kobo Writing Life runbook](references/kobo-writing-life.md). For serialized editions, follow the [Substack chapter and collection guide](references/substack.md).

If authorized delegation is available, hand off independent proof review using the edition spec, proof sheets, and automated report. Ask for findings by filename and page. Keep manuscript edits, renderer fixes, and final acceptance with the agent owning the package.
