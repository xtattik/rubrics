# Rubrics on the website Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (native). Steps use checkbox syntax.

**Goal:** Generate student-facing rubric sections and PDFs from the rubric YAML and publish them on the unit home pages, the Working scientifically overview pages and the resources page.

**Architecture:** `builder/site.py` renders Markdown (expandables containing level tabs) and print HTML from loaded `Sheet` objects. `builder/pages.py` rewrites managed blocks inside existing docs pages. `build_site.py` reads `rubrics/site.yaml`, writes the blocks and prints PDFs with headless Chrome into `docs/downloads/rubrics/`.

**Tech Stack:** Python, PyYAML, existing `builder.model`, MkDocs Material (`pymdownx.details`, `pymdownx.tabbed`), headless Chrome or Edge.

**Spec:** `rubrics/SITE-DESIGN.md` (plus `rubrics/LANGUAGE-GUIDE.md` for wording rules).

## Global Constraints

- Bullets only on the site: no Read me, Language guide, Outcomes; no `covers` tags shown.
- Every managed block lives between `<!-- rubrics: managed by rubrics/build_site.py -->` and `<!-- /rubrics -->` and is rewritten on each build; text outside the markers is never touched.
- Escape `_`, `*`, `|` and backslash in bullet text; never alter wording.
- PDFs: A4 landscape, one rubric per page, text never clipped, written to `docs/downloads/rubrics/<slug>.pdf`.
- Do not push; leave commits local.

## Review Focus

1. A bullet containing `_`, `*`, `|` or a backslash (for example `F_⊥ = mg cos θ`) renders literally, never as emphasis or a table break.
2. Running the build twice changes nothing (idempotent); the second run leaves every file byte-identical.
3. A unit page with no marker block gets one appended once; an existing hand-written page body is untouched.
4. A mistyped path or sheet in `site.yaml` gives a named error, never a traceback.
5. Each managed block matches the YAML (a drift test fails if bullets change and the site was not rebuilt).

---

### Task 1: Renderers

**Files:** Create `rubrics/builder/site.py`; Test `rubrics/tests/test_site.py`.

**Interfaces:**
- Produces `escape(text) -> str`.
- Produces `render_sheets_markdown(sheets, ladder, pdf_href=None, intro=None) -> str`: for each sheet an expandable `??? abstract "<title>"` (indent 4) containing `=== "<Name> · Band N"` tabs (indent 8); each tab has `**Knowledge and understanding**` and `**Application**` bullet lists. An optional first line links the PDF.
- Produces `render_print_html(title, sheets, ladder, intro) -> str`: full HTML document, `@page { size: A4 landscape }`, one `<section>` per sheet with a six-column table (levels as column headings coloured from `style.LEVEL_FILLS`, rows Knowledge and Application), `page-break-after: always`.

- [ ] Write tests: escape cases (`F_⊥`, `a*b`, `x|y`, backslash); markdown has one `??? abstract` per sheet, six tabs each, bullets under both rows in order, every bullet text present once (escaped); PDF link line present only when `pdf_href` given; HTML has one section per sheet, six `<th>` level headings, every bullet present, and A4 landscape CSS.
- [ ] Run them red; implement; run green.

### Task 2: Page editing

**Files:** Create `rubrics/builder/pages.py`; Test `rubrics/tests/test_pages.py`.

**Interfaces:**
- `set_block(text, block, before=None) -> str`: replaces the managed block if present, else inserts before the `before` regex match, else appends at the end (one blank line separation); never touches other text.
- `unit_block(markdown) -> str`: wraps with markers and a `## Rubrics` heading (anchor `rubrics`) plus a one-sentence intro.
- `resources_block(groups) -> str`: `## Outcome rubrics` with three `??? note` groups Skills, Year 11, Year 12; each lists links (`label`, `href`, `pdf`) as bullets; empty group says "Coming as each unit is written."
- `mapping_line(text, href, pdf) -> str`: inserts or replaces a one-line managed `Rubrics: ...` line inside the `??? note "Syllabus mapping"` box (4-space indent, marker comments), after the box's last indented line; unchanged if the page has no mapping box.

- [ ] Tests: idempotent (apply twice = once); surrounding text identical; insert-before and append cases; resources groups and empty state; mapping line inserted once, replaced on second call, absent box leaves text identical.
- [ ] Red, implement, green.

### Task 3: Build script and real build

**Files:** Create `rubrics/site.yaml`, `rubrics/build_site.py`; Modify docs pages (generated blocks); Create `docs/downloads/rubrics/*.pdf`; Test `rubrics/tests/test_site_build.py`.

**Interfaces:**
- `site.yaml`: `skills: {source, syllabus, pages: [...], pdf, title}` and `units: [{name, subject, year, syllabus, page, topics: [...], pdf}]`.
- `build_site.main(argv, root=ROOT, docs=DOCS, pdf=True) -> int`; prints each file written; errors as one named message, exit 1.

- [ ] Tests (tmp project with fixture YAML and docs tree, `pdf=False`): blocks written to the unit page, skills pages and resources page; sub-topic pages with a mapping box get the line; second run is byte-identical; bad topic path and unknown key give exit 1 with the name in stderr and no traceback.
- [ ] Drift test on the real repo: building to a temp copy of docs reproduces the committed managed blocks.
- [ ] Implement; run for real; print PDFs with headless Chrome; open the PDFs' page images to check nothing is clipped.
- [ ] `mkdocs build` clean of new warnings; check the unit page, WS page and resources page in the preview at desktop and phone width.
- [ ] Commit locally.

### Task 4: Notes

- [ ] Add a short "Publishing to the site" section to `rubrics/DESIGN.md` (how to rebuild, how to add a unit); update the project memory; commit locally.
