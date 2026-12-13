"""Build a rubric workbook.

    venv/Scripts/python.exe rubrics/build.py physics-11

Reads rubrics/workbooks/<name>.yaml, checks every sheet, prints warnings, and writes rubrics/out/<title>.xlsx.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from builder import workbook  # noqa: E402
from builder.model import RubricError  # noqa: E402


def main(argv, root=ROOT):
    if len(argv) != 1:
        print('usage: build.py <workbook name>   (for example: build.py physics-11)', file=sys.stderr)
        return 1
    root = Path(root)
    definition_path = root / 'workbooks' / f'{argv[0]}.yaml'
    if not definition_path.exists():
        print(f"no workbook definition called '{argv[0]}' (looked for {definition_path})", file=sys.stderr)
        return 1
    try:
        definition = yaml.safe_load(definition_path.read_text(encoding='utf-8'))
        if not isinstance(definition, dict):
            print(f'could not build {argv[0]}: {definition_path.name} must be a mapping with title, syllabus, skills and topics', file=sys.stderr)
            return 1
        path = workbook.build_workbook(definition, root, root / 'out', log=lambda m: print('warning:', m))
    except RubricError as error:
        print(error, file=sys.stderr)
        return 1
    except PermissionError as error:
        print(f'could not write the workbook for {argv[0]}: {error} (is it open in Excel? close it and try again)', file=sys.stderr)
        return 1
    except (OSError, KeyError, yaml.YAMLError) as error:
        print(f'could not build {argv[0]}: {error!r}', file=sys.stderr)
        return 1
    print(path)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
