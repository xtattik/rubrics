"""Year 11 Chemistry: the syllabus file matches the site, and every sheet passes every check with no warnings."""
from pathlib import Path

import pytest
import yaml

from builder import checks, model
from conftest import LADDER, ROOT, RUBRICS

SYLLABUS = RUBRICS / 'syllabus' / 'chemistry-11.yaml'
SECTIONS = [
    ('separation-of-mixtures', 'CH-11-01', 3), ('atomic-structure', 'CH-11-01', 19), ('periodic-trends', 'CH-11-01', 5),
    ('chemical-bonding', 'CH-11-01', 19), ('conservation-of-mass', 'CH-11-02', 6), ('mole-concept', 'CH-11-02', 8),
    ('measures-of-concentration', 'CH-11-02', 7), ('properties-of-gases', 'CH-11-02', 6), ('classifying-reactions', 'CH-11-03', 13),
    ('rates-of-reactions', 'CH-11-03', 3), ('energy-changes', 'CH-11-03', 10),
]
SHEETS = [s[0] for s in SECTIONS]


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))


def test_the_eleven_sections_with_their_points(syllabus):
    assert syllabus['course'] == 'Chemistry' and syllabus['year'] == 11
    assert [(s['id'], s['outcome'], len(s['points'])) for s in syllabus['sections']] == SECTIONS


def test_the_skills_are_the_physics_skills_with_chemistry_codes(syllabus):
    physics = yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))['skills']
    assert [s['code'] for s in syllabus['skills']] == [f'CH-11WS-0{n}' for n in range(1, 8)]
    assert [s['points'] for s in syllabus['skills']] == [s['points'] for s in physics]


def test_topics_match_the_site_pages_exactly(syllabus):
    from tools import extract_syllabus
    assert extract_syllabus.topics(ROOT, 11, 'chemistry') == syllabus['sections']


@pytest.mark.parametrize('name', SHEETS)
def test_each_chemistry_sheet_has_no_errors_or_warnings(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'chemistry-11' / f'{name}.yaml', syllabus)
    report = checks.check_sheet(sheet, syllabus, LADDER)
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('name', SHEETS)
def test_chemistry_sheets_use_the_nesa_terminology(name):
    text = Path(RUBRICS / 'content' / 'chemistry-11' / f'{name}.yaml').read_text(encoding='utf-8')
    for banned in ('First Nations', 'ATSI', 'Indigenous Australians', 'Aboriginals'):
        assert banned not in text
