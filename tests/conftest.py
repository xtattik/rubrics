import sys
from pathlib import Path

RUBRICS = Path(__file__).resolve().parent.parent
ROOT = RUBRICS.parent
sys.path.insert(0, str(RUBRICS))

import generator_path  # noqa: E402

sys.path.insert(0, str(generator_path.find_generator()))

from builder import course as _course  # noqa: E402

PHYSICS = _course.load_course(RUBRICS)
LADDER = PHYSICS.ladder
