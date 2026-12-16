from builder import site
from conftest import RUBRICS


def test_no_bullet_still_shows_an_underscore_after_conversion():
    for path in list((RUBRICS / 'content').rglob('*.yaml')):
        for line in path.read_text(encoding='utf-8').splitlines():
            if 'text:' in line:
                rendered = site.escape(line.split('text:', 1)[1])
                assert r'\_' not in rendered, f'{path.name}: {line.strip()[:90]}'
