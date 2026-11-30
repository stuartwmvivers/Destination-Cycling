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

## 6. Decisions for the owner

1. **Corsica:** include it? There are no direct flights from Edinburgh or Glasgow at all, but it's superb riding and walking country, and the site is now for research as well as homes. *Recommended: include it.*
2. **How many areas on the Places pages:** today there are 100 (80 by the default ranking, plus extra summer-flight areas, island groups and Portugal). *Recommended: about 130, keeping at least 25 for France*, so France is well covered even where airport access drags the score down. Each new area also needs photos and descriptions (as DC-43).
3. **French prices:** keep them private like Spain's and Portugal's (*recommended*), or publish them, which DVF's licence allows.
4. **Weather download:** the PC needs to stay on for 3–5 days, as in October (DC-7). Is there a good time for that?

## 7. Order

1. Owner approves this plan and answers section 6.
2. Downloads (about 9 GB) and the winter flights check (an hour or so).
3. Code changes, then the network, terrain sampling and climbs for all three countries. Expect hours rather than minutes for France's network.
4. Review the climbs found near the known places (section 5, item 6) before going on.
5. Weather points: 3–5 days unattended. Meanwhile, the Météo-France station checks.
6. Full score, Places data and pages; the owner reviews France's results against the known places.
7. Prices (private copy) and photos for the new areas.
