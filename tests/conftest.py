import sys
from pathlib import Path

RUBRICS = Path(__file__).resolve().parent.parent
ROOT = RUBRICS.parent
sys.path.insert(0, str(RUBRICS))
