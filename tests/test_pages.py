from builder import pages

PAGE = """# Unit title

Intro paragraph.

## Sub-topics

| Sub-topic | Status |
|---|---|
| [A](a.md) | Draft |
"""

MAPPED = """# Forces and Motion

??? note "Syllabus mapping"
    **PY-11-01 — analyses motion.** NESA content:

    - Resolve vectors
    - Use free-body diagrams

## Core

Body text.
"""


def test_a_block_is_appended_once_and_the_page_body_is_untouched():
    once = pages.set_block(PAGE, pages.unit_block('RUBRIC TEXT'))
    assert once.startswith(PAGE.rstrip('\n'))
    assert once.count(pages.START) == 1 and '## Rubrics' in once and 'RUBRIC TEXT' in once
    twice = pages.set_block(once, pages.unit_block('RUBRIC TEXT'))
    assert twice == once


def test_a_changed_block_is_replaced_not_duplicated():
    once = pages.set_block(PAGE, pages.unit_block('OLD'))
    new = pages.set_block(once, pages.unit_block('NEW'))
    assert 'OLD' not in new and 'NEW' in new and new.count(pages.START) == 1


def test_insert_before_an_anchor_when_given():
    text = '# R\n\n## Study tools\n\nx\n\n## Syllabuses\n\ny\n'
    out = pages.set_block(text, pages.unit_block('Z'), before=r'^## Syllabuses')
    assert out.index('Z') < out.index('## Syllabuses') and out.index('## Study tools') < out.index('Z')
    assert out.replace(out[out.index(pages.START):out.index(pages.END) + len(pages.END)], '').count('## Syllabuses') == 1


def test_resources_block_has_three_expandable_groups_and_an_empty_state():
    groups = {
        'Skills': [{'label': 'Physics: Working scientifically', 'href': '../physics-working-scientifically/index.md#rubrics',
                    'pdf': '../downloads/rubrics/ws.pdf'}],
        'Year 11': [{'label': 'Physics: Mechanics', 'href': '../u/index.md#rubrics', 'pdf': '../downloads/rubrics/m.pdf'}],
        'Year 12': [],
    }
    text = pages.resources_block(groups)
    assert text.count('??? note') == 3 and '## Outcome rubrics' in text
    assert '[Physics: Mechanics](../u/index.md#rubrics)' in text and '[PDF](../downloads/rubrics/m.pdf)' in text
    assert 'Coming as each unit is written.' in text


def test_mapping_line_is_inserted_inside_the_box_once_and_replaced_after():
    once = pages.mapping_line(MAPPED, 'index.md#rubrics', '../../downloads/rubrics/m.pdf', 'Fundamentals of mechanics')
    box, rest = once.split('## Core')
    assert 'index.md#rubrics' in box and '    <!-- rubrics-link' in box
    assert rest.strip() == 'Body text.'
    again = pages.mapping_line(once, 'index.md#rubrics', '../../downloads/rubrics/m.pdf', 'Fundamentals of mechanics')
    assert again == once
    changed = pages.mapping_line(once, 'index.md#rubrics', '../../downloads/rubrics/other.pdf', 'Fundamentals of mechanics')
    assert 'other.pdf' in changed and changed.count('rubrics-link:') == 1


def test_a_page_with_no_mapping_box_is_left_alone():
    assert pages.mapping_line(PAGE, 'index.md#rubrics', 'x.pdf', 'U') == PAGE


def test_a_block_with_a_start_marker_but_no_end_marker_is_a_named_error():
    import pytest
    from builder.model import RubricError
    broken = PAGE + '\n' + pages.START + '\n## Rubrics\n\nhalf a block\n'
    with pytest.raises(RubricError, match='no closing'):
        pages.set_block(broken, pages.unit_block('X'))
