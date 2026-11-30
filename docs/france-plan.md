# Plan: adding France (30 November 2026)

Status: **approved by the owner on 30 November 2026.** Downloads started the same day and the winter flights were checked (section 2). The decisions in section 6 are on the owner's dashboard; until they're answered, the recommended choices are used.

The owner chose France as the next country on 30 November 2026, in line with the order in HANDOVER 9.4. The site is now a year-round research resource for places that suit our cycling and walking, not only a tool for choosing a holiday home, so France goes ahead whether or not it changes the top of the ranking. Weather quality is a priority, so station checks are part of this plan rather than an afterthought.

France is a much bigger job than Portugal: its map extract is about 3.4 times Spain's, and it has the Alps, the Massif Central and the Pyrenees' north side, with many more climbs.

## 1. Inputs

| Input | Source | Size and time (estimates) |
|---|---|---|
| Roads, paths, place names, restaurants | Geofabrik `france-latest.osm.pbf` (includes Corsica), plus `andorra-latest` and `monaco-latest` so climbs over those borders count | 5.1 GB + 4 MB + 1 MB (sizes on 30 Nov 2026). Spain's is 1.5 GB. |
| Terrain | Copernicus DEM GLO-30 | About 100 one-degree tiles, roughly 3 GB (Spain took 127 tiles, 3.5 GB). |
| Land cover | ESA WorldCover | About 40 tiles (3° squares). |
| Weather | Open-Meteo, same method (HANDOVER 4) | The free tier allows about 140 points a day. France should need 400–700 points (only bases past the climbing gate need weather), so **3–5 days of unattended fetching**, as for Spain in October. |
| Flights | Same rule as Spain and Portugal (`config/airports.json`) | Section 2. |
| Station checks | **Météo-France open data** (meteo.data.gouv.fr: daily climate data per station and département, free, no key) and/or ECA&D | Section 3. |
| Prices (private) | **DVF** (Demandes de valeurs foncières): every property sale since 2019 with price and floor area, open data from the French tax authority | Section 4. |

**Downloaded 30 Nov 2026:** the France (5.1 GB), Andorra and Monaco extracts, 83 terrain tiles (the terrain cache is now 6.6 GB) and 15 land-cover tiles. `fetch_inputs.py` re-downloads any extract whose size has changed, so it also replaced Spain's, the Canaries' and Portugal's extracts (from 24 and 29 Oct) with the 30 Nov versions. The rebuild for France therefore uses a month-newer map for Spain and Portugal too, which will move their scores slightly; the before/after comparison (section 5) will include that.

Disk: about 9 GB more in the cache (652 GB free). Memory: the road network will be roughly three times Spain's; the machine has 31 GB, which should be enough, but the network build is the step to watch.

## 2. Flights (checked 30 Nov 2026)

Checked the same way as Spain and Portugal (`config/airports.json`): the Edinburgh and Glasgow airport pages on Wikipedia (airline lists), then Google Flights direct-only one-way searches for Wed 13 Jan and Wed 10 Feb 2027, which also show the nearest days with direct flights. Frequencies are estimates from those searches, not timetables. The rule: direct flights every month November to March, about twice a week or more.

| Airport | Serves | From Edinburgh, winter | From Glasgow, winter | Verdict |
|---|---|---|---|---|
| Paris CDG | Paris (and trains south) | 3+ a day (easyJet, Air France) | daily (easyJet) | **Year-round** |
| Geneva | Haute-Savoie, Jura, Mont Blanc | 2 a day (easyJet) | weekends only (ski flights) | **Year-round** (via Edinburgh) |
| Basel-Mulhouse | Vosges, Alsace, Jura | Mon and Fri (easyJet) | - | **Year-round**, just about twice a week |
| Lyon | Rhône-Alpes, Beaujolais, Vercors, Chartreuse | Saturdays only (ski weeks) | - | Seasonal |
| Nantes | Loire, Brittany's south | none in January or February | - | Seasonal (Wikipedia lists it as year-round; the searches found nothing) |
| Nice | Alpes-Maritimes, Riviera hinterland | none | British Airways from May 2027 | Seasonal |
| Marseille, Toulouse, Bordeaux | the south | none | Bordeaux: seasonal | Seasonal |
| Biarritz, Bergerac, Béziers, Poitiers, Grenoble, Chambéry, Paris Orly | the south and the Alps | seasonal per Wikipedia (not searched) | Chambéry: seasonal | Seasonal |

Paris Beauvais (Ryanair, listed year-round) didn't load in the search; it serves the same area as CDG, so it changes nothing.

What this means:

- **In winter, the south of France has no direct flights from Scotland.** Roussillon and the eastern Pyrenees are closer by road to Girona and Barcelona than to any French airport with winter flights. Because the road network will cross the border (as with Portugal), the score will find those Spanish airports automatically.
- The Alps near Geneva, the Jura and the Vosges have year-round access; Lyon only in ski weeks.
- Provence and the Riviera are summer-only by direct flight. They'll score lower on airport access (13% of the default score, never zero), but the site's Priorities let a visitor weight that down, which suits the research use.

Geneva and Basel-Mulhouse are outside France (Basel-Mulhouse is on French soil but run jointly with Switzerland). They count, as they're the natural airports for the French Alps and the Vosges.

## 3. Weather checks

The model's weather has been checked against stations only in Spain (Meteocat, AEMET) and the UK (MIDAS). HANDOVER 5.4 found the model pessimistic: days a little cool and nights warm, and wet days overcounted. France should get the same check before its figures are trusted, especially in the mountains, where the model's smoothed terrain matters most.

- **Météo-France** publishes daily station data (maximum temperature, rainfall, wind) as open data under the Licence Ouverte (Etalab 2.0), which allows reuse with credit. To confirm before publishing: the exact licence page, and that monthly summaries can be shown on the page (as for Meteocat).
- **Stations:** about 15, chosen as for Spain: near the best-scoring areas and spread across climates (the Alps, Provence, the Pyrenees, the Massif Central, the Atlantic side, Corsica), with at least 85% complete records for 2017–2025.
- **Output:** the per-region model-bias table that HANDOVER 9.2 asks for, covering France, plus the same "station vs model" figures that Spain's climate page shows.
- **ECA&D** (DC-21) is the fallback, and would also cover Portugal later.

This doesn't change the climate method or HANDOVER 4.4's reference values; it measures how far the model is off.

## 4. Prices (private unless the owner decides otherwise)

DVF lists every sale with its price and floor area, so a median €/m² per commune (or per group of small communes) can be worked out for the whole country automatically, with no manual lookups. It's open data, so unlike the notaries' figures it *could* be published. The default is to keep it private like Spain's and Portugal's (owner's decision on 29 Oct 2026 for Portugal).

Gaps: DVF excludes Alsace and Moselle (they use a different land register), so the Vosges' east side would have no price. Small villages may have too few sales for a figure, as in Spain.

## 5. Code changes

Much as for Portugal (`docs/portugal-plan.md` section 3), since the pipeline already handles more than one country:

1. **Inputs** (`common.py`, `fetch_inputs.py`): add the France, Andorra and Monaco extracts, and the terrain and land-cover tiles.
2. **One road network across the borders** (`build_network.py`, `extract_features.py`, `extract_eating.py`): the de-duplication written for Portugal covers the Spanish border. Switzerland, Italy, Germany, Belgium and Luxembourg are **not** included, so bases right on those borders (Chamonix, the Jura, Menton) miss climbs on the far side. Adding Switzerland and the Aosta valley later is possible.
3. **Grid** (`bases.py`): add a France box and Corsica. Spain's current box already reaches 43.9° N, which overlaps southern France, so bases must not be counted twice.
4. **Municipalities** (`municipalities.py`): French communes are OSM `admin_level=8` (about 35,000 of them).
5. **Airports** (`config/airports.json`): add Paris CDG, Geneva and Basel-Mulhouse as year-round, and Lyon, Nice, Marseille, Toulouse, Bordeaux, Nantes, Biarritz, Grenoble and Chambéry as seasonal (section 2), once the network covers France.
6. **Known places to test the score** (`gate.py`): Bédoin (Mont Ventoux), Le Bourg-d'Oisans (Alpe d'Huez), Luz-Saint-Sauveur (Tourmalet), Annecy, Céret (Roussillon), Vence, Millau, Corte (Corsica), all expected to pass the gate; Beauce and the Landes expected to fail.
7. **Weather points**: fetched with the same scheduled job and daily check as Spain's (they share the daily allowance, so nothing else can fetch meanwhile).
8. **Places pages** (`make_data.py`): the list of areas needs room for France (section 6), and the regions and "Go to" buttons gain French regions.
9. **Credits**: Météo-France, and DVF if used, on the page and in HANDOVER 6.

Adding France shifts every existing score slightly, because components are scaled by percentiles of all gate-passing bases. A before/after comparison of Spain and Portugal will show by how much, as it did for Portugal.

**Done on 30 Nov 2026** (items 1–6, plus three things found on the way):

- The scripts that read the map extracts already de-duplicated objects across files (written for Portugal), so item 2 needed no change.
- Grid (`bases.py`): three new boxes that don't overlap Spain's: France north of 43.9° N, Provence and the Riviera east of 4.4° E, and Corsica. Spain's box already covers southern France west of 4.4° E.
- Communes (`municipalities.py`): French communes by INSEE code (`FR` + code), Andorra's parishes (`AD`) and Monaco (`MC`). Communes from Switzerland, Italy, Germany and Belgium that come with the French extract are left out.
- Airports: the 16 French (and Swiss-run) airports from section 2.
- Known places: the ten from item 6 plus Bagnères-de-Luchon and Briançon to pass, Nice and Aix-en-Provence as open questions, and Voves (Beauce) and Morcenx (Landes) to fail.
- **Memory:** France has roughly 600 million map nodes. Only about 10 GB of memory was free, so the scripts now keep the node positions for France in a file in the cache instead of in memory. The smaller extracts are unchanged.
- **Climb search** (`find_climbs.py`): the check that keeps two climb feet apart used one east–west scale for the whole run, which was 12–20% off at the ends once the network spans 28° to 51° N. It now uses each junction's own latitude. This can move a few climbs in Spain slightly.
- **Walking, gravel and quiet-road measures** (`reach_measures.py`): a new 1 km grid for France and Corsica, overlapping Spain's mainland grid between 41.2° and 44° N. A point reads the first grid it's at least 25 km inside (more than the largest radius, 20 km), so French bases near 44° N aren't cut short. Every existing base in Spain and Portugal still reads the grid it read before.
- The pipeline's previous outputs are backed up in the cache (`work/pre-france`) for the before/after comparison.

**First results (30 Nov 2026):**

- **Network:** 1.79 million km of rideable road (about 2.7 times the October network), 9.0 million junctions, built in 7 minutes. `check_network.py` gained five French and cross-border distances (Bédoin–Malaucène, Annecy–Talloires, Bourg-d'Oisans–Alpe d'Huez, Perpignan–Figueres, Ajaccio–Corte); all 12 are within 25% of the usual road distance.
- **Climbs:** 7,170 (4,126 before). **Bases:** 42,007, of which 16,115 pass the gate (9,216 before).
- **Known places (`gate.py --places`):** all 14 French ones as expected: the ten climbing bases pass with 9–37 near climbs, and Voves and Morcenx fail with none. Nice passes and Aix-en-Provence just passes. The only unexpected result is Deltebre, as in October. Spain's reference climbs (`validate_climbs.py`) match as before.
- **Famous French climbs:** most are found with about the right gain: Ventoux from Bédoin (1,697 m), the Tourmalet both sides, Galibier, Bonette, Aubisque, Croix de Fer, Grand Colombier, Pailhères, Joux Plane, Jau, Envalira (Andorra). **Several are short or missing.** Some have real dips that end a climb under the agreed rule (a dip of 20 m or more): the Madeleine's north side, the Iseran through Val d'Isère. Others are broken by **false dips at tight hairpins**. On the Col de Turini from La Bollène, the sampled heights drop 38 m in under 100 m on a road that climbs steadily, so the 950 m climb splits into pieces under 300 m and isn't found at all. These come from the terrain model on steep slopes (30 m cells, smoothed over about 150 m), not from the road. Also short: Couillole, Colombière, Mont Cenis, Soulor. Spain has fewer tight hairpin climbs, which is probably why its checks didn't show this.
- **Weather points:** 377 new 25 km cells (1,060 in all), about 2.7 days of fetching at the free tier.

**Prototype fix for false hairpin dips (30 Nov 2026, owner asked for a prototype):** `find_climbs.py --fill G` (off by default; writes `climbs_fillG.json`) treats any stretch of a road's height profile that falls more steeply than G as a terrain-model error and fills it in. Mathematically, each point is raised to the highest of the slope-G cones from the other points of its edge. Heights only ever go up. Junctions can rise too, because tracks often join at a hairpin's apex: each junction takes the highest value any of its roads gives it, and the fill repeats so roads still agree at junctions. Results against no fill:

| | No fill | Fill at 20% | Fill at 15% |
|---|---|---|---|
| 33 famous French climbs within 25% of their usual gain | 19 | 22 | 23 |
| Col de Turini (both main sides run on past the col to 1,887 m) | neither side | Moulinet side, 1,112 m | both sides, 1,112 and 969 m |
| Madeleine, Soulor, Couillole, Cayolle | short | recovered or nearer | recovered or nearer |
| Spain's reference climbs (`validate_climbs.py`) | as before | same; Sa Calobra 625 → 690 m (usual ~670) | same as 20% |
| Climbs in Spain and Portugal whose gain moves by more than 50 m (of about 4,200) | 10 (newer map only) | 36 | 56 |
| ... whose foot or top moves by more than 1 km | about 220 | about 470 | about 770 |

Still short under both: the Izoard, Iseran, Mont Cenis, Loze and Vars, which mostly have real dips (ski resorts, Val d'Isère) or continue past the col. These follow the agreed rule.

The 20% limit is the conservative choice: paved roads very rarely fall more than 20% for long, so real descents are almost never touched. 15% recovers a little more, but it would also flatten genuine short steep ramps, for example in the Basque Country and Asturias. **The owner adopted the 20% fill as the method on 30 Nov 2026** (HANDOVER 9.4; `FILL_GRADE` in `find_climbs.py`; `--fill 0` reproduces the old climbs). Rerun the same evening: 7,167 climbs; 16,124 of 42,007 bases pass the gate (16,115 without the fill; 55 bases gained the gate and 46 lost it, all near the threshold). Every test place in `gate.py --places` comes out as before (Deltebre is still the known exception), and `validate_climbs.py` is unchanged apart from Sa Calobra (625 → 690 m). Three new 25 km weather cells were added (1,063 points); the running download picks them up. Its effect on the score can only be measured once the weather download has finished; the before/after comparison of Spain and Portugal would include it.

## 6. Decisions for the owner

1. **Corsica:** include it? There are no direct flights from Edinburgh or Glasgow at all, but it's superb riding and walking country, and the site is now for research as well as homes. *Recommended: include it.*
2. **How many areas on the Places pages:** today there are 100 (80 by the default ranking, plus extra summer-flight areas, island groups and Portugal). *Recommended: about 130, keeping at least 25 for France*, so France is well covered even where airport access drags the score down. Each new area also needs photos and descriptions (as DC-43).
3. **French prices:** keep them private like Spain's and Portugal's (*recommended*), or publish them, which DVF's licence allows.
4. **Weather download:** the PC needs to be on, with the owner logged in, for about 2 hours a day on 3–5 days, as in October (DC-7). The scheduled task fetches each day's allowance whenever the PC is on and resumes the next day, so it doesn't need to stay on continuously. *Answered 30 Nov: as soon as it's ready; the PC is on 2–3 hours a day this week.*

## 7. Order

1. Owner approves this plan and answers section 6.
2. Downloads (about 9 GB) and the winter flights check (an hour or so).
3. Code changes, then the network, terrain sampling and climbs for all three countries. Expect hours rather than minutes for France's network.
4. Review the climbs found near the known places (section 5, item 6) before going on.
5. Weather points: 3–5 days unattended. Meanwhile, the Météo-France station checks.
6. Full score, Places data and pages; the owner reviews France's results against the known places.
7. Prices (private copy) and photos for the new areas.
