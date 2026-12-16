from collections import Counter

import yaml

from builder import course, model
from conftest import COURSE

SYLLABUS = yaml.safe_load((COURSE / 'syllabus' / 'dit-5.yaml').read_text(encoding='utf-8'))
SECTIONS = {s['id']: s for s in SYLLABUS['sections']}


def _home_ids():
    return [p['id'] for s in SYLLABUS['sections'] for p in s['points']]


def test_69_points_each_home_exactly_once():
    ids = _home_ids()
    duplicates = [i for i, n in Counter(ids).items() if n > 1]
    assert duplicates == [] and len(ids) == 69


def test_wor_split_into_three_sections_with_20_points():
    wor = [SECTIONS[k] for k in ('wor-practice', 'wor-responsibilities', 'wor-innovation')]
    assert {s['outcome'] for s in wor} == {'DIT5-WOR-01'}
    assert [len(s['points']) for s in wor] == [8, 8, 4]


def test_home_point_counts_match_content_map():
    counts = {k: len(SECTIONS[k]['points']) for k in ('usr', 'com', 'saf', 'dep', 'mat', 'use', 'evl', 'ivt')}
    assert counts == {'usr': 6, 'com': 9, 'saf': 4, 'dep': 6, 'mat': 3, 'use': 1, 'evl': 14, 'ivt': 6}


def test_eleven_sections_and_nine_outcomes():
    assert len(SYLLABUS['sections']) == 11
    assert len({s['outcome'] for s in SYLLABUS['sections']}) == 9


def test_every_also_id_is_a_home_point_elsewhere():
    assert model.validate_syllabus(SYLLABUS) == []
    assert sum(len(s.get('also', [])) for s in SYLLABUS['sections']) > 0


def test_course_loads():
    dit = course.load_course(COURSE)
    assert dit.ladder['levels'][5]['name'] == 'Beyond Stage 5' and dit.ladder['levels'][5]['caption'] == 'Beyond the syllabus'
    assert [l['caption'] for l in dit.ladder['levels'][:5]] == ['Elementary', 'Basic', 'Sound', 'Thorough', 'Extensive']


def test_no_physics_wording():
    text = (COURSE / 'course.yaml').read_text(encoding='utf-8')
    for word in ('HSC', 'Band', 'Working scientifically', '60%'):
        assert word not in text, word
