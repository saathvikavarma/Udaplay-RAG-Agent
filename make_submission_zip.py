"""Create a submission zip with executed notebooks + artifacts.

Usage:
  python make_submission_zip.py
  python make_submission_zip.py --execute

If --execute is used:
  - executes notebooks in-place (so outputs are saved)
  - exports HTML copies into outputs/
  - then creates Udaplay_submission.zip one level above the project folder
"""

import argparse
import subprocess
from pathlib import Path
import zipfile


def run(cmd: list[str]):
    print('Running:', ' '.join(cmd))
    subprocess.check_call(cmd)


def execute_notebook(nb: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    run(['jupyter', 'nbconvert', '--to', 'notebook', '--execute', '--inplace', str(nb)])
    run(['jupyter', 'nbconvert', '--to', 'html', '--output-dir', str(out_dir), str(nb)])


def zip_project(root: Path, zip_path: Path):
    include = ['notebooks', 'src', 'data', 'vectorstore', 'reports', 'outputs', 'requirements.txt', 'README.md']
    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for name in include:
            p = root / name
            if p.is_file():
                z.write(p, arcname=str(p.relative_to(root)))
            elif p.is_dir():
                for fp in p.rglob('*'):
                    if fp.is_file():
                        z.write(fp, arcname=str(fp.relative_to(root)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--execute', action='store_true')
    args = ap.parse_args()

    root = Path(__file__).resolve().parent
    out_dir = root / 'outputs'

    if args.execute:
        execute_notebook(root / 'notebooks' / 'Udaplay_01_solution_project.ipynb', out_dir)
        execute_notebook(root / 'notebooks' / 'Udaplay_02_solution_project.ipynb', out_dir)

    zip_path = root.parent / 'Udaplay_submission.zip'
    if zip_path.exists():
        zip_path.unlink()

    zip_project(root, zip_path)
    print('Created:', zip_path)


if __name__ == '__main__':
    main()
