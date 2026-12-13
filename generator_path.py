"""Where the shared rubric tool lives: Marking_Tools/Rubric_Generator next to this repo, or the folder in RUBRIC_GENERATOR."""
import os
from pathlib import Path


def find_generator():
    override = os.environ.get('RUBRIC_GENERATOR')
    path = Path(override) if override else Path(__file__).resolve().parents[2] / 'Marking_Tools' / 'Rubric_Generator'
    if not (path / 'rubrics.py').exists():
        raise SystemExit(f'Rubric_Generator not found at {path}. Clone Marking_Tools next to this repo, or set RUBRIC_GENERATOR to its folder.')
    return path
