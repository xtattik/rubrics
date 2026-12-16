import pytest

import site_path


def _site(folder):
    (folder / 'docs').mkdir(parents=True)
    (folder / 'mkdocs.yml').write_text('', encoding='utf-8')
    return folder


def test_find_site_uses_env_override(tmp_path, monkeypatch):
    site = _site(tmp_path / 'somewhere')
    monkeypatch.setenv('SENIOR_SITE', str(site))
    assert site_path.find_site().resolve() == site.resolve()


def test_find_site_missing_gives_one_line_message(tmp_path, monkeypatch):
    monkeypatch.setenv('SENIOR_SITE', str(tmp_path))
    with pytest.raises(SystemExit) as caught:
        site_path.find_site()
    message = str(caught.value)
    assert message.startswith('Senior science site not found at') and 'SENIOR_SITE' in message and '\n' not in message


def test_the_default_is_the_site_repo_next_to_this_repo(monkeypatch):
    monkeypatch.delenv('SENIOR_SITE', raising=False)
    assert site_path.find_site().name in site_path.SIBLING_NAMES
