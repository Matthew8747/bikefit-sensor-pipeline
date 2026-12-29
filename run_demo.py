"""Run the pipeline on FAKE data.

    python run_demo.py            # all eight notebooks
    python run_demo.py --quick    # notebooks 1-3 only (spreadsheets, no sensor files)

Works in a fresh copy called demo_run/, so your code and any real data folders are never
touched. Results say nothing about bike fitting: the data is random.
"""
import argparse
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUN = ROOT / 'demo_run'
sys.path.insert(0, str(ROOT / 'fake_data'))

NOTEBOOKS = ['01_demographics', '02_borg_rpe', '03_cosmed', '04_mocap', '05_site_data',
             '06_gender_analysis', '07_feature_fusion_ml', '08_report']


def stamp(path):
    """Write FAKE DATA across a chart, so it can't be mistaken for a result."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert('RGB')
    font = ImageFont.load_default(size=max(14, im.width // 40))
    ImageDraw.Draw(im).text((6, 4), 'FAKE DATA', fill=(200, 0, 0), font=font)
    im.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--quick', action='store_true', help='notebooks 1-3 only')
    a = ap.parse_args()

    import nbformat
    from nbclient import NotebookClient
    from make_fake_data import LABEL, make_sensors

    if RUN.exists():
        shutil.rmtree(RUN)
    (RUN / 'notebooks').mkdir(parents=True)
    for f in ('config.yaml', 'loading.py', 'mocap.py', 'preprocessing.py'):
        shutil.copy2(ROOT / f, RUN / f)
    for d in ('demo', 'borg', 'cosmed'):
        shutil.copytree(ROOT / 'fake_data' / d, RUN / d)
    print(LABEL)
    if not a.quick:
        print('Making fake sensor files ...', flush=True)
        make_sensors(RUN)

    for name in NOTEBOOKS[:3] if a.quick else NOTEBOOKS:
        t = time.time()
        nb = nbformat.read(ROOT / 'notebooks' / f'{name}.ipynb', as_version=4)
        nb.cells.insert(0, nbformat.v4.new_markdown_cell(f'# {LABEL}'))
        NotebookClient(nb, timeout=None, kernel_name='python3',
                       resources={'metadata': {'path': str(RUN / 'notebooks')}}).execute()
        nbformat.write(nb, RUN / 'notebooks' / f'{name}.ipynb')
        print(f'  {name:<22} ok  {time.time() - t:5.0f} s', flush=True)

    for png in (RUN / 'processed').rglob('*.png'):
        stamp(png)
    n = len(list((RUN / 'processed').glob('*.csv')))
    print(f'Done. {n} tables and the charts are in {(RUN / "processed").relative_to(ROOT)}/')


if __name__ == '__main__':
    main()
