"""Write syllabus/physics-11.yaml and physics-12.yaml, the content points the rubrics must cover.

    python Science_11-12_Rubrics/tools/extract_syllabus.py --docx "<path to the NESA Physics syllabus .docx>"
    python Science_11-12_Rubrics/tools/extract_syllabus.py --year 12
    python Science_11-12_Rubrics/tools/extract_syllabus.py --course chemistry [--year 12]

- The topic sections come from the "Syllabus mapping" box on each Physics page of the site
  (NESA's wording, verbatim, formulas included), so the rubrics and the site can never disagree.
- The 7 Working scientifically skills come from the NESA syllabus document (they are not on the site in this form).
  Without --docx the skills already in the file are kept. They are the same in both years (PY-11WS-0n / PY-12WS-0n),
  so physics-12.yaml copies them from physics-11.yaml.
"""
import argparse
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

RUBRICS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RUBRICS))
from site_path import find_site  # noqa: E402

ROOT = find_site()  # the senior science website: its pages hold the Syllabus mapping boxes
SYLLABUS_DIR = RUBRICS / 'syllabus'
OUT = SYLLABUS_DIR / 'physics-11.yaml'

# id, point prefix, page under docs/ (and, optionally, a sheet title when the page is only part of a NESA focus area)
SECTIONS = [
    ('quantities-of-motion', 'qm', 'year11-physics/fundamentals-of-mechanics/quantities-of-motion.md'),
    ('motion-relationships', 'mr', 'year11-physics/fundamentals-of-mechanics/motion-relationships.md'),
    ('forces-and-motion', 'fm', 'year11-physics/fundamentals-of-mechanics/forces-and-motion.md'),
    ('motion-on-inclined-planes', 'ip', 'year11-physics/fundamentals-of-mechanics/motion-on-inclined-planes.md'),
    ('momentum-and-energy', 'me', 'year11-physics/fundamentals-of-mechanics/momentum-and-energy.md'),
    ('wave-properties', 'wp', 'year11-physics/waves/wave-properties.md'),
    ('light-and-sound', 'ls', 'year11-physics/waves/light-and-sound.md'),
    ('wave-behaviours', 'wb', 'year11-physics/waves/wave-behaviours.md'),
    ('electrostatics', 'es', 'year11-physics/electricity-and-magnetism/electrostatics.md'),
    ('electric-circuits', 'ec', 'year11-physics/electricity-and-magnetism/electric-circuits.md'),
    ('magnetism', 'em', 'year11-physics/electricity-and-magnetism/magnetism.md'),
]
SECTIONS_12 = [
    ('projectile-motion', 'pm', 'year12-physics/advanced-mechanics/projectile-motion.md'),
    ('circular-motion', 'cm', 'year12-physics/advanced-mechanics/circular-motion.md'),
    ('motion-in-gravitational-fields', 'gf', 'year12-physics/advanced-mechanics/motion-in-gravitational-fields.md'),
    # NESA lists these points at the end of Circular motion; the site (and so the rubrics) give them their own page.
    ('orbital-energy', 'oe', 'year12-physics/advanced-mechanics/orbital-energy.md', 'Orbital energy'),
    ('charged-particles-in-fields', 'cp', 'year12-physics/electromagnetism/charged-particles-in-fields.md'),
    ('motor-effect', 'mo', 'year12-physics/electromagnetism/motor-effect.md'),
    ('electromagnetic-induction', 'ei', 'year12-physics/electromagnetism/electromagnetic-induction.md'),
    ('applications-of-induction', 'ai', 'year12-physics/electromagnetism/applications-of-induction.md'),
    ('electromagnetic-waves', 'ew', 'year12-physics/nature-of-light/electromagnetic-waves.md'),
    ('wave-model-of-light', 'wl', 'year12-physics/nature-of-light/wave-model-of-light.md'),
    ('quantum-model-of-light', 'ql', 'year12-physics/nature-of-light/quantum-model-of-light.md'),
    ('special-relativity', 'sr', 'year12-physics/nature-of-light/special-relativity.md'),
    ('modelling-the-atom', 'ma', 'year12-physics/matter-energy-and-the-cosmos/modelling-the-atom.md'),
    ('radioactivity', 'ra', 'year12-physics/matter-energy-and-the-cosmos/radioactivity.md'),
    ('nuclear-energy', 'ne', 'year12-physics/matter-energy-and-the-cosmos/nuclear-energy.md'),
    ('astrophysics', 'ap', 'year12-physics/matter-energy-and-the-cosmos/astrophysics.md'),
]
CHEMISTRY_11 = [
    ('separation-of-mixtures', 'sm', 'chemistry/year-11/properties-and-structure-of-matter/separation-of-mixtures.md'),
    ('atomic-structure', 'as', 'chemistry/year-11/properties-and-structure-of-matter/atomic-structure-and-electron-configuration.md'),
    ('periodic-trends', 'pt', 'chemistry/year-11/properties-and-structure-of-matter/patterns-and-trends-in-the-periodic-table.md'),
    ('chemical-bonding', 'cb', 'chemistry/year-11/properties-and-structure-of-matter/chemical-bonding.md'),
    ('conservation-of-mass', 'cm', 'chemistry/year-11/quantitative-chemistry/conservation-of-mass.md'),
    ('mole-concept', 'mc', 'chemistry/year-11/quantitative-chemistry/mole-concept.md'),
    ('measures-of-concentration', 'mm', 'chemistry/year-11/quantitative-chemistry/measures-of-concentration.md'),
    ('properties-of-gases', 'pg', 'chemistry/year-11/quantitative-chemistry/properties-of-gases.md'),
    ('classifying-reactions', 'cr', 'chemistry/year-11/chemical-reactions/classifying-chemical-reactions.md'),
    ('rates-of-reactions', 'rr', 'chemistry/year-11/chemical-reactions/rates-of-reactions.md'),
    ('energy-changes', 'en', 'chemistry/year-11/chemical-reactions/energy-changes.md'),
]
# Several Year 12 Chemistry pages split one NESA focus area section, so they carry their own sheet title.
CHEMISTRY_12 = [
    ('dynamic-equilibrium', 'de', 'chemistry/year-12/equilibrium/dynamic-equilibrium.md'),
    ('factors-affecting-equilibrium', 'fe', 'chemistry/year-12/equilibrium/factors-that-affect-equilibrium.md'),
    ('equilibrium-constant', 'ek', 'chemistry/year-12/equilibrium/calculating-the-equilibrium-constant.md'),
    ('solution-equilibria', 'se', 'chemistry/year-12/equilibrium/solution-equilibria.md'),
    ('properties-of-acids-and-bases', 'ab', 'chemistry/year-12/acid-base-reactions/properties-of-acids-and-bases.md'),
    ('bronsted-lowry-and-ph', 'bl', 'chemistry/year-12/acid-base-reactions/bronsted-lowry-and-ph.md', 'Brønsted–Lowry theory and pH'),
    ('acid-strength-and-buffers', 'sb', 'chemistry/year-12/acid-base-reactions/acid-strength-and-buffers.md', 'Acid strength and buffers'),
    ('quantitative-analysis', 'qa', 'chemistry/year-12/acid-base-reactions/quantitative-analysis.md'),
    ('hydrocarbons', 'hc', 'chemistry/year-12/organic-chemistry/hydrocarbons.md'),
    ('alcohols', 'al', 'chemistry/year-12/organic-chemistry/alcohols.md'),
    ('organic-acids', 'oa', 'chemistry/year-12/organic-chemistry/organic-acids.md'),
    ('esters', 'es', 'chemistry/year-12/organic-chemistry/esters.md'),
    ('organic-spectroscopy', 'os', 'chemistry/year-12/applying-chemical-ideas/organic-spectroscopy.md', 'Spectroscopy of organic compounds'),
    ('petroleum-and-polymers', 'pp', 'chemistry/year-12/applying-chemical-ideas/petroleum-and-polymers.md', 'Petroleum and polymers'),
    ('metals-and-elemental-analysis', 'me', 'chemistry/year-12/applying-chemical-ideas/metals-and-elemental-analysis.md', 'Metal ores and elemental analysis'),
    ('redox-and-galvanic-cells', 'rg', 'chemistry/year-12/applying-chemical-ideas/redox-and-galvanic-cells.md', 'Redox and galvanic cells'),
]
COURSES = {('physics', 11): SECTIONS, ('physics', 12): SECTIONS_12, ('chemistry', 11): CHEMISTRY_11, ('chemistry', 12): CHEMISTRY_12}
HEADER = re.compile(r'\*\*([A-Z]{2}-1[12]-\d\d) — (.+?)\.\*\* Focus area: .+? — \*(.+?)\*(?: \([^)]*\))?\.')


def topics(root=ROOT, year=11, course='physics'):
    sections = []
    for section_id, prefix, page, *title in COURSES[(course, year)]:
        lines = (Path(root) / 'docs' / page).read_text(encoding='utf-8').split('\n')
        start = next(i for i, line in enumerate(lines) if line.strip() == '??? note "Syllabus mapping"')
        header, points = None, []
        for line in lines[start + 1:]:
            if line.strip() and not line.startswith('    '):
                break
            if header is None and HEADER.search(line):
                header = HEADER.search(line)
            elif line.startswith('    - '):
                points.append(line[6:].strip())
        if header is None:
            raise SystemExit(f'{page}: no outcome line found in the Syllabus mapping box')
        sections.append({
            'id': section_id, 'title': title[0] if title else header[3], 'outcome': header[1], 'outcome_text': header[2], 'page': page,
            'points': [{'id': f'{prefix}-{n:02d}', 'text': text} for n, text in enumerate(points, start=1)],
        })
    return sections


W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def _paragraphs(docx):
    root = ET.fromstring(zipfile.ZipFile(docx).read('word/document.xml'))
    for p in root.iter(W + 'p'):
        style = p.find(W + 'pPr/' + W + 'pStyle')
        text = ''
        for run in p.iter(W + 'r'):
            raised = run.find(W + 'rPr/' + W + 'vertAlign')
            piece = ''.join(t.text or '' for t in run.iter(W + 't'))
            text += ('^' + piece) if piece and raised is not None and raised.get(W + 'val') == 'superscript' else piece
        if text.strip():
            yield (style.get(W + 'val') if style is not None else ''), text.strip()


def skills(docx):
    paragraphs = list(_paragraphs(docx))
    year11 = next(i for i, (s, t) in enumerate(paragraphs) if s == 'Heading2' and t == 'Outcomes and content for Year 11')
    block = []
    for style, text in paragraphs[year11 + 1:]:
        if style == 'Heading3' and text != 'Working scientifically':
            break
        block.append((style, text))
    outcomes = {}
    for style, text in block:
        found = re.match(r'(.+) (PY-11WS-0\d)$', text)
        if style == 'ListParagraph' and found:
            outcomes[found[2]] = found[1]
    result, current = [], None
    content = False
    for style, text in block:
        if style == 'Heading4':
            content = text == 'Content'
        elif content and style == 'Heading5':
            current = {'title': text, 'points': []}
            result.append(current)
        elif content and style == 'ListParagraph' and current is not None:
            current['points'].append(text)
    out = []
    for n, skill in enumerate(result, start=1):
        code = f'PY-11WS-0{n}'
        out.append({
            'id': re.sub(r'[^a-z0-9]+', '-', skill['title'].lower()).strip('-'), 'title': skill['title'], 'code': code,
            'code12': code.replace('11', '12'), 'statement': outcomes[code],
            'points': [{'id': f'ws{n}-{k:02d}', 'text': t} for k, t in enumerate(skill['points'], start=1)],
        })
    return out


def write(root=ROOT, docx=None, year=11, course='physics'):
    out = SYLLABUS_DIR / f'{course}-{year}.yaml'
    old = yaml.safe_load(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    if (course, year) == ('physics', 11):
        ws = skills(docx) if docx else old.get('skills', [])
    else:
        # The Working scientifically skills are the same in both years and, word for word, in Chemistry;
        # only the outcome codes differ (CH-11WS-01 for PY-11WS-01).
        prefix = {'physics': 'PY', 'chemistry': 'CH'}[course]
        ws = [dict(s, code=s['code'].replace('PY', prefix), code12=s['code12'].replace('PY', prefix)) for s in old.get('skills', [])]
    data = {'course': course.capitalize(), 'year': year, 'sections': topics(root, year, course), 'skills': ws}
    text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10000)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('# Generated by Science_11-12_Rubrics/tools/extract_syllabus.py. Do not edit by hand.\n' + text, encoding='utf-8', newline='\n')
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser()
    parser.add_argument('--docx', type=Path)
    parser.add_argument('--year', type=int, choices=[11, 12], default=11)
    parser.add_argument('--course', choices=['physics', 'chemistry'], default='physics')
    args = parser.parse_args()
    print(write(docx=args.docx, year=args.year, course=args.course))
