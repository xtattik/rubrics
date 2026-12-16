"""Year 12 Chemistry: the syllabus file matches the site, and every sheet passes every check with no warnings."""
from pathlib import Path

import pytest
import yaml

from builder import checks, model
from conftest import LADDER, ROOT, RUBRICS

SYLLABUS = RUBRICS / 'syllabus' / 'chemistry-12.yaml'
SECTIONS = [
    ('dynamic-equilibrium', 'CH-12-01', 5), ('factors-affecting-equilibrium', 'CH-12-01', 8), ('equilibrium-constant', 'CH-12-01', 6),
    ('solution-equilibria', 'CH-12-01', 10), ('properties-of-acids-and-bases', 'CH-12-02', 5), ('bronsted-lowry-and-ph', 'CH-12-02', 8),
    ('acid-strength-and-buffers', 'CH-12-02', 10), ('quantitative-analysis', 'CH-12-02', 8), ('hydrocarbons', 'CH-12-03', 15),
    ('alcohols', 'CH-12-03', 16), ('organic-acids', 'CH-12-03', 7), ('esters', 'CH-12-03', 9), ('organic-spectroscopy', 'CH-12-04', 7),
    ('petroleum-and-polymers', 'CH-12-04', 8), ('metals-and-elemental-analysis', 'CH-12-04', 8), ('redox-and-galvanic-cells', 'CH-12-04', 6),
]
SHEETS = [s[0] for s in SECTIONS]


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load(SYLLABUS.read_text(encoding='utf-8'))


def test_the_sixteen_sections_with_their_points(syllabus):
    assert syllabus['course'] == 'Chemistry' and syllabus['year'] == 12
    assert [(s['id'], s['outcome'], len(s['points'])) for s in syllabus['sections']] == SECTIONS


def test_topics_match_the_site_pages_exactly(syllabus):
    from tools import extract_syllabus
    assert extract_syllabus.topics(ROOT, 12, 'chemistry') == syllabus['sections']


@pytest.mark.parametrize('name', SHEETS)
def test_each_year12_chemistry_sheet_has_no_errors_or_warnings(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'chemistry-12' / f'{name}.yaml', syllabus)
    report = checks.check_sheet(sheet, syllabus, LADDER)
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('name', SHEETS)
def test_year12_chemistry_sheets_use_the_nesa_terminology(name):
    text = Path(RUBRICS / 'content' / 'chemistry-12' / f'{name}.yaml').read_text(encoding='utf-8')
    for banned in ('First Nations', 'ATSI', 'Indigenous Australians', 'Aboriginals'):
        assert banned not in text
