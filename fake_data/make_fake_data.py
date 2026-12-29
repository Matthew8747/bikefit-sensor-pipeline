"""Make the FAKE dataset used by the demo.

Every value is random. Nothing is copied from, or fitted to, a real rider: ranges are
round numbers chosen by hand, and no effect of the bike fit is built in. Fake riders are
numbered from 901 so they cannot be mistaken for study participants.

    python fake_data/make_fake_data.py                    # rebuild the small spreadsheets
    python fake_data/make_fake_data.py --sensors <dir>    # also write sensor + mocap JSON
"""
import argparse
import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import openpyxl

SEED = 2026
RIDERS = list(range(901, 913))                       # 12 fake riders
SEX = {r: ('Female' if r % 2 else 'Male') for r in RIDERS}
MOCAP_RIDERS = RIDERS[:8]
SESSIONS = (2, 3)
TRIAL_S = 1200                                       # 20-minute trial
FIXED = dt.datetime(2000, 1, 1)                      # file timestamps, so rebuilds match
LABEL = 'FAKE DATA - randomly generated, not from any real person'


def rng_for(*key):
    return np.random.default_rng([SEED, *key])


def save(wb, path):
    ws = wb.create_sheet('FAKE DATA')
    ws['A1'] = LABEL
    wb.properties.title = LABEL
    wb.properties.creator = 'make_fake_data.py'
    wb.properties.created = wb.properties.modified = FIXED
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def rider(r):
    g = rng_for(r)
    f = SEX[r] == 'Female'
    height = float(np.round(g.normal(168 if f else 180, 6), 1))
    weight = float(np.round(g.normal(62 if f else 76, 7), 1))
    return dict(height=height, weight=weight, ftp=int(weight * g.uniform(2.4, 3.8)),
                hr=int(g.integers(145, 180)), cadence=float(g.uniform(80, 95)))


def make_form(out):
    head = ['Id', 'Start time', 'Completion time', 'Email', 'Name', 'Assigned sex at birth',
            'Name (to be deleted after collection concludes)', 'Current gender identity', 'Date of Birth',
            'Height (cm)', 'inside leg length (cm) crotch to floor',
            'arm length (cm) shoulder bone to centre of wrist joint (slight bend in arm)',
            'torso length (cm)', 'foot size (specify EU or UK)', 'body weight (kg)', 'Participant ID',
            'Cycling experience (hrs per week)',
            'Experience level e.g. international, national, competitive, recreational, commute, none ...',
            'What type of cycling? e.g. road, track etc.', 'FTP for following sessions\xa0', 'resting heart rate']
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Sheet1'
    ws.append(head)
    hours = ['none', '1-2', '3', '5 hrs', '8', '2', '10+', '4', '1', '6', '0', '7']
    for i, r in enumerate(RIDERS):
        g, x = rng_for(r, 1), rider(r)
        day = dt.datetime(2000, 1, 3) + dt.timedelta(days=i)
        ws.append([i + 1, day, day + dt.timedelta(minutes=30), f'fake{r}@example.invalid', f'Fake Rider {r}',
                   SEX[r], f'Fake Rider {r}', SEX[r], dt.datetime(1970 + int(g.integers(0, 9)), 1, 1),
                   x['height'], round(x['height'] * 0.46, 1), round(x['height'] * 0.33, 1),
                   round(x['height'] * 0.30, 1), f'{int(g.integers(37, 46))} EU', x['weight'], r, hours[i],
                   'recreational', 'road', x['ftp'], str(int(g.integers(50, 80)))])
    save(wb, out / 'demo' / 'session-1-form.xlsx')


def make_borg(out):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Sheet1'
    ws['A1'] = LABEL
    ws.cell(2, 2).value, ws.cell(2, 9).value = 'Session 2', 'Session 3'
    for c, v in enumerate(['ID', '4m', '9m', '14m', '19m', 'Drop times', 'Drop W', None,
                           '4m', '9m', '14m', '19m', 'Drop times', 'Notes', 'Notes'], 1):
        ws.cell(3, c).value = v
    for i, r in enumerate(RIDERS):
        g = rng_for(r, 2)

        def ratings():
            v = g.uniform(3, 6) + np.cumsum([0, *g.uniform(0, 1.6, 3)])
            return [float(np.clip(round(x * 2) / 2, 0, 10)) for x in v]
        drop = i % 5 == 0
        row = [r, *ratings(), '6, 12' if drop else None, 10 if drop else None, None, *ratings(),
               None, 'fake note' if drop else None, None]
        for c, v in enumerate(row, 1):
            ws.cell(4 + i, c).value = v
    save(wb, out / 'borg' / 'borg.xlsx')


COSMED_COLS = {9: 't', 10: 'Rf', 11: 'VT', 12: 'VE', 13: 'IV', 14: 'VO2', 15: 'VCO2', 16: 'RQ', 17: 'O2exp',
               18: 'CO2exp', 19: 'VE/VO2', 20: 'VE/VCO2', 21: 'VO2/kg', 22: 'METS', 23: 'FeO2', 24: 'FeCO2',
               25: 'FetO2', 26: 'FetCO2', 27: 'FiO2', 28: 'FiCO2', 29: 'PeO2', 30: 'PeCO2', 31: 'PetO2',
               32: 'PetCO2', 33: 'Phase', 34: 'Marker', 40: 'EEkc', 41: 'EEh', 44: 'EEkg', 46: 'Fat', 47: 'CHO',
               71: 'Cadence'}


def make_cosmed(out, r, s):
    g, x = rng_for(r, s, 3), rider(r)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Data'
    left = [('ID1', 'FAKE', 'Test date', '01/01/2000', 'Barometric Pressure (mmHg)', 760),
            ('Last Name', 'FAKE', 'Test Time', '12:00:00', 'Ambient Temperature (C)', 20),
            ('First Name', 'FAKE', None, None, 'Ambient Humidity (%)', 50),
            ('Gender', SEX[r], None, None, None, None), ('Age', 25, None, None, None, None),
            ('Height (cm)', x['height'], None, None, None, None),
            ('Weight (kg)', x['weight'], None, None, 'STPD', 0.9)]
    for i, (a, b, c, d, e, f) in enumerate(left, 1):
        for col, v in zip((1, 2, 4, 5, 7, 8), (a, b, c, d, e, f)):
            ws.cell(i, col).value = v
    for k, name in COSMED_COLS.items():
        ws.cell(1, k + 1).value = name
    peak = x['weight'] * g.uniform(38, 52)
    t, row = 0.0, 4
    while t < TRIAL_S:
        vo2 = peak * (0.35 + 0.65 * (1 - math.exp(-t / 60))) * g.normal(1, 0.04)
        rq = g.normal(0.95, 0.02)
        rf = g.normal(38, 2)
        ve = vo2 / g.normal(30, 1)
        v = {'t': dt.time(0, int(t // 60), int(t % 60)), 'Rf': rf, 'VT': ve / rf, 'VE': ve, 'VO2': vo2,
             'VCO2': vo2 * rq, 'RQ': rq, 'VE/VO2': ve / vo2 * 1000, 'VE/VCO2': ve / (vo2 * rq) * 1000,
             'VO2/kg': vo2 / x['weight'], 'METS': vo2 / x['weight'] / 3.5, 'PetO2': g.normal(105, 2),
             'PetCO2': g.normal(38, 1), 'Phase': 'EXERCISE', 'EEkc': vo2 * 7, 'EEh': vo2 * 0.3,
             'Fat': abs(g.normal(0.4, 0.1)), 'CHO': abs(g.normal(3, 0.3)), 'Cadence': g.normal(x['cadence'], 2)}
        for k, name in COSMED_COLS.items():
            if name in v:
                ws.cell(row, k + 1).value = round(v[name], 3) if isinstance(v[name], float) else v[name]
        t += float(g.uniform(2.5, 3.5))
        row += 1
    save(wb, out / 'cosmed' / f'participant-{r}-session-{s}.xlsx')


# ---- Large sensor files: written only for the demo run, never committed -------------------
T0 = 946_728_000_000                                 # 1 Jan 2000, in Unix milliseconds


def make_site(out, r, s):
    g, x = rng_for(r, s, 4), rider(r)

    def rnd(a, n=3):
        return np.round(a, n).tolist()

    def times(step):
        return [T0 + int(1000 * k) for k in np.arange(0, TRIAL_S, step)]

    def grid(n):
        yy, xx = np.mgrid[0:n, 0:n]
        c = (n - 1) / 2
        return 300 * np.exp(-((yy - c * g.uniform(.9, 1.1)) ** 2 + (xx - c * g.uniform(.9, 1.1)) ** 2) / (n * 1.2))

    data = []
    for st, n in ((1, 20), (3, 5), (4, 5), (5, 5)):
        base = grid(n)
        data.append([{'sensor_type': st, 'timestamp': t, 'sensor_data': rnd(base * g.normal(1, .05), 1)}
                     for t in times(10)])
    for st in (2, 9):
        off, load = g.uniform(100, 200, 3), g.uniform(20, 60, 3)
        data.append([{'sensor_type': st, 'timestamp': t,
                      **{f'strain_{k}': round(float(off[k] + (load[k] if i > 5 else 0) + g.normal(0, 3)), 2)
                         for k in range(3)}} for i, t in enumerate(times(2))])
    data.append([{'sensor_type': 6, 'timestamp': t, 'Power': round(float(g.normal(x['ftp'], 4)), 1),
                  'RPM': round(float(g.normal(x['cadence'], 2)), 1)} for t in times(1)])
    data.append([{'sensor_type': 8, 'timestamp': t, 'Heart Rate': int(g.normal(x['hr'], 2))} for t in times(2)])
    data.append([{'sensor_type': 13, 'timestamp': t, 'Balance': round(float(g.normal(50, 1.5)), 1)} for t in times(2)])
    off = g.uniform(50, 90, 2)
    data.append([{'sensor_type': 14, 'timestamp': t, 'sensor_0': round(float(off[0] + 20 * math.sin(i)), 2),
                  'sensor_1': round(float(off[1] + 20 * math.sin(i)), 2)} for i, t in enumerate(times(1))])
    macs = ['8383', '8386', '9244', '9245', '9246', '9247', '9248', '9249']   # keys in config.yaml
    level = {m: g.uniform(35, 65) for m in macs}
    data.append([{'sensor_type': 11, 'timestamp': t, 'device_mac': m,
                  'current_saturated_hgb_percent': round(float(np.clip(g.normal(level[m], 3), 1, 99)), 1),
                  'total_hgb_concentration': round(float(g.normal(12, .2)), 2)} for t in times(5) for m in macs])
    ids = ['0', '1', '2', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18']
    burst = {k: g.uniform(1.0, 3.0) for k in ids}
    trig = []
    for t in times(4):
        gate = np.sin(np.arange(34) / 34 * 2 * np.pi) > 0
        pk = {}
        for k in ids:
            pk[k] = {'EMG 1': rnd(g.normal(0, 1, 34) * np.where(gate, burst[k], .4))}
            for ax, m in zip('XYZ', (0, 0, 9.8)):
                pk[k]['ACC ' + ax] = rnd(g.normal(m, .5, 8), 2)
                pk[k]['GYRO ' + ax] = rnd(g.normal(0, 40, 20), 1)
        trig.append({'sensor_type': 10, 'timestamp': t, 'data': pk})
    data.append(trig)
    doc = {'_id': f'FAKE-{r}-{s}', 'note': LABEL, 'sessionId': f'FAKE-{r}', 'name': f'session {s}',
           'dateCreated': '2000-01-01T12:00:00Z', 'duration': f'{TRIAL_S}s', 'bikeAdjustments': {},
           'trignoPositions': [], 'moxyPositions': [],
           'user': {'username': f'participant-{r}', 'sex': SEX[r], 'heightCM': x['height'], 'weightKG': x['weight']},
           'sensorData': data}
    path = out / 'site-data' / f'participant-{r}-session-{s}.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc))


def make_mocap(out, r, s, seconds=140, fs=100):
    g, x = rng_for(r, s, 5), rider(r)
    n = seconds * fs
    phase = 2 * np.pi * np.cumsum(g.normal(x['cadence'], 1, n)) / 60 / fs

    def rot(deg):
        a = np.radians(deg)
        m = np.zeros((n, 16))
        m[:, 0] = m[:, 15] = 1
        m[:, 5] = m[:, 10] = np.round(np.cos(a), 4)
        m[:, 6], m[:, 9] = np.round(-np.sin(a), 4), np.round(np.sin(a), 4)
        return [[int(v) if v in (0, 1) else v for v in row] for row in m.tolist()]

    segs = [{'name': 'pelvis', 'pose': rot(np.zeros(n))}]
    for side, lag in (('l', np.pi), ('r', 0)):
        hip = 70 + g.normal(0, 3) + 20 * np.cos(phase + lag)
        knee = -(70 + g.normal(0, 3)) - 35 * np.cos(phase + lag)
        ankle = g.normal(0, 3) + 8 * np.cos(phase + lag + 1)
        segs += [{'name': f'{side}_thigh', 'pose': rot(hip)}, {'name': f'{side}_shank', 'pose': rot(hip + knee)},
                 {'name': f'{side}_foot', 'pose': rot(hip + knee + ankle)}]
    d = out / 'mo-cap'
    d.mkdir(parents=True, exist_ok=True)
    (d / f'participant-{r}-session-{s}.json').write_text(json.dumps(
        {'note': LABEL, 'data': {'subjects': [{'segments': segs}]}, 'trial': {'frame_rate': fs}}))


def make_small(out):
    make_form(out)
    make_borg(out)
    for r in RIDERS:
        for s in SESSIONS:
            make_cosmed(out, r, s)


def make_sensors(out):
    for r in RIDERS:
        for s in SESSIONS:
            make_site(out, r, s)
            if r in MOCAP_RIDERS:
                make_mocap(out, r, s)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--sensors', type=Path, help='folder for the large fake sensor files')
    a = ap.parse_args()
    make_small(Path(__file__).resolve().parent)
    if a.sensors:
        make_sensors(a.sensors)
    print(LABEL)
