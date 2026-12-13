"""The Fundamentals of mechanics rubrics (and, as they are written, the other Year 11 Physics sections)."""
import re

import pytest
import yaml

from builder import checks, model
from conftest import RUBRICS

SYLLABUS = yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))
LADDER = model.load_ladder()
CONTENT = RUBRICS / 'content' / 'physics-11'
SKILL_IDS = {s['id'] for s in SYLLABUS['skills']}

# Terms that must appear somewhere on each sheet, so the syllabus language is visible to students.
ANCHORS = {
    'quantities-of-motion': ['scalar', 'vector', 'displacement', 'components', 'instantaneous', 'average velocity', 'two dimensions'],
    'motion-relationships': ['gradient', 'area', 'v = u + at', 's = ut', 'v² = u² + 2as', 'relative velocity', 'acceleration due to gravity', 'best-fit'],
    'forces-and-motion': ['free-body diagram', 'net force', 'newton', 'f = ma', 'friction', 'normal force', 'components', 'third law'],
    'motion-on-inclined-planes': ['inclined plane', 'component', 'normal force', 'friction', 'angle', 'gravitational'],
    'momentum-and-energy': ['momentum', 'impulse', 'kinetic energy', 'conservation', 'elastic', 'work', 'potential energy'],
}
# Sections whose syllabus content names a required practical (checked from the syllabus text).
PRACTICAL_WORDS = re.compile(r'\b(Conduct|Investigate|Perform)\b')


def files():
    return sorted(CONTENT.glob('*.yaml')) if CONTENT.exists() else []


def load(path):
    return model.load_sheet(path, SYLLABUS)


def all_text(sheet):
    return ' '.join(b.text for bullets in sheet.cells.values() for b in bullets).lower()


def test_the_five_mechanics_files_exist_as_they_are_written():
    expected = {'quantities-of-motion', 'motion-relationships', 'forces-and-motion', 'motion-on-inclined-planes', 'momentum-and-energy'}
    assert expected <= {p.stem for p in files()}


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_the_sheet_has_no_rule_errors_and_covers_every_content_point(path):
    sheet = load(path)
    report = checks.check_sheet(sheet, SYLLABUS, LADDER)
    assert report.errors == []
    assert sheet.id == path.stem


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_the_sheet_names_its_practicals_and_skills(path):
    sheet = load(path)
    section = next(s for s in SYLLABUS['sections'] if s['id'] == sheet.id)
    has_practical = any(PRACTICAL_WORDS.search(p['text']) for p in section['points'])
    if has_practical:
        assert sheet.practicals, f'{sheet.id} has a practical point in the syllabus but no practicals line'
    assert sheet.skills and set(sheet.skills) <= SKILL_IDS


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_the_sheets_use_the_syllabus_language(path):
    text = all_text(load(path))
    missing = [a for a in ANCHORS.get(path.stem, []) if a not in text]
    assert missing == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_no_cell_is_heavy_and_the_top_level_is_not_a_copy_of_the_bottom(path):
    sheet = load(path)
    for bullets in sheet.cells.values():
        assert sum(len(b.text) for b in bullets) < 900
    for row in ('knowledge', 'application'):
        assert {b.text for b in sheet.cells[('emerging', row)]}.isdisjoint({b.text for b in sheet.cells[('extending', row)]})


def test_print_the_ladder_warnings_for_review(capsys):
    warnings = [w for p in files() for w in checks.check_sheet(load(p), SYLLABUS, LADDER).warnings]
    with capsys.disabled():
        print(f'\nMechanics ladder warnings: {len(warnings)}')
        for w in warnings:
            print('  ', w)
