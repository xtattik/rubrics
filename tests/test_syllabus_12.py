"""The Year 12 Physics content points the rubrics must cover (rubrics/syllabus/physics-12.yaml)."""
from collections import Counter

import pytest
import yaml

from conftest import ROOT, RUBRICS

SYLLABUS = RUBRICS / 'syllabus' / 'physics-12.yaml'

SECTIONS = [
    ('projectile-motion', 'Projectile motion', 'PY-12-01', 'pm', 6),
    ('circular-motion', 'Circular motion', 'PY-12-01', 'cm', 11),
    ('motion-in-gravitational-fields', 'Motion in gravitational fields', 'PY-12-01', 'gf', 13),
    ('orbital-energy', 'Orbital energy', 'PY-12-01', 'oe', 7),
    ('charged-particles-in-fields', 'Charged particles in electric and magnetic fields', 'PY-12-02', 'cp', 12),
    ('motor-effect', 'The motor effect and electric motors', 'PY-12-02', 'mo', 10),
    ('electromagnetic-induction', 'Electromagnetic induction', 'PY-12-02', 'ei', 9),
    ('applications-of-induction', 'Applications of electromagnetic induction', 'PY-12-02', 'ai', 13),
    ('electromagnetic-waves', 'Electromagnetic waves', 'PY-12-03', 'ew', 5),
    ('wave-model-of-light', 'The wave model of light', 'PY-12-03', 'wl', 11),
    ('quantum-model-of-light', 'The quantum model of light', 'PY-12-03', 'ql', 18),
    ('special-relativity', 'Light and special relativity', 'PY-12-03', 'sr', 8),
    ('modelling-the-atom', 'Modelling the atom', 'PY-12-04', 'ma', 24),
    ('radioactivity', 'Radioactivity', 'PY-12-04', 'ra', 15),
    ('nuclear-energy', 'Nuclear energy', 'PY-12-04', 'ne', 21),
    ('astrophysics', 'Astrophysics', 'PY-12-04', 'ap', 12),
]


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))


def test_the_sixteen_sections_in_site_order_with_their_points(syllabus):
    assert syllabus['course'] == 'Physics' and syllabus['year'] == 12
    found = [(s['id'], s['title'], s['outcome'], s['points'][0]['id'].split('-')[0], len(s['points'])) for s in syllabus['sections']]
    assert found == SECTIONS
    for section in syllabus['sections']:
        prefix = section['points'][0]['id'].split('-')[0]
        assert [p['id'] for p in section['points']] == [f'{prefix}-{n:02d}' for n in range(1, len(section['points']) + 1)]


def test_the_skills_are_the_year_11_skills(syllabus):
    year11 = yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))
    assert syllabus['skills'] == year11['skills']


def test_every_id_is_unique(syllabus):
    ids = [p['id'] for s in syllabus['sections'] for p in s['points']] + [p['id'] for s in syllabus['skills'] for p in s['points']]
    assert [i for i, n in Counter(ids).items() if n > 1] == []


def test_topics_match_the_site_pages_exactly():
    """Editing a page's syllabus-mapping box without regenerating the file must fail."""
    from tools import extract_syllabus
    assert extract_syllabus.topics(ROOT, 12) == yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))['sections']
