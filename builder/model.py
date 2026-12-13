"""Load rubric YAML into plain objects. Any problem raises RubricError with a message starting `sheet <id>:`."""
from dataclasses import dataclass, field
from pathlib import Path

import yaml

LEVELS = ['emerging', 'developing', 'competent', 'proficient', 'mastery', 'extending']
ROWS = ['knowledge', 'application']
LADDER_PATH = Path(__file__).resolve().parent.parent / 'ladder.yaml'

TOPIC_KEYS = {'sheet', 'practicals', 'skills', 'levels'}
SKILL_KEYS = {'skill', 'levels'}
BULLET_KEYS = {'text', 'covers'}


class RubricError(Exception):
    pass


@dataclass
class Bullet:
    text: str
    covers: list = field(default_factory=list)


@dataclass
class Sheet:
    kind: str            # 'topic' or 'skill'
    id: str
    title: str
    outcome: str         # PY-11-01, or "PY-11WS-01 / PY-12WS-01" for a skill
    statement: str       # the outcome statement
    practicals: str | None
    skills: list         # skill ids the section's practical work uses (topics only)
    cells: dict          # (level, row) -> [Bullet]


def _read(path):
    path = Path(path)
    try:
        data = yaml.safe_load(path.read_text(encoding='utf-8'))
    except (OSError, yaml.YAMLError) as exc:
        raise RubricError(f'sheet {path.stem}: could not read the file ({exc})') from None
    if not isinstance(data, dict):
        raise RubricError(f'sheet {path.stem}: the file must hold a mapping')
    return data, path.stem


def load_ladder(path=LADDER_PATH):
    return yaml.safe_load(Path(path).read_text(encoding='utf-8'))


def _cells(sid, levels):
    if not isinstance(levels, dict):
        raise RubricError(f'sheet {sid}: levels must be a mapping of the six level names')
    for key in levels:
        if key not in LEVELS:
            raise RubricError(f"sheet {sid}: unknown level '{key}' (expected {', '.join(LEVELS)})")
    for key in LEVELS:
        if key not in levels:
            raise RubricError(f"sheet {sid}: missing level '{key}'")
    cells = {}
    for level in LEVELS:
        rows = levels[level]
        if not isinstance(rows, dict):
            raise RubricError(f'sheet {sid} / {level}: must be a mapping with knowledge and application')
        for key in rows:
            if key not in ROWS:
                raise RubricError(f"sheet {sid} / {level}: unknown row '{key}' (expected knowledge, application)")
        for row in ROWS:
            if row not in rows:
                raise RubricError(f"sheet {sid} / {level}: missing row '{row}'")
            raw = rows[row]
            if not isinstance(raw, list):
                raise RubricError(f'sheet {sid} / {level} / {row}: must be a list of bullets')
            bullets = []
            for n, item in enumerate(raw, start=1):
                where = f'sheet {sid} / {level} / {row} / bullet {n}'
                if not isinstance(item, dict):
                    raise RubricError(f'{where}: must be a mapping with text and covers')
                for key in item:
                    if key not in BULLET_KEYS:
                        raise RubricError(f"{where}: unknown key '{key}' (expected text, covers)")
                if not isinstance(item.get('text'), str) or not item['text'].strip():
                    raise RubricError(f"{where}: missing 'text'")
                covers = item.get('covers', [])
                if not isinstance(covers, list) or not all(isinstance(c, str) for c in covers):
                    raise RubricError(f'{where}: covers must be a list of content point ids')
                bullets.append(Bullet(' '.join(item['text'].split()), list(covers)))
            cells[(level, row)] = bullets
    return cells


def _sheet(data, syllabus, source):
    has_sheet, has_skill = 'sheet' in data, 'skill' in data
    if has_sheet == has_skill:
        raise RubricError(f'sheet {source}: must name a section (sheet:) or a skill (skill:), not both and not neither')
    allowed = TOPIC_KEYS if has_sheet else SKILL_KEYS
    sid = str(data['sheet'] if has_sheet else data['skill'])
    for key in data:
        if key not in allowed:
            raise RubricError(f"sheet {sid}: unknown key '{key}' (expected {', '.join(sorted(allowed))})")
    skill_ids = {s['id']: s for s in syllabus['skills']}
    if has_sheet:
        section = next((s for s in syllabus['sections'] if s['id'] == sid), None)
        if section is None:
            raise RubricError(f"sheet {sid}: '{sid}' is not a section of the syllabus file")
        skills = data.get('skills', [])
        if not isinstance(skills, list):
            raise RubricError(f'sheet {sid}: skills must be a list of skill ids')
        for skill in skills:
            if skill not in skill_ids:
                raise RubricError(f"sheet {sid}: skills: '{skill}' is not a skill of the syllabus file")
        return Sheet('topic', sid, section['title'], section['outcome'], section['outcome_text'],
                     data.get('practicals'), list(skills), _cells(sid, data.get('levels')))
    skill = skill_ids.get(sid)
    if skill is None:
        raise RubricError(f"sheet {sid}: '{sid}' is not a skill of the syllabus file")
    return Sheet('skill', sid, skill['title'], f"{skill['code']} / {skill['code12']}", skill['statement'],
                 None, [], _cells(sid, data.get('levels')))


def load_sheet(path, syllabus):
    data, source = _read(path)
    return _sheet(data, syllabus, source)


def load_skills(path, syllabus):
    data, source = _read(path)
    if set(data) != {'skills'} or not isinstance(data['skills'], list):
        raise RubricError(f"sheet {source}: the file must hold one list called 'skills'")
    return [_sheet(item if isinstance(item, dict) else {}, syllabus, source) for item in data['skills']]
