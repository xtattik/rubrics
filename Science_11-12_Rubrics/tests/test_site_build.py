import dataclasses
import shutil

from builder import course, publish
from conftest import ROOT, RUBRICS


def test_the_published_blocks_match_the_yaml(tmp_path):
    """If a bullet changes and the site is not rebuilt, this fails: run venv/Scripts/python.exe rubrics/build_site.py and commit."""
    docs = tmp_path / 'docs'
    shutil.copytree(ROOT / 'docs', docs, ignore=shutil.ignore_patterns('downloads', 'images', 'labs', 'javascripts'))
    physics = course.load_course(RUBRICS)
    physics = dataclasses.replace(physics, site=dict(physics.site, docs=str(docs)))
    publish.build_site(physics, pdf=False, log=lambda m: None)
    for path in docs.rglob('*.md'):
        real = ROOT / 'docs' / path.relative_to(docs)
        assert path.read_text(encoding='utf-8') == real.read_text(encoding='utf-8'), \
            f'{real} is out of date: run venv/Scripts/python.exe rubrics/build_site.py and commit'
