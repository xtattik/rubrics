import shutil

import pytest
import yaml
from openpyxl import load_workbook

from builder import front, model, workbook
from conftest import LADDER, RUBRICS
from helpers import LEVELS, deep, make_project, write_yaml

FRONT = RUBRICS / 'content' / 'front.yaml'
GRADES = ['E · Band 2', 'D · Band 3', 'C · Band 4', 'B · Band 5', 'A · Band 6', 'A+ · Beyond Stage 6']


def built(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root)
    shutil.copy(FRONT, root / 'content' / 'front.yaml')
    definition['front'] = 'content/front.yaml'
    path = workbook.build_workbook(definition, root, out, log=lambda m: None, ladder=LADDER)
    return load_workbook(path), yaml.safe_load(FRONT.read_text(encoding='utf-8'))


def rows(ws):
    return [[c.value for c in row] for row in ws.iter_rows()]


def test_the_front_sheets_come_first_in_order(tmp_path):
    wb, _ = built(tmp_path)
    assert wb.sheetnames == ['Read me', 'Language guide', 'Outcomes', 'Working scientifically', 'Sec']


def test_read_me_has_the_title_and_every_paragraph(tmp_path):
    wb, data = built(tmp_path)
    ws = wb['Read me']
    assert ws['A1'].value == 'Fixture Rubrics'
    body = {row[0]: row[1] for row in rows(ws)[1:] if row[0]}
    assert list(body) == [p['heading'] for p in data['readme']['paragraphs']]
    assert list(body.values()) == [p['text'] for p in data['readme']['paragraphs']]


def test_read_me_covers_the_points_a_student_needs():
    text = ' '.join(p['text'] for p in yaml.safe_load(FRONT.read_text(encoding='utf-8'))['readme']['paragraphs'])
    for needle in ['I can', 'next', 'Competent', 'Band 4', '60%', '40%', 'Year 12', 'not NESA', 'Extending', 'whole course', 'F_x']:
        assert needle in text, needle


def test_the_language_guide_level_table_comes_from_the_ladder_file(tmp_path):
    wb, data = built(tmp_path)
    ladder = LADDER
    table = [r for r in rows(wb['Language guide']) if r[0] in [l['name'] for l in ladder['levels']]][:6]
    assert [(r[0], r[2]) for r in table] == [(l['name'], f"{l['grade']} · {l['caption']}") for l in ladder['levels']]
    assert [r[1] for r in table] == [data['levels'][l] for l in LEVELS]


def test_the_language_guide_has_the_rules_and_both_ladders(tmp_path):
    wb, data = built(tmp_path)
    flat = [c for r in rows(wb['Language guide']) for c in r if c]
    for rule in data['language']['rules']:
        assert rule in flat
    for ladder_name in ('knowledge', 'application'):
        for item in data['language'][ladder_name]:
            assert item['move'] in flat and item['stems'] in flat


def test_outcomes_lists_each_outcome_and_skill_with_its_sheets(tmp_path):
    wb, _ = built(tmp_path)
    table = {r[0]: r for r in rows(wb['Outcomes']) if r[0] and str(r[0]).startswith('PY-')}
    assert table['PY-11-01'][1] == 'A student analyses motion' and table['PY-11-01'][2] == 'Sec'
    assert table['PY-11WS-01 / PY-12WS-01'][1] == 'A student does a'
    assert table['PY-11WS-01 / PY-12WS-01'][2] == 'Working scientifically'
    assert table['PY-11WS-02 / PY-12WS-02'][2] == 'Working scientifically'


def test_every_sheet_in_the_workbook_is_listed_in_outcomes_and_every_listed_sheet_exists(tmp_path):
    wb, _ = built(tmp_path)
    listed = set()
    for r in rows(wb['Outcomes']):
        if r[0] and str(r[0]).startswith('PY-') and r[2] and not r[2].startswith('Not in this workbook'):
            listed.update(name.strip() for name in r[2].split(','))
    built_sheets = set(wb.sheetnames) - {'Read me', 'Language guide', 'Outcomes'}
    assert listed == built_sheets


def test_an_outcome_with_no_sheet_yet_says_so(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root)
    syllabus = yaml.safe_load((root / 'syllabus' / 'fx.yaml').read_text(encoding='utf-8'))
    syllabus['sections'].append({'id': 'other', 'title': 'Other', 'outcome': 'PY-11-02', 'outcome_text': 'explains waves',
                                 'page': 'y.md', 'points': [{'id': 'ot-01', 'text': 'x'}]})
    write_yaml(root / 'syllabus' / 'fx.yaml', syllabus)
    shutil.copy(FRONT, root / 'content' / 'front.yaml')
    definition['front'] = 'content/front.yaml'
    ws = load_workbook(workbook.build_workbook(definition, root, out, log=lambda m: None, ladder=LADDER))['Outcomes']
    table = {r[0]: r for r in rows(ws) if r[0] and str(r[0]).startswith('PY-')}
    assert table['PY-11-02'][2] == 'Not in this workbook yet'


def test_front_sheets_print_landscape_a4_one_page_wide(tmp_path):
    wb, _ = built(tmp_path)
    for name in ('Read me', 'Language guide', 'Outcomes'):
        ws = wb[name]
        assert ws.page_setup.orientation == 'landscape' and ws.page_setup.paperSize == 9
        assert (ws.page_setup.fitToWidth, ws.page_setup.fitToHeight) == (1, 0)
        assert ws.page_margins.top >= 0.75 and ws.page_margins.header <= 0.35
        assert all(ws.row_dimensions[r].height and ws.row_dimensions[r].height < 400 for r in range(1, ws.max_row + 1) if ws.cell(r, 1).value)


def test_the_real_front_file_is_complete():
    data = front.load_front(FRONT)
    assert list(data['levels']) == LEVELS
    for name in ('knowledge', 'application'):
        assert [item['level'] for item in data['language'][name]] == LEVELS


@pytest.mark.parametrize('mutate, expected', [
    (lambda d: d['levels'].pop('mastery'), "missing level 'mastery'"),
    (lambda d: d['language']['knowledge'].pop(), 'knowledge ladder'),
    (lambda d: d['readme'].pop('paragraphs'), 'readme'),
    (lambda d: d['language'].pop('rules'), 'rules'),
    (lambda d: d['language']['knowledge'].__setitem__(0, 'not a mapping'), 'knowledge ladder'),
])
def test_a_broken_front_file_is_a_named_error(tmp_path, mutate, expected):
    data = deep(yaml.safe_load(FRONT.read_text(encoding='utf-8')))
    mutate(data)
    path = write_yaml(tmp_path / 'front.yaml', data)
    with pytest.raises(model.RubricError, match=expected):
        front.load_front(path)


def test_the_language_guide_starts_each_ladder_table_on_a_fresh_page_so_a_table_is_never_split(tmp_path):
    wb, data = built(tmp_path)
    ws = wb['Language guide']
    heading_rows = [r for r in range(1, ws.max_row + 1) if str(ws.cell(r, 1).value).startswith('Knowledge and understanding: what changes')]
    breaks = {b.id for b in ws.row_breaks.brk}
    assert heading_rows and heading_rows[0] - 1 in breaks
