"""Publish the rubrics on the senior science website (the code lives in Marking_Tools/Rubric_Generator).

    python Science_11-12_Rubrics/build_site.py            # rewrite the page blocks and print the PDFs
    python Science_11-12_Rubrics/build_site.py --no-pdf   # page blocks only

Reads course.yaml. The site is found by site_path.py (the site repo next to this one, or SENIOR_SITE).
Every block is rewritten between markers, so running it twice changes nothing.
Then commit the changed pages and PDFs in the site repo.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from generator_path import find_generator  # noqa: E402
from site_path import find_site  # noqa: E402

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path.insert(0, str(find_generator()))
    docs = find_site() / 'docs'
    from builder import course as course_mod

    # course.yaml's site: docs is only the usual home layout; point it at the site that was actually found
    _load_course = course_mod.load_course

    def load_course(path):
        loaded = _load_course(path)
        if loaded.site:
            loaded.site['docs'] = str(docs)
        return loaded

    course_mod.load_course = load_course
    import rubrics
    print(f'Site: {docs.parent}')
    sys.exit(rubrics.main(['site', str(HERE), *sys.argv[1:]]))
