import pytest

from builder import model
from helpers import LEVELS, ROWS, SYLLABUS, deep, skill_sheet, topic_sheet, write_yaml


def load(tmp_path, data):
    return model.load_sheet(write_yaml(tmp_path / 'sheet.yaml', data), SYLLABUS)


def test_a_valid_topic_sheet_loads(tmp_path):
    sheet = load(tmp_path, topic_sheet())
    assert (sheet.kind, sheet.id, sheet.title, sheet.outcome) == ('topic', 'sec', 'Sec', 'PY-11-01')
    assert sheet.statement == 'analyses motion'
    assert sheet.practicals == 'A practical' and sheet.skills == ['skill-a']
    assert set(sheet.cells) == {(level, row) for level in LEVELS for row in ROWS}
    first = sheet.cells[('emerging', 'knowledge')]
    assert len(first) == 3 and first[0].text.startswith('I can name') and first[0].covers == ['sc-01', 'sc-02']
    assert first[1].covers == []


def test_a_valid_skill_sheet_loads(tmp_path):
    sheet = load(tmp_path, skill_sheet())
    assert (sheet.kind, sheet.id, sheet.title) == ('skill', 'skill-a', 'Skill A')
    assert sheet.outcome == 'PY-11WS-01 / PY-12WS-01' and sheet.statement == 'does a'
    assert sheet.practicals is None and sheet.skills == []


def test_load_skills_reads_every_skill_in_one_file(tmp_path):
    data = {'skills': [skill_sheet('skill-a'), skill_sheet('skill-b', ('ws2-01',))]}
    sheets = model.load_skills(write_yaml(tmp_path / 'ws.yaml', data), SYLLABUS)
    assert [s.id for s in sheets] == ['skill-a', 'skill-b']


@pytest.mark.parametrize('mutate, expected', [
    (lambda d: d['levels'].__setitem__('emergin', d['levels'].pop('emerging')), "unknown level 'emergin'"),
    (lambda d: d['levels'].pop('mastery'), "missing level 'mastery'"),
    (lambda d: d['levels']['competent'].pop('application'), "missing row 'application'"),
    (lambda d: d['levels']['competent'].__setitem__('knowlege', []), "unknown row 'knowlege'"),
    (lambda d: d['levels']['competent'].__setitem__('knowledge', 'I can explain a thing'), 'must be a list of bullets'),
    (lambda d: d['levels']['competent']['knowledge'].__setitem__(0, 'just text'), 'must be a mapping'),
    (lambda d: d['levels']['competent']['knowledge'][0].pop('text'), "missing 'text'"),
    (lambda d: d['levels']['competent']['knowledge'][0].__setitem__('cover', ['sc-01']), "unknown key 'cover'"),
    (lambda d: d['levels']['competent']['knowledge'][0].__setitem__('covers', 'sc-01'), 'covers must be a list'),
    (lambda d: d.__setitem__('sheet', 'nope'), "'nope' is not a section"),
    (lambda d: d.__setitem__('skills', ['no-such-skill']), "'no-such-skill' is not a skill"),
    (lambda d: d.__setitem__('extra', 1), "unknown key 'extra'"),
    (lambda d: d.__setitem__('levels', ['not', 'a', 'mapping']), 'levels must be a mapping'),
])
def test_a_bad_topic_sheet_raises_a_named_error_not_a_traceback(tmp_path, mutate, expected):
    data = deep(topic_sheet())
    mutate(data)
    with pytest.raises(model.RubricError) as caught:
        load(tmp_path, data)
    message = str(caught.value)
    assert message.startswith('sheet ') and expected in message


def test_a_sheet_naming_neither_a_section_nor_a_skill_is_refused(tmp_path):
    with pytest.raises(model.RubricError, match='must name a section'):
        load(tmp_path, {'levels': {}})


def test_unreadable_yaml_is_a_rubric_error(tmp_path):
    path = tmp_path / 'broken.yaml'
    path.write_text('sheet: [unclosed', encoding='utf-8')
    with pytest.raises(model.RubricError, match='broken'):
        model.load_sheet(path, SYLLABUS)


def test_the_ladder_file_has_six_levels_and_verbs_for_each():
    ladder = model.load_ladder(model.LADDER_PATH)
    assert [(l['key'], l['name'], l['grade'], l['band']) for l in ladder['levels']] == [
        ('emerging', 'Emerging', 'E', 'Band 2'), ('developing', 'Developing', 'D', 'Band 3'),
        ('competent', 'Competent', 'C', 'Band 4'), ('proficient', 'Proficient', 'B', 'Band 5'),
        ('mastery', 'Mastery', 'A', 'Band 6'), ('extending', 'Extending', 'A+', 'Beyond Stage 6')]
    for row in ROWS:
        for level in LEVELS:
            assert len(ladder['verbs'][row][level]) >= 4
