#!/usr/bin/env python3
"""Data for the Places pages (docs/interface-plan.md, DC-27): run by hand, its output is committed and copied by the build.

Areas: bases one per SPREAD_KM (as the score page's "one per area" list): the best AREAS under the agreed default settings,
the best AREAS counting summer-only flights, the best REGION_MIN on the Balearics, the Canaries and Madeira and CORSICA_MIN on Corsica, the
best PORTUGAL_MIN on mainland Portugal, and enough of the best in France (Corsica included) for at least FRANCE_MIN there
(owner, 30 November 2026: about 130 areas, at least 25 in France, DC-46).
For each: its score components (so the page can re-rank live), place, setting, airports, near climbs, and the year's
weather at the base itself:
- the high at the base's own height: the weather point's daily high (2017-2025), moved from the model's height
  to the base's height (Copernicus DEM) at LAPSE degrees per km, as weather_score.py does for the climbs;
- dry days (< 1 mm); "sit-out" days (high >= 18 C and dry); rideable days as the score's (at the climbs' height).
Eating out: the eating-out centres from pipeline/score/extract_eating.py within EAT_KM, centres of one name merged.
Writes data/processed/site/areas.json and grid.json and, if the private join exists, data/private/site_prices.json
(private: never commit; only `build_site.py --private` copies it).
Usage (score venv, DC_CACHE set): python pipeline/site/make_data.py
"""
import datetime as dt, json, math, os, sys
import numpy as np, rasterio
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'score'))
from common import ROOT, SCORE_JSON, WORK, DEM, dem_name
from price_shortlist import airport_curve, province

AREAS, REGION_MIN, PORTUGAL_MIN, FRANCE_MIN, SPREAD_KM, LAPSE = 100, 8, 16, 25, 15, 6.5
CORSICA_MIN = 5   # Corsica has no direct flights at all: a few areas show it without crowding out mainland France
STICKY = 1.0      # points: an area already listed is kept over a neighbour that beats it by less (fewer lost photos and favourites)
EAT_KM, EAT_LIST = 10, 8   # eating-out centres within EAT_KM in a straight line (about a 15-minute drive); the nearest EAT_LIST names
REGIONS = {'balearics': lambda lat, lon: 38.5 < lat < 40.3 and lon > 1.1,   # as places.js's WHERE filters
           'canaries': lambda lat, lon: lat < 30, 'madeira': lambda lat, lon: 32 < lat < 34,
           'corsica': lambda lat, lon: 41.3 < lat < 43.1 and lon > 8.4}
OUT = os.path.join(ROOT, 'data', 'processed', 'site')
PRIVATE_OUT = os.path.join(ROOT, 'data', 'private', 'site_prices.json')
prev_ids = os.path.join(ROOT, 'data', 'processed', 'site_area_ids.json')   # every area id ever issued, so none is reused for another place

def setting(built):
    return 'Countryside' if built < 4 else 'Village' if built < 10 else 'Small town' if built < 20 else 'Town' if built < 35 else 'City edge'

def elevation(lat, lon):
    f = os.path.join(DEM, dem_name(math.floor(lat), math.floor(lon)) + '.tif')
    if not os.path.exists(f): return None
    with rasterio.open(f) as r:
        v = next(r.sample([(lon, lat)]))[0]
    return None if v < -100 else float(v)

def main():
    d = json.load(open(SCORE_JSON, encoding='utf-8'))
    B, W, C = d['bases'], d['weights'], d['climbs']; N = len(B['lat'])
    # the score file lists bases as score_export.py does (WORK/bases.json with a near climb, in order); weather is keyed by network node
    nodes = [b['node'] for b in json.load(open(os.path.join(WORK, 'bases.json')))['bases'] if b['near']]
    assert len(nodes) == N, 'WORK/bases.json out of step with the score file'
    wnode = {w['node']: w for w in json.load(open(os.path.join(WORK, 'weather_bases.json')))['bases']}
    wb = [wnode[n] for n in nodes]
    mu = json.load(open(os.path.join(WORK, 'municipalities.json'), encoding='utf-8'))
    def country(i):   # from the municipality's code: 'PT…', 'FR…', 'AD…', 'MC', else Spain's INE code
        k = mu['munis'][mu['base_muni'][i]]['ine'] if mu['base_muni'][i] >= 0 else ''
        return k[:2] if k[:2] in ('PT', 'FR', 'AD', 'MC') else 'ES'
    portuguese = lambda i: country(i) == 'PT'
    def total(i, seasonal):
        ap = airport_curve(B['yr_min'][i])
        if seasonal: ap = max(ap, d['seasonal_credit'] * airport_curve(B['any_min'][i]))
        return (sum(W[k] * ((B['c_' + k][i] or 0) if k != 'airport' else ap) for k in W) / sum(W.values()) * 100
                * (1 - d['built']['strength'] * (B['c_built'][i] or 0)))
    gated = [i for i in range(N) if len(B['near'][i]) >= d['gate_n']]
    km = lambda i, j: math.hypot(B['lat'][i] - B['lat'][j], (B['lon'][i] - B['lon'][j]) * math.cos(math.radians(B['lat'][i]))) * 111.2
    # the areas listed before this run (ids, and STICKY): read here, before areas.json is rewritten
    prev = os.path.join(OUT, 'areas.json')
    prev = json.load(open(prev, encoding='utf-8'))['areas'] if os.path.exists(prev) else []
    known = {(round(a['lat'], 4), round(a['lon'], 4)): a['id'] for a in prev}
    listed = lambda i: (round(B['lat'][i], 4), round(B['lon'][i], 4)) in known
    def spread(pool, n, seasonal, taken=()):
        """The best n of pool under one setting, one per SPREAD_KM; skips any within SPREAD_KM of taken."""
        out = []
        for i in sorted(pool, key=lambda i: -(total(i, seasonal) + STICKY * listed(i))):
            if all(km(i, j) > SPREAD_KM for j in out): out.append(i)
            if len(out) >= n: break
        return [i for i in out if all(km(i, j) > SPREAD_KM for j in taken)]
    # the page re-ranks only these areas, so pick them under more than one setting (owner, 28 October 2026: no Balearic
    # area made the default 80, as their airports have only summer flights): the best AREAS with year-round flights,
    # the best AREAS counting summer-only routes too, and the best REGION_MIN on each island group
    top = spread(gated, AREAS, False)
    top += spread(gated, AREAS, True, top)
    for name, region in REGIONS.items():
        top += spread([i for i in gated if region(B['lat'][i], B['lon'][i])], CORSICA_MIN if name == 'corsica' else REGION_MIN, True, top)
    top += spread([i for i in gated if portuguese(i) and B['lat'][i] > 34], PORTUGAL_MIN, True, top)
    # France: top up with the best French areas (summer flights counted) until FRANCE_MIN are listed
    french = sum(country(i) == 'FR' for i in top)
    if french < FRANCE_MIN:
        pool = [i for i in gated if country(i) == 'FR']
        n = FRANCE_MIN - french
        while True:   # spread() drops any within SPREAD_KM of those taken, so ask for more until n are new
            extra = spread(pool, n, True, top)
            if len(extra) >= FRANCE_MIN - french or n > len(pool): break
            n += 1
        top += extra[:FRANCE_MIN - french]
    top.sort(key=lambda i: -total(i, False))

    d0 = dt.date(2017, 1, 1); month = np.array([(d0 + dt.timedelta(days=k)).month for k in range(3287)])
    years = 9; cache = {}
    def point(pid):
        if pid not in cache:
            w = json.load(open(os.path.join(WORK, 'weather', pid + '.json')))
            cache[pid] = (np.array(w['tmax'], float), np.array(w['precip'], float), w['model_elev'])
        return cache[pid]

    airports = {a['code']: a for a in d['airports']}
    E = json.load(open(os.path.join(WORK, 'eating.json'), encoding='utf-8')); EC = E['centres']
    exy = lambda la, lo: (np.asarray(lo) * 111.195 * np.cos(np.radians(la)), np.asarray(la) * 111.195)
    etree = cKDTree(np.column_stack(exy(np.array([c['lat'] for c in EC]), np.array([c['lon'] for c in EC]))))
    # some bases are too far from a named place for score_export.py to name: "near" the closest one, so no list shows a blank
    PL = json.load(open(os.path.join(WORK, 'names.json'), encoding='utf-8'))['places']
    ptree = cKDTree(np.column_stack(exy(np.array([p['lat'] for p in PL]), np.array([p['lon'] for p in PL]))))
    B['name'] = [n or f"near {PL[ptree.query(np.array(exy(la, lo)))[1]]['name']}" for n, la, lo in zip(B['name'], B['lat'], B['lon'])]
    def eating(i):
        q = np.array(exy(B['lat'][i], B['lon'][i]))
        by = {}
        for j in etree.query_ball_point(q, EAT_KM + 5):   # a town counts if any of its spots is within EAT_KM, and then all of them
            c = EC[j]; k = math.dist(q, exy(c['lat'], c['lon']))
            town = c['name'].split(', ')[-1]   # a city's districts ("Albaicín Alto, Granada") count under the city
            e = by.setdefault(town, {'name': town, 'km': k, 'n': 0, 'r': 0, 'c': 0, 'b': 0, 'spots': []})
            e['km'] = min(e['km'], k); e['spots'].append([c['lat'], c['lon'], c['n']])
            for f in 'nrcb': e[f] += c[f]
        out = sorted((e for e in by.values() if e['km'] <= EAT_KM), key=lambda e: e['km'])
        for e in out: e['km'] = round(e['km'], 1)
        res = {'within': len(out), 'list': out[:EAT_LIST]}
        if not out:   # nothing within EAT_KM: say where the nearest is
            dd, j = etree.query(q); res['nearest'] = {'name': EC[j]['name'], 'km': round(float(dd)), 'n': EC[j]['n']}
        return res
    # the named town's own OSM point (its centre), for the Google Maps pin: the base itself is a grid point that can be
    # a few km out of town (owner, 30 November 2026). None for "near X" areas, which aren't in a town.
    by_name = {}
    for p in PL: by_name.setdefault(p['name'], []).append(p)
    def town(i):
        q = exy(B['lat'][i], B['lon'][i])
        c = [(math.dist(q, exy(p['lat'], p['lon'])), p) for p in by_name.get(B['name'][i], [])]
        k, p = min(c, key=lambda x: x[0], default=(None, None))
        return [p['lat'], p['lon']] if p and k <= SPREAD_KM else None
    # area ids stay as they were when a rerun shifts the base numbers (adding France did): favourites, links and the
    # photo, facility and appeal files are keyed by id. A base already listed keeps its id; a new one gets 'a' + its
    # base number, unless an earlier area had that id, so an old favourite never points at a different place.
    used = set(known.values()) | set(json.load(open(prev_ids, encoding='utf-8'))) if os.path.exists(prev_ids) else set(known.values())
    def area_id(i):
        k = known.get((round(B['lat'][i], 4), round(B['lon'][i], 4)))
        if k: return k
        k = f'a{i}'
        while k in used: k += 'n'
        return k
    areas = []
    for rank, i in enumerate(top, 1):
        z = elevation(B['lat'][i], B['lon'][i])
        tmax, pr, zm = point(wb[i]['weather_point'])
        t = tmax - LAPSE / 1000 * ((z if z is not None else wb[i]['climb_height']) - zm)
        ok = ~np.isnan(t) & ~np.isnan(pr)
        high = [round(float(np.nanmean(t[month == m])), 1) for m in range(1, 13)]
        dry = [round(float(np.bincount(month[ok & (pr < 1)], minlength=13)[m] / years), 1) for m in range(1, 13)]
        sit = [round(float(np.bincount(month[ok & (pr < 1) & (t >= 18)], minlength=13)[m] / years), 1) for m in range(1, 13)]
        climbs = []
        for c, road in sorted(B['near'][i], key=lambda x: -C['gain'][x[0]])[:10]:
            climbs.append({'name': C['top_name'][c] or C['foot_name'][c] or 'Unnamed climb', 'from': C['foot_name'][c],
                           'gain': C['gain'][c], 'km': C['length_km'][c], 'grade': C['grade'][c], 'top_z': C['top_z'][c],
                           'away_km': road / 10, 'foot': [C['foot_lat'][c], C['foot_lon'][c]], 'top': [C['top_lat'][c], C['top_lon'][c]]})
        m = mu['base_muni'][i]; mm = mu['munis'][m] if m >= 0 else None
        ap = lambda code: {'code': code, 'name': airports[code]['name'], 'edi': airports[code].get('edi'), 'gla': airports[code].get('gla')} if code else None
        areas.append({
            'id': area_id(i), 'base': i, 'default_rank': rank, 'name': B['name'][i], 'lat': B['lat'][i], 'lon': B['lon'][i], 'town': town(i),
            'muni': mm['name'] if mm else None, 'province': province(mm['ine']) if mm else '', 'country': country(i),
            'elev': None if z is None else round(z), 'built5': B['built5'][i], 'setting': setting(B['built5'][i] or 0),
            'c': {k: B['c_' + k][i] for k in ['climbing', 'weather', 'quiet', 'walking', 'flat', 'gravel', 'built']},
            'near_n': len(B['near'][i]),
            'yr': {'min': B['yr_min'][i], **(ap(B['yr_code'][i]) or {})} if B['yr_code'][i] else None,
            'any': {'min': B['any_min'][i], **(ap(B['any_code'][i]) or {})} if B['any_code'][i] else None,
            'm': {k: B['m_' + k][i] for k in ['quiet_km', 'loops', 'flat_km', 'gravel_km', 'walk_km', 'waymarked_km', 'peak_n']},
            'ride': B['w_month'][i], 'ride_year': B['w_ride'][i], 'own_weather': B['w_own'][i],
            'high': high, 'dry': dry, 'sit': sit, 'climbs': climbs, 'eat': eating(i),
        })
    os.makedirs(OUT, exist_ok=True)
    meta = {'generated': d['generated'], 'weights': W, 'seasonal_credit': d['seasonal_credit'], 'built': d['built'], 'gate_n': d['gate_n'],
            'weather': d['weather'], 'airports_status': d['airports_status'],
            'airports': {a['code']: {'name': a['name'], 'edi': a.get('edi'), 'gla': a.get('gla')} for a in d['airports']},
            'eating': {'walk_m': E['walk_m'], 'min_n': E['min_n'], 'km': EAT_KM, 'osm': E['osm']}}
    json.dump({'meta': meta, 'areas': areas}, open(os.path.join(OUT, 'areas.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(sorted(used | {a['id'] for a in areas}), open(prev_ids, 'w', encoding='utf-8'))
    print(f'{len(areas)} areas -> data/processed/site/areas.json ({os.path.getsize(os.path.join(OUT, "areas.json")) // 1024} KB)')

    # every base, for the Explore map: what the page needs to score and describe it, in columns, rounded
    codes = sorted({c for c in B['yr_code'] + B['any_code'] if c and c != 'None'})
    names = sorted(set(B['name'])); name_ix = {n: k for k, n in enumerate(names)}
    r2 = lambda x: None if x is None else round(x, 2)
    grid = {'codes': codes, 'names': names,
            'munis': [[m['name'], province(m['ine'])] for m in mu['munis']], 'mu': mu['base_muni'],
            'lat': B['lat'], 'lon': B['lon'], 'nm': [name_ix[n] for n in B['name']], 'n': [len(x) for x in B['near']],
            **{k: [r2(x) for x in B['c_' + k]] for k in ['climbing', 'weather', 'quiet', 'walking', 'flat', 'gravel', 'built']},
            'ym': B['yr_min'], 'yc': [codes.index(c) if c in codes else -1 for c in B['yr_code']],
            'am': B['any_min'], 'ac': [codes.index(c) if c in codes else -1 for c in B['any_code']], 'wr': [None if x is None else round(x) for x in B['w_ride']],
            'area': {a['id']: a['base'] for a in areas},
            # eating out for the Explore map: every centre, and for each base the nearest centre and how many are within EAT_KM
            'ec': {'lat': [c['lat'] for c in EC], 'lon': [c['lon'] for c in EC], 'n': [c['n'] for c in EC], 'name': [c['name'] for c in EC]}}
    near = [etree.query(np.array(exy(B['lat'][i], B['lon'][i]))) for i in range(N)]
    grid['ek'] = [round(float(dd), 1) if dd < 50 else None for dd, _ in near]
    grid['ej'] = [int(j) if dd < 50 else -1 for dd, j in near]
    grid['en'] = [len({EC[j]['name'].split(', ')[-1] for j in etree.query_ball_point(np.array(exy(B['lat'][i], B['lon'][i])), EAT_KM)}) for i in range(N)]
    json.dump(grid, open(os.path.join(OUT, 'grid.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{N:,} bases -> data/processed/site/grid.json ({os.path.getsize(os.path.join(OUT, "grid.json")) // 1024} KB)')

    sp = os.path.join(ROOT, 'data', 'private', 'score_prices.json')
    if os.path.exists(sp):   # private: never commit (data/private is git-ignored)
        p = json.load(open(sp, encoding='utf-8')); out = {}
        for a in areas:
            k = p['base_muni'][a['base']]
            if k is not None and k >= 0: out[a['id']] = p['munis'][k]
        json.dump({'source': p.get('source'), 'prices': out, 'grid_eur': [p['munis'][k]['eur_m2'] if k is not None and k >= 0 else None for k in p['base_muni']]},
                  open(PRIVATE_OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(f'{len(out)} of {len(areas)} areas priced -> data/private/site_prices.json (private)')
    for a in areas[:12]:
        print(f"{a['default_rank']:>3} {a['name']:<24} {a['setting']:<11} {a['elev']} m  Jan high {a['high'][0]}  Jan sit-out {a['sit'][0]}  {a['yr']['code'] if a['yr'] else '-'} {a['yr']['min'] if a['yr'] else ''}")

if __name__ == '__main__':
    main()
