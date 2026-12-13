"""Small builders shared by the rubric tests."""
import copy

import yaml

LEVELS = ['emerging', 'developing', 'competent', 'proficient', 'mastery', 'extending']
ROWS = ['knowledge', 'application']

SYLLABUS = {
    'course': 'Physics', 'year': 11,
    'sections': [{
        'id': 'sec', 'title': 'Sec', 'outcome': 'PY-11-01', 'outcome_text': 'analyses motion',
        'page': 'x.md', 'points': [{'id': 'sc-01', 'text': 'First point'}, {'id': 'sc-02', 'text': 'Second point'}],
    }],
    'skills': [
        {'id': 'skill-a', 'title': 'Skill A', 'code': 'PY-11WS-01', 'code12': 'PY-12WS-01', 'statement': 'does a',
         'points': [{'id': 'ws1-01', 'text': 'Do a'}, {'id': 'ws1-02', 'text': 'Do a again'}]},
        {'id': 'skill-b', 'title': 'Skill B', 'code': 'PY-11WS-02', 'code12': 'PY-12WS-02', 'statement': 'does b',
         'points': [{'id': 'ws2-01', 'text': 'Do b'}]},
    ],
}

# Opening verbs that sit on the ladder, three per level and row.
VERBS = {
    'knowledge': {
        'emerging': ['name', 'state', 'recall'], 'developing': ['describe', 'outline', 'identify'],
        'competent': ['explain', 'compare', 'classify'], 'proficient': ['justify', 'link', 'apply'],
        'mastery': ['evaluate', 'propose', 'distinguish'], 'extending': ['derive', 'show', 'extend'],
    },
    'application': {
        'emerging': ['follow', 'use', 'measure'], 'developing': ['calculate', 'draw', 'record'],
        'competent': ['solve', 'plan', 'construct'], 'proficient': ['rearrange', 'resolve', 'design'],
        'mastery': ['model', 'evaluate', 'propose'], 'extending': ['derive', 'quantify', 'critique'],
    },
}


def bullet(level, row, n, covers=()):
    verb = VERBS[row][level][n]
    return {'text': f'I can {verb} an idea about {row} number {n} at the {level} level', 'covers': list(covers)}


def good_levels(covers=None):
    """Six levels by two rows, three bullets each; `covers` tags go on the first bullet of the first cell."""
    levels = {}
    for level in LEVELS:
        levels[level] = {row: [bullet(level, row, n) for n in range(3)] for row in ROWS}
    if covers:
        levels['emerging']['knowledge'][0]['covers'] = list(covers)
    return levels


def topic_sheet():
    return {'sheet': 'sec', 'practicals': 'A practical', 'skills': ['skill-a'], 'levels': good_levels(['sc-01', 'sc-02'])}


def skill_sheet(skill='skill-a', covers=('ws1-01', 'ws1-02')):
    return {'skill': skill, 'levels': good_levels(list(covers))}


def write_yaml(path, data):
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding='utf-8')
    return path


def deep(data):
    return copy.deepcopy(data)


def make_project(root, topic=None, skills=None, title='Fixture Rubrics'):
    """Write a tiny syllabus, a skills file and one topic file under `root`; return the workbook definition."""
    (root / 'syllabus').mkdir(parents=True, exist_ok=True)
    (root / 'content').mkdir(parents=True, exist_ok=True)
    write_yaml(root / 'syllabus' / 'fx.yaml', SYLLABUS)
    write_yaml(root / 'content' / 'ws.yaml', {'skills': skills or [skill_sheet('skill-a'), skill_sheet('skill-b', ('ws2-01',))]})
    write_yaml(root / 'content' / 'sec.yaml', topic or topic_sheet())
    return {'title': title, 'syllabus': 'fx', 'skills': 'content/ws.yaml', 'topics': ['content/sec.yaml']}
