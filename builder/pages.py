"""Edit generated blocks inside existing docs pages. Text outside the markers is never touched."""
import re

from builder.model import RubricError

START = '<!-- rubrics: managed by rubrics/build_site.py -->'
END = '<!-- /rubrics -->'
LINK_START = '<!-- rubrics-link: managed by rubrics/build_site.py -->'
LINK_END = '<!-- /rubrics-link -->'

INTRO = ('Read across a rubric from left to right. The level where most statements are true for you is where you are now; '
         'the level to its right is your next step. A tick on a rubric is not a mark.')


def wrap(body):
    return f'{START}\n{body.rstrip()}\n{END}'


def set_block(text, body, before=None):
    """Replace the managed block, or insert it before the `before` match, or append it at the end of the page."""
    block = wrap(body)
    if START in text and END not in text.split(START, 1)[1]:
        raise RubricError(f'a page has the opening marker {START} but no closing {END}; add the closing marker or remove the block')
    if START in text:
        pattern = re.escape(START) + r'.*?' + re.escape(END)
        return re.sub(pattern, lambda m: block, text, count=1, flags=re.S)
    if before:
        m = re.search(before, text, re.M)
        if m:
            return text[:m.start()] + block + '\n\n' + text[m.start():]
    return text.rstrip('\n') + '\n\n' + block + '\n'


def unit_block(markdown):
    return f'## Rubrics\n\n{INTRO}\n\n{markdown.rstrip()}'


def resources_block(groups):
    out = ['## Outcome rubrics', '',
           'What you can do at each level, for every unit and for the Working scientifically skills. Open a group to find the rubrics.', '']
    for name, items in groups.items():
        out.append(f'??? note "{name}"')
        out.append('')
        if items:
            for item in items:
                out.append(f'    - [{item["label"]}]({item["href"]}) · [PDF]({item["pdf"]})')
        else:
            out.append('    Coming as each unit is written.')
        out.append('')
    return '\n'.join(out).rstrip()


def mapping_line(text, href, pdf, unit_name):
    """Put one managed 'Rubrics' line at the end of the page's Syllabus mapping box, if it has one."""
    lines = text.split('\n')
    start = next((i for i, l in enumerate(lines) if l.startswith('??? note "Syllabus mapping"')), None)
    if start is None:
        return text
    cleaned, skipping = [], False
    for l in lines:
        if l.strip() == LINK_START:
            skipping = True
            if cleaned and cleaned[-1].strip() == '':
                cleaned.pop()
        if not skipping:
            cleaned.append(l)
        if l.strip() == LINK_END:
            skipping = False
    lines = cleaned
    end = start + 1
    while end < len(lines) and (lines[end].strip() == '' or lines[end].startswith('    ')):
        end += 1
    last = end
    while lines[last - 1].strip() == '':
        last -= 1
    insert = ['', f'    {LINK_START}',
              f'    Rubrics for this unit: [{unit_name}]({href}) · [PDF]({pdf})',
              f'    {LINK_END}']
    return '\n'.join(lines[:last] + insert + lines[last:])
