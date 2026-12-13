"""The real Waves rubrics (Physics Year 11) pass every writing, coverage and ladder check, with no warnings."""
import pytest
import yaml

from builder import checks, model
from conftest import RUBRICS

SHEETS = ['wave-properties', 'light-and-sound', 'wave-behaviours']


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', SHEETS)
def test_each_waves_sheet_has_no_errors_or_warnings(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'physics-11' / f'{name}.yaml', syllabus)
    report = checks.check_sheet(sheet, syllabus, model.load_ladder())
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('name', SHEETS)
def test_no_bullet_in_a_waves_sheet_names_a_specific_people_or_place(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'physics-11' / f'{name}.yaml', syllabus)
    text = ' '.join(b.text for bullets in sheet.cells.values() for b in bullets)
    for specific in ('Wurundjeri', 'Mount William', 'Mabuiag', 'Torres Strait Islander Peoples of'):
        assert specific not in text
