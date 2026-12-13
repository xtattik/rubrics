"""Colours and borders shared by the workbook sheets."""
from openpyxl.styles import Border, Side

from builder.model import LEVELS

LEVEL_FILLS = dict(zip(LEVELS, ['F2F2F2', 'DCEBF7', 'B9D8EE', '8FC1E3', '5FA5D3', 'D9C2EA']))
INK = '1F1F1F'
SIDE = Side(style='thin', color='A6A6A6')
BORDER = Border(left=SIDE, right=SIDE, top=SIDE, bottom=SIDE)
DOT = ' · '
