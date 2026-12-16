"""Checks on the written DIT sheets that the generator doesn't make: no warnings, generic wording, the Competent anchor, real steps."""
import re

import pytest
import yaml

from builder import checks, course, model
from conftest import COURSE

DIT = course.load_course(COURSE)
SYLLABUS = yaml.safe_load((COURSE / 'syllabus' / 'dit-5.yaml').read_text(encoding='utf-8'))
SECTIONS = {s['id']: s for s in SYLLABUS['sections']}
CONTENT = COURSE / 'content' / 'dit-5'
LEVELS, ROWS = model.LEVELS, model.ROWS

# Syllabus terms each sheet must use somewhere, so students meet the syllabus language. Filled in as each sheet is written.
ANCHORS = {
    'wor-practice': ['purposes of design', 'disciplines', 'design processes', 'collaborative', 'interdisciplinary', 'careers',
                     'past and contemporary', 'Aboriginal and Torres Strait Islander designers'],
    'wor-innovation': ['innovation', 'incremental', 'disruptive', 'radical', 'entrepreneurial', 'business planning', 'market analysis',
                       'pitching'],
    'usr': ['end users', 'needs', 'opportunities', 'design brief', 'universal design', 'safety by design', 'accessibility',
            'inclusivity', 'factors affecting design'],
    'com': ['graphical communication', 'annotate', 'folio', 'written texts', 'collaborative', 'digital', 'presentation', 'pitching'],
    'dep': ['project management', 'modelling', 'prototypes', 'CAD', 'CAM', 'digital control', 'time', 'finance', 'resources'],
    'mat': ['properties', 'characteristics', 'suitability', 'sustainable materials', 'life-cycle', 'circular economy',
            'Aboriginal and Torres Strait Islander'],
    'use': ['select', 'justify', 'tools', 'equipment', 'processes', 'resources'],
    'ivt': ['emerging technologies', 'historic', 'contemporary', 'assistive', 'adaptive', 'artificial intelligence', 'preferred futures',
            'sustainability', 'Aboriginal and Torres Strait Islander'],
    'evl': ['specifications', 'criteria', 'design process', 'iterative', 'end-user testing', 'critique', 'existing design solutions',
            'sustainable design', 'research'],
    'saf': ['risk', 'safe work practices', 'tools', 'equipment', 'regulations', 'standards', 'codes of practice', 'data', 'online'],
    'wor-responsibilities': ['ICIP', 'intellectual property', 'copyright', 'sustainability', 'ethical', 'legislation', 'accessibility',
                             'cultural', 'Aboriginal and Torres Strait Islander', 'responsibilities'],
}

# Named materials, machines, software and brands: a bullet naming one stops fitting other projects.
NAMED = ['timber', 'wood', 'pine', 'plywood', 'MDF', 'acrylic', 'perspex', 'aluminium', 'steel', 'cardboard', 'foam', 'fabric',
         'Arduino', 'micro:bit', 'Raspberry Pi', 'laser cutter', '3D printer', 'drop saw', 'bandsaw', 'lathe',
         'Fusion', 'Tinkercad', 'SketchUp', 'Canva', 'ChatGPT']
PHYSICS = ['HSC', 'Band', 'Working scientifically']


def files():
    return sorted(CONTENT.glob('*.yaml'))


def load(path):
    return model.load_sheet(path, SYLLABUS)


def bullets(sheet):
    return [(level, row, b) for level in LEVELS for row in ROWS for b in sheet.cells[(level, row)]]


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_sheet_has_no_errors_or_warnings(path):
    report = checks.check_sheet(load(path), SYLLABUS, DIT.ladder)
    assert report.errors == [] and report.warnings == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_sheet_id_matches_file_name(path):
    assert load(path).id == path.stem


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_no_named_materials_or_machines(path):
    found = [(f'{level} / {row}', word) for level, row, b in bullets(load(path)) for word in NAMED
             if re.search(rf'(?<![\w-]){re.escape(word)}(?![\w-])', b.text, re.I)]
    assert found == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_no_physics_wording(path):
    text = path.read_text(encoding='utf-8')
    assert [w for w in PHYSICS if re.search(rf'\b{w}\b', text)] == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_every_home_point_appears_at_competent(path):
    sheet = load(path)
    at_competent = {c for row in ROWS for b in sheet.cells[('competent', row)] for c in b.covers}
    missing = [p['id'] for p in SECTIONS[sheet.id]['points'] if p['id'] not in at_competent]
    assert missing == []


def _after_verb(text):
    return ' '.join(text.lower().split()[3:])   # drop "I can <verb>"


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_adjacent_levels_are_not_copies(path):
    sheet = load(path)
    copies = []
    for row in ROWS:
        for lower, upper in zip(LEVELS, LEVELS[1:]):
            below = {_after_verb(b.text) for b in sheet.cells[(lower, row)]}
            copies += [f'{upper} / {row}: {b.text}' for b in sheet.cells[(upper, row)] if _after_verb(b.text) in below]
    assert copies == []


def test_wor_sheets_share_no_bullets():
    seen, shared = {}, []
    for path in [p for p in files() if p.stem.startswith('wor-')]:
        for _level, _row, b in bullets(load(path)):
            key = ' '.join(b.text.lower().split())
            if key in seen and seen[key] != path.stem:
                shared.append(b.text)
            seen[key] = path.stem
    assert shared == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_sheet_uses_the_syllabus_language(path):
    text = ' '.join(b.text for _l, _r, b in bullets(load(path))).lower()
    assert [a for a in ANCHORS.get(path.stem, []) if a.lower() not in text] == []


def test_pdf_lists_every_written_sheet():
    listed = DIT.pdfs[0]['topics']
    order = [s['id'] for s in SYLLABUS['sections']]
    written = [f'content/dit-5/{p.stem}.yaml' for p in sorted(files(), key=lambda p: order.index(p.stem))]
    assert listed == written


# Syllabus wording that must appear in the Competent column itself (the anchor rule), beyond the covers tags.
COMPETENT_TERMS = {
    'evl': ['quality', 'develop specifications', 'conduct research', 'sustainable design strategies', 'most appropriate idea',
            'justify the effectiveness'],
    'wor-responsibilities': ['cultural considerations', 'quality', 'location'],
}


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_competent_uses_the_full_syllabus_terms(path):
    sheet = load(path)
    text = ' '.join(b.text for row in ROWS for b in sheet.cells[('competent', row)]).lower()
    assert [t for t in COMPETENT_TERMS.get(path.stem, []) if t not in text] == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_mastery_trade_offs_are_in_unfamiliar_contexts(path):
    """Guide §3: judging trade-offs is Mastery only in an unfamiliar project; quantified trade-offs are Beyond Stage 5."""
    sheet = load(path)
    loose = [b.text for row in ROWS for b in sheet.cells[('mastery', row)] if 'trade-off' in b.text.lower() and 'unfamiliar' not in b.text.lower()]
    assert loose == []


@pytest.mark.parametrize('path', files(), ids=lambda p: p.stem)
def test_hierarchy_of_controls_only_beyond_stage_5(path):
    """Not a syllabus term, and an A or B never needs work beyond the syllabus."""
    sheet = load(path)
    early = [b.text for level in LEVELS[:-1] for row in ROWS for b in sheet.cells[(level, row)] if 'hierarchy of controls' in b.text.lower()]
    assert early == []


def test_use_bullets_choose_or_justify():
    """USE is about choosing: every Application bullet from Competent up says how the student selects or justifies."""
    path = CONTENT / 'use.yaml'
    if not path.exists():
        pytest.skip('use.yaml not written yet')
    sheet = load(path)
    words = ('select', 'choose', 'justify', 'compare', 'match')
    loose = [b.text for level in LEVELS[2:] for b in sheet.cells[(level, 'application')]
             if not any(w in b.text.lower() for w in words)]
    assert loose == []


def _all_bullets():
    for path in files():
        sheet = load(path)
        for level in LEVELS:
            for row in ROWS:
                for b in sheet.cells[(level, row)]:
                    yield path.stem, level, row, b.text


def test_cultural_knowledge_used_in_design_names_the_protocols():
    """Guide §6: a student's own design draws on Aboriginal and Torres Strait Islander Knowledges only with ICIP protocols or permission."""
    loose = [t for _, _, _, t in _all_bullets()
             if 'Torres Strait Islander' in t and ('my own design' in t or 'my design' in t)
             and not ('ICIP' in t or 'permission' in t)]
    assert loose == []


@pytest.mark.parametrize('phrase, home', [('adoption curve', None), ('diffusion of innovations', 'wor-innovation'),
                                          ('investors', 'com'), ('jig', 'use'), ('hand processes', 'use')])
def test_idea_lives_on_one_sheet(phrase, home):
    """A Beyond Stage 5 idea, or a choosing idea, is written once (review: DEP/USE, COM/WOR, IVT/WOR duplicates)."""
    sheets = {s for s, _, _, t in _all_bullets() if phrase in t}
    assert sheets <= ({home} if home else set())


def test_com_competent_application_pitches_and_plans():
    """ie-12 is a doing point: Competent Application must develop a business plan and pitch."""
    text = ' '.join(b.text for b in load(CONTENT / 'com.yaml').cells[('competent', 'application')]).lower()
    assert 'business plan' in text and 'pitch' in text
