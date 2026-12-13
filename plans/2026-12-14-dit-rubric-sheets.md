# DIT Rubric Sheets Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Write the DIT language guide and all 11 rubric sheets (9 outcomes, WOR as three sheets), checked by the generator and printed as one PDF. A pilot of three sheets is reviewed by Nathan before the other eight are written.

**Architecture:** Content only. Sheets are YAML files in `DIT_Rubrics/content/dit-5/<section id>.yaml`, in the same bullet format as Physics (`text`, `covers`). The generator (`Marking_Tools/Rubric_Generator`) does all the checking and printing. A DIT content test file adds checks the generator doesn't do: no warnings, generic wording, no Physics wording, and syllabus terms present.

**Tech Stack:** YAML; pytest through the generator venv `C:/Code Projects/Marking_Tools/Rubric_Generator/venv/Scripts/python.exe`; PDF via `rubrics.py pdf .` (needs Chrome or Edge).

**Spec:** `C:\Code Projects\DIT_Rubrics\DESIGN.md` (approved 2026-12-14). Content points: `syllabus/dit-5.yaml` (made from `notes/content-map.md`). Level language draft: the table at the end of `notes/content-map.md`. Voice model: `C:\Code Projects\Senior_Science_Site\rubrics\LANGUAGE-GUIDE.md` and any Physics sheet, for example `Senior_Science_Site/rubrics/content/physics-11/electric-circuits.yaml`.

## Global Constraints

- **Every bullet passes the generator checks:** it starts "I can ". There are no deficit words (cannot, unable, struggle(s), fail(s), poor, weak, limited, minimal, incorrect, misconception, nothing) and no hedges after "I can" (not, never, only, rarely, sometimes…). A bullet over 40 words warns; over 60 is an error. Each cell has 3 or 4 bullets. There are no repeated bullets.
- **Zero warnings on DIT sheets.** If a verb warning is genuinely right, add the verb to `DIT_Rubrics/ladder.yaml` at that level and ledger it as a ruling. Otherwise reword.
- **Every home point is covered** on its home sheet. `also` points may be cited, never required.
- **A content point as the syllabus words it sits at Competent.** Levels below simplify it; levels above add justification, independence, unfamiliar contexts or trade-offs.
- **Common Grade Scale progression:** elementary → basic → sound → thorough → extensive, with **new situations at Mastery**. **SOLO on the Knowledge row only, where it reads naturally:** one idea (Emerging) → several separate ideas (Developing) → connected (Competent, familiar context) → connected and justified (Proficient) → transferred to unfamiliar contexts (Mastery) → generalised beyond the course (Beyond Stage 5). **Application row:** with step-by-step help → with some help, familiar task → independently, familiar task → independently with refinement, choosing between options → in an unfamiliar project, judging trade-offs → strong Year 11 Design and Technology or Engineering Studies practice.
- **Beyond Stage 5** = what a strong Year 11 Design and Technology or Engineering Studies student does: industry-standard documentation, testing against published standards, justified trade-offs between competing specifications, and similar. It's a goal, never a requirement.
- **Generic wording:** no named material, machine, software, brand, project, place, Nation or designer. Say "tools and equipment", "a material", "CAD software", "a design project", "an Aboriginal or Torres Strait Islander designer". Named examples belong in unit materials.
- **Aboriginal and Torres Strait Islander content** uses the syllabus's own capitalisation (Country, Community/Communities, Knowledges, Cultural, Customary, Practices, ICIP). Bullets about protocols describe working *with* Community and with permission, never using Cultural material freely.
- **No Physics or HSC wording:** no "HSC", "Band", "Working scientifically", "60%".
- **Don't copy NESA text at length.** Content-point terms are fine. Common Grade Scale descriptors are paraphrased, never quoted.
- **Don't push DIT_Rubrics** (it has no remote). Commit locally only.

## Review Focus

1. **A bullet that only fits one kind of project** (for example "I can sand the timber smooth"). A teacher with an electronics or packaging project expects every bullet to apply. Pinned by `test_no_named_materials_or_machines` (Task 1). The reviewer also reads for project-specific phrasing the word list can't catch.
2. **A level step that's only a verb swap** (Proficient = Competent with "justify" in place of "explain"). Expected: each level adds one real step (independence, range, unfamiliarity or justification). Pinned in part by `test_adjacent_levels_are_not_copies` (Task 1), and otherwise by the pilot review.
3. **A home point covered only at Emerging or Developing.** Expected: the point appears at Competent in full, as the anchor rule says. Pinned by `test_every_home_point_appears_at_competent` (Task 1).
4. **USE and DEP saying the same thing.** Expected: USE bullets are about *choosing and justifying* tools, equipment and processes; DEP bullets are about *carrying them out skilfully*. Pinned by `test_use_bullets_choose_or_justify` (Task 9), plus the review.
5. **The three WOR sheets reading as one sheet cut in three** (overlapping bullets). Expected: each WOR sheet is complete on its own, and a teacher can make one best-fit WOR judgement across them. Pinned by `test_wor_sheets_share_no_bullets` (Task 1).

---

## Part A: language guide and pilot

### Task 1: The DIT language guide and the content tests

**Files:**
- Create: `DIT_Rubrics/LANGUAGE-GUIDE.md`
- Create: `DIT_Rubrics/tests/test_content.py`

**LANGUAGE-GUIDE.md sections** (modelled on the Physics guide, about 1,500 to 2,000 words):
1. **The levels:** a table of Level, Grade, caption (Common Grade Scale word), what the grade scale says (paraphrased) and, for the Knowledge row, the SOLO move. Check the Common Grade Scale wording against NESA's own page before paraphrasing it.
2. **How every cell is written:** the seven Physics rules adapted to design, plus rule 8, *works for any project* (Global Constraints, generic wording). Evidence is something in the folio, the product, the prototype or the testing.
3. **The ladder:** two tables, Knowledge (SOLO moves and stems) and Application (independence, range, unfamiliarity, with stems), as in Global Constraints.
4. **The Competent anchor**, with one worked example: a content point, then how it reads at Developing, Competent and Proficient.
5. **Beyond Stage 5** and its two rules: beyond-the-course difficulty is Beyond Stage 5; if the syllabus names it and the wording isn't an A-level phrase, it sits at Competent.
6. **Aboriginal and Torres Strait Islander content and ICIP** (Global Constraints).
7. **Where the wording comes from:** the syllabus content points, the Common Grade Scale and SOLO, none of them quoted.

**`tests/test_content.py`** runs over every file in `content/dit-5/` (parametrised, so it grows as sheets are added) and holds:
- `test_sheet_has_no_errors_or_warnings`: `checks.check_sheet` gives `errors == [] and warnings == []`, using `course.load_course(COURSE).ladder`.
- `test_sheet_id_matches_file_name`
- `test_no_named_materials_or_machines`: no bullet contains (case-insensitive, whole word) any of: timber, wood, pine, plywood, MDF, acrylic, perspex, aluminium, steel, cardboard, foam, fabric, Arduino, micro:bit, Raspberry Pi, laser cutter, 3D printer, drop saw, bandsaw, lathe, Fusion, Tinkercad, SketchUp, Canva, ChatGPT.
- `test_no_physics_wording`: none of HSC, Band, Working scientifically.
- `test_every_home_point_appears_at_competent`: each id in the section's `points` is in the `covers` of at least one Competent bullet.
- `test_adjacent_levels_are_not_copies`: for each row and each pair of neighbouring levels, no bullet text matches once its first verb is removed (lower-case, after the word following "I can").
- `test_wor_sheets_share_no_bullets`: bullet texts are disjoint across the `wor-*` files that exist.
- `test_sheet_uses_the_syllabus_language`: each sheet's text contains every term in `ANCHORS[sheet_id]`, a dict defined in the test file and filled in by each sheet's task.
- `test_pdf_lists_every_written_sheet`: `course.yaml`'s `pdfs[0].topics` is exactly the files in `content/dit-5/`, both ways (a listed file that doesn't exist fails, and so does a written file that isn't listed), in syllabus section order.

- [ ] **Step 1:** Write `test_content.py` with an empty `ANCHORS = {}`. Run it. Expected: it collects 0 parametrised cases and passes (there are no sheets yet). The non-parametrised `test_pdf_lists_every_written_sheet` passes with an empty list.
- [ ] **Step 2:** Write `LANGUAGE-GUIDE.md`.
- [ ] **Step 3:** Commit `DIT rubrics: language guide and content tests`.

### Task 2: EVL sheet (pilot)

**Files:** Create `content/dit-5/evl.yaml`. Modify `course.yaml` (`pdfs[0].topics` += `content/dit-5/evl.yaml`) and `tests/test_content.py` (ANCHORS).

**Pinned:** home points: ie-03, ie-08, inv-07, inv-09, inv-10, idg-03, idg-04, idg-05, idg-06, idg-09, ev-01, ev-02, ev-03, ev-04 (14). It may cite: dp-04, ie-07, inv-02, idg-07, pr-01, ev-05. ANCHORS:

```python
'evl': ['specifications', 'criteria', 'design process', 'iterative', 'end-user testing', 'critique', 'existing design solutions', 'sustainable design', 'research'],
```

14 home points over 3 to 4 bullets per Competent cell is tight. Bullets may combine closely linked points (for example idg-05 and idg-06), as the Physics sheets do. Keep each one idea a student can tick.

- [ ] **Step 1:** Add the ANCHORS entry and an `evl` topics line to course.yaml. Run `pytest -q`. Expected: FAIL in `test_pdf_lists_every_written_sheet`, because `content/dit-5/evl.yaml` is listed but doesn't exist.
- [ ] **Step 2:** Write `evl.yaml`: six levels × two rows, following the guide.
- [ ] **Step 3:** Run `pytest -q`. Expected: all pass, with 0 warnings from `check_sheet`.
- [ ] **Step 4:** Commit `DIT rubrics: EVL sheet (pilot)`.

### Task 3: SAF sheet (pilot)

Same shape as Task 2. **Home points:** inv-03, idg-08, pr-04, at-01. **Also:** de-05, ie-06. ANCHORS:

```python
'saf': ['risk', 'safe work practices', 'tools', 'equipment', 'regulations', 'standards', 'codes of practice', 'data', 'online'],
```

Notes: Application carries most of the weight. Risk management should climb from following a safety instruction to identifying hazards, assessing risk, choosing controls and reviewing them. Where the hierarchy of controls sits on the ladder is the writer's call: ledger it. Digital safety (inv-03, at-01's online environments) needs at least one bullet at each of Developing, Competent and Proficient.

Commit `DIT rubrics: SAF sheet (pilot)`.

### Task 4: WOR Responsibilities, ethics and sustainability (pilot)

Same shape. File: `content/dit-5/wor-responsibilities.yaml`. **Home points:** de-03, de-04, de-05, de-06, de-07, dp-01, dp-02, dp-06. **Also:** inv-06, idg-08, at-06. ANCHORS:

```python
'wor-responsibilities': ['ICIP', 'intellectual property', 'copyright', 'sustainability', 'ethical', 'legislation', 'accessibility', 'cultural', 'Aboriginal and Torres Strait Islander', 'responsibilities'],
```

Notes: Knowledge-heavy. The Application row is about applying these in *my own* designs (dp-01, dp-06 "to inform their own designs"). Protocol bullets follow the guide's Aboriginal and Torres Strait Islander section.

Commit `DIT rubrics: WOR Responsibilities sheet (pilot)`.

### Task 5: Pilot PDF and hand-over

- [ ] **Step 1:** Run `"C:/Code Projects/Marking_Tools/Rubric_Generator/venv/Scripts/python.exe" "C:/Code Projects/Marking_Tools/Rubric_Generator/rubrics.py" pdf .` in `DIT_Rubrics`. Expected: exit 0, writes `out/dit-stage5-outcome-rubrics.pdf`.
- [ ] **Step 2:** Open the PDF (Read tool on the PDF). Check that the front page lists six levels, each sheet fits one landscape page, and the level headers show the captions.
- [ ] **Step 3:** Run the final whole-change review for Part A (fresh reviewer, Sonnet per Nathan's standing note), with Review Focus 1 to 3 and 5. Fix Critical and Important findings.
- [ ] **Step 4:** Commit. Then **stop: Part B waits for Nathan's review of the pilot PDF**. Send him the PDF path and the rulings list.

## Part B: the other eight sheets (after Nathan's pilot feedback)

### Task 6: Apply the pilot feedback

Update `LANGUAGE-GUIDE.md`, `ladder.yaml` and the three pilot sheets with Nathan's feedback. Every change of rule goes in the guide first. Tests green; commit `DIT rubrics: pilot feedback`.

### Tasks 7 to 10: remaining sheets, two per task

Each sheet follows the Task 2 shape: anchors and topics line first (RED), then the sheet, then green, then commit. Topics in course.yaml stay in syllabus section order: wor-practice, wor-responsibilities, wor-innovation, usr, com, saf, dep, mat, use, evl, ivt.

| Task | Sheet | Home points | ANCHORS | Notes |
|---|---|---|---|---|
| 7 | `wor-practice` | de-01, de-02, dp-03, dp-04, dp-05, dp-07, dp-09, ie-11 | purposes of design, disciplines, design processes, collaborative, interdisciplinary, careers, past and contemporary, Aboriginal and Torres Strait Islander designers | No named designers (generic constraint) |
| 7 | `wor-innovation` | ie-01, ie-02, ie-04, ie-10 (also: dp-08, ie-03, ie-12, ie-13) | innovation, incremental, disruptive, radical, entrepreneurial, business planning, market analysis, pitching | Only 4 home points: use the also points for range |
| 8 | `usr` | ie-05, ie-06, ie-07, inv-04, inv-05, inv-06 | end users, needs, opportunities, design brief, universal design, safety by design, accessibility, inclusivity, factors affecting design | |
| 8 | `com` | ie-09, ie-12, ie-13, idg-01, idg-02, ev-05, ut-04, at-05, at-07 | graphical communication, annotate, folio, written texts, collaborative, digital, presentation, pitching | Nathan may want COM split into topics later (DESIGN.md); write it as one sheet |
| 9 | `dep` | inv-02, idg-07, pr-01, at-02, at-03, at-04 | project management, modelling, prototypes, CAD, CAM, digital control, time, finance, resources | Doing skilfully, not choosing |
| 9 | `mat` | inv-01, inv-08, pr-02 (also: de-07, idg-04) | properties, characteristics, suitability, sustainable materials, life-cycle, circular economy, Aboriginal and Torres Strait Islander | |
| 9 | `use` | pr-03 (also: inv-01, pr-02, at-01, at-02, at-04) | select, justify, tools, equipment, processes, resources | Add `test_use_bullets_choose_or_justify`: every Competent-and-above Application bullet in use.yaml contains select, choose, justify, compare or match |
| 10 | `ivt` | dp-08, ut-01, ut-02, ut-03, ut-05, at-06 | emerging technologies, historic, contemporary, assistive, adaptive, artificial intelligence, preferred futures, sustainability, Aboriginal and Torres Strait Islander | AI bullets: critique and ethical use, not "use AI to do it" |


### Task 11: Full PDF and final review

- [ ] **Step 1:** `pytest -q`. Expected: all pass, 11 sheets.
- [ ] **Step 2:** `rubrics.py pdf .` Expected: exit 0, and a PDF with a front page plus 11 sheet pages.
- [ ] **Step 3:** Final whole-change review (Sonnet unless Nathan asks for Opus), covering all five Review Focus items. Apply Critical and Important fixes test-first. Ledger the minors.
- [ ] **Step 4:** Commit `DIT rubrics: all 11 sheets`, and update `DIT_Rubrics/README.md` status. Send Nathan the PDF.
