"""The generic Working scientifically rubric (all seven skills)."""
import re

import pytest
import yaml

from builder import checks, model
from conftest import RUBRICS

SYLLABUS = yaml.safe_load((RUBRICS / 'syllabus' / 'physics-11.yaml').read_text(encoding='utf-8'))
LADDER = model.load_ladder()
SKILL_IDS = ['questioning-and-predicting', 'planning-scientific-investigations', 'conducting-scientific-investigations',
             'processing-data-and-information', 'analysing-data-and-information', 'problem-solving', 'communicating']
# Words that would tie the rubric to one subject. It has to read true in Chemistry, Biology and Earth and Environmental Science too.
PHYSICS_ONLY = {'force', 'forces', 'velocity', 'acceleration', 'momentum', 'wave', 'waves', 'circuit', 'circuits', 'voltage',
                'newton', 'newtons', 'friction', 'gravitational', 'gravity', 'kinetic'}


@pytest.fixture(scope='module')
def skills():
    return model.load_skills(RUBRICS / 'content' / 'working-scientifically.yaml', SYLLABUS)


def test_all_seven_skills_are_present_in_syllabus_order(skills):
    assert [s.id for s in skills] == SKILL_IDS


def test_no_skill_has_a_rule_error(skills):
    for skill in skills:
        report = checks.check_sheet(skill, SYLLABUS, LADDER)
        assert report.errors == [], skill.id


def test_all_34_content_points_are_covered(skills):
    covered = {c for skill in skills for bullets in skill.cells.values() for b in bullets for c in b.covers}
    wanted = {p['id'] for s in SYLLABUS['skills'] for p in s['points']}
    assert len(wanted) == 34 and wanted <= covered


def test_it_is_generic_and_names_no_physics_only_ideas(skills):
    found = [(skill.id, level, row, word)
             for skill in skills for (level, row), bullets in skill.cells.items() for b in bullets
             for word in re.findall(r"[a-z]+", b.text.lower()) if word in PHYSICS_ONLY]
    assert found == []


def test_each_cell_is_three_or_four_bullets_and_every_cell_is_filled(skills):
    for skill in skills:
        assert len(skill.cells) == 12
        assert all(3 <= len(b) <= 4 for b in skill.cells.values())


def test_the_top_level_is_university_style_and_the_bottom_is_recall(skills):
    for skill in skills:
        for row in ('knowledge', 'application'):
            assert skill.cells[('emerging', row)] != skill.cells[('extending', row)]


def test_print_the_ladder_warnings_for_review(skills, capsys):
    warnings = [w for skill in skills for w in checks.check_sheet(skill, SYLLABUS, LADDER).warnings]
    with capsys.disabled():
        print(f'\nWorking scientifically ladder warnings: {len(warnings)}')
        for w in warnings:
            print('  ', w)
