"""Publish the rubrics on the website (the code lives in Marking_Tools/Rubric_Generator).

    venv/Scripts/python.exe rubrics/build_site.py            # rewrite the page blocks and print the PDFs
    venv/Scripts/python.exe rubrics/build_site.py --no-pdf   # page blocks only

Reads rubrics/course.yaml. Every block is rewritten between markers, so running it twice changes nothing.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from generator_path import find_generator  # noqa: E402

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path.insert(0, str(find_generator()))
    import rubrics
    sys.exit(rubrics.main(['site', str(HERE), *sys.argv[1:]]))
