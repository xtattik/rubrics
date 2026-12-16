# Rubrics (work in progress)

Private working repo for rubric development, so the drafts stay in sync between home and work.
Once final versions are on the school servers this repo can be archived or deleted.

| Folder | What it holds |
|---|---|
| `Science_7-10_Rubrics/` | Science Stage 4 and Stage 5 outcome rubrics (course folders `stage-4/`, `stage-5/`, shared ladder and language guide) |
| `Maths_7-10_Rubrics/` | Mathematics Stage 4 outcome rubrics (Stage 5 not started) |
| `Science_11-12_Rubrics/` | Stage 6 Physics and Chemistry, Years 11 and 12 (moved from `senior_science_website/rubrics`, history kept) |
| `DIT_Rubrics/` | Design and Innovation Technology Stage 5 rubrics (history kept from its old local repo) |

Each course folder is built with `marking-tools/Rubric_Generator`. Built PDFs are kept in each `out/` folder (Stage 6 PDFs go straight into the senior science website).

`Science_11-12_Rubrics/build_site.py` writes the Stage 6 rubric blocks and PDFs into the senior science website,
so keep that repo cloned next to this one (`C:\Code Projects\Senior_Science_Site`), or set `SENIOR_SITE` to it.
After a build, commit the changed pages and PDFs in the site repo.

**If you're finished with this repo, archive it on GitHub rather than deleting it,** unless the Stage 6 source has a new home:
the senior science website no longer holds it.

## Daily use

- Before you start: `git pull` (or run `C:\Code Projects\pull-all.bat`, which pulls every repo).
- When you finish: `git add -A`, `git commit -m "what changed"`, `git push`.
