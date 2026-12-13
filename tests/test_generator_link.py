import pytest

import generator_path


def test_find_generator_uses_env_override(tmp_path, monkeypatch):
    (tmp_path / 'rubrics.py').write_text('', encoding='utf-8')
    monkeypatch.setenv('RUBRIC_GENERATOR', str(tmp_path))
    assert generator_path.find_generator() == tmp_path


def test_find_generator_missing_gives_one_line_message(tmp_path, monkeypatch):
    monkeypatch.setenv('RUBRIC_GENERATOR', str(tmp_path))
    with pytest.raises(SystemExit) as caught:
        generator_path.find_generator()
    message = str(caught.value)
    assert message.startswith('Rubric_Generator not found at') and 'RUBRIC_GENERATOR' in message and '\n' not in message


def test_the_default_is_marking_tools_next_to_this_repo(monkeypatch):
    monkeypatch.delenv('RUBRIC_GENERATOR', raising=False)
    found = generator_path.find_generator()
    assert found.parts[-2:] == ('Marking_Tools', 'Rubric_Generator')
