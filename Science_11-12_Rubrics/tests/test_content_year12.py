"""The real Year 12 Physics rubrics pass every writing, coverage and ladder check, with no warnings."""
from pathlib import Path

import pytest
import yaml

from builder import checks, model
from conftest import LADDER, RUBRICS

SHEETS = sorted(p.stem for p in (RUBRICS / 'content' / 'physics-12').glob('*.yaml'))


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load((RUBRICS / 'syllabus' / 'physics-12.yaml').read_text(encoding='utf-8'))


def test_the_advanced_mechanics_sheets_exist():
    assert {'projectile-motion', 'circular-motion', 'motion-in-gravitational-fields', 'orbital-energy'} <= set(SHEETS)


@pytest.mark.parametrize('name', SHEETS)
def test_each_year12_sheet_has_no_errors_or_warnings(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'physics-12' / f'{name}.yaml', syllabus)
    report = checks.check_sheet(sheet, syllabus, LADDER)
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('name', SHEETS)
def test_year12_sheets_use_the_nesa_terminology(name):
    text = Path(RUBRICS / 'content' / 'physics-12' / f'{name}.yaml').read_text(encoding='utf-8')
    for banned in ('First Nations', 'ATSI', 'Indigenous Australians', 'Aboriginals'):
        assert banned not in text
