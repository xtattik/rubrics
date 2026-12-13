"""The real Electricity and magnetism rubrics (Physics Year 11) pass every writing, coverage and ladder check, with no warnings."""
import pytest
import yaml

from builder import checks, model
from conftest import RUBRICS

SHEETS = ['electrostatics', 'electric-circuits', 'magnetism']


@pytest.fixture(scope='module')
def syllabus():
    return yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', SHEETS)
def test_each_electricity_sheet_has_no_errors_or_warnings(name, syllabus):
    sheet = model.load_sheet(RUBRICS / 'content' / 'physics-11' / f'{name}.yaml', syllabus)
    report = checks.check_sheet(sheet, syllabus, model.load_ladder())
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('name', SHEETS)
def test_subscripts_are_written_with_a_space_before_following_text(name):
    """`q_1 q_2` and `μ_0 NI` are written with a space so the subscript regex stops at the right place."""
    text = (RUBRICS / 'content' / 'physics-11' / f'{name}.yaml').read_text(encoding='utf-8')
    for risky in ('q_1q_2', 'μ_0I', 'μ_0N'):
        assert risky not in text
