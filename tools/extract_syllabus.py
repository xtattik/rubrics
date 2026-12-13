"""Write rubrics/syllabus/physics-11.yaml, the content points the rubrics must cover.

    venv/Scripts/python.exe rubrics/tools/extract_syllabus.py --docx "<path to the NESA Physics syllabus .docx>"

- The 11 topic sections come from the "Syllabus mapping" box on each Year 11 Physics page of the site
  (NESA's wording, verbatim, formulas included), so the rubrics and the site can never disagree.
- The 7 Working scientifically skills come from the NESA syllabus document (they are not on the site in this form).
  Without --docx the skills already in the file are kept.
"""
import argparse
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / 'rubrics' / 'syllabus' / 'physics-11.yaml'

# id, point prefix, page under docs/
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
HEADER = re.compile(r'\*\*(PY-11-\d\d) — (.+?)\.\*\* Focus area: .+? — \*(.+?)\*\.')


def topics(root=ROOT):
    sections = []
    for section_id, prefix, page in SECTIONS:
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
            'id': section_id, 'title': header[3], 'outcome': header[1], 'outcome_text': header[2], 'page': page,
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


def write(root=ROOT, docx=None):
    old = yaml.safe_load(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    data = {'course': 'Physics', 'year': 11, 'sections': topics(root),
            'skills': skills(docx) if docx else old.get('skills', [])}
    text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=10000)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('# Generated by rubrics/tools/extract_syllabus.py. Do not edit by hand.\n' + text, encoding='utf-8', newline='\n')
    return OUT


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser()
    parser.add_argument('--docx', type=Path)
    args = parser.parse_args()
    print(write(docx=args.docx))
