# Design Innovation Technology Stage 5 outcome rubrics, and a shared rubric tool: design

Date: 14 December 2026. Status: **approved by Nathan, 14 December 2026.**

Items marked **(proposed)** are my calls, not yet discussed. Everything else was decided in conversation with Nathan on 14 December 2026.

## 1. Intent

In 2027 Nathan teaches Year 10 Design Innovation Technology (DIT) under the **new 2025 syllabus**, starting before its 2028 start date so programs aren't written twice. His partner teacher is in their first year, and neither has resources. Before sequencing or programming, they need a **shared standard**: for each outcome, what a student can do at each level. Teachers judge work with it, students self-assess with it, and it becomes the **measuring stick for reports and the marks database**. Every project is marked against the same 9 outcomes, and data builds up against them over the year.

A second goal comes with it. The Physics rubric tools (`Senior_Science_Site/rubrics/`) become a **shared tool** that any course can use: DIT now, and later Stage 4/5 Science, Chemistry, Biology and Earth and Environmental Science.

## 2. Goals

### DIT rubrics

- **One rubric per outcome**, 9 outcomes: DIT5-WOR-01, USR-01, COM-01, SAF-01, DEP-01, MAT-01, USE-01, EVL-01, IVT-01. (The syllabus lists 16 outcome entries across its three focus areas, but six repeat.)
- **WOR is split into three topic sheets**, because it has 20 home content points: *Designers and design practice*, *Responsibilities, ethics and sustainability*, *Innovation and enterprise*. Reporting stays on WOR as one outcome. In total that's **11 sheets**.
- **Six levels**: Emerging (E), Developing (D), Competent (C), Proficient (B), Mastery (A), and a sixth "beyond" level shown as **Beyond Stage 5**. Not band-aligned.
- **Level language aligned to the Common Grade Scale**, which is the school's shared Stage 5 standard across subjects. The scale's words are elementary, basic, sound, thorough and extensive, and at A the student applies learning "to new situations".
- **SOLO only where it fits.** It's Nathan's preference, not NESA's. It fits the Knowledge row: unistructural, multistructural, relational, then extended abstract. On the Application row the step up is about independence, range and how unfamiliar the situation is. The draft table is in `notes/content-map.md`.
- **Positive "I can…" bullets**, in the same voice as the Physics rubrics, with 3 to 4 bullets per cell.
- **Two rows per sheet, Knowledge and Application** **(proposed)**, because the database stores that split. Some outcomes lean one way (SAF and DEP towards Application, WOR and IVT towards Knowledge), but every sheet has both.
- **A syllabus content point as written sits at Competent** **(proposed)**. This is Nathan's Physics rule.
- **Every content point is covered.** `notes/content-map.md` gives each of the 69 Stage 5 content points a permanent ID and one home outcome (or WOR topic). Some points also feed other outcomes. Every home point must be covered by at least one bullet on its home sheet. A sheet may also cite points it shares with other outcomes.
- **Wording that works across materials and projects** **(proposed)**. One SAF sheet has to fit timber, electronics, packaging and graphics projects, so bullets say "tools and equipment", not "the drop saw". Project-specific examples go in unit materials. This follows Nathan's Physics ruling that rubric examples stay generic.
- **Beyond Stage 5 means what a strong Year 11 Design and Technology or Engineering Studies student does** **(proposed)**. Examples: industry-standard documentation, testing against published standards, justified trade-offs between competing specifications.
- **Outputs**: rubric content in YAML, checked by the tool, giving PDFs straight away. Website blocks come once a DIT site exists. JSON for the marks database comes later, through the rubric-suite roadmap (§7).

### Shared tool

- **It moves to `C:\Code Projects\Marking_Tools\Rubric_Generator\`** (Nathan's choice, 14 Dec), inside the Marking_Tools repo, which is already on GitHub, alongside the other rubric tools. That makes it easier to split those tools back out once the marks database is finalised. The Marking_Tools release script (`make_release.bat`) doesn't package it. Each course keeps its content where the course lives. Physics content stays in `Senior_Science_Site/rubrics/`, and DIT content goes in `DIT_Rubrics/`.
- **Each course has a `course.yaml`** that supplies everything course-specific:
  - level labels: the name, grade and band or stage text shown under each level;
  - the course's verb ladder (each course gets its own `ladder.yaml`, starting from a copy of a shared base);
  - the front-sheet text (Read me, language guide);
  - an **optional** shared skills rubric (Working scientifically for Stage 6 science; none for DIT);
  - an optional site target (docs folder, pages, PDF folder).
- **The six level keys stay fixed** (`emerging` … `extending`) in every course, so the database can line courses up. Only the labels change. In DIT, `extending` is shown as "Beyond Stage 5". In Stage 4/5 Science it will probably show the same way, and in Stage 6 as "Beyond Stage 6".
- **Shared content points.** The syllabus file gains an optional `also` list per section: points from other sections that a sheet may cite but need not cover. Physics doesn't use it.
- **Physics output must not change.** After the move, building the Physics site pages and PDFs gives byte-identical files, and every existing test passes, either in the tool's repo or in the Senior Science Site.

## 3. Not included, and what would count as failure

**Not included:**
- Stage 4 (DIT4-ADJ-01: teachers adapt Stage 5);
- Life Skills outcomes (12 DITLS outcomes; can be added later if a student needs them);
- mapping back to the 2019 Design and Technology syllabus (only if accreditation needs it);
- task-specific marking criteria;
- a DIT website (its location is decided once the first rubrics exist);
- the syllabus extractor for other subjects (it stays Physics-only until Chemistry starts);
- Stage 4/5 Science and other Stage 6 rubrics, which this design only makes possible;
- the database import, which belongs to the rubric-suite roadmap.

**It has failed if:**
- a bullet is negative, vague, or something nobody could point to in a folio or a product;
- a bullet names a specific material, machine or project, so it stops fitting other projects;
- the level steps don't match the Common Grade Scale's progression, or Mastery doesn't involve new situations;
- SOLO is forced onto a bullet where it reads awkwardly;
- a home content point is missing from its sheet;
- WOR's three sheets can't be rolled back up to a single WOR judgement;
- any Physics page or PDF changes as a side effect of the tool move;
- the tool keeps Physics-specific wording (HSC bands, "Working scientifically", 60/40) in a DIT output.

## 4. Approaches considered

| | Approach | Trade-off |
|---|---|---|
| **A (chosen)** | One shared tool in its own folder; each course supplies its content and a `course.yaml`. | Fixes reach every course; fits the rubric-suite roadmap. Costs a one-off move and a check that Physics output is unchanged. |
| B | Copy the tool into a DIT project. | Fastest start and no risk to Physics, but two copies drift and every fix is made twice. |
| C | Write DIT content now and add tooling later. | Nothing blocked, but no wording or coverage checks while writing, and those caught real gaps in Waves and Electricity and magnetism. |

Nathan chose A after checking that it also serves Stage 4/5 Science and the other Stage 6 sciences. It does, apart from the per-subject syllabus extractor (see §3).

## 5. DIT content files **(proposed layout)**

```
DIT_Rubrics/
  DESIGN.md                    this file
  LANGUAGE-GUIDE.md            DIT voice: Common Grade Scale words, SOLO on the Knowledge row, generic wording, Beyond Stage 5
  course.yaml                  labels, ladder, front text, (later) site target
  ladder.yaml                  verbs per level: the base set plus design verbs (sketch, prototype, model, construct, refine, test, critique…)
  notes/content-map.md         the 69 content points sorted under the outcomes (reviewed by Nathan)
  syllabus/dit-5.yaml          the content map as data: 11 sections (WOR ×3 + 8 outcomes), home points, `also` points
  content/dit-5/*.yaml         one file per sheet, same bullet format as Physics (`text`, `covers`)
  out/                         PDFs
```

The `practicals` and `skills` fields aren't used for DIT. The syllabus file is written by hand from the content map, not extracted.

### WOR roll-up and outputs **(my calls, after the builder check)**

- **WOR roll-up is metadata only.** Each WOR sheet is tagged with outcome DIT5-WOR-01 and its topic. The teacher reaches one WOR judgement by best fit across the three sheets, the same way a judgement is made across a sheet's bullets. Any calculated roll-up belongs to the marks database (rubric-suite roadmap), not this tool.
- **DIT is PDFs only, with no Excel workbook.** The Excel builder stays as it is for Physics, and its tests keep passing. The DIT PDF opens with a short front page: how to read the rubric, and the six levels with their Common Grade Scale words, taken from `course.yaml`. The "front-sheet text" in `course.yaml` means that page.
- **Physics "unchanged" is checked on the generated page blocks and PDF HTML**, not the PDF bytes, because Chrome stamps a time into each PDF.

## 6. Order of work

1. **Move the tool** into `Marking_Tools/Rubric_Generator`, add `course.yaml` support, the `also` lists and optional skills, and wire Physics to it. Then prove the Physics output is identical. Senior Science Site has no unpushed commits at present, so nothing is in flight.
2. **Set up the DIT course**: `course.yaml`, `ladder.yaml`, `LANGUAGE-GUIDE.md`, and `syllabus/dit-5.yaml` from the content map.
3. **Pilot three sheets** **(proposed)**: EVL (the biggest, and the backbone of every project), SAF (practical and safety-critical), and WOR *Responsibilities, ethics and sustainability* (knowledge-heavy, with Aboriginal and Torres Strait Islander protocols and ICIP). Nathan reviews the voice, the Common Grade Scale and SOLO steps, and Beyond Stage 5.
4. **The other eight sheets**, then one review pass over all eleven.

## 7. Effect on the rubric-suite roadmap

`UDL-Marks-DB/docs/superpowers/specs/2026-12-13-rubric-suite-roadmap.md` names the Senior Science Site rubric files as the single master. After this change, **each course's content folder is the master for that course**, and `Rubric_Generator` is the one tool that reads them all. The roadmap's outcome → topic → Knowledge/Application structure holds for DIT unchanged: 9 outcomes, WOR with three topics, and the others with one each. The roadmap file should get a one-line note when this lands.

## 8. Calls I made, for you to check

- Knowledge and Application rows on every DIT sheet.
- A content point as written sits at Competent.
- Generic, material-neutral wording.
- Beyond Stage 5 = a strong Year 11 Design and Technology or Engineering Studies student.
- The pilot sheets: EVL, SAF, and WOR Responsibilities.
- The "also feeds" points may be cited on other sheets but only have to be covered on their home sheet.
- DIT gets PDFs first. The website waits until you decide where DIT lives.

## 9. Left to the builder

- how the code is split inside `Rubric_Generator`, and how each course calls it (a command with a course path is fine). Rebuilding a course's rubrics needs the Marking_Tools checkout next to it; the published site pages don't;
- the `course.yaml` field names;
- how the Physics byte-identical check is run;
- PDF styling for DIT;
- the base verb set, and the exact verbs added for DIT;
- the wording of every cell, within the language guide.
