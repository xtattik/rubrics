"""The writing rules, the syllabus-coverage rule and the verb-ladder check."""
import re
from dataclasses import dataclass, field

from builder.model import LEVELS, ROWS

DEFICIT = {'cannot', "can't", 'unable', "doesn't", "don't", 'struggle', 'struggles', 'fail', 'fails',
           'poor', 'weak', 'limited', 'minimal', 'incorrect', 'misconception'}
WARN_WORDS, MAX_WORDS = 40, 60
QUOTED = re.compile(r'"[^"]*"|“[^”]*”')


@dataclass
class Report:
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


def _points(sheet, syllabus):
    if sheet.kind == 'topic':
        return next(s for s in syllabus['sections'] if s['id'] == sheet.id)['points']
    return next(s for s in syllabus['skills'] if s['id'] == sheet.id)['points']


def _first_verb(text):
    match = re.match(r'I can ([A-Za-z’\'-]+)', text)
    return match[1].lower() if match else None


def check_sheet(sheet, syllabus, ladder):
    report = Report()
    points = _points(sheet, syllabus)
    point_ids = {p['id'] for p in points}
    covered = set()
    seen = {}
    for level in LEVELS:
        for row in ROWS:
            bullets = sheet.cells[(level, row)]
            cell = f'sheet {sheet.id} / {level} / {row}'
            if not 3 <= len(bullets) <= 4:
                report.errors.append(f'{cell}: has {len(bullets)} bullets, needs 3 or 4')
            for n, bullet in enumerate(bullets, start=1):
                where = f'{cell} / bullet {n}'
                text = bullet.text
                if not text.startswith('I can '):
                    report.errors.append(f'{where}: must start "I can"')
                outside_quotes = QUOTED.sub(' ', text).replace('’', "'")
                for word in re.findall(r"[A-Za-z']+", outside_quotes):
                    if word.lower() in DEFICIT:
                        report.errors.append(f'{where}: deficit word "{word}" (write what the student can do)')
                words = len(text.split())
                if words > MAX_WORDS:
                    report.errors.append(f'{where}: {words} words (over {MAX_WORDS} is a paragraph, not a bullet)')
                elif words > WARN_WORDS:
                    report.warnings.append(f'{where}: {words} words (aim for {WARN_WORDS} or fewer)')
                key = ' '.join(text.lower().split())
                if key in seen:
                    report.errors.append(f'{where}: repeats the bullet at {seen[key]}')
                else:
                    seen[key] = f'{level} / {row} / bullet {n}'
                for cid in bullet.covers:
                    if cid in point_ids:
                        covered.add(cid)
                    else:
                        report.errors.append(f'{where}: covers {cid}, which is not a content point of {sheet.title}')
                verb = _first_verb(text) if text.startswith('I can ') else None
                if verb:
                    message = _verb_warning(verb, level, row, ladder)
                    if message:
                        report.warnings.append(f'{where}: {message}')
    for point in points:
        if point['id'] not in covered:
            report.errors.append(f'sheet {sheet.id}: content point {point["id"]} is not covered by any bullet ("{point["text"][:80]}")')
    return report


def _verb_warning(verb, level, row, ladder):
    verbs = ladder['verbs'][row]
    at = LEVELS.index(level)
    near = {LEVELS[i] for i in (at - 1, at, at + 1) if 0 <= i < len(LEVELS)}
    homes = [name for name in LEVELS if verb in verbs[name]]
    if not homes:
        return f'new verb "{verb}": add it to ladder.yaml or reword'
    if near.isdisjoint(homes):
        return f'"{verb}" usually belongs at {" or ".join(homes)} (check it suits {level}, or reword)'
    return None
