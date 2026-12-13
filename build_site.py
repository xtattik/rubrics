"""Publish the rubrics on the website.

    venv/Scripts/python.exe rubrics/build_site.py            # rewrite the page blocks and print the PDFs
    venv/Scripts/python.exe rubrics/build_site.py --no-pdf   # page blocks only

Reads rubrics/site.yaml. Every block is rewritten between markers, so running it twice changes nothing.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from builder import checks, model, pages, site, workbook  # noqa: E402
from builder.model import RubricError  # noqa: E402

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parent / 'docs'
PDF_DIR = 'downloads/rubrics'


def _rel(target, start_dir):
    return os.path.relpath(target, start_dir).replace(os.sep, '/')


def _load_config(root):
    path = root / 'site.yaml'
    try:
        config = yaml.safe_load(path.read_text(encoding='utf-8'))
    except (OSError, yaml.YAMLError) as exc:
        raise RubricError(f'site.yaml: could not read it ({exc})') from None
    if not isinstance(config, dict) or not isinstance(config.get('skills'), dict) or not isinstance(config.get('units'), list):
        raise RubricError('site.yaml: needs a skills section and a list of units')
    for key in ('title', 'source', 'syllabus', 'pages', 'pdf'):
        if key not in config['skills']:
            raise RubricError(f"site.yaml: skills is missing '{key}'")
    for n, unit in enumerate(config['units'], 1):
        for key in ('name', 'subject', 'year', 'syllabus', 'page', 'topics', 'pdf'):
            if not isinstance(unit, dict) or key not in unit:
                raise RubricError(f"site.yaml: unit {n} is missing '{key}'")
    problems = []
    for unit in config['units']:
        if unit['year'] not in (11, 12):
            problems.append(f"site.yaml: unit '{unit['name']}' has year {unit['year']}; use 11 or 12")
    pages_used = [e['page'] for e in config['skills']['pages']] + [u['page'] for u in config['units']]
    for value in dict.fromkeys(pages_used):
        if pages_used.count(value) > 1:
            problems.append(f"site.yaml: the page '{value}' is used by more than one unit or skills entry")
    pdfs_used = [config['skills']['pdf']] + [u['pdf'] for u in config['units']]
    for value in dict.fromkeys(pdfs_used):
        if pdfs_used.count(value) > 1:
            problems.append(f"site.yaml: the pdf name '{value}' is used by more than one unit")
    if problems:
        raise RubricError('\n'.join(problems))
    config.setdefault('resources_page', 'resources/index.md')
    return config


def _syllabus(root, name):
    path = root / 'syllabus' / f'{name}.yaml'
    if not path.exists():
        raise RubricError(f"site.yaml: no syllabus file called '{name}' (looked for {path})")
    return yaml.safe_load(path.read_text(encoding='utf-8'))


def _read_page(docs, rel):
    path = docs / rel
    if not path.exists():
        raise RubricError(f'site.yaml: the page {rel} does not exist under {docs}')
    return path, path.read_text(encoding='utf-8')


def _write(path, text, written):
    if not path.exists() or path.read_text(encoding='utf-8') != text:
        path.write_text(text, encoding='utf-8', newline='\n')
    written.append(path)


def find_browser():
    for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
              shutil.which('chrome') or '', shutil.which('msedge') or ''):
        if p and os.path.exists(p):
            return p
    raise RubricError('no Chrome or Edge found for printing the PDFs (use --no-pdf to skip them)')


def print_pdf(html, pdf_path):
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'rubrics.html'
        source.write_text(html, encoding='utf-8')
        subprocess.run([find_browser(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                        '--run-all-compositor-stages-before-draw', '--virtual-time-budget=20000',
                        f'--print-to-pdf={pdf_path}', source.as_uri()], check=True, capture_output=True, timeout=180)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RubricError(f'the browser did not produce {pdf_path}')


def _print_if_changed(html, pdf_path, hashes):
    """Chrome writes a fresh timestamp each time, so only print when the content changed (or the PDF is missing)."""
    digest = hashlib.sha256(html.encode('utf-8')).hexdigest()
    if not pdf_path.exists() or hashes.get(pdf_path.name) != digest:
        print_pdf(html, pdf_path)
    hashes[pdf_path.name] = digest


def _validate(skills, skills_syllabus, skills_source, units, ladder, log):
    """The same writing and coverage checks as the Excel build, so a bad bullet can never be published."""
    problems = workbook._skill_set_problems(skills, skills_syllabus, skills_source)
    for sheet in skills:
        report = checks.check_sheet(sheet, skills_syllabus, ladder)
        problems += report.errors
        for warning in report.warnings:
            log(f'warning: {warning}')
    for unit, syllabus, sheets in units:
        for sheet in sheets:
            report = checks.check_sheet(sheet, syllabus, ladder)
            problems += report.errors
            for warning in report.warnings:
                log(f'warning: {warning}')
    if problems:
        raise RubricError(f'{len(problems)} problem(s) found, nothing published:\n' + '\n'.join(problems))


def build(root, docs, pdf, log):
    config = _load_config(root)
    ladder = model.load_ladder(root / 'ladder.yaml')
    written, groups = [], {'Skills': [], 'Year 11': [], 'Year 12': []}
    manifest = root / 'pdf-hashes.json'
    hashes = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else {}
    pdf_dir = docs / PDF_DIR

    skills_cfg = config['skills']
    skills_syllabus = _syllabus(root, skills_cfg['syllabus'])
    skills = model.load_skills(root / skills_cfg['source'], skills_syllabus)
    loaded = []
    for unit in config['units']:
        syllabus = _syllabus(root, unit['syllabus'])
        loaded.append((unit, syllabus, [model.load_sheet(root / topic, syllabus) for topic in unit['topics']]))
    _validate(skills, skills_syllabus, skills_cfg['source'], loaded, ladder, log)

    skills_pdf = pdf_dir / f"{skills_cfg['pdf']}.pdf"
    for entry in skills_cfg['pages']:
        path, text = _read_page(docs, entry['page'])
        md = site.render_sheets_markdown(skills, ladder, pdf_href=_rel(skills_pdf, path.parent))
        _write(path, pages.set_block(text, pages.unit_block(md)), written)
        groups['Skills'].append({'label': f"{entry['subject']}: {skills_cfg['title']}", 'page': path, 'pdf': skills_pdf})
    if pdf:
        _print_if_changed(site.render_print_html(skills_cfg['title'], skills, ladder, pages.INTRO), skills_pdf, hashes)
        written.append(skills_pdf)

    for unit, syllabus, sheets in loaded:
        unit_pdf = pdf_dir / f"{unit['pdf']}.pdf"
        path, text = _read_page(docs, unit['page'])
        md = site.render_sheets_markdown(sheets, ladder, pdf_href=_rel(unit_pdf, path.parent))
        _write(path, pages.set_block(text, pages.unit_block(md)), written)
        pages_by_section = {sec['id']: sec['page'] for sec in syllabus['sections']}
        for sheet in sheets:
            sub = docs / pages_by_section.get(sheet.id, f'{sheet.id}.md')
            if sub.exists():
                new = pages.mapping_line(sub.read_text(encoding='utf-8'), 'index.md#rubrics', _rel(unit_pdf, sub.parent), unit['name'])
                _write(sub, new, written)
        group = f"Year {unit['year']}"
        groups[group].append({'label': f"{unit['subject']}: {unit['name']}", 'page': path, 'pdf': unit_pdf})
        if pdf:
            _print_if_changed(site.render_print_html(f"{unit['subject']} Year {unit['year']}: {unit['name']}", sheets, ladder, pages.INTRO), unit_pdf, hashes)
            written.append(unit_pdf)

    if pdf:
        manifest.write_text(json.dumps(hashes, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')
    res_path, res_text = _read_page(docs, config['resources_page'])
    link_groups = {name: [{'label': i['label'], 'href': _rel(i['page'], res_path.parent) + '#rubrics', 'pdf': _rel(i['pdf'], res_path.parent)}
                          for i in items] for name, items in groups.items()}
    _write(res_path, pages.set_block(res_text, pages.resources_block(link_groups), before=r'^## Syllabuses and exam resources'), written)
    for path in written:
        log(f'wrote {path}')
    return written


def main(argv, root=ROOT, docs=DOCS, pdf=None):
    argv = list(argv)
    if pdf is None:
        pdf = '--no-pdf' not in argv
    try:
        build(Path(root), Path(docs), pdf, log=print)
    except RubricError as error:
        print(error, file=sys.stderr)
        return 1
    except PermissionError as error:
        print(f'could not write a file: {error} (is a PDF open in a viewer? close it and try again)', file=sys.stderr)
        return 1
    except (OSError, KeyError, yaml.YAMLError, subprocess.SubprocessError) as error:
        print(f'could not publish the rubrics: {error!r}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
