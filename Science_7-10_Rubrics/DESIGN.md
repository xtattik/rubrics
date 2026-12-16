# Science Stage 4 and Stage 5 outcome rubrics: design

Date: 14 December 2026. Status: **first full draft, all sheets written.** Nathan approved the sample (Stage 4, Changing Earth) and the topic split on 14 December 2026, noting that thin sheets can be merged later if they look odd.

Items marked **(guess)** are my calls and need Nathan's yes or no. Everything else follows his request of 14 December 2026 or the DIT and Physics designs he has already approved.

## 1. What this replaces

The old Stage 4 and Stage 5 science rubrics (`Marking_Tools/Rubric_Marking_Tool/program/original rubrics/`) have one rubric per outcome, terse dot points ("Identifies...", "Cannot identify variables"), grade headers E to A++, and some outcomes that bundle unrelated mini topics. *Change* (SC4-CHG-01) is the clearest case: energy transfer, chemical change and plate tectonics on one sheet.

The new rubrics follow the Stage 6 Physics and DIT design:

- **Six levels with names:** Emerging (E), Developing (D), Competent (C), Proficient (B), Mastery (A), and Beyond Stage 4 or Beyond Stage 5 (A+).
- **Captions from the Common Grade Scale** (Elementary, Basic, Sound, Thorough, Extensive), as in DIT, because Stage 4 and 5 report on the grade scale, not HSC bands.
- **Positive "I can…" bullets**, 3 to 4 per cell, two rows: Knowledge and understanding, and Application.
- **One sheet per topic, not per outcome.** Each focus area is split into topic sheets that each hold one connected idea. Reporting still rolls up to the outcome, the same way DIT's three WOR sheets roll up to WOR.
- **Every content point covered** on its home sheet, with the syllabus point as written sitting at Competent.
- Built with `Marking_Tools/Rubric_Generator`, so the same checks (wording, coverage, verb ladder) and the same PDF layout apply.

## 2. Folder layout **(guess)**

```
Science_7-10_Rubrics/
  DESIGN.md, LANGUAGE-GUIDE.md      this file and the wording rules (shared by both stages)
  ladder.yaml                       verb ladder, shared by both stages
  stage-4/  course.yaml, syllabus/science-4.yaml, content/science-4/<sheet>.yaml, out/
  stage-5/  the same, for Stage 5
  notes/    the syllabus content as copied from the NESA website
```

Two course folders because the A+ level is labelled differently (Beyond Stage 4, Beyond Stage 5). It sits beside `DIT_Rubrics` with no git repo yet. It could move into `Stage-4-Science-Site` and `stage-5-science-site` later, the way the Stage 6 rubrics live in the Senior Science Site.

## 3. Proposed topic sheets

Content points are copied word for word from the NESA syllabus website (14 Dec 2026; source text in `notes/`). Point ids are the focus area prefix and the point's position in the syllabus, which match the codes in `Stage-4-Science-Site/audit/syllabus-content.md` and `stage-5-science-site/specs/stage-5-syllabus-map.md` (except Data science 2, where the site map merged two points). Formulas the web page shows as images (F = mg, density, V = IR, v = fλ, v = d/t, a = Δv/t, F = ma) were typed back in.

### Stage 4: 19 topic sheets (was 8 rubrics)

| Outcome | Old rubric | New sheets (content points) |
|---|---|---|
| SC4-OTU-01 | Observing Universe | **How scientists observe and measure** (OTU-01 to 12) · **The Sun, Earth and Moon** (OTU-13 to 19) |
| SC4-FOR-01 | Forces | **Forces, gravity and weight** (FOR-01 to 09) · **Magnets and electromagnets** (FOR-10 to 13, 19) · **Simple machines** (FOR-14 to 18) |
| SC4-CLS-01 | Cells and Classification | **Classifying living things** (CC-01 to 07, 19) · **Cells** (CC-08 to 18) |
| SC4-SOL-01 | Solutions and Mixtures | **States of matter and properties of water** (SM-01 to 07) · **Solutions** (SM-08 to 12) · **Mixtures and separating them** (SM-13 to 19) |
| SC4-LIV-01 | Living Systems | **Organ systems in animals and plants** (LS-01 to 08) · **Ecosystems** (LS-09 to 15) |
| SC4-PRT-01 | Atomic Structure / Periodic Table | **Atoms and the periodic table** (PT-04 to 12, 14, 15) · **Properties and uses of elements and compounds** (PT-01 to 03, 13, 16) |
| SC4-CHG-01 | Change | **Energy transfer and transformation** (CH-01 to 07, 21) · **Physical and chemical change** (CH-08 to 11) · **Changing Earth** (CH-12 to 20) ← sample |
| SC4-DA1-01 | Data Science | **Data and scientific inquiry** (DS-01 to 04, 11 to 13) · **Scientific models** (DS-05 to 10, 14) |

### Stage 5: 23 topic sheets (was 10 rubrics)

| Outcome | New sheets (content points) |
|---|---|
| SC5-EGY-01 | **Energy conservation and efficiency** (EGY-01 to 03) · **Electrical circuits** (EGY-07 to 12) · **Energy sources and the future** (EGY-04 to 06, 13 to 16) |
| SC5-DIS-01 | **Coordination and homeostasis** (DIS-01 to 05) · **Disease and how it spreads** (DIS-06 to 10) · **Immunity and preventing disease** (DIS-11 to 17) |
| SC5-MAT-01 | **Earth's resources** (MAT-01 to 04) · **Atoms, bonding and formulas** (MAT-05 to 11) · **Hydrocarbons** (MAT-12 to 17) · **Polymers and plastics** (MAT-18 to 23) |
| SC5-ENV-01 | **Climate and climate change** (ENV-03 to 12) · **Sustainability, pollution and recycling** (ENV-01, 02, 13 to 18) |
| SC5-GEV-01 | **Evolution and natural selection** (GEV-13 to 16) |
| SC5-GEV-02 | **DNA and inheritance** (GEV-01 to 09) · **Genetic technologies** (GEV-10 to 12, 17) |
| SC5-RXN-01 | **Chemical reactions and equations** (RXN-01 to 09, 19) · **Nuclear reactions** (RXN-12 to 18) |
| SC5-RXN-02 | **Rates of reaction** (RXN-10, 11) |
| SC5-WAM-01 | **Waves and the electromagnetic spectrum** (WAM-01 to 07, 17) · **Sound and light** (WAM-08 to 16) |
| SC5-WAM-02 | **Motion and Newton's laws** (WAM-18 to 25) |
| SC5-DA2-01 | **Evaluating claims: evidence and pseudoscience** (DA2-01 to 11) · **Big data** (DA2-12 to 19) |

### Working scientifically

One sheet per Working scientifically outcome (WS-01 to WS-08) in each stage, eight per stage, with the content points grouped exactly as the syllabus groups them. Each stage prints two PDFs: the topic rubrics and the Working scientifically rubrics.

### Which outcome each Stage 5 sheet reports to

The syllabus pages do not label points with GEV-01/02, RXN-01/02 or WAM-01/02, so I matched them by the outcome wording **(guess, check)**: DNA, inheritance and genetic technologies to GEV-02 and evolution to GEV-01; rates to RXN-02 and everything else in Reactions (including nuclear) to RXN-01; waves, sound and light to WAM-01 and motion (with the "in context" argument) to WAM-02.

## 4. Still open

1. **Thin sheets.** Rates of reaction (2 points), Energy conservation and efficiency (3) and Evolution (4) are small. Merge them if they look odd in use.
2. **Outcome matching** for the Stage 5 GEV, RXN and WAM sheets (see above).
3. **Marking tool.** The Rubric_Marking_Tool still loads the old S4/S5 datasets. Exporting the new rubrics into its format is a later step.
4. **Beyond Stage 4/5** bullets are my own picks of next-stage content (for example radioactive dating on Changing Earth). Worth a skim.
