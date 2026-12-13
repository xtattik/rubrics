import math

import pytest
import yaml
from openpyxl import load_workbook

import build
from builder import model, workbook
from helpers import LEVELS, deep, make_project, skill_sheet, topic_sheet, write_yaml

FILLS = ['F2F2F2', 'DCEBF7', 'B9D8EE', '8FC1E3', '5FA5D3', 'D9C2EA']
NAMES = ['Emerging', 'Developing', 'Competent', 'Proficient', 'Mastery', 'Extending']
GRADES = ['E · Band 2', 'D · Band 3', 'C · Band 4', 'B · Band 5', 'A · Band 6', 'A+ · Beyond Stage 6']


def built(tmp_path, **kwargs):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root, **kwargs)
    warnings = []
    path = workbook.build_workbook(definition, root, out, log=warnings.append)
    return load_workbook(path), path, warnings


def test_the_file_is_named_for_the_title_and_sheets_are_in_order(tmp_path):
    wb, path, _ = built(tmp_path)
    assert path.name == 'Fixture Rubrics.xlsx' and path.parent == tmp_path / 'out'
    assert wb.sheetnames == ['Working scientifically', 'Sec']


def test_topic_sheet_layout(tmp_path):
    ws = built(tmp_path)[0]['Sec']
    assert ws['A1'].value == 'Outcome PY-11-01: a student analyses motion'
    assert ws['A2'].value == 'Sec'
    assert ws['A3'].value == 'Required practicals: A practical'
    assert ws['A4'].value == 'Working scientifically skills used: Skill A'
    assert [ws.cell(5, c).value for c in range(2, 8)] == NAMES
    assert [ws.cell(6, c).value for c in range(2, 8)] == GRADES
    assert ws['A7'].value == 'Knowledge and understanding' and ws['A8'].value == 'Application'


def test_bullets_appear_as_lines_in_their_cells(tmp_path):
    ws = built(tmp_path)[0]['Sec']
    expected = '\n'.join(f'• I can {v} an idea about knowledge number {n} at the emerging level'
                         for n, v in enumerate(['name', 'state', 'recall']))
    assert ws['B7'].value == expected
    assert ws['G8'].value.count('\n') == 2 and ws['G8'].value.startswith('• I can derive')


def test_a_section_without_practicals_says_so(tmp_path):
    data = deep(topic_sheet())
    data.pop('practicals')
    data['skills'] = []
    ws = built(tmp_path, topic=data)[0]['Sec']
    assert ws['A3'].value == 'Required practicals: none listed for this section'
    assert ws['A4'].value == 'Working scientifically skills used: none listed'


def test_working_scientifically_stacks_the_skills_with_their_codes(tmp_path):
    ws = built(tmp_path)[0]['Working scientifically']
    assert 'Working scientifically' in ws['A1'].value
    assert [ws.cell(3, c).value for c in range(2, 8)] == NAMES and [ws.cell(4, c).value for c in range(2, 8)] == GRADES
    blocks = [r for r in range(5, ws.max_row + 1) if str(ws.cell(r, 1).value).startswith('PY-11WS')]
    assert [ws.cell(r, 1).value for r in blocks] == [
        'PY-11WS-01 / PY-12WS-01 · Skill A: a student does a', 'PY-11WS-02 / PY-12WS-02 · Skill B: a student does b']
    first = blocks[0]
    assert ws.cell(first + 1, 1).value == 'Knowledge and understanding' and ws.cell(first + 2, 1).value == 'Application'
    assert ws.cell(first + 1, 2).value.startswith('• I can name')
    assert blocks[1] == first + 3


def test_print_setup_is_landscape_a4_one_page_wide_with_repeating_headers(tmp_path):
    wb = built(tmp_path)[0]
    for name, rows in (('Sec', '5:6'), ('Working scientifically', '3:4')):
        ws = wb[name]
        assert ws.page_setup.orientation == 'landscape' and ws.page_setup.paperSize == 9
        assert ws.sheet_properties.pageSetUpPr.fitToPage is True
        assert (ws.page_setup.fitToWidth, ws.page_setup.fitToHeight) == (1, 0)
        assert ws.print_title_rows.replace('$', '') == rows
        assert ws.oddHeader.center.text == name


def test_level_headers_use_the_level_colours_and_always_say_the_level_in_text(tmp_path):
    ws = built(tmp_path)[0]['Sec']
    for offset, colour in enumerate(FILLS):
        for row in (5, 6):
            assert ws.cell(row, 2 + offset).fill.fgColor.rgb.endswith(colour)
    assert [ws.cell(5, c).value for c in range(2, 8)] == NAMES


def test_column_widths(tmp_path):
    ws = built(tmp_path)[0]['Sec']
    assert ws.column_dimensions['A'].width == workbook.LABEL_WIDTH
    assert all(ws.column_dimensions[c].width == workbook.LEVEL_WIDTH for c in 'BCDEFG')
    assert workbook.LABEL_WIDTH + 6 * workbook.LEVEL_WIDTH <= 210   # narrow enough to print at a readable size


def test_row_heights_fit_the_wrapped_text(tmp_path):
    ws = built(tmp_path)[0]['Sec']
    for row in (7, 8):
        longest = 0
        for col in range(2, 8):
            lines = sum(math.ceil((len(line) + 2) / workbook.CHARS_PER_LINE) for line in ws.cell(row, col).value.split('\n'))
            longest = max(longest, lines)
        assert ws.row_dimensions[row].height == pytest.approx(longest * 13.5 + 8)
        assert ws.row_dimensions[row].height <= 400


def test_a_cell_too_tall_for_excel_fails_the_build_naming_the_cell(tmp_path):
    data = deep(topic_sheet())
    for i, bullet in enumerate(data['levels']['mastery']['knowledge']):
        bullet['text'] = 'I can evaluate ' + ' '.join(['idea'] * 56) + f' number{i}'
    data['levels']['mastery']['knowledge'].append({'text': 'I can propose ' + ' '.join(['idea'] * 56) + ' number9', 'covers': []})
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root, topic=data)
    with pytest.raises(model.RubricError) as caught:
        workbook.build_workbook(definition, root, out, log=lambda m: None)
    assert 'sheet sec / mastery / knowledge' in str(caught.value) and '400' in str(caught.value)
    assert not out.exists() or list(out.iterdir()) == []


def test_a_rule_error_stops_the_build_and_writes_no_file(tmp_path):
    data = deep(topic_sheet())
    data['levels']['competent']['knowledge'][1]['text'] = 'I cannot name a force'
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root, topic=data)
    with pytest.raises(model.RubricError) as caught:
        workbook.build_workbook(definition, root, out, log=lambda m: None)
    assert 'sheet sec / competent / knowledge / bullet 2' in str(caught.value) and 'cannot' in str(caught.value)
    assert not out.exists() or list(out.iterdir()) == []


def test_every_problem_is_reported_not_just_the_first(tmp_path):
    data = deep(topic_sheet())
    data['levels']['competent']['knowledge'][1]['text'] = 'I cannot name a force'
    data['levels']['mastery']['application'][0]['text'] = 'Model a thing'
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root, topic=data)
    with pytest.raises(model.RubricError) as caught:
        workbook.build_workbook(definition, root, out, log=lambda m: None)
    assert 'competent / knowledge / bullet 2' in str(caught.value) and 'mastery / application / bullet 1' in str(caught.value)


def test_warnings_are_logged_and_the_build_still_succeeds(tmp_path):
    data = deep(topic_sheet())
    data['levels']['competent']['knowledge'][0]['text'] = 'I can zorble an idea about knowledge'
    _, path, warnings = built(tmp_path, topic=data)
    assert path.exists()
    assert warnings == ['sheet sec / competent / knowledge / bullet 1: new verb "zorble": add it to ladder.yaml or reword']


def test_a_sheet_name_over_31_characters_is_refused(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root)
    syllabus = (root / 'syllabus' / 'fx.yaml').read_text(encoding='utf-8').replace('title: Sec', 'title: ' + 'A very long section title that cannot fit')
    (root / 'syllabus' / 'fx.yaml').write_text(syllabus, encoding='utf-8')
    with pytest.raises(model.RubricError, match='31 characters'):
        workbook.build_workbook(definition, root, out, log=lambda m: None)


def test_the_command_line_builds_a_named_workbook(tmp_path, capsys):
    root = tmp_path / 'proj'
    definition = make_project(root)
    (root / 'workbooks').mkdir()
    write_yaml(root / 'workbooks' / 'fx.yaml', definition)
    assert build.main(['fx'], root=root) == 0
    assert (root / 'out' / 'Fixture Rubrics.xlsx').exists()
    assert 'Fixture Rubrics.xlsx' in capsys.readouterr().out


def test_the_command_line_reports_errors_without_a_traceback(tmp_path, capsys):
    root = tmp_path / 'proj'
    data = deep(topic_sheet())
    data['levels']['competent']['knowledge'][1]['text'] = 'I cannot name a force'
    definition = make_project(root, topic=data)
    (root / 'workbooks').mkdir()
    write_yaml(root / 'workbooks' / 'fx.yaml', definition)
    assert build.main(['fx'], root=root) == 1
    captured = capsys.readouterr()
    assert 'sheet sec / competent / knowledge / bullet 2' in captured.err and 'Traceback' not in captured.err
    assert not (root / 'out').exists() or list((root / 'out').iterdir()) == []


def test_the_command_line_names_a_missing_definition(tmp_path, capsys):
    assert build.main(['nope'], root=tmp_path) == 1
    assert 'nope' in capsys.readouterr().err


def test_a_long_skill_title_is_fine_because_skills_share_one_tab(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root)
    path = root / 'syllabus' / 'fx.yaml'
    path.write_text(path.read_text(encoding='utf-8').replace('title: Skill A', 'title: Planning scientific investigations in a long title'), encoding='utf-8')
    built_path = workbook.build_workbook(definition, root, out, log=lambda m: None)
    assert load_workbook(built_path).sheetnames == ['Working scientifically', 'Sec']


def test_each_working_scientifically_skill_after_the_first_starts_a_new_page(tmp_path):
    ws = built(tmp_path)[0]['Working scientifically']
    blocks = [r for r in range(5, ws.max_row + 1) if str(ws.cell(r, 1).value).startswith('PY-11WS')]
    breaks = {b.id for b in ws.row_breaks.brk}
    assert len(blocks) == 2 and blocks[0] - 1 not in breaks and blocks[1] - 1 in breaks


def test_the_top_margin_leaves_room_for_the_page_header(tmp_path):
    wb = built(tmp_path)[0]
    for name in ('Sec', 'Working scientifically'):
        assert wb[name].page_margins.top >= 0.75 and wb[name].page_margins.header <= 0.35


def test_a_missing_skill_stops_the_build(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    definition = make_project(root, skills=[skill_sheet('skill-a')])
    with pytest.raises(model.RubricError) as caught:
        workbook.build_workbook(definition, root, out, log=lambda m: None)
    assert 'skill-b' in str(caught.value) and 'missing' in str(caught.value)
    assert not out.exists() or list(out.iterdir()) == []


def test_skills_in_the_wrong_order_or_twice_stop_the_build(tmp_path):
    root, out = tmp_path / 'proj', tmp_path / 'out'
    reordered = make_project(root, skills=[skill_sheet('skill-b', ('ws2-01',)), skill_sheet('skill-a')])
    with pytest.raises(model.RubricError, match='syllabus order'):
        workbook.build_workbook(reordered, root, out, log=lambda m: None)
    twice = make_project(root, skills=[skill_sheet('skill-a'), skill_sheet('skill-a'), skill_sheet('skill-b', ('ws2-01',))])
    with pytest.raises(model.RubricError, match='more than once'):
        workbook.build_workbook(twice, root, out, log=lambda m: None)


@pytest.mark.parametrize('content', ['', '- a', 'just words'])
def test_a_workbook_definition_that_is_not_a_mapping_is_a_named_error(tmp_path, capsys, content):
    (tmp_path / 'workbooks').mkdir()
    (tmp_path / 'workbooks' / 'fx.yaml').write_text(content, encoding='utf-8')
    assert build.main(['fx'], root=tmp_path) == 1
    err = capsys.readouterr().err
    assert 'fx' in err and 'Traceback' not in err and 'Excel' not in err


def test_a_mistyped_syllabus_name_does_not_blame_excel(tmp_path, capsys):
    root = tmp_path / 'proj'
    definition = make_project(root)
    definition['syllabus'] = 'no-such-syllabus'
    (root / 'workbooks').mkdir()
    write_yaml(root / 'workbooks' / 'fx.yaml', definition)
    assert build.main(['fx'], root=root) == 1
    err = capsys.readouterr().err
    assert 'no-such-syllabus' in err and 'Excel' not in err


def test_the_committed_workbook_matches_a_fresh_build(tmp_path):
    from openpyxl import load_workbook
    from conftest import RUBRICS
    out = tmp_path / 'out'
    path = workbook.build_workbook(yaml.safe_load((RUBRICS / 'workbooks' / 'physics-11.yaml').read_text(encoding='utf-8')), RUBRICS, out, log=lambda m: None)
    fresh, committed = load_workbook(path), load_workbook(RUBRICS / 'out' / path.name)
    assert fresh.sheetnames == committed.sheetnames
    for name in fresh.sheetnames:
        a = [[c.value for c in row] for row in fresh[name].iter_rows()]
        b = [[c.value for c in row] for row in committed[name].iter_rows()]
        assert a == b, f'{name} is out of date: run build.py physics-11 and commit the workbook'
