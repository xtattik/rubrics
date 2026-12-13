import re

import pytest
import yaml

from builder import model, site
from helpers import LEVELS, ROWS, deep, make_project, topic_sheet


@pytest.fixture
def loaded(tmp_path):
    root = tmp_path / 'proj'
    make_project(root)
    syllabus = yaml.safe_load((root / 'syllabus' / 'fx.yaml').read_text(encoding='utf-8'))
    sheets = [model.load_sheet(root / 'content' / 'sec.yaml', syllabus)]
    skills = model.load_skills(root / 'content' / 'ws.yaml', syllabus)
    return sheets, skills, model.load_ladder()


@pytest.mark.parametrize('raw, shown', [
    ('F_⊥ = mg cos θ', 'F<sub>⊥</sub> = mg cos θ'), ('a*b', r'a\*b'), ('x|y', r'x\|y'), (r'a\b', r'a\\b'),
])
def test_escape_makes_symbols_literal(raw, shown):
    assert site.escape(raw) == shown


def test_markdown_has_one_expandable_per_sheet_with_six_tabs(loaded):
    sheets, skills, ladder = loaded
    text = site.render_sheets_markdown(skills, ladder)
    assert len(re.findall(r'^\?\?\? abstract "', text, re.M)) == len(skills)
    assert len(re.findall(r'^    === "', text, re.M)) == 6 * len(skills)
    assert '=== "Competent · Band 4"' in text and '=== "Extending · Beyond Stage 6"' in text


def test_every_bullet_appears_once_under_its_own_row(loaded):
    sheets, _, ladder = loaded
    text = site.render_sheets_markdown(sheets, ladder)
    for (level, row), bullets in sheets[0].cells.items():
        for b in bullets:
            assert text.count('- ' + site.escape(b.text)) == 1
    first_tab = text.split('=== "Emerging')[1].split('=== "Developing')[0]
    assert first_tab.index('**Knowledge and understanding**') < first_tab.index('**Application**')


def test_pdf_link_only_when_given(loaded):
    sheets, _, ladder = loaded
    assert 'download' not in site.render_sheets_markdown(sheets, ladder).lower()
    with_link = site.render_sheets_markdown(sheets, ladder, pdf_href='../../downloads/rubrics/x.pdf')
    assert '[Download all these rubrics (PDF)](../../downloads/rubrics/x.pdf)' in with_link


def test_the_front_sheets_are_not_on_the_site(loaded):
    sheets, _, ladder = loaded
    text = site.render_sheets_markdown(sheets, ladder)
    assert 'Language guide' not in text and 'covers' not in text


def test_print_html_has_a_section_per_sheet_and_every_bullet(loaded):
    sheets, _, ladder = loaded
    html = site.render_print_html('Fixture', sheets, ladder, 'Read across.')
    assert html.count('<section') == len(sheets)
    assert len(re.findall(r'<th class="level', html)) == 6 * len(sheets)
    assert 'size: A4 landscape' in html and 'Read across.' in html
    for bullets in sheets[0].cells.values():
        for b in bullets:
            assert site.escape_html(b.text) in html


def test_print_html_escapes_markup_in_bullets(loaded):
    sheets, _, ladder = loaded
    sheets[0].cells[('emerging', 'knowledge')][0].text = 'I can compare a < b & c > d'
    html = site.render_print_html('Fixture', sheets, ladder, 'x')
    assert 'a &lt; b &amp; c &gt; d' in html and 'a < b' not in html


def test_a_longer_rubric_gets_a_smaller_print_size_so_it_fits_one_page(loaded):
    sheets, _, ladder = loaded
    short = site.font_size_for(sheets[0])
    for key in ('competent', 'proficient'):
        for row in ('knowledge', 'application'):
            for b in sheets[0].cells[(key, row)]:
                b.text = b.text + ' and then some more words to make the statement run to several lines in a narrow column'
    longer = site.font_size_for(sheets[0])
    assert longer < short and 6.5 <= longer <= 10
    assert f'font-size:{longer}pt' in site.render_print_html('t', sheets, ladder, 'x')


@pytest.mark.parametrize('raw, shown', [
    ('F_x = F cos θ', 'F<sub>x</sub> = F cos θ'),
    ('f_s,max = μ_s N', 'f<sub>s,max</sub> = μ<sub>s</sub> N'),
    ('F_netΔt = Δp', 'F<sub>net</sub>Δt = Δp'),
    ('v_A, v_B and v_AB.', 'v<sub>A</sub>, v<sub>B</sub> and v<sub>AB</sub>.'),
    ('Σmv_before = Σmv_after', 'Σmv<sub>before</sub> = Σmv<sub>after</sub>'),
])
def test_subscripts_become_real_subscripts_on_the_site_and_in_the_pdf(raw, shown):
    assert site.escape(raw) == shown
    assert site.escape_html(raw) == shown


def test_no_bullet_still_shows_an_underscore_after_conversion():
    import yaml
    from conftest import RUBRICS
    for path in list((RUBRICS / 'content').rglob('*.yaml')):
        for line in path.read_text(encoding='utf-8').splitlines():
            if 'text:' in line:
                rendered = site.escape(line.split('text:', 1)[1])
                assert r'\_' not in rendered, f'{path.name}: {line.strip()[:90]}'


def test_an_underscore_that_is_not_a_subscript_stays_literal():
    assert site.escape('a lone _x stays') == r'a lone \_x stays'
    assert site.escape_html('a lone _x stays') == 'a lone _x stays'
