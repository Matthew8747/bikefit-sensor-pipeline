"""Data-entry fixes for the demographics form and the Borg sheet.

Makes corrected COPIES; the originals are not changed:
  demo/session-1-form.xlsx -> demo/session-1-form_v2.xlsx
  borg/borg_v2.xlsx        -> borg/borg_v3.xlsx

Rules are general (no rider is named in this code):
  D1  Date columns (Start time, Completion time, Date of Birth) holding an Excel serial
      number instead of a date: convert the serial to the date it stands for.
  D2  Every participant was 18 or older. A date of birth giving age < 18 at form
      completion is a typing error: blank it (age becomes missing; nothing is guessed).
  D3  "Cycling experience (hrs per week)" entries written as a distance ("N km"):
      not hours. Replace with "not reported (N km per week)", which the notebook parser
      reads as missing.
  B1  Borg drop-time cells written as a count ("xN" = N drops, times not recorded):
      blank the time cell and write a note in the rider's note column (H).
      Notebook 02 then records a drop with unknown timing.

Change logs never contain dates of birth.
Usage: python fix_inputs.py --repo <repo root>
"""
import argparse, csv, datetime as dt, re, sys
from collections import Counter
from pathlib import Path

import openpyxl
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--repo', required=True)
ap.add_argument('--logdir', help='where to write change logs (default <repo>/pipeline_v2/data_fixes)')
A = ap.parse_args()
R = Path(A.repo)
LOG = Path(A.logdir) if A.logdir else R / 'pipeline_v2' / 'data_fixes'
LOG.mkdir(parents=True, exist_ok=True)
EPOCH = dt.datetime(1899, 12, 30)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# ------------------------------------------------------------------ demographics
src, dst = R / 'demo' / 'session-1-form.xlsx', R / 'demo' / 'session-1-form_v2.xlsx'
if dst.exists():
    sys.exit(f'{dst} already exists; stopping (new files only).')
wb = openpyxl.load_workbook(src)
ws = wb['Sheet1']
hdr = [c.value for c in ws[1]]
col = {h: i + 1 for i, h in enumerate(hdr)}
DATE_COLS = ['Start time', 'Completion time', 'Date of Birth']
HRS = 'Cycling experience (hrs per week)'
PID = 'Participant ID'
fmt = {}
for c in DATE_COLS:
    fmts = Counter(ws.cell(r, col[c]).number_format for r in range(2, ws.max_row + 1)
                   if isinstance(ws.cell(r, col[c]).value, dt.datetime))
    fmt[c] = fmts.most_common(1)[0][0]
changes = []
for r in range(2, ws.max_row + 1):
    pid = ws.cell(r, col[PID]).value
    if pid is None:
        continue
    for c in DATE_COLS:                                   # D1
        cell = ws.cell(r, col[c])
        if is_num(cell.value):
            cell.value = EPOCH + dt.timedelta(seconds=round(float(cell.value) * 86400))
            cell.number_format = fmt[c]
            changes.append((r, pid, c, 'D1', 'Excel serial number -> date', 'value not shown' if c == 'Date of Birth' else str(cell.value)))
    dob, end = ws.cell(r, col['Date of Birth']).value, ws.cell(r, col['Completion time']).value
    if isinstance(dob, dt.datetime) and isinstance(end, dt.datetime):     # D2
        age = (end - dob).days / 365.25
        if age < 18:
            ws.cell(r, col['Date of Birth']).value = None
            changes.append((r, pid, 'Date of Birth', 'D2', f'implied age {age:.1f} < 18', 'blanked'))
    h = ws.cell(r, col[HRS])                              # D3
    m = re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(k|km|kms|k/week|km/week)\s*', str(h.value or ''), flags=re.I)
    if m:
        new = f'not reported ({m.group(1)} km per week)'
        changes.append((r, pid, HRS, 'D3', repr(h.value), new))
        h.value = new
wb.save(dst)
with open(LOG / 'changes_session-1-form_v2.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet_row', 'participant_id', 'column', 'rule', 'was', 'now'])
    w.writerows(changes)
print(f'demographics: {len(changes)} cells changed -> {dst.name}')
for ch in changes:
    print('  ', ch)

# check, the way notebook 01 reads it
d = pd.read_excel(dst, sheet_name='Sheet1')
d = d[pd.to_numeric(d[PID], errors='coerce').notna()]
age = (pd.to_datetime(d['Completion time'], errors='coerce') - pd.to_datetime(d['Date of Birth'], errors='coerce')).dt.days / 365.25
print(f'check: riders {len(d)}; age missing {int(age.isna().sum())}; age < 18: {int((age < 18).sum())}; '
      f'range {age.min():.1f}-{age.max():.1f}')
assert (age.dropna() >= 18).all()

# ------------------------------------------------------------------ Borg
bsrc, bdst = R / 'borg' / 'borg_v2.xlsx', R / 'borg' / 'borg_v3.xlsx'
if bdst.exists():
    sys.exit(f'{bdst} already exists; stopping (new files only).')
wb = openpyxl.load_workbook(bsrc)
ws = wb['Sheet1']
DROP_COLS, NOTE_COL = [6, 13], 8                         # F = S2 drop times, M = S3 drop times, H = notes
bchanges = []
for r in range(4, ws.max_row + 1):
    pid = ws.cell(r, 1).value
    for c in DROP_COLS:
        v = ws.cell(r, c).value
        m = re.fullmatch(r'\s*x\s*(\d+)\s*', str(v or ''), flags=re.I)
        if m:                                            # B1
            note = f"{m.group(1)} drops, times not recorded (sheet said '{v}')"
            old = ws.cell(r, NOTE_COL).value
            ws.cell(r, NOTE_COL).value = note if not old else f'{old}; {note}'
            ws.cell(r, c).value = None
            bchanges.append((r, pid, 'S2' if c == 6 else 'S3', 'B1', repr(v), note))
wb.save(bdst)
with open(LOG / 'changes_borg_v3.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['sheet_row', 'participant_id', 'session', 'rule', 'was', 'now'])
    w.writerows(bchanges)
print(f'borg: {len(bchanges)} cells changed -> {bdst.name}')
for ch in bchanges:
    print('  ', ch)

print('done')
