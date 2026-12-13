# Shared Rubric Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move the Physics rubric tool out of `Senior_Science_Site/rubrics/` into `Marking_Tools/Rubric_Generator/`, make it course-agnostic through a per-course `course.yaml`, prove Physics output is unchanged, and set up the DIT course folder so its rubric sheets can be written and checked.

**Architecture:** `Rubric_Generator` holds only code: the `builder/` package, one command-line entry `rubrics.py` with `site`, `pdf` and `workbook` subcommands that take a course folder, and fixture-only tests. Each course folder holds its own `course.yaml`, `ladder.yaml`, `syllabus/`, `content/` and content tests. The Senior Science Site keeps its documented commands (`rubrics/build.py`, `rubrics/build_site.py`) as thin shims that call the generator.

**Tech Stack:** Python 3.14, PyYAML, openpyxl, pytest; Chrome/Edge headless for PDFs (existing `print_pdf`).

**Spec:** `C:\Code Projects\DIT_Rubrics\DESIGN.md` (approved 2026-12-14). Content map: `C:\Code Projects\DIT_Rubrics\notes\content-map.md`.

**Follow-on plan (not this one):** DIT language guide, pilot sheets (EVL, SAF, WOR Responsibilities) and the other eight sheets. It is written once this plan lands.

## Global Constraints

- Generator location: `C:\Code Projects\Marking_Tools\Rubric_Generator\`, inside the Marking_Tools git repo. `make_release.bat` must not package it.
- Marking_Tools has two uncommitted changes that aren't ours (`Rubric_Builder/program/datasets/_all.js`, `Rubric_Marking_Tool/program/datasets/_all.js`). Never stage, commit or revert them: `git add` named paths only.
- **Never push** any repo (Marking_Tools, Senior_Science_Site, UDL-Marks-DB, DIT_Rubrics). Commit locally only. Nathan pushes or asks.
- The six level keys stay fixed: `emerging, developing, competent, proficient, mastery, extending`. Rows stay `knowledge, application`. Each cell holds 3 to 4 bullets.
- **Physics output identical:** after the move, running the Physics site build leaves `git status` in Senior_Science_Site clean for `docs/` and `rubrics/pdf-hashes.json`. The hashes are SHA-256 of each PDF's print HTML, so unchanged hashes mean unchanged PDFs.
- Physics test baseline: **221 passed** (`venv/Scripts/python.exe -m pytest -q` in `Senior_Science_Site/rubrics`). After the split, generator tests plus Senior site tests must account for all 221. Count them: none may be lost, though parametrised counts may shift if a test is split.
- DIT outputs must contain no Physics wording: "HSC", "Band", "Working scientifically", "60%".
- `extending` is labelled "Beyond Stage 5" in DIT.
- Shell: Git Bash available. Always run Python from a venv, by explicit path.

## Review Focus

1. **A course folder that isn't next to Marking_Tools** (for example, someone clones the science site alone). Expected: the shim prints one clear line naming where it looked for Rubric_Generator and how to set `RUBRIC_GENERATOR`, and exits with code 1. No traceback. Test in Task 6.
2. **A `covers` tag naming an `also` point that doesn't exist anywhere in the syllabus.** Expected: an error naming the sheet, the bullet and the bad id. Test in Task 3.
3. **A course.yaml missing a level, or with a seventh one.** Expected: one error naming the level, before any file is written. Test in Task 2.
4. **Running `pdf` on a course where a sheet listed in `pdfs:` doesn't exist.** Expected: an error naming the missing file, nothing printed. Test in Task 5.
5. **A content point that's home in two sections of the DIT syllabus, or in none.** Expected: the DIT syllabus test fails naming the id. Test in Task 7.

---

### Task 0: Baseline

- [ ] **Step 1:** In `C:\Code Projects\Senior_Science_Site\rubrics` run `../venv/Scripts/python.exe -m pytest -q`. Expected: `221 passed`.
- [ ] **Step 2:** Run `venv/Scripts/python.exe rubrics/build_site.py` from `Senior_Science_Site`, then `git status --short`. Expected: empty. If it isn't, stop and report: the baseline isn't clean.
- [ ] **Step 3:** Record `git rev-parse HEAD` for Senior_Science_Site and Marking_Tools in the task report.

### Task 1: Create Rubric_Generator with the existing code and fixture tests

**Files:**
- Create: `Marking_Tools/Rubric_Generator/` with `builder/` (copied unchanged from `Senior_Science_Site/rubrics/builder/`), `requirements.txt` (openpyxl, PyYAML, pytest), `base-ladder.yaml` (copy of `Senior_Science_Site/rubrics/ladder.yaml`), `README.md` (three lines: what it is, the commands, set up the venv), `tests/conftest.py`, `tests/helpers.py`.
- Move into generator tests: every test file, and every test within a file, that reads **only** `helpers` fixtures and `tmp_path`: `test_checks.py`, `test_model.py`, `test_pages.py`, and the fixture-only tests in `test_site.py`, `test_workbook.py`, `test_front.py` and `test_site_build.py`. **A test that reads anything under the real course folder (`RUBRICS`, `ROOT/'docs'`, real content YAML) stays in the Senior site.**
- Modify: `Marking_Tools/.gitignore`: add `Rubric_Generator/venv/`.

**Interfaces:**
- Produces: `builder.model.LADDER_PATH` now points to `Rubric_Generator/base-ladder.yaml`. Fixture tests use it.

- [ ] **Step 1:** Create the venv: `python -m venv "C:/Code Projects/Marking_Tools/Rubric_Generator/venv"`, then install `-r requirements.txt`.
- [ ] **Step 2:** Copy the files and tests listed above. Point `conftest.py` at the generator folder.
- [ ] **Step 3:** Run `venv/Scripts/python.exe -m pytest -q` in Rubric_Generator. Expected: all pass. Record the count G1.
- [ ] **Step 4:** Commit in Marking_Tools: `git add Rubric_Generator .gitignore` (named paths only), message `Rubric_Generator: copy the rubric tool out of Senior Science Site`.

### Task 2: course.yaml: levels with captions, a course ladder and front-page text

**Files:**
- Create: `Rubric_Generator/builder/course.py`
- Modify: `builder/site.py`, `builder/workbook.py`, `builder/front.py`. Replace every `info['band']` / `levels[key]["band"]` with `caption`.
- Test: `Rubric_Generator/tests/test_course.py`

**Interfaces:**
- Produces:
  ```python
  @dataclass
  class Course:
      dir: Path
      name: str                  # "Physics Year 11", "Design Innovation Technology Stage 5"
      ladder: dict               # {'levels': [{key, name, grade, caption}], 'verbs': {...}}, the shape renderers already use
      front_page: dict | None    # {'intro': str, 'levels': {key: str}}, used by pdf (Task 5)
      site: dict | None          # the old site.yaml contents plus 'docs' (Task 4)
      pdfs: list | None          # [{'name', 'title', 'topics': [paths]}] (Task 5)
  def load_course(course_dir: Path) -> Course   # raises RubricError
  ```
- course.yaml shape:
  ```yaml
  name: Design Innovation Technology Stage 5
  ladder: ladder.yaml            # verbs only, relative to the course folder
  levels:                        # exactly the six keys, in order
    - {key: emerging, name: Emerging, grade: E, caption: Elementary}
    ...
    - {key: extending, name: Extending, grade: A+, caption: Beyond Stage 5}
  front_page: {intro: "...", levels: {emerging: "...", ...}}   # optional
  site: {...}                    # optional
  pdfs: [...]                    # optional
  ```
  `load_course` merges `levels` into the ladder dict under `'levels'`. A `levels:` key inside the course's `ladder.yaml` is an error, to stop two sources.

- [ ] **Step 1: Write failing tests** in `test_course.py`:
  - `test_load_course_merges_levels_into_ladder`: a fixture course gives `course.ladder['levels'][5] == {'key': 'extending', 'name': 'Extending', 'grade': 'A+', 'caption': 'Beyond Stage 5'}` and `course.ladder['verbs']` from its ladder.yaml.
  - `test_missing_level_is_an_error` (Review Focus 3): drop `mastery`, so `RubricError` mentions `mastery`.
  - `test_extra_level_is_an_error`: add `{key: legend,...}`, so `RubricError` mentions `legend`.
  - `test_levels_out_of_order_is_an_error`.
  - `test_ladder_file_with_levels_is_an_error`.
  - `test_print_header_uses_caption`: `site.render_print_html` with captions `Beyond Stage 5` contains `Beyond Stage 5` and no `Band`.
- [ ] **Step 2:** Run them and check they fail.
- [ ] **Step 3:** Implement `load_course`, and rename `band` → `caption` in the renderers. Update `helpers` / fixtures so existing tests build a ladder with `caption`.
- [ ] **Step 4:** Run the full generator suite. Expected: all pass.
- [ ] **Step 5:** Commit (named paths), `Rubric_Generator: course.yaml with level captions and a per-course ladder`.

### Task 3: Optional skills and shared (`also`) content points

**Files:**
- Modify: `builder/model.py` (`_sheet`: `syllabus.get('skills', [])`; a topic sheet's `skills` field optional); `builder/checks.py` (`check_sheet`); `builder/workbook.py` (`_skill_set_problems` and `build_workbook` accept no skills).
- Test: `tests/test_checks.py`, `tests/test_model.py`

**Interfaces:**
- Syllabus section gains optional `also: [point ids]`. A point listed in `also` must be a home point of a *different* section.
- `check_sheet(sheet, syllabus, ladder) -> Report`, same signature. A `covers` id is valid if it's in the section's `points` or `also`. Coverage is required for `points` only.

- [ ] **Step 1: Write failing tests:**
  - `test_also_point_may_be_cited_without_error`
  - `test_also_point_need_not_be_covered`
  - `test_home_point_still_must_be_covered`
  - `test_unknown_also_id_in_syllabus_is_an_error` (Review Focus 2): section `also: [zz-99]`, so a `RubricError`/report error names `zz-99`.
  - `test_also_pointing_at_own_section_is_an_error`
  - `test_covers_unknown_id_names_sheet_and_bullet`: the error text contains `sheet sec / emerging / knowledge / bullet 1` and the id.
  - `test_syllabus_without_skills_loads_topic_sheets`: a syllabus with no `skills` key, and a topic sheet without `skills`/`practicals`.
- [ ] **Step 2:** Run them and check they fail.
- [ ] **Step 3:** Implement. `also` ids are validated once per syllabus, in `checks` or a small `model.validate_syllabus(syllabus) -> list[str]` called by every build path.
- [ ] **Step 4:** Run the full generator suite. Expected: pass.
- [ ] **Step 5:** Commit, `Rubric_Generator: optional skills rubric; sections may cite shared points`.

### Task 4: `rubrics.py` with `site` and `workbook` subcommands

**Files:**
- Create: `Rubric_Generator/rubrics.py`, `builder/publish.py` (the body of the old `build_site.build`, `_validate`, `print_pdf`, `_print_if_changed`, `find_browser`)
- Test: `tests/test_cli.py`, plus the fixture tests moved from `test_site_build.py` (now targeting `publish`)

**Interfaces:**
- `python rubrics.py site <course_dir> [--no-pdf]`. Reads `course.site`, whose keys are the old site.yaml keys plus `docs:` (path relative to the course folder, Physics: `../docs`), `pdf_dir:` (default `downloads/rubrics`) and `hashes:` (default `pdf-hashes.json` in the course folder). `skills` is optional in `site`.
- `python rubrics.py workbook <course_dir> <workbook-name>` reads `<course_dir>/workbooks/<name>.yaml`, exactly as the old `build.py` did.
- `builder.publish.build_site(course: Course, pdf: bool, log) -> list[Path]`
- `builder.publish.print_if_changed(html: str, pdf_path: Path, hashes: dict) -> None`
- `rubrics.main(argv: list[str]) -> int`: 0 on success, 1 with a one-line message on `RubricError`, `PermissionError` or `OSError`. Same messages as the old scripts.
- The year check (11 or 12) and the Year 11 / Year 12 / Skills resource groups stay as they are: they're the Senior site's layout.

- [ ] **Step 1: Write failing tests** in `test_cli.py`:
  - `test_site_build_rewrites_blocks_for_fixture_course`: the old fixture site-build test, run through `rubrics.main(['site', str(course), '--no-pdf'])`, returns 0 and writes the block.
  - `test_site_without_skills_section_builds`
  - `test_unknown_subcommand_prints_usage_and_returns_1`
  - `test_course_dir_without_course_yaml_returns_1_with_message`
  - `test_workbook_subcommand_writes_xlsx`: a fixture workbook definition gives `out/Fixture Rubrics.xlsx`.
- [ ] **Step 2:** Run them and check they fail.
- [ ] **Step 3:** Implement, moving code without rewriting it. Behaviour and messages are unchanged.
- [ ] **Step 4:** Run the full suite. Expected: pass.
- [ ] **Step 5:** Commit, `Rubric_Generator: one command for site and workbook builds, driven by course.yaml`.

### Task 5: `pdf` subcommand for courses without a site, with a front page

**Files:**
- Modify: `builder/site.py` (`render_print_html` gains `front: dict | None = None`), `builder/publish.py`, `rubrics.py`
- Test: `tests/test_pdf.py`

**Interfaces:**
- `python rubrics.py pdf <course_dir>` checks every sheet in every `pdfs:` entry (the same `_validate` as `site`), then writes `<course_dir>/out/<name>.pdf`, using `print_if_changed` with `<course_dir>/pdf-hashes.json`.
- `render_print_html(title, sheets, ladder, intro, front=None) -> str`. When `front` is given, the first `<section>` is a front page: the title, `front['intro']`, then a table with one row per level: name (grade), caption, `front['levels'][key]`. With `front=None` the output is byte-identical to before.
- `builder.publish.build_pdfs(course: Course, log, printer=print_if_changed) -> list[Path]`. `printer` is injectable so tests don't need Chrome.

- [ ] **Step 1: Write failing tests:**
  - `test_print_html_without_front_is_unchanged`: compare against the output of the pre-change function for a fixture. Snapshot the string in the test before editing.
  - `test_front_page_lists_six_levels_with_captions`
  - `test_build_pdfs_validates_before_printing`: a sheet with a deficit word, so `RubricError` and the fake printer is never called.
  - `test_build_pdfs_missing_topic_file_names_it` (Review Focus 4).
  - `test_build_pdfs_writes_one_pdf_per_entry`: fake printer called with `out/<name>.pdf`.
- [ ] **Step 2:** Run them and check they fail.
- [ ] **Step 3:** Implement.
- [ ] **Step 4:** Run the full suite. Expected: pass.
- [ ] **Step 5:** Commit, `Rubric_Generator: PDF-only builds with an optional front page`.

### Task 6: Wire the Senior Science Site to the generator and prove Physics is unchanged

**Files (Senior_Science_Site):**
- Create: `rubrics/course.yaml`: `name: Physics Year 11`, `ladder: ladder.yaml`, `levels` (moved from ladder.yaml, `band` → `caption`, same text), `site:` (the contents of site.yaml plus `docs: ../docs`).
- Modify: `rubrics/ladder.yaml` (remove `levels:`), `rubrics/build.py` and `rubrics/build_site.py` (become shims: find the generator, then call `rubrics.main(['workbook'|'site', <rubrics dir>, *args])`), `rubrics/tests/conftest.py` (put the generator on `sys.path`), `rubrics/DESIGN.md` ("Publishing to the website" section: where the code now lives, and the `RUBRIC_GENERATOR` override).
- Delete: `rubrics/builder/`, `rubrics/site.yaml`, and the test files or tests moved in Task 1.
- Test: `rubrics/tests/test_generator_link.py`

**Interfaces:**
- Shims and conftest share one lookup, defined in the shim module `rubrics/generator_path.py`:
  `find_generator() -> Path`: env `RUBRIC_GENERATOR` if set, else `<Code Projects>/Marking_Tools/Rubric_Generator` (that is, `Path(__file__).resolve().parents[2] / 'Marking_Tools' / 'Rubric_Generator'`). It raises `SystemExit` with the message `Rubric_Generator not found at <path>. Clone Marking_Tools next to this repo, or set RUBRIC_GENERATOR to its folder.` when `rubrics.py` isn't there.

- [ ] **Step 1: Write failing tests** in `test_generator_link.py`:
  - `test_find_generator_uses_env_override`
  - `test_find_generator_missing_gives_one_line_message` (Review Focus 1): env pointed at an empty tmp dir, so `SystemExit` whose text starts `Rubric_Generator not found at`.
- [ ] **Step 2:** Make the changes listed above.
- [ ] **Step 3:** Run `../venv/Scripts/python.exe -m pytest -q` in `Senior_Science_Site/rubrics`. Expected: all pass. Record count S.
- [ ] **Step 4:** Check the count: `S + G_moved ≥ 221 + new tests`, where G_moved is the number of generator tests that came from the Senior site. Report the arithmetic.
- [ ] **Step 5: Physics unchanged.** From `Senior_Science_Site` run `venv/Scripts/python.exe rubrics/build_site.py`, then `git status --short docs rubrics/pdf-hashes.json`. Expected: **empty**. Also run `venv/Scripts/python.exe rubrics/build.py physics-11`. Expected: it writes the xlsx without error (the xlsx isn't kept in step, so its diff doesn't matter).
- [ ] **Step 6:** Commit in Senior_Science_Site (named paths, including deletions), `Rubrics: tool code moved to Marking_Tools/Rubric_Generator; course.yaml`.
- [ ] **Step 7:** Add one line to `UDL-Marks-DB/docs/superpowers/specs/2026-12-13-rubric-suite-roadmap.md`: "2026-12-14: rubric tool moved to Marking_Tools/Rubric_Generator; each course's content folder (Senior_Science_Site/rubrics, DIT_Rubrics) is the master for that course." Commit in UDL-Marks-DB.

### Task 7: DIT course folder, ready for sheets

**Files (`C:\Code Projects\DIT_Rubrics`, which becomes a git repo):**
- Create: `.gitignore` (`out/`, `__pycache__/`), `course.yaml`, `ladder.yaml`, `syllabus/dit-5.yaml`, `content/dit-5/.gitkeep`, `tests/conftest.py` (generator on path, same lookup as Task 6: env `RUBRIC_GENERATOR` or `../Marking_Tools/Rubric_Generator`), `tests/test_syllabus.py`, `README.md` (the commands: `"C:/Code Projects/Marking_Tools/Rubric_Generator/venv/Scripts/python.exe" "C:/Code Projects/Marking_Tools/Rubric_Generator/rubrics.py" pdf .`, and running the tests with the generator venv).

**Values pinned by the spec:**
- `course.yaml` levels:

  | key | name | grade | caption |
  |---|---|---|---|
  | emerging | Emerging | E | Elementary |
  | developing | Developing | D | Basic |
  | competent | Competent | C | Sound |
  | proficient | Proficient | B | Thorough |
  | mastery | Mastery | A | Extensive |
  | extending | Extending | A+ | Beyond Stage 5 |

- `front_page.levels`: the "Grade-scale words" column of the level table in `notes/content-map.md`. `intro` is the Physics INTRO sentence, reworded for projects: read across, the level where most statements are true is where you are now, the level to its right is your next step, and a tick isn't a mark.
- `syllabus/dit-5.yaml`: `course: Design Innovation Technology`, `stage: 5`, 11 sections. Section ids and titles:
  - `wor-practice`: *Designers and design practice*
  - `wor-responsibilities`: *Responsibilities, ethics and sustainability*
  - `wor-innovation`: *Innovation and enterprise*

  These three are all outcome `DIT5-WOR-01`. Then `usr`, `com`, `saf`, `dep`, `mat`, `use`, `evl`, `ivt`, each with its outcome code and statement from the syllabus. `points` = the home points for that section from `content-map.md` (WOR topics per Q1's lists), with `id` and `text` exactly as in the map. `also` = the "Also fed by" ids. For WOR, the outcome's also-points go to one topic each: `wor-innovation` gets dp-08, ie-03, ie-12, ie-13; `wor-responsibilities` gets inv-06, idg-08, at-06. No `skills` key.
- `ladder.yaml`: `verbs:` = a copy of `Rubric_Generator/base-ladder.yaml` verbs, plus the design verbs for both rows: application gets `sketch, prototype, model, construct, refine, test, critique, annotate, generate, iterate, pitch, specify`, and knowledge gets `critique` at mastery. Place each verb at the level it first fits; the warning check flags misplacements later.
- `pdfs:` one entry: `{name: dit-stage5-outcome-rubrics, title: "Design Innovation Technology Stage 5: Outcome Rubrics", topics: []}`. Topics are added as sheets are written (follow-on plan).

- [ ] **Step 1: Write failing tests** in `tests/test_syllabus.py`:
  - `test_69_points_each_home_exactly_once` (Review Focus 5): collect every `points` id across sections, so there are 69 ids with no duplicates.
  - `test_wor_split_into_three_sections_with_20_points`: the three `wor-*` sections share outcome `DIT5-WOR-01` and hold 8 + 8 + 4 points.
  - `test_home_point_counts_match_content_map`: usr 6, com 9, saf 4, dep 6, mat 3, use 1, evl 14, ivt 6.
  - `test_every_also_id_is_a_home_point_elsewhere`
  - `test_course_loads`: `load_course(DIT_Rubrics)` succeeds, and the extending caption is `Beyond Stage 5`.
  - `test_no_physics_wording`: `course.yaml` + `front_page` text contain none of `HSC`, `Band`, `Working scientifically`, `60%`.
- [ ] **Step 2:** Run them (`<generator venv>/python.exe -m pytest -q` in DIT_Rubrics) and check they fail.
- [ ] **Step 3:** Write the files.
- [ ] **Step 4:** Run the tests. Expected: all pass.
- [ ] **Step 5:** Run `git init`, add the files, including the existing `DESIGN.md`, `notes/`, `plans/`. Commit `DIT rubrics: course set up; content map as syllabus data`.
