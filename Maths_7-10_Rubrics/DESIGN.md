# Mathematics Stage 4 outcome rubrics: design

Date: 15 December 2026. Status: **full first draft, all sheets written** (nathan approved the plan on 15 December 2026).

## What this replaces

The old Stage 4 Maths rubrics in `Marking_Tools/Rubric_Marking_Tool/program/datasets/dataMathS4.js` (dataset `math-s4`): 16 rubrics, one per outcome, already on the Mathematics K–10 (2022) codes, with E to A++ paragraphs in two rows (Knowledge & Skills, Problem Solving & Application). They had no rubric for **Computation with integers (MA4-INT-C-01)**.

The new rubrics follow the Science 7–10, Stage 6 and DIT design:

- **Six levels:** Emerging, Developing, Competent, Proficient, Mastery, Beyond Stage 4. Grade letters and Common Grade Scale captions stay in `course.yaml` for teachers and the marks tools, and are not printed.
- **Positive "I can…" bullets**, 3 to 4 per cell.
- **Two rows named after Working mathematically:** Understanding and fluency (`knowledge`) and Problem solving and reasoning (`application`), set by `rows:` in `course.yaml`.
- **Every content point covered**, with the syllabus point as written sitting at Competent.
- Built with `Marking_Tools/Rubric_Generator`; `rubrics.py library stage-4` writes `mathematics-stage-4.json` for the Rubric Tool Suite and marks database.

## Sheets (18, reporting to 17 outcomes)

One sheet per focus area, in syllabus order. Maths focus areas already hold one connected idea each, so only the largest is split.

| Outcome | Sheet | Points |
|---|---|---|
| MA4-INT-C-01 | Computation with integers (new) | 12 |
| MA4-FRC-C-01 | Fractions, decimals and percentages: equivalence and order | 22 |
| MA4-FRC-C-01 | Fractions, decimals and percentages: calculating and percentages | 18 |
| MA4-RAT-C-01 | Ratios and rates | 14 |
| MA4-ALG-C-01 | Algebraic techniques | 16 |
| MA4-IND-C-01 | Indices | 16 |
| MA4-EQU-C-01 | Equations | 10 |
| MA4-LIN-C-01 | Linear relationships | 14 |
| MA4-LEN-C-01 | Length | 10 |
| MA4-PYT-C-01 | Right-angled triangles (Pythagoras' theorem) | 7 |
| MA4-ARE-C-01 | Area | 13 |
| MA4-VOL-C-01 | Volume | 13 |
| MA4-ANG-C-01 | Angle relationships | 16 |
| MA4-GEO-C-01 | Properties of geometrical figures | 12 |
| MA4-DAT-C-01 | Data classification and visualisation | 13 |
| MA4-DAT-C-02 | Data analysis | 15 |
| MA4-PRO-C-01 | Probability | 11 |
| MAO-WM-01 | Working mathematically | 3 |

Content points are copied from the NESA syllabus website (15 Dec 2026) into `stage-4/syllabus/mathematics-4.yaml`, with the syllabus heading each sits under as `group`. Formulas shown with MathJax were typed back in as plain text (A = ½bh, l = θ/360 × 2πr...).

## Still open

1. **Working mathematically.** NESA has one overarching WM outcome and says it is assessed together with the content outcomes. The sheet's points are the outcome's 3 parts. Use it across a unit or the year, or drop it if the faculty prefers WM only inside the content rubrics.
2. **Fractions split.** Two sheets, both reporting to MA4-FRC-C-01. Merge back if teachers prefer one.
3. **Beyond Stage 4** bullets are my picks of Stage 5 Core and Paths content (surds, simultaneous equations, trigonometry...). Worth a skim by a maths teacher.
4. **Ladder.** `ladder.yaml` started from the science ladder and was extended with the maths verbs used here; procedural verbs (solve, simplify) sit at several levels because the step in maths is mostly problem complexity and independence.
5. Stage 5 Mathematics (Core and Paths) is not written yet.
