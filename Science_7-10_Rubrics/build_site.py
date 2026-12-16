"""Write a stage's Rubrics page on its website, and copy the rubric PDFs there.

    python build_site.py stage-4 "C:/Code Projects/stage-4-science-site"
    python build_site.py stage-5 "C:/Code Projects/stage-5-science-site"

Run `rubrics.py pdf <stage>` first, so out/ holds the current PDFs. The page is rewritten whole
from <stage>/site.yaml, so running this twice changes nothing. Needs Marking_Tools/Rubric_Generator
next to this folder, or its folder in RUBRIC_GENERATOR.
"""
import dataclasses
import os
import shutil
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
GENERATOR = Path(os.environ.get('RUBRIC_GENERATOR') or HERE.parent / 'Marking_Tools' / 'Rubric_Generator')


def main(stage, site_root):
    sys.path.insert(0, str(GENERATOR))
    from builder import course as course_mod, model, site

    course_dir = HERE / stage
    course = course_mod.load_course(course_dir)
    cfg = yaml.safe_load((course_dir / 'site.yaml').read_text(encoding='utf-8'))
    docs = Path(site_root) / 'docs'
    page = docs / cfg['page']
    pdf_dir = docs / cfg['pdf_dir']

    # Every sheet named in site.yaml, loaded from the syllabus its PDF entry uses.
    sheets, pdfs = {}, []
    for entry in course.pdfs:
        syllabus = yaml.safe_load((course_dir / 'syllabus' / f"{entry['syllabus']}.yaml").read_text(encoding='utf-8'))
        for rel in entry['topics']:
            sheet = model.load_sheet(course_dir / rel, syllabus)
            # The outcome code goes in the box title, for teachers.
            sheets[sheet.id] = dataclasses.replace(sheet, title=f'{sheet.title} ({sheet.outcome})')
        pdfs.append((entry['title'], entry['name'] + '.pdf'))
    named = [sid for group in cfg['groups'] for sid in group['sheets']]
    missing = [sid for sid in named if sid not in sheets]
    unused = [sid for sid in sheets if sid not in named]
    if missing or unused:
        sys.exit(f'site.yaml: unknown sheets {missing}; sheets not on the page {unused}')

    pdf_dir.mkdir(parents=True, exist_ok=True)
    for _title, name in pdfs:
        shutil.copyfile(course_dir / 'out' / name, pdf_dir / name)
    rel_pdf = os.path.relpath(pdf_dir, page.parent).replace(os.sep, '/')

    stage_no = stage.split('-')[-1]
    lines = [
        '# Rubrics', '',
        f'These rubrics describe what you can do in each Stage {stage_no} science topic, across all the work you do in it: '
        'practical work, models, tests and written tasks.', '',
        'Open a topic and read the levels from left to right, starting at Emerging. The level where most of the statements '
        'are true for you is where you are now, and the next level is your next step. A tick on a rubric is not a mark.', '',
    ]
    lines += [f'[{title} (PDF)]({rel_pdf}/{name}){{ .md-button }}' for title, name in pdfs]
    lines.append('')
    for group in cfg['groups']:
        lines += [f"## {group['name']}", '']
        lines.append(site.render_sheets_markdown([sheets[sid] for sid in group['sheets']], course.ladder).rstrip('\n'))
        lines.append('')
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print(f'wrote {page} and {len(pdfs)} PDFs in {pdf_dir}')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
