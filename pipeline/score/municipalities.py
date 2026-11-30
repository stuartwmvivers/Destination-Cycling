#!/usr/bin/env python3
"""Municipality of every base, for property prices (phase 6; docs/price-data-plan.md).

Municipal boundaries are OSM boundary=administrative areas: admin_level=8 in Spain, with the INE municipality code
(`ine:municipio`) where tagged; admin_level=7 in Portugal (the 308 concelhos; level 8 is a parish), with Statistics
Portugal's four-digit code in `ref:ine`, stored as 'PT' + the code; French communes are admin_level=8 with the INSEE
code (`ref:INSEE`), stored as 'FR' + the code; Andorra's parishes 'AD' + their number; Monaco 'MC'. Each base takes the municipality it lies in (or
the nearest within 2 km, for a point just offshore or on a boundary gap).
Output: WORK/municipalities.json: {'munis': [{id, name, ine, lat, lon}], 'base_muni': [index per base in
data/processed/score/bases.json order, or -1]}. Ids change when the extracts do: join on `ine`, not `id`.
Usage (score venv): python pipeline/score/municipalities.py
"""
import glob, json, os, time
import numpy as np
import osmium, shapely
from shapely import wkb
from common import OSM, SCORE_JSON, WORK, node_index

def code(tags, strict=False):
    """The municipality's code ('' if it has none), or None if this boundary isn't a municipality.
    strict (the France, Andorra and Monaco extracts): a level-8 boundary needs a code, so the Swiss, Italian, German
    and Belgian communes along France's borders are left out rather than taken as Spanish."""
    lvl = tags.get('admin_level')
    if tags.get('ref:INSEE') and lvl == '8': return 'FR' + tags['ref:INSEE']
    if tags.get('ISO3166-2', '').startswith('AD-') and lvl == '7': return 'AD' + tags['ISO3166-2'][3:]
    if tags.get('ISO3166-1') == 'MC' and lvl == '2': return 'MC'
    es, pt = tags.get('ine:municipio', ''), tags.get('ref:ine', '')
    if pt and not es: return 'PT' + pt if lvl == '7' else None
    if lvl != '8' or strict and not es: return None
    return es

def main():
    t = time.time()
    fab = osmium.geom.WKBFactory()
    names, ines, geoms, seen = [], [], [], set()
    for f in sorted(glob.glob(os.path.join(OSM, '*-latest.osm.pbf'))):
        strict = os.path.basename(f).split('-')[0] in ('france', 'andorra', 'monaco')
        fp = osmium.FileProcessor(f).with_locations(node_index(f)).with_areas(osmium.filter.TagFilter(('boundary', 'administrative')))
        for o in fp:
            if not isinstance(o, osmium.osm.Area) or o.from_way() or o.orig_id() in seen: continue
            k = code(o.tags, strict)
            if k is None: continue
            try: g = wkb.loads(fab.create_multipolygon(o), hex=True)
            except Exception: continue
            seen.add(o.orig_id()); names.append(o.tags.get('name', '')); ines.append(k); geoms.append(g)
        print(f'{os.path.basename(f)}: {len(geoms):,} municipalities so far ({time.time() - t:.0f} s)', flush=True)
    tree = shapely.STRtree(geoms)
    B = json.load(open(SCORE_JSON, encoding='utf-8'))['bases']
    pts = shapely.points(np.array(B['lon']), np.array(B['lat']))
    base_muni = np.full(len(pts), -1)
    hit_pt, hit_geom = tree.query(pts, predicate='within')
    base_muni[hit_pt] = hit_geom
    miss = np.flatnonzero(base_muni < 0)
    if len(miss):
        idx, dist = tree.query_nearest(pts[miss], max_distance=0.02, return_distance=True, all_matches=False)
        base_muni[miss[idx[0]]] = idx[1]
    c = shapely.centroid(geoms)
    out = {'munis': [{'id': i, 'name': n, 'ine': k, 'lat': round(float(p.y), 4), 'lon': round(float(p.x), 4)}
                     for i, (n, k, p) in enumerate(zip(names, ines, c))],
           'base_muni': [int(x) for x in base_muni]}
    json.dump(out, open(os.path.join(WORK, 'municipalities.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(geoms):,} municipalities ({sum(1 for k in ines if k):,} with an INE code); '
          f'{(base_muni >= 0).sum():,} of {len(pts):,} bases placed ({time.time() - t:.0f} s)')

if __name__ == '__main__':
    main()
