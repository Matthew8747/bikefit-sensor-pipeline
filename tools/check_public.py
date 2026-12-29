"""Stop private material reaching git. Standard library only.

    python tools/check_public.py            # check every file in the repo folder
    python tools/check_public.py --staged   # check only files staged for commit (used by the hook)

Fails on: notebook outputs, data files outside fake_data/, participant numbers outside the
fake range (901-912), e-mail addresses, and local drive paths. It can't recognise a name.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {'.git', '.venv', 'venv', 'demo_run', '__pycache__', '.ipynb_checkpoints'}
DATA = {'.xlsx', '.xls', '.csv', '.tsv', '.json', '.gz', '.xml', '.bson', '.qtm', '.c3d', '.npy', '.npz',
        '.parquet', '.pkl', '.zip', '.pdf', '.html', '.jpg', '.jpeg', '.mp4', '.png'}
OK = re.compile(r'^(fake_data/(demo/session-1-form|borg/borg|cosmed/participant-9(0[1-9]|1[0-2])-session-[23])\.xlsx'
                r'|docs/figures/[a-z_]+\.png|Matthew_Pearson_Dissertation\.pdf)$')
RULES = {
    'participant number': re.compile(r'(?i)\b(?:participant|rider)s?[-_ ]?(?!9(?:0[1-9]|1[0-2])\b)\d{1,3}\b'),
    'e-mail address': re.compile(r'[\w.+-]+@(?!example\.invalid)[\w-]+\.[\w.]+'),
    'local path': re.compile(r'(?i)\b[A-Z]:[\\/]{1,2}[A-Za-z0-9_]'),
}
# generic wording that is not about a real rider
ALLOW = re.compile(r'participant-1-session-2\.xlsx|participant-99|participant-9\?\?')


def files():
    if '--staged' in sys.argv:
        out = subprocess.run(['git', 'diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z'],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
        return [ROOT / f for f in out.split('\0') if f]
    return [p for p in ROOT.rglob('*') if p.is_file() and not SKIP & set(p.relative_to(ROOT).parts)]


def main():
    bad, paths = [], files()
    for p in paths:
        rel = p.relative_to(ROOT).as_posix()
        if p.suffix.lower() in DATA:
            if not OK.match(rel):
                bad.append(f'{rel}: data-type file outside the allowed list')
            continue
        if p == Path(__file__).resolve():        # this file holds the patterns themselves
            continue
        text = p.read_text(encoding='utf-8', errors='replace')
        if p.suffix == '.ipynb':
            cells = json.loads(text)['cells']
            text = '\n'.join(''.join(c['source']) for c in cells)
            for i, c in enumerate(cells):
                if c.get('outputs') or c.get('execution_count'):
                    bad.append(f'{rel}: cell {i} has saved output')
        for n, line in enumerate(ALLOW.sub('', text).splitlines(), 1):
            for label, rule in RULES.items():
                if rule.search(line):
                    bad.append(f'{rel}:{n}: {label}')
    print('\n'.join(bad) if bad else f'OK: {len(paths)} files checked')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
