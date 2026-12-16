"""Build a rubric workbook (the code lives in Marking_Tools/Rubric_Generator).

    python Science_11-12_Rubrics/build.py physics-11

Reads workbooks/<name>.yaml, checks every sheet, prints warnings, and writes out/<title>.xlsx.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from generator_path import find_generator  # noqa: E402

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2:
        print('usage: build.py <workbook name>   (for example: build.py physics-11)', file=sys.stderr)
        sys.exit(1)
    sys.path.insert(0, str(find_generator()))
    import rubrics
    sys.exit(rubrics.main(['workbook', str(HERE), sys.argv[1]]))
