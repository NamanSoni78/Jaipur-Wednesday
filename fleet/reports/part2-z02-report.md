# Part 2 — Zone Z02 Report: Upper Ridge Forest

> **Zone:** `z02` (`Upper Ridge Forest`) · **Branch:** `part2/z02`
> **Chunks (15 × 400 m):** `c5_0`–`c9_2` (`rect: [5, 0, 9, 2]`, `x ∈ [-2000, 0]`, `z ∈ [-4000, -2800]`)
> **Total Placements:** **979** (117 unique catalog objects; 0 procedural buildings replaced; 0 errors, 0 warnings)

---

## 1. Research & Real-World Grounding

Before placing a single object, we mapped `z02`'s world bounds to real-world coordinates (`26.9579°–26.9744° N, 75.7861°–75.8093° E`), covering the north slopes and upper ridge woodland of **Nahargarh Wildlife Sanctuary** (historically the Kacchawa royal *Shikargah* hunting reserve between Nahargarh Fort to the south, Jaigarh Fort Crown to the east, and Nahargarh Biological Park to the northeast).

Key grounding inputs recorded in `public/world/part2/z02/notes.md`:
- **Copernicus DEM Topography (`heightmap.bin`):** Sampled across all 15 chunks (4×4 grid per chunk = 240 terrain cells, elevation `86.6–232.5 m` relative, slopes `5.4°` on the `c7_0` summit plateau to `46.4°` on the `c8_1` gorge wall). This revealed four real landforms: (1) the steep west-facing escarpment (`c5_0`–`c5_2`), (2) the flat `c7_0`–`c6_1` summit tableland, (3) the deep shaded north-central nullah gorge (`c6_2`, `c7_2`, `c8_0`–`c8_2`), and (4) the eastern ravines rising onto the `c9_2` Jaigarh approach shoulder.
- **OSM/Overture Ground Truth (`public/world/chunks/c5_0..c9_2.json.gz`):** Verified `b = 0` (0 procedural buildings) and `sl = 0` (zero streetlamps) across all 15 chunks, `zn = forest` throughout, and 3 real OSM pedestrian ridge-trail polylines (`rd0`, `cl = 9`, width `4.0 m`) hugging the western border in `c5_0`, `c5_1`, and `c5_2`.
- **Aravalli Dry Deciduous Flora:** Mapped real Nahargarh ecological guilds — *Dhok* (*Anogeissus pendula*), *Khair* (*Senegalia catechu*), *Kikar/Babool* (*Vachellia nilotica*), *Salar* (*Boswellia serrata*), *Palash/Dhak* (*Butea monosperma*), *Amaltas* (*Cassia fistula*), *Neem*, *Ber*, *Thor* (*Euphorbia caducifolia*), and nullah-floor *Arjuna*, *Pilkhan*, *Jamun*, *Peepal*, wild *Khajoor*, and bamboo — to 117 verified catalog recipes under District 5 (*Aravalli Forts & Lake* — wilderness palette, zero city glow).

---

## 2. Approach & Multi-Agent Architecture

We split the 15 chunks into **5 geographic column-clusters** (`c5`, `c6`, `c7`, `c8`, `c9`), assigning one dedicated builder subagent per 3-chunk cluster while retaining zone-level architectural oversight:
- **Zero script-authored placements:** Every placement was authored individually in JSON with a specific topographic/ecological `why` string and documented in `public/world/part2/z02/dossier.md` (31.8 KB). Helper scripts were used strictly for DEM terrain analysis, exact `heightmap.bin` ground-snapping (`y`), and AABB overlap / catalog validation.
- **Topography-driven density & species zonation:**
  - **Shaded North-Central Nullahs (`c6_2`, `c7_2`, `c8_0`–`c8_2`, `c9_1`):** Dense multi-tier riverine woodland (`arjuna`, `pilkhan`, `jamun`, `peepal`, `date_palm.wild_short`, `bamboo`, `reed.sarkanda_green`, `boulder_mossy`) using `monsoon_deep` and `dusty_olive` variants.
  - **Sun-Baked Quartzite Ridges & West Scarp (`c5_0`–`c5_2`, upper `c6_0`, `c8_1` lip):** Sparse thorny `kikar`, `neem.dry_sparse`, `cactus.thor_*` / `prickly_*`, `bush.ber_thorny`, and `boulder_crag_3m` / `boulder_large_aravalli` in `pre_monsoon_dry` and `aravalli_ochre`.
  - **Summit Fire Lines (`c7_0`, `c7_1`, east `c6_0`):** Open 16–20 m firebreak clearings edged by `charred_grey` / `sun_bleached` snags, fallen logs, dry winter scrub, and stacked quartzite cairns.
- **Five Hand-Composed Wilderness Anchors:**
  1. **Western Trailhead Hanuman Rock Shrine (`c5_2`):** `vegetation.tree.peepal.mature`, `street.misc.shrine.c`, `vegetation.rock.stacked_sacred`, mossy stone bench beside the `z01` trail entry.
  2. **Sacred Peepal Ridge Saddle Shrine (`c6_1`):** `vegetation.tree.peepal.sacred_hero`, saffron-cloth altar (`street.misc.shrine.f`), sindoor stones, leaf drift, and stone slab bench.
  3. **Rajasthan Forest Department Ridge Guard Chowki (`c7_0`):** Weathered tin watchman cabin (`street.misc.cabin.e`, `olive_salvage`), parked open-top Mahindra patrol jeep (`vehicles.car.jeep.open.a`), rural charpai (`furniture.charpai.rural_weathered`), water camper, wooden bench, direction signpost, and unlit hurricane lantern — zero urban glow.
  4. **Deep Nullah-Bend Shiva Lingam & Peepal Shrine (`c8_0`):** `vegetation.tree.peepal.sacred_hero`, stepped-plinth Shiva Lingam chabutra (`street.misc.shrine.g`), 3-bell temple frame (`heritage.temple.bell.frame.a`), stepping stones, and flat sitting boulders (echoing Jaipur's Hathni Kund Shiva shrine).
  5. **Ruined Kacchawa Shikargah Sandstone Watchpost (`c9_2`):** 4-pillar sandstone chhatri (`heritage.chhatri.dome4.b`), two weathered ridge fort-wall segments (`heritage.fort.wall.section.b`), sandstone rubble, retaining boulders, and tree-base shrine overlooking `z03` (*Jaigarh Fort Crown*).

---

## 3. Placement Counts by Category

| Category / Sub-Family | Count | Share | Notes |
|---|---:|---:|---|
| `vegetation.tree` (living + deadwood/snags) | 528 | 53.9% | 12+ species: kikar, neem, sheesham, arjuna, pilkhan, jamun, peepal, amaltas, gulmohar (Palash), wild date palm, snags/logs |
| `vegetation.rock` | 178 | 18.2% | Quartzite crags, split boulders, mossy stream rocks, rubble, trail cairns, sindoor stones |
| `vegetation.bush` | 77 | 7.9% | Wild Aravalli scrub, thorny ber, dry winter twigs, lantana thickets |
| `vegetation.cactus` | 46 | 4.7% | *Thor* (*Euphorbia*) and *Nagphani* (*Opuntia*) on dry rocky scarps |
| `vegetation.bamboo` | 38 | 3.9% | Dry, mixed, and arching clumps in shaded nullahs |
| `vegetation.grass` + `reed` + `litter` + `moss` | 66 | 6.7% | Dry scrub grass (27), fallen leaf/petal drifts (17), sarkanda reeds (13), rock moss (9) |
| `roads` (`roads.seg` 22 + `roads.side` 7) | 29 | 3.0% | 100% G4 coverage of `c5_0`, `c5_1`, `c5_2` OSM footpath + whitewashed guard stones |
| `street` (shrines, chowki cabin, benches, sign) | 9 | 0.9% | 4 wilderness shrines, 1 guard cabin, 3 benches, 1 trail fork signpost |
| `heritage` (Shikargah ruin + shrine bell) | 4 | 0.4% | 1 sandstone chhatri, 2 weathered fort wall sections, 1 3-bell shrine frame |
| `vehicles` / `furniture` / `market` / `decor` | 4 | 0.4% | 1 open patrol jeep, 1 rural charpai, 1 water camper, 1 hurricane lantern |
| **Total (`z02`, 15 chunks)** | **979** | **100.0%** | **64–68 placements per chunk; 117 unique catalog refs** |

---

## 4. Gate Output (`qa_zones.py` & `npm run build`)

### `python3 tools/part2/qa_zones.py --zone z02` — **EXIT 0**

```text
zone z02 — Upper Ridge Forest
  OK   zone.json — manifest
  OK   c5_0 — 65 placements, no procedural buildings, roads 3/3 (100%)
  OK   c5_1 — 66 placements, no procedural buildings, roads 11/11 (100%)
  OK   c5_2 — 68 placements, no procedural buildings, roads 15/15 (100%)
  OK   c6_0..c9_2 — 64–68 placements each, no procedural buildings
  OK   dossier.md
------------------------------------------------------------------------------
gate                        errors  warnings
G0 zone.json schema              0         0
G1 catalog-only                  0         0
G2 coverage                      0         0
G3 physical                      0         0
G4 roads                         0         0
G5 dossier                       0         0
G6 handmade heuristics           0         0
------------------------------------------------------------------------------
979 placements — PASS (0 errors), 0 warning(s)
```

### `npm run build` — **EXIT 0**
- Next.js 16.5.1 (Turbopack) compiled cleanly in 3.5 s; TypeScript passed in 4.9 s; all 5 static pages prerendered with zero errors.

---

## 5. Visual QA Captures (`research/qa/part2-z02/`)

12 WebGL `/objectlab` screenshots (`day` / `golden` / `night` × 2 hero chunks + 2 regular chunks, 0 runtime errors, logged in `research/qa/part2-z02/capture-stats.json`) plus 1 full-zone DEM aerial distribution map:
- `01-c7_0-hero-chowki-cabin-{day,golden,night}.png` — `street.misc.cabin.e` (Forest Guard Chowki)
- `02-c9_2-hero-shikargah-chhatri-{day,golden,night}.png` — `heritage.chhatri.dome4.b` (Kacchawa Shikargah Watchpost)
- `03-c6_1-regular-sacred-peepal-{day,golden,night}.png` — `vegetation.tree.peepal.sacred_hero` (Sacred Peepal Ridge Saddle)
- `04-c8_0-regular-nullah-shrine-{day,golden,night}.png` — `street.misc.shrine.g` (Nullah-Bend Shiva Lingam Shrine)
- `05-z02-aerial-topography-map.png` — All 979 placements overlaid on Copernicus DEM contours, chunk grid, and OSM `rd0` footpaths.

---

## 6. Border & Edge Decisions

- **West Border (`z01 Nahargarh West Wilds`, `x = -2000`):** Exact centerline continuity on all three OSM trail crossings: `c5_2 rd0` enters at `(-2000.0, -3065.6)`, continues across `z = -3200` into `c5_1 rd0` at `(-1977.38, -3200.0)`, exits back to `z01` at `(-2000.0, -3288.84)`, and re-enters briefly at `c5_0 rd0` `(-2000.0, -3985.8)` → `(-1991.87, -4000.0)`. All border modules terminate within 2 m of the boundary using `roads.seg.1l_10m_gravel_shoulder` / `roads.seg.1l_5m_plain` (`dusty_dry` / `sun_bleached`).
- **East Border (`z03 Jaigarh Fort Crown`, `x = 0`) & South Border (`z06` / `z07`, `z = -2800`):** Zero OSM roads cross these edges. All non-road placements keep a ≥6 m clearance inside chunk boundaries to prevent cross-zone AABB overlaps at merge while feathering woodland canopy and quartzite outcrops naturally into neighboring slopes.

---

## 7. Honest Self-Critique & Orchestrator Notes

- **Catalog Substitution for Native *Dhok* & *Palash*:** The 5,889-object catalog has no dedicated *Anogeissus pendula* (*dhok*) or *Butea monosperma* (*palash*) recipes. Rather than authoring redundant vegetation recipes when strong silhouettes already existed, we represented *dhok*/*khair* slopes with crooked/dry-scrub `kikar` + gnarled `neem` + `sheesham` in `pre_monsoon_dry`/`dusty_olive`, and used `gulmohar.compact`/`leaning` (`late_orange`/`scarlet_bloom`) sparingly as seasonal *Palash* flame-of-the-forest bursts. A future shared `vegetation.tree.dhok.*` recipe would make the Aravalli silhouette even sharper.
- **Unpaved Dirt Trail Modules:** The `roads.seg.*` catalog contains asphalt-based single-lane gravel-shoulder segments rather than pure laterite dirt tracks. We used `roads.seg.1l_10m_gravel_shoulder` and `roads.seg.1l_5m_plain` in `dusty_dry`/`sun_bleached` to satisfy G4 (`roads.*` family requirement) while reading as dusty ridge trails; a future `roads.seg.dirt_trail_10m` catalog recipe would improve visual realism on forest tracks across `z01`, `z02`, and `z06`.
- **Canopy Density Trade-Off:** Each 400 × 400 m chunk carries 64–68 hand-authored placements (979 total vs. 6,000 procedural single-billboard trees). At ground level the groves, nullahs, shrines, and fire lines read organically and richly layered; from high-altitude aerial views over 16-hectare chunks, the mid-slope gaps between groves are slightly more open than a closed monsoon canopy (consistent with dry-season Aravalli scrub-woodland, though a follow-up polish pass could add additional understory/mid-canopy clusters if denser aerial coverage is desired).
