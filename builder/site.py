"""Render loaded rubric sheets for the website (Markdown) and for printing (HTML)."""
import html as _html
import re

from builder.model import LEVELS, ROWS
from builder.style import LEVEL_FILLS

ROW_TITLES = {'knowledge': 'Knowledge and understanding', 'application': 'Application'}


# A subscript is "_" right after a letter, then letters or digits (and the symbols ⊥ and ∥), for example F_x, f_s,max, v_AB.
# Write a space before anything that is not part of the subscript: "μ_s N", not "μ_sN".
SUBSCRIPT = re.compile(r'(?<=[^\W\d_])_([A-Za-z0-9⊥∥]+(?:,[A-Za-z0-9]+)*)')


def _convert(text, literal):
    parts, pos = [], 0
    for m in SUBSCRIPT.finditer(text):
        parts.append(literal(text[pos:m.start()]))
        parts.append(f'<sub>{m.group(1)}</sub>')
        pos = m.end()
    parts.append(literal(text[pos:]))
    return ''.join(parts)


def _markdown_literal(text):
    for ch in ('\\', '_', '*', '|'):
        text = text.replace(ch, '\\' + ch)
    return text


def escape(text):
    """Make a bullet safe in Markdown: subscripts become <sub>, and other symbols stay literal (never emphasis or a table break)."""
    return _convert(text, _markdown_literal)


def escape_html(text):
    return _convert(text, lambda t: _html.escape(t, quote=False))


def _levels(ladder):
    return {item['key']: item for item in ladder['levels']}


def render_sheets_markdown(sheets, ladder, pdf_href=None):
    """One expandable per sheet, with one tab per level and the two rows stacked inside each tab."""
    levels = _levels(ladder)
    out = []
    if pdf_href:
        out.append(f'[Download all these rubrics (PDF)]({pdf_href}){{ .md-button }}\n')
    for sheet in sheets:
        out.append(f'??? abstract "{sheet.title}"\n')
        for key in LEVELS:
            info = levels[key]
            out.append(f'    === "{info["name"]} · {info["band"]}"\n')
            for row in ROWS:
                out.append(f'        **{ROW_TITLES[row]}**\n')
                out.extend(f'        - {escape(b.text)}' for b in sheet.cells[(key, row)])
                out.append('')
        out.append('')
    return '\n'.join(out).rstrip() + '\n'


_CSS = """
@page { size: A4 landscape; margin: 10mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 9pt; color: #1f1f1f; margin: 0; }
section { page-break-after: always; }
section:last-child { page-break-after: auto; }
h1 { font-size: 15pt; margin: 0 0 2mm 0; }
p.intro { margin: 0 0 3mm 0; font-size: 9pt; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { border: 0.5pt solid #a6a6a6; padding: 1.2mm; vertical-align: top; text-align: left; }
th.label, td.label { width: 17mm; font-weight: bold; background: #f2f2f2; }
th.level { font-size: 1.05em; }
td ul { margin: 0; padding-left: 4mm; }
td li { margin-bottom: 1mm; line-height: 1.22; }
"""


PAGE_HEIGHT_PT = 595 - 2 * 30        # A4 landscape less the page margins
FIXED_PT = 78                        # title, intro and the level header row
COLUMN_PT = (297 - 20 - 17) / 6 * 2.835 - 24    # level column width less padding and bullet indent
SIZES = [10, 9.5, 9, 8.5, 8, 7.5, 7, 6.5]


def font_size_for(sheet):
    """The largest print size at which the whole rubric (both rows) is expected to fit on one landscape page."""
    for size in SIZES:
        chars_per_line = COLUMN_PT / (size * 0.5)
        total = 0
        for row in ROWS:
            tallest = 0
            for key in LEVELS:
                lines = sum(-(-len(b.text) // int(chars_per_line)) for b in sheet.cells[(key, row)])
                tallest = max(tallest, lines * size * 1.22 + len(sheet.cells[(key, row)]) * 4 + 9)
            total += tallest
        if total + FIXED_PT <= PAGE_HEIGHT_PT:
            return size
    return SIZES[-1]


def render_print_html(title, sheets, ladder, intro):
    levels = _levels(ladder)
    head = ''.join(
        f'<th class="level {key}" style="background:#{LEVEL_FILLS[key]}">{escape_html(levels[key]["name"])}'
        f' ({escape_html(levels[key]["grade"])})<br><small>{escape_html(levels[key]["band"])}</small></th>' for key in LEVELS)
    parts = [f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{escape_html(title)}</title><style>{_CSS}</style></head><body>']
    for sheet in sheets:
        parts.append(f'<section><h1>{escape_html(sheet.title)}</h1><p class="intro">{escape_html(intro)}</p>')
        parts.append(f'<table style="font-size:{font_size_for(sheet)}pt"><thead><tr><th class="label"></th>{head}</tr></thead><tbody>')
        for row in ROWS:
            cells = ''.join(
                '<td><ul>' + ''.join(f'<li>{escape_html(b.text)}</li>' for b in sheet.cells[(key, row)]) + '</ul></td>' for key in LEVELS)
            parts.append(f'<tr><td class="label">{ROW_TITLES[row]}</td>{cells}</tr>')
        parts.append('</tbody></table></section>')
    parts.append('</body></html>')
    return ''.join(parts)
