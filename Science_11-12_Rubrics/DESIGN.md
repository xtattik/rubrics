# Stage 6 outcome rubrics: design

> **Moved 16 December 2026.** These rubrics used to live in `senior_science_website/rubrics/`. They now live in the private `rubrics` repo as `Science_11-12_Rubrics/` (history kept). `build_site.py` still writes the rubric blocks and PDFs into the senior science website, which it finds next to this repo (`C:\Code Projects\Senior_Science_Site` or `senior_science_website`) or in `SENIOR_SITE`. After a build, commit the changed pages and PDFs in the site repo. Paths below that say `rubrics/` mean this folder.

Date: 13 December 2026. Status: **approved by Nathan, 13 December 2026** (with one change: no hard 25-word limit; see sections 2 and 7).

Items marked **(proposed)** are my choices, not yet discussed. Everything else was decided in conversation with Nathan on 13 December 2026.

## 1. Intent

Rubrics for the whole course, not for one assignment, like the Stage 4 and Stage 5 rubrics Nathan already uses. Teachers use them to judge work, and **students use them to self-assess** and to find their next step: read across to the next level and see what to aim for. Everyone reads from the same playbook.

For each Stage 6 syllabus section, a rubric describes what a student can do at six levels. It is aligned to NESA's HSC performance bands but is our own wording, so it can be positive, specific and usable by a Year 11 student.

## 2. Goals

- **Six levels,** all phrased as "I can…": Emerging (E, Band 2), Developing (D, Band 3), **Competent (C, Band 4, the middle of the rubric)**, Proficient (B, Band 5), Mastery (A, Band 6), and **Extending (A+)**, beyond Stage 6 at first and second year university level. Band 1 ("did not demonstrate the minimum") has no column.
- **Two rows per rubric:** *Knowledge and understanding* and *Application*. This matches NESA's weighting: in both years, Working scientifically skills are 60% and knowledge and understanding of content 40%.
- **One rubric per syllabus section,** not per whole outcome. Year 11 Physics is 11 rubrics: Fundamentals of mechanics (PY-11-01) has five (Quantities of motion, Motion relationships, Forces and motion, Motion on inclined planes, Momentum and energy), Waves (PY-11-02) three, Electricity and magnetism (PY-11-03) three.
- **A generic Working scientifically rubric,** the seven syllabus skills, shared across Physics and Chemistry and written so Biology and Earth and Environmental Science can use it later. Its Application rows are what the topic rubrics' practical and data language points back to.
- **One shared language** (`LANGUAGE-GUIDE.md`): the same verbs, steps and tone at every level, in Year 11 and Year 12, in every subject. Only the content changes.
- **Every syllabus content point appears.** For each section, every content point is covered by at least one bullet at some level, checked by a test.
- **Wording grounded in NESA's own material:** the official band descriptors for the verbs, and NESA's HSC exam feedback ("better responses") for what Proficient and Mastery work looks like (`notes/hsc-feedback-themes.md`).

## 3. Not included, and what would count as failure

**Not included (for now):** an Example row (Nathan: leave it out); Year 12 and Chemistry rubrics (the pilot is Year 11 Physics; Year 12 and Chemistry follow, and Biology and Earth and Environmental Science after that); a separate student-friendly version (the rubrics themselves are written for students); marks or grade calculations; task-specific marking criteria (these can be built from the rubrics later); Life Skills outcomes; publishing on the website.

**It has failed if:**

- a bullet is negative, vague ("understands") or something nobody could point to in a piece of work;
- a level does not clearly build on the one below, or a Band 6 verb sits at Competent;
- a syllabus content point is missing from a section's rubric;
- the same idea is worded differently on different sheets, so students meet a moving target;
- a cell is too long for a student to self-assess from, or a bullet reads like a paragraph or an essay (clarity beats brevity, so a long bullet is fine, a wall of text is not);
- it claims to be NESA's own rubric, or copies NESA's text at length.

## 4. Approaches considered

| | Approach | Trade-off |
|---|---|---|
| **A (chosen)** | Rubric text lives in a plain data file per sheet (YAML); a script builds the Excel workbook and checks it. | One place to edit; consistent formatting; checks catch missing content points, negative wording and over-long bullets; Year 12 and Chemistry reuse everything. Needs a small build step. |
| B | Write the Excel workbook by hand. | Quick for one sheet, but wording drifts, nothing checks coverage, and each future course repeats the work. |
| C | Word or PDF only. | Prints well; not editable by the department as a tracker, and Nathan's existing rubrics are Excel. |

Nathan's existing rubrics are Excel, so Excel is the output either way.

## 5. What the workbook looks like **(proposed)**

One workbook per course and year, for example **Physics Year 11 Outcome Rubrics.xlsx**:

| Sheet | Content |
|---|---|
| Read me | How to use it for self-assessment and finding the next step; levels, grades and bands; the 60/40 weighting |
| Language guide | The levels table and the ladder (section 3 of the guide), so students see how the levels differ in every subject |
| Outcomes | The outcome codes and statements (PY-11-01 to 03, the seven PY-11WS skills) and which sheet covers what |
| Working scientifically | The seven skills stacked on one sheet, each with Knowledge and Application rows across six levels. Identical wording in Physics and Chemistry |
| 11 topic sheets | One per syllabus section: outcome and section at the top; Knowledge row; Application row; a line naming the section's required practicals and the Working scientifically skills they use. Set to print on one landscape page |

Level columns are colour-coded (colour-blind-safe) and show grade and band under the level name. Each cell is 3 to 4 bullets starting "I can…". A bullet is as long as it needs to be to be clear: about 30 words is typical, never an essay.

## 6. The language guide (see `LANGUAGE-GUIDE.md`)

It sets the levels, the writing rules (positive, observable, one idea per bullet, a clear progression, 3 to 4 bullets), the Knowledge and Application ladders, the meaning of Extending, how Year 11 and Year 12 share the ladder, and a worked sample sheet (Forces and motion) so Nathan can react to the voice before the pilot.

## 7. Build and checks **(proposed)**

```
rubrics/
  DESIGN.md  LANGUAGE-GUIDE.md
  notes/hsc-feedback-themes.md
  syllabus/physics-11.yaml          the content points of each section, from the NESA syllabus
  content/physics-11/*.yaml         one file per sheet: six levels x two rows, each bullet tagged with the content points it covers
  content/working-scientifically.yaml
  build.py                          writes the workbook
  out/                              finished workbooks (committed)
  tests/
```

The build fails, naming the sheet and the bullet, when:

- a level or row is missing, or a cell has fewer than 3 or more than 4 bullets;
- a bullet does not start "I can", runs past 60 words (a warning above 40), or uses negative or deficit words ("cannot", "unable", "struggles", "limited", "minimal");
- a syllabus content point in that section is covered by no bullet;
- two bullets in the same row are identical.

Whether a progression feels right, and whether the physics is correct, stay with human review: Nathan's, and a check of the physics against the site's pages.

## 8. Pilot, then rollout

1. **Working scientifically** (7 skills) and the **five Mechanics sheets** in one workbook. Nathan reviews the voice, the level steps and the Extending ideas.
2. Changes go into the guide and the builder, then **Waves** (3) and **Electricity and magnetism** (3).
3. Later, on separate plans: Year 12 Physics, Year 11 and 12 Chemistry, then Biology and Earth and Environmental Science (reusing the Working scientifically sheet).

## 9. Calls I made, for you to check

- The top level is called **Extending** (you named the others).
- Bullets start "I can…" (first person) rather than "Students can…", so a student can tick them as their own.
- Mastery means NESA's Band 6 extras: unfamiliar situations, proposing solutions to complex scenarios, effective modifications, modelling.
- The Working scientifically sheet is one stacked sheet, as your Stage 4 file did, and each topic is its own sheet, as your Stage 5 file did.
- The rubrics live in this repository under `rubrics/` with the finished Excel files committed; you copy them to your Syllabi folder. Nothing goes on the website.
- NESA's feedback pages say "better responses", never "Band 5 or 6"; treating them as the upper bands is an assumption, as you suggested.

## 10. Left to the builder

The YAML layout, the exact colours and column widths, the print set-up, the wording of every cell (within the guide), and the check tool.

## Publishing to the website

The rubrics are shown on the site as well as in Excel (design: `SITE-DESIGN.md`). Both come from the same YAML.

- Rebuild after changing any bullet: `python Science_11-12_Rubrics/build_site.py` (add `--no-pdf` to skip the PDFs; the PDFs need Chrome or Edge). Then commit the changed pages and the PDFs in `docs/downloads/rubrics/`.
- Each unit home page, each subject's Working scientifically overview and the resources page get a block between `<!-- rubrics: managed by rubrics/build_site.py -->` and `<!-- /rubrics -->`. Never edit inside the markers: it is rewritten on every build. Sub-topic pages get one managed "Rubrics for this unit" line at the end of their Syllabus mapping box.
- To add a unit, add an entry under `site: units:` in `course.yaml` (name, subject, year, syllabus, page, pdf and its topic files). To show the skills rubric on another subject's Working scientifically page, add it under `skills.pages`.
- A test (`test_the_published_blocks_match_the_yaml`) fails if the site pages are out of date with the YAML.
- The Excel workbook is still built separately with `build.py`.

**Where the code lives (moved 2026-12-14).** The rubric code is now shared with other courses in `Marking_Tools/Rubric_Generator` (see `DIT_Rubrics/DESIGN.md`). This folder keeps only the course: `course.yaml` (level labels and the site settings that used to be `site.yaml`), `ladder.yaml` (verbs only), `syllabus/`, `content/` and the content tests. `build_site.py` and `build.py` are thin wrappers that find the generator in `Marking_Tools/Rubric_Generator` next to this repo; set `RUBRIC_GENERATOR` to its folder if it lives elsewhere. The tests need it too.

**Subscripts.** In the YAML, write a subscript as `F_x`, `f_s,max`, `v_AB`. The site and PDFs show a real subscript. Excel cells are plain text, so there it stays `F_x` (the Read me sheet explains this). Put a space before anything that is not part of the subscript: `μ_s N`, not `μ_sN`.

**Excel is optional (decided 2026-12-13).** The website pages and PDFs are the main outputs, and the YAML is the source. `build_site.py` runs the same writing and coverage checks as the Excel build, so skipping Excel loses no checking. The Excel builder (`build.py`) still works if a spreadsheet is wanted, but `out/Physics Year 11 Outcome Rubrics.xlsx` is no longer kept in step with the YAML and may be out of date. Excel also shows subscripts as plain `F_x`.

## Year 12 Physics (added 14 December 2026)

- `syllabus/physics-12.yaml` comes from the Year 12 site pages' Syllabus mapping boxes: `python Science_11-12_Rubrics/tools/extract_syllabus.py --year 12`. Its Working scientifically skills are copied from `physics-11.yaml` (the same skills, PY-11WS / PY-12WS), so the one Working scientifically rubric serves both years.
- 16 sheets, one per site page, in `content/physics-12/`. Orbital energy has its own sheet although NESA lists those points at the end of Circular motion, because the site gives them their own page.
- `derive` is now a Competent Application verb in `ladder.yaml`: the Year 12 syllabus names derivations (escape velocity, orbital velocity, the law of periods, r = mv/(qB), q/m), and section 5 of the language guide puts what the syllabus names at Competent.
- The deficit-word check treats "weak" as negative; `ladder.yaml` lists subject terms (weak force, weak acid...) that the check skips.
- Pending sign-off: if band cutoffs move, only the `caption` values in `course.yaml` (and possibly where bullets sit) change; a switch to formal third-person wording is a text edit in `content/` plus a rebuild.

## Year 11 Chemistry (added 14 December 2026)

- `syllabus/chemistry-11.yaml`: `python Science_11-12_Rubrics/tools/extract_syllabus.py --course chemistry`, from the Year 11 Chemistry site pages. The Working scientifically content is word for word the same as Physics (checked against NESA), so its skills are copied from `physics-11.yaml` with CH-11WS / CH-12WS codes.
- 11 sheets in `content/chemistry-11/`, one per site page, written to the same guide; Band 5 and 6 language draws on `notes/hsc-chemistry-feedback-themes.md`.
- New verbs in `ladder.yaml`: `balance` (Developing and Competent Application), `determine` and `manipulate` (Competent Application, because the syllabus names them).
- Done 14 December 2026: the Chemistry Working scientifically page shows CH codes (see Year 12 Chemistry below).

## Year 12 Chemistry (added 14 December 2026)

- `syllabus/chemistry-12.yaml`: `extract_syllabus.py --course chemistry --year 12`. 16 sheets in `content/chemistry-12/`, one per site page. Six pages split one NESA focus area section (two in Acid–base reactions, four in Applying chemical ideas), so those sheets take the page's title.
- Verbs added because Year 12 Chemistry points open with them: `use` and `discuss` (Competent Knowledge), `sketch` (Competent Application).
- `ladder.yaml` `terms:` lists subject phrases (weak acid, weak force...) that the deficit-word check skips (needs Rubric_Generator from 14 December 2026).
- The Chemistry Working scientifically page now has its own PDF, `working-scientifically-chemistry.pdf`, showing CH-11WS / CH-12WS codes: its `skills.pages` entry names `syllabus: chemistry-11` and its own `pdf`.
