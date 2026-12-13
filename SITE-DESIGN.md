# Showing the rubrics on the website (design)

Approved by Nathan 2026-12-13 ("let's try it like that - if it doesn't work, we can update it later").

## Intent

Students should be able to see the outcome rubrics on the site itself, without opening Excel. Visibility for students matters more than the Excel file; the Excel files stay as the teacher's copy, and the same YAML will later feed JSON for the rubric creator and database tools (not now).

## What gets built

- **Unit home page** (for example `year11-physics/fundamentals-of-mechanics/index.md`): a `## Rubrics` section after the sub-topics table. One expandable section per sub-topic rubric. Inside each, one tab per level (Emerging to Extending), each tab showing the Knowledge and Application bullets. Bullets only: no Read me, Language guide or Outcomes sheets.
- **Skills (Working scientifically):** the same kind of `## Rubrics` section on each subject's Working scientifically overview page (Physics and Chemistry exist now), one expandable per skill. The skills rubric is generic, so every subject shows identical text generated from one file.
- **Resources page:** a `## Outcome rubrics` section with three expandable groups, Skills, Year 11 and Year 12. Each group links to the rubric sections on the unit and skills pages and to the PDF. It does not repeat the rubric text (Nathan's choice: one copy to maintain, nothing overwhelming).
- **PDFs:** one for Skills and one per unit, landscape A4, one rubric per page, printed by headless Chrome as the student workbooks are. Linked from the unit home page, the Skills section, the resources page, and one line in each sub-topic page's Syllabus mapping box. No PDF links elsewhere on the sub-topic pages.
- Units with no rubric yet show nothing; the resources groups say "coming" where empty.

## Anti-goals

- No change to the Excel build or the rubric wording.
- No second copy of the rubric text in hand-edited files: every block is generated between markers and rewritten on each build.
- No PDF link clutter on sub-topic pages beyond the one line in the Syllabus mapping box.

## Approaches considered

1. **Generate Markdown and HTML from the YAML (chosen).** Same source as the Excel, no drift, follows the existing workbook-link pattern (managed block plus headless Chrome PDF).
2. Convert the Excel files to the web. Rejected: Excel is only an output, and its six-column layout does not suit a phone.
3. Build a client-side viewer (JSON plus JavaScript). Rejected for now: heavier, and the JSON will exist later anyway.

## Decisions I made (Nathan can change them)

- Layout: tabs per level inside an expandable per rubric, so a phone shows one level at a time.
- Unit-to-page mapping lives in `rubrics/course.yaml` (under `site:`; it was `rubrics/site.yaml` until 2026-12-14), so adding a unit means adding a few lines there.
- A drift test fails if a managed block no longer matches the YAML, so a changed bullet cannot be left unpublished.
- Escaped characters in bullets (`_`, `*`, `|`) so symbols such as F_⊥ never turn into emphasis.
