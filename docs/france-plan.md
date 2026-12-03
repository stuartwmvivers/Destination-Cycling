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

**Results (3 Dec 2026, `pipeline/meteofrance_check.py`).** Licence confirmed: Licence Ouverte 2.0 on data.gouv.fr. For each of 21 places, the nearest station within 25 km with at least 85% of days for 2017–2025 is used, preferring stations that also record gusts (all 21 have gusts). The model is the score's own weather point nearest the station, with its high moved to the station's height at 6.5 °C/km. Figures are yearly, over the days both have. The summary is in `data/processed/station_checks/meteofrance.json`.

| Place | Station | km | Station m | Model m | High: st − model | Wet days st/model | Rideable st/model | Oct–May rideable st/model |
|---|---|---|---|---|---|---|---|---|
| Bédoin (Ventoux) | Carpentras | 11 | 98 | 690 | +1.0 | 64/106 | 213/133 | 125/83 |
| Le Bourg-d'Oisans | Alpe-d'Huez | 6 | 1860 | 1620 | +2.0 | 109/164 | 109/67 | 34/16 |
| Luz-Saint-Sauveur | Adast | 12 | 446 | 1200 | +1.3 | 115/206 | 201/131 | 116/81 |
| Annecy | Meythet | 4 | 455 | 741 | +1.3 | 117/135 | 180/160 | 95/80 |
| Céret | Vivès | 6 | 261 | 39 | +1.6 | 64/69 | **170/194** | **103/114** |
| Vence | Châteauneuf-Grasse | 10 | 379 | 769 | +1.0 | 66/112 | 257/211 | 152/127 |
| Millau | Millau | 5 | 712 | 788 | +0.6 | 89/129 | **132/163** | **67/80** |
| Corte | Corte | 4 | 350 | 655 | +1.7 | 75/117 | 254/215 | 154/126 |
| Ajaccio | Ajaccio | 4 | 5 | 241 | +0.8 | 66/118 | 281/236 | 174/140 |
| Bagnères-de-Luchon | Luchon | 1 | 618 | 1895 | +1.1 | 114/180 | 205/144 | 124/88 |
| Briançon | Villar-St-Pancrace | 2 | 1310 | 1439 | +2.4 | 81/133 | 165/123 | 89/53 |
| Nice | Nice-Rimiez | 4 | 238 | 269 | +1.0 | 62/85 | 266/238 | 163/146 |
| Aix-en-Provence | Aix-en-Provence | 2 | 173 | 229 | +1.4 | 59/81 | 243/208 | 146/122 |
| Chambéry (Savoie) | Chambéry-Aix | 9 | 235 | 500 | +0.6 | 115/143 | 183/172 | 96/93 |
| Bugey (Ain) | Belley | 7 | 330 | 364 | +0.2 | 116/138 | 185/174 | 96/92 |
| Pau | Pau-Uzein | 11 | 183 | 218 | +1.2 | 127/168 | 205/173 | 123/104 |
| Clermont-Ferrand | Clermont-Fd | 5 | 331 | 725 | +1.2 | 87/154 | 179/140 | 95/75 |
| Foix (Ariège) | Cos | 4 | 519 | 464 | +0.5 | 126/145 | 204/181 | 118/103 |
| Die (Drôme) | St-Roman-Diois | 8 | 545 | 1153 | +1.9 | 93/116 | 186/171 | 104/94 |
| Digne-les-Bains | Digne-les-Bains | 5 | 554 | 1176 | +1.6 | 77/106 | 245/207 | 147/120 |
| Draguignan (Var) | Seillans | 14 | 278 | 73 | +1.5 | 67/82 | 232/215 | 140/126 |

What it shows:
1. **The same pattern as Spain (HANDOVER 5.4).** The model is too cool by day everywhere (+0.2 to +2.4 °C after the height correction) and overcounts wet days everywhere, by 7% at Céret to 80% at Luz. So at 19 of 21 places there are more real rideable days than modelled, typically 10–20% more in the lowlands and 40–100% more in the high mountains (Bourg-d'Oisans, Briançon, Luz, Luchon, Bédoin). **The score's weather is pessimistic in France as in Spain, and most so in the Alps and Pyrenees,** so mountain bases are, if anything, under-rated on weather. Rankings within a region probably hold; between the mountains and the coast the gap is narrower in reality than in the score.
2. **Wind cuts both ways.** At Céret (the Tramontane) and Millau (an exposed station on the plateau above the town), the stations record gusts of 50 km/h or more on 156 and 166 days a year, against 114 and 70 in the model, so the model counts *more* rideable days than the stations. At Bédoin it is the other way round: the model point sits 600 m up the Ventoux slopes and records twice the station's windy days. Gusts depend on exposure far more than temperature or rain do, and the model's gusts aren't adjusted for height, so the wind part of a rideable day is the least reliable piece for any one base. Station gusts are also instantaneous, while the model's are an hourly maximum.
3. Several pairs compare a valley station with a model point hundreds of metres higher (Luchon 618 m against 1,895 m, Luz 446 m against 1,200 m). The temperature is corrected for height, but rain and wind aren't, which adds to the wet-day gap there. This is how the score treats every base, so it is the right comparison for the score, but not a pure test of the model.

As for Spain (owner's decision, 20–21 Oct 2026, "option 3"), nothing is corrected: these figures measure the bias and nothing more. A per-region correction would need to be labelled and switchable (HANDOVER 5.4).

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

**Full score with France (3 Dec 2026).** The weather download finished on 2 Dec. Rerun order: `weather_score.py`, `score_export.py`, then `municipalities.py` (it reads the exported score file, so it must come after the export), then the private `price_join.py`.

- 20,882 bases with a near climb, 16,124 of them passing the gate; weather from all 1,063 points.
- **Known places:** all 14 French ones as expected (validation table printed by `score_export.py`). Among the 16,124 gate-passing bases: Annecy ranks 2,124th, Céret 1,165th, Bédoin 3,884th, Vence 4,496th, Bourg-d'Oisans 5,850th, and Luz-Saint-Sauveur, Luchon and Briançon 8,900th–11,500th. The high mountain bases score full marks for climbing but almost nothing for weather: it is measured at the climbs' height and weighted to October–May, when the cols are cold or snowbound. Airport access also holds most of France back, as only Paris, Geneva and Basel have year-round flights from Edinburgh or Glasgow.
- **Spain and Portugal against the scores before France** (the committed file of 1 Nov, so the hairpin fill and the climb-search fix are included too, and can't be separated): Spearman 0.995 over the 9,077 bases that pass the gate in both; median change +1.2 points (more than 1 point for 5,891 bases, more than 3 for 322). Weather +0.10 at the median and flat roads −0.06, because France's cooler and flatter bases now set the percentile scale; gravel +0.05, quiet roads and walking −0.02 to −0.04. 54 bases lost the gate and 55 gained it. 37 of the top 50 in Spain and Portugal (one per 15 km) stay; the rest swap with near ties (Cómpeta 16th → just outside, Frigiliana in).
- **France in the ranking:** 34 French areas in the overall top 200 (one per 15 km), led by the Savoie and Haute-Savoie between Chambéry, Annecy and the Bugey (Saint-Sulpice 44th, Saint-Jean-de-Chevelu 45th, Massingy 51st), close to Geneva's year-round flights.

**Places (3 Dec 2026, `make_data.py`).** 129 areas: 84 in Spain, 20 in Portugal, 25 in France (5 of them in Corsica). Settings: the best 100 by the default ranking and 100 counting summer flights (was 80), 8 per island group, 5 for Corsica (it has no direct flights at all), 16 for mainland Portugal, and enough of France's best to reach 25 (owner, DC-45/46). Two changes keep the list stable across reruns: an area already listed is kept over a neighbour within 15 km that beats it by less than a point (`STICKY`), and an area keeps its id when the base numbers shift, so favourites, links, photos and the appeal and facility figures stay with the right place (`data/processed/site_area_ids.json` records every id issued, so none is reused). Of the previous 100 areas, 93 stay; 7 drop out (Real, near Mogán, Cinfães, Marratxí, Costitx, s'Arenal de Llucmajor, s'Arracó) and 36 are new. The French 25 are mostly the Savoie, Isère and Haute-Savoie lowlands near Geneva and Lyon, plus Provence (Venasque, Bonnieux), the Riviera hills (Peille, Le Rouret), Roussillon (Saint-Génis-des-Fontaines) and Corsica. None is in the high Alps or Pyrenees, for the reasons above. Photos and descriptions for the 37 new entries are in `config/place_info.json` (photos picked from Commons file names and descriptions, not viewed one by one). France has no holiday-let figures yet.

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
