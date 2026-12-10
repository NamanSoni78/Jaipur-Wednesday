# SPEC-WORLD-DATA.md — World data contract (v1)

> Owner: data pipeline (`scripts/pipeline/`, agent A). Consumers: engine (`src/engine/`, agent C), future Rapier physics. **Changing any field name, unit or file layout = spec version bump + worklog entry.**

## 1. Coordinate frame (EXACT)

Input vertices (lat, lon, user-provided):
- NW (26.986903, 75.804954), NE (26.963344, 75.871342), SE (26.893307, 75.838148), SW (26.919559, 75.762898)

Transform chain (do it ONCE, reuse everywhere):
1. WGS84 → UTM zone 43N (EPSG:32643) with pyproj `always_xy=True`.
2. `C = UTM(center_lon=75.8193355, center_lat=26.94077825)`; subtract: `de = e - Cx`, `dn = n - Cy`.
3. Rotation: the SW→SE edge vector `(de_e, dn_e) = UTM(SE) - UTM(SW)`; angle `theta = atan2(dn_e, de_e)` (≈ -21.36°). Rotate all offsets by `-theta` so the square becomes axis-aligned:
   `x_e = de·cos(-theta) - dn·sin(-theta)`  (east-ish axis)
   `y_n = de·sin(-theta) + dn·cos(-theta)`  (north-ish axis)
4. THREE.JS WORLD AXES (what everything is stored in):
   - `X = x_e` (east-ish), `Z = -y_n` (south-ish), `Y = elevation` (meters, **relative**: absolute DEM height minus global DEM minimum, so min terrain = 0).
   - World extent: X ∈ [-4000, +4000], Z ∈ [-4000, +4000] (the 8.02 km square is clipped to exactly 8000 m).
5. Store in `manifest.json`: `rotationDeg` (= -theta in degrees, so engine can invert), `centerLatLon` = [26.94077825, 75.8193355], plus `utmEpsg` for reference.
6. Engine's inverse (documented here, implemented by engine, NOT pipeline): `x_e = X`, `y_n = -Z`; rotate by `+theta`; then `lat = centerLat + y_n/111320`, `lon = centerLon + x_e/(111320·cos(centerLat))`.

All pipeline geometry (footprints, road polylines, zones, water, tree points) is stored in this X/Z frame, in **chunk-local centimeter integers** (see §4).

## 2. Files written by the pipeline (all under `public/world/`)

| File | Format | Content |
| --- | --- | --- |
| `manifest.json` | JSON | see §3 |
| `heightmap.bin` | raw uint16 LE, 1024×1024 row-major | row 0 = NORTH edge (Z=-4000), col 0 = WEST (X=-4000). `value = round(elevRel_cm / 1)` → **centimeters**, relative elevation (min=0). 7.8125 m/px. Bilinear-sampled by consumers. |
| `chunks/c{i}_{j}.json.gz` | gzip(level 9) JSON | i = 0..19 west→east, j = 0..19 north→south. Chunk (i,j) covers X ∈ [-4000+400i, -4000+400(i+1)), Z ∈ [-4000+400j, -4000+400(j+1)). See §4. |
| `minimap.png` | PNG RGB 1024×1024 | top-down (north up): x_px = (X+4000)/8000·1024, y_px = (Z+4000)/8000·1024. Legend in §6. |
| `landmarks.json` | JSON | teleport targets, §7 |

Optional (stretch): `ground_truth.jpg` — Sentinel-2 true color via Element84 STAC (no auth). If it fails, skip silently.

## 3. manifest.json (exact shape)

```json
{
  "version": "0.1.0",
  "worldName": "Jaipur",
  "centerLatLon": [26.94077825, 75.8193355],
  "rotationDeg": -21.36,
  "sizeM": 8000,
  "chunkSizeM": 400,
  "gridN": 20,
  "heightmap": { "file": "heightmap.bin", "res": 1024, "hMinAbsM": 411.2, "hMaxRelM": 312.4, "unit": "cm", "row0": "north" },
  "minimap": "minimap.png",
  "atlas": "atlas/atlas.json",
  "landmarks": "landmarks.json",
  "roadClasses": ["motorway","trunk","primary","secondary","tertiary","residential","unclassified","service","track","pedestrian"],
  "roadWidthsM":  [20,16,14,11,8.5,6,5,3.5,3.5,4],
  "roles": ["residential","commercial","shop","civic","religious","industrial","monument"],
  "roofStyles": ["flat","parapet","gabled"],
  "zoneTypes": ["park","forest","scrub","farmland","barren","water","urban"],
  "treeKinds": ["broadleaf","palm","scrub","pine"],
  "stats": { "buildings": 0, "roads": 0, "waterPolys": 0, "trees": 0, "streetlights": 0, "heightCoveragePct": 0 },
  "sources": [
    {"name":"Overture Maps (OSM/ODbL)","url":"https://overturemaps.org","license":"ODbL, (c) OpenStreetMap contributors"},
    {"name":"Copernicus DEM GLO-30","url":"https://registry.opendata.aws/copernicus-dem/","license":"ESA free license, contains modified Copernicus data"}
  ]
}
```

## 4. Chunk JSON schema (gzipped; short keys; ALL coords = chunk-local cm ints)

Chunk-local origin: `X0 = -4000+400·i` (west edge), `Z0 = -4000+400·j` (north edge). A point (lx, lz) means world (X0+lx, Z0+lz) in **centimeters** (0..40000). Integers only.

```json
{
  "v": 1, "i": 5, "j": 9,
  "b":  [ { "p": [lx,lz, lx,lz, ...], "h": 1250, "f": 4, "mh": 0,
            "c": [218,140,126], "rc": [190,120,100], "r": 0, "rf": 0, "nm": "optional",
            "t": "pink_jharokha", "g": "shopfront_v2", "rt": "sandstone_slab",
            "cr": 0, "ch": 0, "ov": "rule-id" } ],
  "rd": [ { "pts": [lx,lz, lx,lz, ...], "w": 1400, "cl": 2, "ow": 0, "nm": "MI Road" } ],
  "wa": [ { "p": [lx,lz, ...], "lvl": 1780 } ],
  "zn": [ { "p": [lx,lz, ...], "t": 1 } ],
  "tr": [ [lx,lz, s, k] ],
  "sl": [ [lx,lz] ],
  "tk": [ [lx,lz, h] ]
}
```

- `b` buildings: `p` closed footprint ring (no repeated last point), ≥3 points, simplified (Douglas-Peucker 0.2 m), area ≥ 4 m². `h` = height cm (≥200), `f` = floors int, `mh` = min-height cm (building_parts above ground), `c`/`rc` = facade/roof RGB 0-255, `r` = role index (manifest.roles), `rf` = roof style index, `nm` = optional display name (≤48 chars).
  - **Override/hero ops** (all optional; set by `06_heroes.py` and `07_area_overrides.py`, consumed by chunkWorker.js):
    `t` = forced facade tile name (atlas.json facades.tiles key) · `g` = street-level ground-floor tile name (floor 0 only — shopfronts/arcades; V0.11.1) · `rt` = forced roof tile name (roofs.tiles key) · `cr` = 1 crenellated parapet (merlons, ring ≤2) · `ch` = chhatri count override (ring 1) · `hx` = 1 hero-injected record (stripped + re-injected by 06_heroes.py; never suppressed) · `up` = 1 upgraded monument (never suppressed) · `ov` = area-override rule id (set by 07_area_overrides.py; used for idempotent re-runs via `ovAbsent`).
  - Ownership: chunk files belong to exactly ONE fleet area — see `public/world/areas.json` (10 areas tile the 20×20 grid; parallel agents patch disjoint files).
- `rd` roads: `pts` polyline ≥2 points (in chunk-local cm, clipped at chunk edges — a road crossing a boundary appears in BOTH chunks with points exactly on the shared edge so the engine can weld), `w` = full width cm, `cl` = class index, `ow` = 1 if one-way, `nm` optional.
- `wa` water: polygon ring; `lvl` = flat surface elevation in cm (RELATIVE, same datum as heightmap) = median DEM elevation sampled along the polygon boundary.
- `zn` zones: polygon ring, `t` = zoneTypes index. Zones are clipped at chunk edges (allowed to be cut).
- `tr` trees: [x, y, scale(100=1.0), kindIdx]; height on terrain computed by engine. Cap 400/chunk.
- `sl` streetlights: [x, y]; engine builds pole+bulb at terrain height. Cap 120/chunk.
- `tk` rooftop tanks: [x, y, buildingTopCm]; engine places a black cylinder at (x,y) on the roof plane `buildingTopCm`.
- Buildings are assigned to the chunk containing their **centroid** (never sliced). Roads/water/zones ARE sliced at chunk boundaries.
- If a chunk is empty: still write the file `{"v":1,"i":...,"j":...}` with empty arrays.
- JSON: no spaces after separators, keys in the order above (keeps gzip small). Every array of coordinates is flat `[x,y,x,y,...]`.

## 5. Layer rules

**Buildings** (source: Overture theme `building`):
- Height priority: Overture `height` → `num_floors*3.2` → deterministic fallback table (seed = round(centroid X*100 + centroid Z*100)):
  walled city 7–12 m; residential 6–10; shop/commercial 8–15 (25% chance 15–21 near primary roads <60 m); monument 12–20; industrial 5–8. ±10% jitter.
- Walled-city ring (approx lat/lon polygon — tint buildings whose centroid is inside with Pink City palette `#d89c92 #d49084 #dea59a #cf8878 #e0a896`): (26.9253,75.8170) (26.9284,75.8215) (26.9290,75.8265) (26.9245,75.8320) (26.9150,75.8277) (26.9085,75.8133) (26.9130,75.8090) (26.9205,75.8125) closed.
- Facade color priority: Overture `facade_color` → role+zone palette (residential creams `#e8dcc4 #ddd2b8 #e6cfa8 #d9c9a8`, commercial `#c8c4bc #b8bcc4`, monument/religious sandstone `#c8846a #b8785c #d49a7a`, industrial `#b0a8a0`). Roof colors: gray gravel `#8a8580`, pink plaster `#cfa090`, sandstone `#b8836a`, tin `#9aa4ac` (random by seed).
- Role mapping: Overture class/subtype → residential (default), retail/shop→2, commercial/office→1, school/hospital/government/civic→3, church/temple/mosque/place_of_worship→4, industrial/warehouse→5; name contains (fort|mahal|palace|mandir|temple|jaigarh|nahargarh|hawa|albert|jal) case-insensitive → monument(6).
- `building_part` rows: emit as separate buildings with `mh` = their min_height (cm), keep parent building too.

**Roads** (Overture theme `segment`): width from Overture `width` if present else class defaults (manifest.roadWidthsM). Skip: proposed/class under construction. Keep `name`. Road class mapping: Overture class + subclass → closest manifest.roadClasses entry.

**Water** (Overture theme `water`): polygons; also mark matching zone `zn t=5`. For each polygon: `lvl` = median of DEM along its boundary (sampled every ~30 m), in cm.

**Zones** (Overture `land_cover` + `land_use`): map to the 7 zoneTypes (park ← leisure=garden/park + landuse recreation; forest ← land_cover=trees/forest; scrub; farmland; barren/sand; water ← water polys; urban ← built-up/residential/commercial landuse as a LOW-PRIORITY last-polygon zone). If a point is covered by several zones, priority order: water > forest > park > farmland > scrub > barren > urban. Cap total zone polys per chunk at 24 (largest-first by area).

**Trees** (`tr`): forest zones → 1 tree / 45 m² (kind broadleaf, scale 80–130); scrub zones → 1/60 m² (kind scrub, scale 60–100); park zones → 1/250 m²; roadsides along trunk/primary/secondary → every 28 m ±6 m jitter, 45% chance, lateral offset `w/2 + 5.5 m`, kind broadleaf/palm 85/15; hill slopes (elevRel > 120 m): sparse scrub 1/220 m². Deterministic seed per chunk. Skip trees inside building footprints (buffer 1 m) and inside water.

**Streetlights** (`sl`): along trunk/primary/secondary roads every 35 m, lateral offset `w/2 + 2.2 m`, alternate sides; tertiary/residential every 60 m one side. Cap 120.

**Rooftop tanks** (`tk`): residential/shop/commercial buildings with h ≥ 600 cm → 55% chance, position = centroid + jitter (±25% of bbox, kept ≥ 1.5 m inside footprint), third value = building top cm. Cap 80.

**Trees/lights/tanks MUST NOT exceed caps** — if over cap, drop extras deterministically (skip every k-th).

## 6. minimap.png legend

Background: hillshaded terrain from the heightmap (light from NW, multiplier 0.55–1.0). Then paint in order: farmland `#8a7a3a`, barren `#a89070`, forest `#2d4a27`, park `#3a5c2e`, water `#2a6fa8`, urban ground `#6b5f55` (from zones), buildings (walled-city `#d8a08a` else `#a89a8c`), roads: motorway/trunk/primary `#f5ead0` 3 px, secondary `#ded4c0` 2 px, others `#9a938a` 1 px. No labels. Landmarks drawn by the engine on top (not baked).

## 7. landmarks.json

```json
{ "v": 1, "items": [ { "n": "Hawa Mahal", "tag": "monument", "lat": 26.9239, "lon": 75.8267, "x": 12.4, "z": -308.7, "hoverM": 45 } ] }
```
`x`,`z` = three.js world coords (pipeline computes them); `hoverM` = suggested camera hover height above terrain (default 60). Must include (curated): Hawa Mahal, Jal Mahal, Nahargarh Fort, Jaigarh Fort, Albert Hall Museum, City Palace, Jantar Mantar, Iswari Lat, Badi Chaupar, Choti Chaupar, Chandpol Gate, Sanganeri Gate, New Gate, Ghat Gate, Ajmeri Gate, Bapu Bazaar, Johari Bazaar, MI Road, Ram Niwas Garden, Statue Circle, Central Park, Galtaji Temple, Kanak Vrindavan Garden, Nahargarh Biological Park, Man Sagar Lake. Plus up to 60 more Overture `place` entries (categories: landmark, monument, museum, temple, market, park, hospital, school, university, transit_station), preferring curated names + confidence > 0.7. Tags: monument/fort/palace/temple/market/park/lake/museum/gate/transit/civic.

## 8. Pipeline requirements

- Python 3.12, venv at `tools/venv-pipeline/` (gitignored). Deps pinned in `requirements.txt`: overturemaps, geopandas, shapely, pyproj, rasterio, numpy, pillow, scipy.
- Idempotent steps 00→05, runnable alone, `run_all.sh` chains them. Raw downloads cached in `scripts/pipeline/cache/` (gitignored) so re-runs are fast.
- **Memory budget: stay under ~2 GB.** Load parquet with only needed columns; process per-chunk; `del` + `gc.collect()` between phases.
- Determinism: every random choice = `random.Random(seed)` with seed derived from stable IDs (centroid or Overture id). Re-running produces byte-identical outputs.
- Validation (`05_validate.py`): all 400 chunk files exist and parse; no NaN/inf; all coords within [0, 40000]; heights ≥ 200 cm; road widths 150–2500 cm; report JSON + 4 matplotlib sample-chunk plots to `research/qa/pipeline/`; print a summary table (counts, height coverage %, avg chunk size, total size).
- Attribution string embedded in manifest.sources (see §3).
