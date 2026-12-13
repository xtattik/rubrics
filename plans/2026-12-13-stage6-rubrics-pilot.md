# Stage 6 rubrics: Physics Year 11 pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One Excel workbook, `rubrics/out/Physics Year 11 Outcome Rubrics.xlsx`, with a generic Working scientifically rubric and the five Fundamentals of mechanics rubrics, written to the approved language guide and checked by a script.

**Architecture:** Rubric text lives in YAML (one file per sheet). A loader turns it into plain objects, a checker applies the writing rules and the syllabus-coverage rule, and a writer builds the workbook with openpyxl (wrapped text, row heights that fit, one landscape page wide). The content points come from a generated syllabus file. The wording is written by hand against `LANGUAGE-GUIDE.md`, then checked.

**Tech Stack:** Python 3.14 (the repo `venv`), PyYAML, openpyxl (new, added to `rubrics/requirements.txt`), pytest; Excel (installed on this machine) for a visual check through PowerShell.

**Spec:** `rubrics/DESIGN.md` and `rubrics/LANGUAGE-GUIDE.md` (approved 13 December 2026); the research note `rubrics/notes/hsc-feedback-themes.md`.

## Global Constraints

- Six levels, keys in this order: `emerging`, `developing`, `competent`, `proficient`, `mastery`, `extending`; labels Emerging / Developing / Competent / Proficient / Mastery / Extending; grades E / D / C / B / A / A+; bands Band 2 / Band 3 / Band 4 / Band 5 / Band 6 / "beyond Stage 6".
- Two rows per rubric: `knowledge` ("Knowledge and understanding") and `application` ("Application"). **No Example row.**
- Every cell is **3 to 4 bullets**. Every bullet starts with "I can". Positive and observable. No deficit words: cannot, can't, unable, doesn't, don't, struggle, struggles, fail, fails, poor, weak, limited, minimal, incorrect, misconception.
- A bullet may be as long as it needs to be: **warning above 40 words, build failure above 60**. No two bullets in a row are identical.
- **Every syllabus content point in a section is tagged by at least one bullet** (`covers: [id, ...]`), and every tag names a real content point.
- The Working scientifically rubric is generic (no Physics-only content) so Chemistry, Biology and Earth and Environmental Science can reuse it; one sheet, the seven skills stacked.
- Colour is never the only signal: each level column shows its name, grade and band as text.
- Output is Excel. Nothing is published on the website. Work on `main`, commit locally, **never push without asking**.
- Test command (all tasks): `venv/Scripts/python.exe -m pytest rubrics/tests -q`

## Review Focus

1. A negative bullet, a bullet that doesn't start "I can", or one that is a paragraph: the build fails naming the sheet, level, row and bullet. (Task 2)
2. A content point no bullet covers, or a `covers` tag that names no content point: the build fails naming it. (Task 2)
3. A misspelled key, a missing level or row, or the wrong number of bullets: the build fails naming the sheet, never a traceback. (Task 2)
4. Text cut off in Excel: every cell's full text is visible (row heights fit the wrapped text, no row over Excel's 409-point limit) and each sheet prints one page wide. (Tasks 3 and 9)
5. The same idea worded differently on different sheets, or a Mastery-level move appearing at Competent: a ladder check reports each bullet whose opening verb doesn't belong at its level, and the build lists those for review. (Tasks 2, 5 to 8)

## File Structure

```
rubrics/
  DESIGN.md  LANGUAGE-GUIDE.md  plans/  notes/
  requirements.txt
  ladder.yaml                    the levels, and the opening verbs that belong at each level, per row
  syllabus/physics-11.yaml       generated: sections and content points (topics from the site, WS from the NESA docx)
  tools/extract_syllabus.py      writes syllabus/physics-11.yaml
  content/
    front.yaml                   Read me text and the Outcomes list
    working-scientifically.yaml
    physics-11/quantities-of-motion.yaml  motion-relationships.yaml  forces-and-motion.yaml
               motion-on-inclined-planes.yaml  momentum-and-energy.yaml
  workbooks/physics-11.yaml      which sheets, in which order, with the workbook title
  builder/
    __init__.py
    model.py                     load YAML into objects; RubricError
    checks.py                    rules, coverage, ladder
    workbook.py                  writes the Excel file
  build.py                       command line: venv/Scripts/python.exe rubrics/build.py physics-11
  out/                           finished workbooks (committed)
  tests/
```

---

### Task 1: Project set-up and the syllabus file

**Files:**
- Create: `rubrics/requirements.txt`, `rubrics/tools/extract_syllabus.py`, `rubrics/syllabus/physics-11.yaml`, `rubrics/tests/conftest.py`, `rubrics/tests/test_syllabus.py`
- Install: `venv/Scripts/python.exe -m pip install openpyxl`

**Interfaces:**
- Produces `syllabus/physics-11.yaml`:
  ```yaml
  course: Physics
  year: 11
  sections:           # the 11 topic sections, in syllabus order
    - {id: quantities-of-motion, title: Quantities of motion, outcome: PY-11-01,
       outcome_text: analyses motion and events using scientific laws and models, page: year11-physics/fundamentals-of-mechanics/quantities-of-motion.md,
       points: [{id: qm-01, text: "Classify distance, ..."}, ...]}
  skills:             # the 7 Working scientifically skills
    - {id: questioning-and-predicting, title: Questioning and predicting, code: PY-11WS-01, code12: PY-12WS-01,
       statement: develops and evaluates questions and hypotheses for scientific investigations,
       points: [{id: ws1-01, text: "..."}, ...]}
  ```
  Point ids are a short section prefix plus a two-digit position: `qm` (quantities of motion), `mr`, `fm`, `ip` (inclined planes), `me` (momentum and energy), `wp`, `ls`, `wb`, `es`, `ec`, `em`, and `ws1` to `ws7`.
- `tools/extract_syllabus.py --docx <path to the NESA Physics syllabus .docx>`: topic points come from the "Syllabus mapping" box of each of the 11 Year 11 Physics pages under `docs/year11-physics/` (verbatim, with formulas), skill points from the docx headings under "Outcomes and content for Year 11 → Working scientifically". Without `--docx` it regenerates only the topics and keeps the skills already in the file.

- [ ] **Step 1: Write failing tests** (`test_syllabus.py`): the file loads; there are exactly 11 sections in the order Quantities of motion, Motion relationships, Forces and motion, Motion on inclined planes, Momentum and energy, Wave properties, Light and sound, Wave behaviours, Electrostatics, Electric circuits, Magnetism; point counts are 10, 6, 12, 7, 14, 7, 11, 20, 16, 22, 8; the 7 skills have 3, 6, 4, 5, 8, 4, 4 points (34 in all); every id is unique; the Mechanics section ids match the pages' headings; **drift test:** regenerating the topics from the site pages gives exactly the committed file (so editing a page's mapping box without regenerating fails). `import openpyxl` works.
- [ ] **Step 2: Run; expect FAIL** (nothing exists).
- [ ] **Step 3: Install openpyxl, write `requirements.txt` (`openpyxl`, `PyYAML`, `pytest`), implement the extractor, run it with `--docx "C:\Users\Nathan\OneDrive\Desktop\Current admin\Syllabi\Stage 6\S6 Physics Syllabus.docx"`.**
- [ ] **Step 4: Run; expect PASS.**
- [ ] **Step 5: Commit** `git add rubrics && git commit -m "Rubrics: syllabus content points"`.

---

### Task 2: Loader, rules and ladder checks

**Files:**
- Create: `rubrics/ladder.yaml`, `rubrics/builder/__init__.py`, `rubrics/builder/model.py`, `rubrics/builder/checks.py`, `rubrics/tests/test_model.py`, `rubrics/tests/test_checks.py`

**Interfaces:**
- Consumes: `syllabus/physics-11.yaml` (Task 1).
- Produces:
  - Sheet YAML for a topic:
    ```yaml
    sheet: forces-and-motion          # equals a syllabus section id
    practicals: "Investigate the relationship between force, mass and acceleration"
    skills: [planning, conducting, processing, analysing]     # skill ids this section's practical work uses
    levels:
      emerging:
        knowledge:
          - {text: "I can name common forces ...", covers: [fm-04]}
        application: [ ... ]
      developing: ...
    ```
    A skill sheet has `skill: planning-scientific-investigations` in place of `sheet`, no `practicals`/`skills`, and tags `covers` with skill point ids.
  - `model.load_sheet(path: Path, syllabus: dict) -> Sheet` (dataclasses `Sheet(kind, id, title, outcome, practicals, skills, cells)` where `cells[(level, row)] = [Bullet(text, covers)]`); raises `model.RubricError` with a message beginning `sheet <id>:` for a bad key, a missing level or row, an unknown `sheet`/`skill`, or a non-list cell. Never a traceback.
  - `ladder.yaml`: `levels:` (key, name, grade, band) and `verbs:` mapping each of the six levels to the opening verbs that belong there for each row (for example emerging/knowledge: name, state, recall, label, recognise; competent/knowledge: explain, compare, classify, describe; mastery/knowledge: evaluate, propose, justify, distinguish; extending/knowledge: derive, show, extend, explain why).
  - `checks.check_sheet(sheet, syllabus, ladder) -> Report` where `Report.errors` and `Report.warnings` are lists of strings each beginning `sheet <id> / <level> / <row> / bullet <n>:` where relevant. **Errors:** a cell without 3 or 4 bullets; a bullet not starting "I can"; a deficit word (the Global Constraints list, whole words, case-insensitive); more than 60 words; a duplicate bullet within a row; a content point of the section or skill covered by no bullet; a `covers` id that isn't in the section or skill. **Warnings:** more than 40 words; the verb after "I can" is not in the ladder for that level and row **or the neighbouring level above or below**, or is not in the ladder at all ("new verb: add it to ladder.yaml or reword").

- [ ] **Step 1: Write failing tests.** `test_model.py`: a valid tiny sheet loads; a misspelled level key, a missing row, a cell given as text instead of a list, an unknown `sheet`, a missing `text`, and an unknown `covers` key each raise `RubricError` naming the sheet and what is wrong. `test_checks.py` (small fixture syllabus of two points): each error and warning above is produced by exactly one deliberately bad bullet, with the right location text; a fully good sheet gives no errors and no warnings; "I can't" and "I cannot" and "limited" are caught but "I can describe a limited range of ..." is **not** wrongly flagged if the word is part of a phrase from the syllabus quoted in the bullet (allow a bullet to include the word between quotation marks); a 41-word bullet warns, a 61-word bullet errors; an off-ladder verb warns and a neighbouring-level verb doesn't.
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement** `model.py`, `checks.py` and `ladder.yaml`.
- [ ] **Step 4: Run; expect PASS.**
- [ ] **Step 5: Commit** `"Rubrics: loader and checks"`.

---

### Task 3: The workbook writer

**Files:**
- Create: `rubrics/builder/workbook.py`, `rubrics/build.py`, `rubrics/workbooks/physics-11.yaml`, `rubrics/tests/test_workbook.py`

**Interfaces:**
- Consumes: `model.load_sheet`, `checks.check_sheet`, `ladder.yaml`, the syllabus file.
- Produces:
  - `workbook.build_workbook(definition: dict, root: Path, out_dir: Path) -> Path` writes `<out_dir>/<definition title>.xlsx`. `workbooks/physics-11.yaml` has `title: Physics Year 11 Outcome Rubrics`, `syllabus: physics-11`, `front: content/front.yaml`, `skills: content/working-scientifically.yaml`, `topics: [content/physics-11/quantities-of-motion.yaml, ...]`.
  - Sheets, in order: **Read me**, **Language guide**, **Outcomes**, **Working scientifically**, then one sheet per topic named by the section title (Excel names are 31 characters at most; "Motion on inclined planes" fits).
  - Topic sheet layout: row 1 outcome code and statement; row 2 section title; row 3 a line "Required practicals: ..." and "Working scientifically skills used: ..." (from the YAML); then a header row (level name), a second header row (grade and band as text), then the **Knowledge and understanding** row and the **Application** row. Column A is the row label, columns B to G the six levels. Cells hold the bullets as `• I can ...` lines. The Working scientifically sheet stacks the seven skills the same way, each with its code (`PY-11WS-01 / PY-12WS-01`) and statement above its two rows.
  - Look: level header fills (E `F2F2F2`, D `DCEBF7`, C `B9D8EE`, B `8FC1E3`, A `5FA5D3`, A+ `D9C2EA`), dark text, thin borders, wrapped text, top-aligned, 10 pt. Column widths 22 for the label and 38 for each level. **Row heights are set from the wrapped text**: lines = for each bullet, `ceil((len + 2) / 42)`, height = `lines * 13.5 + 8`; the build fails with the sheet and cell if any row would exceed 400 points. Landscape, A4, fit to one page wide, any number of pages tall, repeat the header rows, print title the sheet name.
  - `build.py physics-11` loads every sheet, runs the checks, **prints every warning**, stops on any error naming the sheet (exit code 1, a message, no traceback), otherwise writes the file and prints its path.

- [ ] **Step 1: Write failing tests** (a small fixture workbook definition and two sheets in `tmp_path`, read back with openpyxl): sheet names and order; level header texts; grade/band header row; each bullet appears as a `• ` line in its cell; the Working scientifically sheet has seven skill blocks with their codes; print setup (landscape, fit to width, A4); row heights are at least `lines * 13.5` for the longest cell and never over 400; a cell that would need more than 400 points fails the build with the cell named; a sheet with a rule error stops the build and no file is written; warnings are printed and the build still succeeds; level fills match the colours above.
- [ ] **Step 2: Run; expect FAIL.**
- [ ] **Step 3: Implement** the writer and `build.py`.
- [ ] **Step 4: Run; expect PASS.**
- [ ] **Step 5: Commit** `"Rubrics: workbook writer"`.

---

### Task 4: Front pages (Read me, Language guide, Outcomes)

**Files:**
- Create: `rubrics/content/front.yaml`; modify `builder/workbook.py`; test in `rubrics/tests/test_front.py`

**Interfaces:**
- `front.yaml` has `readme:` (a list of paragraphs, each `{heading, text}`), `outcomes:` (code, title, statement for PY-11-01 to PY-11-03 and the seven `PY-11WS` skills, and for each the sheets that cover it), and the language-guide tables (levels; the two ladders) copied from `LANGUAGE-GUIDE.md` sections 1 and 3.
- The Read me explains: what the rubrics are for; how to self-assess (read across, find the level where most "I can" statements are true, then read the next column for your next step); how levels relate to grades and HSC bands (Competent is the middle and the standard we aim for); that Working scientifically is 60% and knowledge 40% of Stage 6 assessment and that the same ladder is used in Year 11 and Year 12; that these are our own wording aligned to NESA's bands, not NESA's rubrics.

- [ ] **Step 1: Write failing tests:** the three front sheets exist with the text from `front.yaml`; the Language guide sheet's level table has the six levels with the grade and band from `ladder.yaml` (so the two can't drift); every outcome listed names an existing sheet; every sheet in the workbook is listed in Outcomes.
- [ ] **Step 2: Run; expect FAIL.** **Step 3: Implement and write the text.** **Step 4: Run; expect PASS.**
- [ ] **Step 5: Commit** `"Rubrics: Read me, Language guide and Outcomes sheets"`.

---

### Task 5: Working scientifically content

**Files:** Create `rubrics/content/working-scientifically.yaml`; test in `rubrics/tests/test_content_ws.py`.

For each of the seven skills (questioning and predicting; planning scientific investigations; conducting scientific investigations; processing data and information; analysing data and information; problem-solving; communicating): six levels, Knowledge row and Application row, 3 to 4 bullets per cell, written to `LANGUAGE-GUIDE.md` and tagged with the skill's content points (34 in all). The wording is **generic**: no Physics-only terms, so it reads true in Chemistry, Biology and Earth and Environmental Science. Draw the verbs from the official descriptors (outlines, implements, plans, evaluates risks, mitigates, modifies, designs, explains phenomena, proposes solutions) and the themes in `notes/hsc-feedback-themes.md` (justify means give reasons; reliability, random and systematic error; separate experimental error from mistakes; read a gradient from a triangle on the line; suggest a practical improvement; communicate succinctly with labelled diagrams). Extending bullets use first and second year university practice (uncertainty propagation, statistical tests, dimensional analysis, design of experiments, critiquing methodology like a reviewer).

- [ ] **Step 1: Write the failing test:** the file loads; all 7 skills present; `check_sheet` gives **no errors** for each skill; every one of the 34 skill content points is covered; no bullet contains a Physics-only word from a short list (force, velocity, acceleration, momentum, wave, circuit, field, current, voltage, energy); the number of ladder warnings is printed (not asserted) so it can be reviewed.
- [ ] **Step 2: Run; expect FAIL.** **Step 3: Write the content.** **Step 4: Run; expect PASS** and read the warnings; fix any that are real wording drift.
- [ ] **Step 5: Commit** `"Rubrics: Working scientifically"`.

---

### Task 6: Mechanics sheets 1: Quantities of motion, Motion relationships

**Files:** Create `rubrics/content/physics-11/quantities-of-motion.yaml`, `motion-relationships.yaml`; test in `rubrics/tests/test_content_mechanics.py`.

Written to the guide, six levels by two rows, tagged with all 10 and all 6 content points respectively. The Application row carries the calculation, graphing and practical language; each sheet's `practicals` and `skills` lines name the section's required practical (Motion relationships: compare two methods of graphically determining a value for acceleration due to gravity and assess accuracy and reliability) and the skills it uses. The physics is checked against the site pages (`docs/year11-physics/fundamentals-of-mechanics/`): scalar and vector, vector addition and components, average and instantaneous quantities, motion graphs and the gradient and area meanings, the three uniformly accelerated motion equations, relative velocity in two dimensions. Extending bullets: calculus definitions of velocity and acceleration, deriving the equations of motion by integration, error analysis of g, numerical integration of motion in a spreadsheet.

- [ ] **Step 1: Write the failing test** (shared by Tasks 6 to 8, parametrised over the section files that exist): each loads, no errors, full content-point coverage, and the printed ladder warnings. **Step 2: Run; expect FAIL.** **Step 3: Write the content.** **Step 4: Run; expect PASS** and read the warnings.
- [ ] **Step 5: Commit** `"Rubrics: Quantities of motion and Motion relationships"`.

---

### Task 7: Mechanics sheets 2: Forces and motion, Motion on inclined planes

**Files:** Create `rubrics/content/physics-11/forces-and-motion.yaml` (start from the approved sample in `LANGUAGE-GUIDE.md` section 7, tagged with all 12 content points) and `motion-on-inclined-planes.yaml` (all 7 points; required practical: the relationship between the angle of an inclined plane and acceleration; the Aboriginal and Torres Strait Islander point on inclined planes is covered by a Knowledge bullet at an appropriate level, worded from the site page and flagged cautiously as the page does).

The physics is checked against the site pages: free-body diagrams, net force by vector analysis, Newton's three laws, friction, connected bodies, normal force and components on an incline, deriving a = g sin θ − μg cos θ, constant velocity and accelerating cases.

- [ ] **Steps 1 to 5 as in Task 6** (extend the parametrised test), commit `"Rubrics: Forces and motion and Motion on inclined planes"`.

---

### Task 8: Mechanics sheet 3: Momentum and energy

**Files:** Create `rubrics/content/physics-11/momentum-and-energy.yaml` (all 14 content points; required practical: conservation of momentum in collisions).

The physics is checked against the site page: conservative and non-conservative forces, conditions for conservation of mechanical energy, work and kinetic energy, gravitational potential energy, conservation of momentum and its conditions, elastic and inelastic collisions classified by kinetic energy, impulse. Extending bullets: work by a variable force as an integral, centre of mass, two-dimensional collisions, energy and momentum in a reference frame change.

- [ ] **Steps 1 to 5 as in Task 6**, commit `"Rubrics: Momentum and energy"`.

---

### Task 9: Build, look, and read it as a student

**Files:** `rubrics/out/Physics Year 11 Outcome Rubrics.xlsx`; `rubrics/tools/export_pdf.ps1`; fixes only.

- [ ] **Step 1:** Run `venv/Scripts/python.exe rubrics/build.py physics-11`; read every warning.
- [ ] **Step 2:** `export_pdf.ps1` opens the workbook in Excel (read-only), exports it to a PDF, and closes Excel only if no other workbook is open; render each page to a picture and **look at every page**: no cut-off text, the header rows repeat, each topic sheet prints one page wide, text is readable at print size.
- [ ] **Step 3:** Read each rubric as a Year 11 student would: Does the next column read like a goal? Are the steps between levels clear? Does any bullet sound negative, vague or like a copy of the level below? Is the physics right? Fix what is found, each fix with a failing test first where a rule can catch it.
- [ ] **Step 4:** Commit the final workbook `"Rubrics: pilot workbook"`.

---

### Task 10: Hand over, then STOP for Nathan

- [ ] Send Nathan the workbook, and **stop** for his review. Say plainly what the checks can't judge: whether the progression feels right to a teacher, whether the Extending ideas are the right ones, and whether the wording suits his students. Then, on his feedback, change the guide and builder before Waves and Electricity and magnetism.

---

## Not in this plan

Waves and Electricity and magnetism rubrics, Year 12 Physics, Chemistry (Years 11 and 12), Biology and Earth and Environmental Science, an Example row, a student tracking sheet, and publishing on the website. Each gets its own plan after Nathan's feedback.
