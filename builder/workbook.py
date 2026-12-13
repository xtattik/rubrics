"""Write the Excel workbook: validate everything first, then lay the sheets out."""
import math
from pathlib import Path

import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.pagebreak import Break
from openpyxl.worksheet.properties import PageSetupProperties

from builder import checks, front, model
from builder.style import BORDER, DOT, INK, LEVEL_FILLS
from builder.model import LEVELS, ROWS, RubricError

ROW_LABELS = {'knowledge': 'Knowledge and understanding', 'application': 'Application'}
LABEL_WIDTH, LEVEL_WIDTH = 20, 31
CHARS_PER_LINE, LINE_POINTS, PAD_POINTS, MAX_HEIGHT = 34, 13.5, 8, 400
MERGED_CHARS = 195
BULLET = '• '


def cell_text(bullets):
    return '\n'.join(BULLET + b.text for b in bullets)


def cell_height(bullets):
    lines = sum(math.ceil(len(BULLET + b.text) / CHARS_PER_LINE) for b in bullets)
    return lines * LINE_POINTS + PAD_POINTS


def merged_height(text, size=14):
    return max(1, math.ceil(len(text) / MERGED_CHARS)) * size + 4


def _problems(sheet, syllabus, ladder, log):
    problems = []
    report = checks.check_sheet(sheet, syllabus, ladder)
    problems.extend(report.errors)
    for warning in report.warnings:
        log(warning)
    if sheet.kind == 'topic' and (len(sheet.title) > 31 or any(ch in sheet.title for ch in '[]:*?/\\')):
        problems.append(f"sheet {sheet.id}: the tab name '{sheet.title}' is longer than 31 characters or has a character Excel does not allow")
    for level in LEVELS:
        for row in ROWS:
            height = cell_height(sheet.cells[(level, row)])
            if height > MAX_HEIGHT:
                problems.append(f'sheet {sheet.id} / {level} / {row}: needs {height:.0f} points of height, over the {MAX_HEIGHT} limit '
                                f'(Excel stops at 409), so shorten the cell')
    return problems


def _skill_set_problems(skills, syllabus, source):
    """Every skill in the syllabus must appear exactly once, in syllabus order, so a skill can never go missing silently."""
    ids = [s.id for s in skills]
    expected = [s['id'] for s in syllabus['skills']]
    problems = [f'{source}: skill {i} is listed more than once' for i in dict.fromkeys(ids) if ids.count(i) > 1]
    problems += [f'{source}: skill {i} is missing' for i in expected if i not in ids]
    if not problems and ids != expected:
        problems.append(f'{source}: skills must follow syllabus order ({", ".join(expected)})')
    return problems


def _header_rows(ws, first_row, ladder):
    names = {l['key']: l for l in ladder['levels']}
    ws.cell(first_row, 1, 'Level')
    ws.cell(first_row + 1, 1, 'Grade · HSC band')
    for col, level in enumerate(LEVELS, start=2):
        info = names[level]
        ws.cell(first_row, col, info['name'])
        ws.cell(first_row + 1, col, f"{info['grade']} · {info['band']}")
    for r, (size, bold) in enumerate(((11, True), (9, False))):
        for col in range(1, 8):
            cell = ws.cell(first_row + r, col)
            cell.font = Font(name='Calibri', size=size, bold=bold or col == 1, color=INK)
            cell.alignment = Alignment(horizontal='center' if col > 1 else 'left', vertical='center', wrap_text=True)
            cell.border = BORDER
            cell.fill = PatternFill('solid', start_color=LEVEL_FILLS[LEVELS[col - 2]] if col > 1 else 'FFFFFF')
        ws.row_dimensions[first_row + r].height = 20 if r == 0 else 16


def _text_row(ws, row, text, size=10, bold=False, fill=None, italic=False):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
    cell = ws.cell(row, 1, text)
    cell.font = Font(name='Calibri', size=size, bold=bold, italic=italic, color=INK)
    cell.alignment = Alignment(wrap_text=True, vertical='center')
    if fill:
        cell.fill = PatternFill('solid', start_color=fill)
    ws.row_dimensions[row].height = merged_height(text, size + 5)


def _body_rows(ws, first_row, sheet):
    for offset, row in enumerate(ROWS):
        r = first_row + offset
        label = ws.cell(r, 1, ROW_LABELS[row])
        label.font = Font(name='Calibri', size=10, bold=True, color=INK)
        label.alignment = Alignment(wrap_text=True, vertical='top')
        label.fill = PatternFill('solid', start_color='F2F2F2')
        label.border = BORDER
        tallest = 0
        for col, level in enumerate(LEVELS, start=2):
            bullets = sheet.cells[(level, row)]
            cell = ws.cell(r, col, cell_text(bullets))
            cell.font = Font(name='Calibri', size=10, color=INK)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
            cell.border = BORDER
            tallest = max(tallest, cell_height(bullets))
        ws.row_dimensions[r].height = tallest


def _page_setup(ws, title_rows, freeze):
    ws.column_dimensions['A'].width = LABEL_WIDTH
    for col in 'BCDEFG':
        ws.column_dimensions[col].width = LEVEL_WIDTH
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_title_rows = title_rows
    ws.oddHeader.center.text = ws.title
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = 0.8
    ws.page_margins.bottom = 0.6
    ws.page_margins.header = 0.3
    ws.freeze_panes = freeze
    ws.sheet_view.zoomScale = 90


def add_skills_sheet(wb, skills, ladder):
    ws = wb.create_sheet('Working scientifically')
    _text_row(ws, 1, 'Working scientifically', size=14, bold=True)
    _text_row(ws, 2, 'Working scientifically is assessed in every topic and in both years of Stage 6, and these skills read the same in '
                     'Physics, Chemistry and the other Stage 6 sciences.', italic=True)
    _header_rows(ws, 3, ladder)
    row = 5
    for index, skill in enumerate(skills):
        if index:
            ws.row_breaks.append(Break(id=row - 1))   # each skill starts a fresh page, so a skill is never split
        _text_row(ws, row, f'{skill.outcome}{DOT}{skill.title}: a student {skill.statement}', size=11, bold=True, fill='E7E6E6')
        _body_rows(ws, row + 1, skill)
        row += 3
    _page_setup(ws, '3:4', 'B5')
    return ws


def add_topic_sheet(wb, sheet, ladder, skill_titles):
    ws = wb.create_sheet(sheet.title)
    _text_row(ws, 1, f'Outcome {sheet.outcome}: a student {sheet.statement}', size=11, bold=True)
    _text_row(ws, 2, sheet.title, size=14, bold=True)
    _text_row(ws, 3, 'Required practicals: ' + (sheet.practicals or 'none listed for this section'))
    used = ', '.join(skill_titles[s] for s in sheet.skills) or 'none listed'
    _text_row(ws, 4, f'Working scientifically skills used: {used}')
    _header_rows(ws, 5, ladder)
    _body_rows(ws, 7, sheet)
    _page_setup(ws, '5:6', 'B7')
    return ws


def build_workbook(definition, root, out_dir, log=print):
    root, out_dir = Path(root), Path(out_dir)
    syllabus_path = root / 'syllabus' / f"{definition['syllabus']}.yaml"
    if not syllabus_path.exists():
        raise RubricError(f"no syllabus file called '{definition['syllabus']}' (looked for {syllabus_path})")
    syllabus = yaml.safe_load(syllabus_path.read_text(encoding='utf-8'))
    ladder = model.load_ladder()
    skills = model.load_skills(root / definition['skills'], syllabus)
    topics = [model.load_sheet(root / path, syllabus) for path in definition['topics']]
    problems = _skill_set_problems(skills, syllabus, definition['skills'])
    front_data = front.load_front(root / definition['front']) if definition.get('front') else None
    for sheet in skills + topics:
        problems.extend(_problems(sheet, syllabus, ladder, log))
    if problems:
        raise RubricError(f'{len(problems)} problem(s) found, no workbook written:\n' + '\n'.join(problems))
    skill_titles = {s['id']: s['title'] for s in syllabus['skills']}
    wb = Workbook()
    wb.remove(wb.active)
    if definition.get('front'):
        front.add_front_sheets(wb, definition['title'], front_data, syllabus, ladder, skills, topics)
    add_skills_sheet(wb, skills, ladder)
    for sheet in topics:
        add_topic_sheet(wb, sheet, ladder, skill_titles)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{definition['title']}.xlsx"
    wb.save(path)
    return path
