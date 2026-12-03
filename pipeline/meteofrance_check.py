#!/usr/bin/env python3
"""Check the score's modelled weather in France against Météo-France stations (docs/france-plan.md section 3).

Météo-France daily climate data (meteo.data.gouv.fr, "Données climatologiques de base - quotidiennes", Licence
Ouverte 2.0): one file per département and period, downloaded to data/raw/meteofrance/ (git-ignored):
  https://meteofrance.s3.sbg.io.cloud.ovh.net/data/synchro_ftp/BASE/QUOT/Q_<dep>_previous-1950-2024_RR-T-Vent.csv.gz
  and Q_<dep>_latest-2025-2026_RR-T-Vent.csv.gz (Corsica is département 20).
Fields used: RR (mm, 06-06 UTC, credited to the day it starts), TX (deg C), FXI (max instantaneous gust at 10 m,
m/s x 3.6 -> km/h). Values flagged doubtful (Q = 2) are dropped.

For each test place: the nearest station within MAX_KM with at least MIN_COVER of its days 2017-2025 for TX and RR,
preferring one with gusts too. The model is the score's own weather point nearest the station (WORK/weather), with
its daily high moved from the model's height to the station's at LAPSE C/km, as weather_score.py does.
Measures over the days both have (HANDOVER 4.2): mean high, wet days (>= 1 mm), rideable days (high >= 11 C, < 1 mm,
gust < 50 km/h; only where the station has gusts), each scaled to a year. The raw daily data is never committed;
the summary goes to data/processed/station_checks/meteofrance.json.
Usage (score venv, DC_CACHE set): python pipeline/meteofrance_check.py
"""
import csv, datetime as dt, glob, gzip, io, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score'))
from common import ROOT, WORK

RAW = os.path.join(ROOT, 'data', 'raw', 'meteofrance')
OUT = os.path.join(ROOT, 'data', 'processed', 'station_checks', 'meteofrance.json')
MAX_KM, MIN_COVER, LAPSE = 25, 0.85, 6.5
D0, NDAYS = dt.date(2017, 1, 1), 3287
# test places (docs/france-plan.md section 5, item 6) plus areas that rank well, spread across France's climates
PLACES = [
    ('Bédoin (Ventoux)', 44.124, 5.180), ("Le Bourg-d'Oisans", 45.055, 6.030), ('Luz-Saint-Sauveur', 42.873, -0.003),
    ('Annecy', 45.899, 6.129), ('Céret', 42.486, 2.748), ('Vence', 43.722, 7.112), ('Millau', 44.098, 3.078),
    ('Corte', 42.306, 9.150), ('Ajaccio', 41.919, 8.738), ('Bagnères-de-Luchon', 42.790, 0.594), ('Briançon', 44.899, 6.643),
    ('Nice', 43.703, 7.266), ('Aix-en-Provence', 43.529, 5.447), ('Chambéry (Savoie)', 45.566, 5.920),
    ('Bugey (Ain)', 45.830, 5.720), ('Pau', 43.296, -0.370), ('Clermont-Ferrand', 45.778, 3.087), ('Foix (Ariège)', 42.965, 1.607),
    ('Die (Drôme)', 44.754, 5.370), ('Digne-les-Bains', 44.092, 6.236), ('Draguignan (Var)', 43.537, 6.465),
]

def km(a, b, c, d):
    return math.hypot((a - c) * 111.2, (b - d) * 111.2 * math.cos(math.radians(a)))

def num(v, q):
    return None if v == '' or q == '2' else float(v)

def load_stations():
    st = {}
    for f in sorted(glob.glob(os.path.join(RAW, 'Q_*_RR-T-Vent.csv.gz'))):
        with gzip.open(f, 'rt', encoding='utf-8', errors='replace') as fh:
            r = csv.reader(fh, delimiter=';'); h = next(r); ix = {k: i for i, k in enumerate(h)}
            for row in r:
                d = row[ix['AAAAMMJJ']]
                if not '20170101' <= d <= '20251231': continue
                k = row[ix['NUM_POSTE']]
                s = st.get(k)
                if s is None:
                    s = st[k] = {'id': k, 'name': row[ix['NOM_USUEL']], 'lat': float(row[ix['LAT']]), 'lon': float(row[ix['LON']]),
                                 'alt': float(row[ix['ALTI']]), 'tx': np.full(NDAYS, np.nan), 'rr': np.full(NDAYS, np.nan), 'fx': np.full(NDAYS, np.nan)}
                i = (dt.date(int(d[:4]), int(d[4:6]), int(d[6:])) - D0).days
                for key, col in (('tx', 'TX'), ('rr', 'RR'), ('fx', 'FXI')):
                    v = num(row[ix[col]], row[ix['Q' + col]])
                    if v is not None: s[key][i] = v * 3.6 if key == 'fx' else v
        print(f'{os.path.basename(f)}: {len(st):,} stations so far', file=sys.stderr, flush=True)
    return st

def main():
    st = load_stations()
    for s in st.values():
        s['cover'] = {k: float(np.mean(~np.isnan(s[k]))) for k in ('tx', 'rr', 'fx')}
    pts = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(WORK, 'weather', 'w*.json')))]
    rows = []
    for name, la, lo in PLACES:
        cand = [s for s in st.values() if km(la, lo, s['lat'], s['lon']) <= MAX_KM and s['cover']['tx'] >= MIN_COVER and s['cover']['rr'] >= MIN_COVER]
        if not cand:
            print(f'{name}: no station with {MIN_COVER:.0%} of days within {MAX_KM} km'); continue
        s = min(cand, key=lambda s: (s['cover']['fx'] < MIN_COVER, km(la, lo, s['lat'], s['lon'])))
        p = min(pts, key=lambda p: km(s['lat'], s['lon'], p['lat'], p['lon']))
        mt = np.array(p['tmax'], float) - LAPSE / 1000 * (s['alt'] - p['model_elev'])
        mr, mg = np.array(p['precip'], float), np.array(p['gust'], float)
        both = ~np.isnan(s['tx']) & ~np.isnan(s['rr']) & ~np.isnan(mt) & ~np.isnan(mr)
        yr = 365.25 / both.sum()
        r = {'place': name, 'station': s['id'], 'station_name': s['name'], 'station_km': round(km(la, lo, s['lat'], s['lon']), 1),
             'station_elev': s['alt'], 'model_point': p['id'], 'model_km': round(km(s['lat'], s['lon'], p['lat'], p['lon']), 1),
             'model_elev': p['model_elev'], 'cover': {k: round(v, 3) for k, v in s['cover'].items()},
             'high_st': round(float(np.mean(s['tx'][both])), 1), 'high_model': round(float(np.mean(mt[both])), 1),
             'wet_st': round(float(np.sum(s['rr'][both] >= 1) * yr)), 'wet_model': round(float(np.sum(mr[both] >= 1) * yr))}
        if s['cover']['fx'] >= MIN_COVER:
            b2 = both & ~np.isnan(s['fx']) & ~np.isnan(mg); y2 = 365.25 / b2.sum()
            ride = lambda t, rr, g: (t >= 11) & (rr < 1) & (g < 50)
            r['ride_st'] = round(float(np.sum(ride(s['tx'], s['rr'], s['fx'])[b2]) * y2))
            r['ride_model'] = round(float(np.sum(ride(mt, mr, mg)[b2]) * y2))
            # October-May, the months the score weights fully
            m = np.array([(D0 + dt.timedelta(days=i)).month for i in range(NDAYS)]); w = b2 & ((m >= 10) | (m <= 5))
            r['ride_winter_st'] = round(float(np.sum(ride(s['tx'], s['rr'], s['fx'])[w]) / w.sum() * 243))
            r['ride_winter_model'] = round(float(np.sum(ride(mt, mr, mg)[w]) / w.sum() * 243))
        rows.append(r)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump({'source': 'Météo-France, Données climatologiques de base - quotidiennes (meteo.data.gouv.fr), Licence Ouverte 2.0',
               'period': '2017-2025', 'rules': {'max_km': MAX_KM, 'min_cover': MIN_COVER, 'lapse_c_per_km': LAPSE}, 'rows': rows},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"{'place':22} {'station':28} {'km':>4} {'m':>5} {'model m':>7} | {'high st-mod':>11} | {'wet st/mod':>10} | {'ride st/mod':>11} | {'Oct-May ride':>12}")
    for r in rows:
        print(f"{r['place']:22} {r['station_name'][:28]:28} {r['station_km']:4.0f} {r['station_elev']:5.0f} {r['model_elev']:7.0f} | "
              f"{r['high_st'] - r['high_model']:+11.1f} | {r['wet_st']:>4}/{r['wet_model']:<5} | "
              + (f"{r['ride_st']:>5}/{r['ride_model']:<5} | {r['ride_winter_st']:>5}/{r['ride_winter_model']:<6}" if 'ride_st' in r else f"{'no gusts':>11} |"))

if __name__ == '__main__':
    main()
