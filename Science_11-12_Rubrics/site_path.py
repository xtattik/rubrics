"""Where the senior science website lives: the folder in SENIOR_SITE, or the site repo next to this rubrics repo
(C:\\Code Projects\\Senior_Science_Site, or senior_science_website if it was cloned under its GitHub name)."""
import os
from pathlib import Path

SIBLING_NAMES = ('Senior_Science_Site', 'senior_science_website')


def find_site():
    override = os.environ.get('SENIOR_SITE')
    base = Path(__file__).resolve().parents[2]
    candidates = [Path(override)] if override else [base / name for name in SIBLING_NAMES]
    for path in candidates:
        if (path / 'docs').is_dir() and (path / 'mkdocs.yml').exists():
            return path.absolute()
    where = candidates[0] if override else base / SIBLING_NAMES[0]
    raise SystemExit(f'Senior science site not found at {where}. Clone senior_science_website next to the rubrics repo, or set SENIOR_SITE to its folder.')
