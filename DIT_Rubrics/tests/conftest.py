import os
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
_override = os.environ.get('RUBRIC_GENERATOR')
GENERATOR = Path(_override) if _override else COURSE.parent / 'Marking_Tools' / 'Rubric_Generator'
if not (GENERATOR / 'rubrics.py').exists():
    raise SystemExit(f'Rubric_Generator not found at {GENERATOR}. Clone Marking_Tools next to this folder, or set RUBRIC_GENERATOR to its folder.')
sys.path.insert(0, str(GENERATOR))
