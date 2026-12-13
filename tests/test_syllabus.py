"""The syllabus content points the rubrics must cover."""
import re
from collections import Counter

import pytest
import yaml

from conftest import ROOT, RUBRICS

SYLLABUS = RUBRICS / 'syllabus' / 'physics-11.yaml'

SECTIONS = [
    ('quantities-of-motion', 'Quantities of motion', 'PY-11-01', 'qm', 10),
    ('motion-relationships', 'Motion relationships', 'PY-11-01', 'mr', 6),
    ('forces-and-motion', 'Forces and motion', 'PY-11-01', 'fm', 12),
    ('motion-on-inclined-planes', 'Motion on inclined planes', 'PY-11-01', 'ip', 7),
    ('momentum-and-energy', 'Momentum and energy', 'PY-11-01', 'me', 14),
    ('wave-properties', 'Wave properties', 'PY-11-02', 'wp', 7),
    ('light-and-sound', 'Light and sound', 'PY-11-02', 'ls', 11),
    ('wave-behaviours', 'Wave behaviours', 'PY-11-02', 'wb', 20),
    ('electrostatics', 'Electrostatics', 'PY-11-03', 'es', 16),
    ('electric-circuits', 'Electric circuits', 'PY-11-03', 'ec', 22),
    ('magnetism', 'Magnetism', 'PY-11-03', 'em', 8),
]
SKILLS = [
    ('questioning-and-predicting', 'Questioning and predicting', 'PY-11WS-01', 3),
    ('planning-scientific-investigations', 'Planning scientific investigations', 'PY-11WS-02', 6),
    ('conducting-scientific-investigations', 'Conducting scientific investigations', 'PY-11WS-03', 4),
    ('processing-data-and-information', 'Processing data and information', 'PY-11WS-04', 5),
    ('analysing-data-and-information', 'Analysing data and information', 'PY-11WS-05', 8),
    ('problem-solving', 'Problem-solving', 'PY-11WS-06', 4),
    ('communicating', 'Communicating', 'PY-11WS-07', 4),
]


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))


def test_openpyxl_is_installed():
    import openpyxl
    assert openpyxl.__version__


def test_the_eleven_sections_in_syllabus_order_with_their_points(syllabus):
    assert syllabus['course'] == 'Physics' and syllabus['year'] == 11
    found = [(s['id'], s['title'], s['outcome'], s['points'][0]['id'].split('-')[0], len(s['points'])) for s in syllabus['sections']]
    assert found == SECTIONS
    for section in syllabus['sections']:
        assert [p['id'] for p in section['points']] == [f"{section['points'][0]['id'].split('-')[0]}-{n:02d}" for n in range(1, len(section['points']) + 1)]
        assert section['outcome_text'] and all(p['text'].strip() for p in section['points'])


def test_mechanics_points_are_the_nesa_wording(syllabus):
    forces = next(s for s in syllabus['sections'] if s['id'] == 'forces-and-motion')
    texts = [p['text'] for p in forces['points']]
    assert texts[1] == 'Use free-body diagrams and vector analysis to determine the net force acting on an object'
    assert texts[-1] == 'Solve a variety of problems in static and dynamic real-world situations by applying Newton’s laws of motion'
    inclined = next(s for s in syllabus['sections'] if s['id'] == 'motion-on-inclined-planes')
    assert any('Aboriginal and/or Torres Strait Islander Peoples used inclined planes' in p['text'] for p in inclined['points'])


def test_the_seven_working_scientifically_skills(syllabus):
    found = [(s['id'], s['title'], s['code'], len(s['points'])) for s in syllabus['skills']]
    assert found == SKILLS
    assert sum(len(s['points']) for s in syllabus['skills']) == 34
    assert [s['code12'] for s in syllabus['skills']] == [s['code'].replace('11', '12') for s in syllabus['skills']]
    analysing = next(s for s in syllabus['skills'] if s['id'] == 'analysing-data-and-information')
    assert [p['id'] for p in analysing['points']] == [f'ws5-{n:02d}' for n in range(1, 9)]
    assert any('percentage error' in p['text'] for p in analysing['points'])


def test_every_id_is_unique(syllabus):
    ids = [p['id'] for s in syllabus['sections'] for p in s['points']] + [p['id'] for s in syllabus['skills'] for p in s['points']]
    assert [i for i, n in Counter(ids).items() if n > 1] == []


def test_section_titles_match_the_site_pages(syllabus):
    for section in syllabus['sections']:
        page = (ROOT / 'docs' / section['page']).read_text(encoding='utf-8')
        assert re.match(r'# (.+)', page)[1].lower() == section['title'].lower()


def test_topics_match_the_site_pages_exactly():
    """Editing a page's syllabus-mapping box without regenerating the file must fail."""
    from tools import extract_syllabus
    regenerated = extract_syllabus.topics(ROOT)
    committed = yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))['sections']
    assert regenerated == committed
