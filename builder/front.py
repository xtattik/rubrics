"""The three front sheets: Read me, Language guide and Outcomes."""
import math
from pathlib import Path

import yaml
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.pagebreak import Break
from openpyxl.worksheet.properties import PageSetupProperties

from builder.model import LEVELS, RubricError
from builder.style import BORDER, INK, LEVEL_FILLS


def load_front(path):
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding='utf-8'))
    except (OSError, yaml.YAMLError) as exc:
        raise RubricError(f'sheet front: could not read {path.name} ({exc})') from None
    if not isinstance(data, dict):
        raise RubricError('sheet front: the file must hold a mapping')
    readme = data.get('readme')
    if not isinstance(readme, dict) or not readme.get('paragraphs'):
        raise RubricError('sheet front: readme needs a list of paragraphs')
    for p in readme['paragraphs']:
        if not (isinstance(p, dict) and p.get('heading') and p.get('text')):
            raise RubricError('sheet front: every readme paragraph needs a heading and text')
    levels = data.get('levels')
    if not isinstance(levels, dict):
        raise RubricError('sheet front: levels must give a description for each level')
    for key in LEVELS:
        if not levels.get(key):
            raise RubricError(f"sheet front: levels is missing level '{key}'")
    language = data.get('language')
    if not isinstance(language, dict) or not language.get('rules'):
        raise RubricError('sheet front: language needs rules')
    for name in ('knowledge', 'application'):
        items = language.get(name)
        if not isinstance(items, list) or [i.get('level') for i in items if isinstance(i, dict)] != LEVELS:
            raise RubricError(f'sheet front: the {name} ladder needs one row for each of the six levels, in order')
        for item in items:
            if not (item.get('move') and item.get('stems')):
                raise RubricError(f"sheet front: the {name} ladder row for {item['level']} needs a move and stems")
    return data


def _height(values_and_widths, size=10):
    lines = max(max(1, math.ceil(len(str(v)) / (w * 1.05))) for v, w in values_and_widths if v is not None)
    return lines * (size + 3.5) + 6


def _page(ws, widths):
    for letter, width in widths.items():
        ws.column_dimensions[letter].width = width
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.oddHeader.center.text = ws.title
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = 0.8
    ws.page_margins.bottom = 0.6
    ws.page_margins.header = 0.3
    ws.sheet_view.zoomScale = 90


def _put(ws, row, col, value, widths, bold=False, size=10, fill=None, italic=False, border=True, valign='top'):
    cell = ws.cell(row, col, value)
    cell.font = Font(name='Calibri', size=size, bold=bold, italic=italic, color=INK)
    cell.alignment = Alignment(wrap_text=True, vertical=valign)
    if border:
        cell.border = BORDER
    if fill:
        cell.fill = PatternFill('solid', start_color=fill)
    return cell


def _merged(ws, row, text, last_col, width, size=10, bold=False, italic=False, fill=None):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=last_col)
    cell = ws.cell(row, 1, text)
    cell.font = Font(name='Calibri', size=size, bold=bold, italic=italic, color=INK)
    cell.alignment = Alignment(wrap_text=True, vertical='center')
    if fill:
        cell.fill = PatternFill('solid', start_color=fill)
    ws.row_dimensions[row].height = _height([(text, width)], size)


def add_read_me(wb, title, data):
    ws = wb.create_sheet('Read me')
    widths = {'A': 28, 'B': 120}
    _page(ws, widths)
    _merged(ws, 1, title, 2, 148, size=16, bold=True)
    row = 2
    for paragraph in data['readme']['paragraphs']:
        _put(ws, row, 1, paragraph['heading'], widths, bold=True, fill='F2F2F2')
        _put(ws, row, 2, paragraph['text'], widths)
        ws.row_dimensions[row].height = _height([(paragraph['text'], widths['B']), (paragraph['heading'], widths['A'])])
        row += 1
    return ws


def _table_header(ws, row, labels, widths):
    for col, label in enumerate(labels, start=1):
        _put(ws, row, col, label, widths, bold=True, fill='E7E6E6', valign='center')
    ws.row_dimensions[row].height = 20


def add_language_guide(wb, data, ladder):
    ws = wb.create_sheet('Language guide')
    widths = {'A': 16, 'B': 84, 'C': 56}
    _page(ws, widths)
    _merged(ws, 1, 'Language guide', 3, 156, size=16, bold=True)
    if data['language'].get('intro'):
        _merged(ws, 2, data['language']['intro'], 3, 156, italic=True)
    row = 3
    _merged(ws, row, 'The six levels', 3, 156, size=12, bold=True)
    _table_header(ws, row + 1, ['Level', 'What this band typically does', 'Grade · HSC band'], widths)
    row += 2
    for info in ladder['levels']:
        text = data['levels'][info['key']]
        _put(ws, row, 1, info['name'], widths, bold=True, fill=LEVEL_FILLS[info['key']])
        _put(ws, row, 2, text, widths)
        _put(ws, row, 3, f"{info['grade']} · {info['band']}", widths)
        ws.row_dimensions[row].height = _height([(text, widths['B'])])
        row += 1
    row += 1
    _merged(ws, row, 'How every box is written', 3, 156, size=12, bold=True)
    row += 1
    for n, rule in enumerate(data['language']['rules'], start=1):
        _put(ws, row, 1, f'Rule {n}', widths, bold=True, fill='F2F2F2')
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=3)
        _put(ws, row, 2, rule, widths)
        ws.cell(row, 3).border = BORDER
        ws.row_dimensions[row].height = _height([(rule, widths['B'] + widths['C'])])
        row += 1
    for name, heading, second in (('knowledge', 'Knowledge and understanding: what changes at each level', 'The thinking move'),
                                  ('application', 'Application: what changes at each level', 'What I can do')):
        row += 1
        if name == 'knowledge':
            ws.row_breaks.append(Break(id=row - 1))   # the two ladder tables start on a fresh page so neither is split
        _merged(ws, row, heading, 3, 156, size=12, bold=True)
        _table_header(ws, row + 1, ['Level', second, 'Typical stems'], widths)
        row += 2
        names = {l['key']: l for l in ladder['levels']}
        for item in data['language'][name]:
            _put(ws, row, 1, names[item['level']]['name'], widths, bold=True, fill=LEVEL_FILLS[item['level']])
            _put(ws, row, 2, item['move'], widths)
            _put(ws, row, 3, item['stems'], widths)
            ws.row_dimensions[row].height = _height([(item['move'], widths['B']), (item['stems'], widths['C'])])
            row += 1
    return ws


def add_outcomes(wb, syllabus, topics, skills):
    ws = wb.create_sheet('Outcomes')
    widths = {'A': 26, 'B': 90, 'C': 50}
    _page(ws, widths)
    _merged(ws, 1, 'Outcomes and rubric sheets', 3, 166, size=16, bold=True)
    _merged(ws, 2, 'Each row is a syllabus outcome. The last column says which rubric sheets describe it.', 3, 166, italic=True)
    _table_header(ws, 3, ['Outcome', 'What the outcome says', 'Rubric sheets'], widths)
    row = 4
    seen = []
    for section in syllabus['sections']:
        if section['outcome'] in seen:
            continue
        seen.append(section['outcome'])
        sheets = [t.title for t in topics if t.outcome == section['outcome']]
        _outcome_row(ws, row, section['outcome'], f"A student {section['outcome_text']}", ', '.join(sheets) or 'Not in this workbook yet', widths)
        row += 1
    for skill in skills:
        _outcome_row(ws, row, skill.outcome, f'A student {skill.statement}', 'Working scientifically', widths)
        row += 1
    return ws


def _outcome_row(ws, row, code, statement, sheets, widths):
    _put(ws, row, 1, code, widths, bold=True, fill='F2F2F2')
    _put(ws, row, 2, statement, widths)
    _put(ws, row, 3, sheets, widths)
    ws.row_dimensions[row].height = _height([(statement, widths['B']), (sheets, widths['C']), (code, widths['A'])])


def add_front_sheets(wb, title, data, syllabus, ladder, skills, topics):
    add_read_me(wb, title, data)
    add_language_guide(wb, data, ladder)
    add_outcomes(wb, syllabus, topics, skills)
