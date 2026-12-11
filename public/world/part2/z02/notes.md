# Z02 — Upper Ridge Forest: Research Notes & Ecological Grounding

> **Zone:** `z02` (`Upper Ridge Forest`) · **Chunks:** `c5_0`–`c9_2` (15 × 400 m = 2.4 km²)
> **World Bounds:** `x ∈ [-2000, 0] m`, `z ∈ [-4000, -2800] m`
> **Real-World Footprint:** `26.9579°–26.9744° N, 75.7861°–75.8093° E` — North slopes and upper ridge woodland of **Nahargarh Wildlife Sanctuary** (historically the Kacchawa royal *Shikargah* / hunting reserve, between Nahargarh Fort to the south, Jaigarh Fort Crown to the east, and Nahargarh Biological Park / Kukas to the northeast).
> **Procedural Buildings Replaced:** `0` (`b = 0` in all 15 chunks; `zn = forest` across all 15 chunks; `sl = 0` — zero urban lighting).

---

## 1. Real-World Geography & Topography (from Copernicus DEM / `heightmap.bin`)

Elevation across `z02` spans **88.8 m to 232.5 m** relative to the world datum (`~475 m to ~619 m` ASL), creating four distinct micro-habitats:

1. **Western Escarpment & Real OSM Ridge Footpath (`c5_0`, `c5_1`, `c5_2`):**
   - Steep 17°–39.5° west-facing slopes (`119–224 m`) dropping toward `z01` (*Nahargarh West Wilds*).
   - Contains the zone's only OSM/Overture road polylines (`cl = 9`, `pedestrian`, width `4.0 m`):
     - `c5_2 rd0`: `(-2000.0, -3065.6)` → `(-1977.38, -3200.0)` (continues from `z01 c4_2 rd0`)
     - `c5_1 rd0`: `(-1977.38, -3200.0)` → `(-2000.0, -3288.84)` (exits back into `z01 c4_1 rd0`)
     - `c5_0 rd0`: `(-2000.0, -3985.8)` → `(-1991.87, -4000.0)` (continues from `z01 c4_0 rd1` to north world edge)
   - Exposed sun-baked quartzite scarp on west-facing ribs; dry *kikar* (*Vachellia nilotica*), thorny *ber* (*Ziziphus mauritiana*), and *thor* (*Euphorbia caducifolia*) cactus clinging to rock ledges.

2. **Central Upper Ridge Tableland & Fire-Line Crest (`c6_0`, `c6_1`, `c7_0`, `c7_1`):**
   - High, gently undulating summit plateau (`206–232.5 m`; `c7_0` averages only `5.4°` slope across 15/16 plateau cells).
   - Characteristic of Nahargarh Sanctuary's ridge-top **fire lines (firebreaks)**: 12–18 m wide cleared earth/scrub corridors kept clear of dense canopy by the Rajasthan Forest Department to halt dry-season grass fires, bordered by charred snags, dry winter scrub, and stacked quartzite cairns.
   - Ideal site for a single small **Rajasthan Forest Department Guard Chowki (`c7_0`)** overlooking the north slopes and fire-line junction, plus an open-air **Sacred Peepal Ridge Shrine (`c6_1`)** on a flat shaded saddle.

3. **Deep Shaded North-Central Nullahs & Seasonal Ravines (`c6_2`, `c7_2`, `c8_0`, `c8_1`, `c8_2`):**
   - Dramatic drainage incisions dropping down to `86.6–100 m` with 22°–46.4° valley walls (especially `c8_0` with 4 major nullah cells, `c8_1` gorge, and `c8_2` deep southern valley floor flowing toward `z06`).
   - Analogous to Jaipur's real **Hathni Kund / Ambika Van** monsoon stream valleys: cooler north-facing aspect and seasonal runoff support noticeably denser, taller dry-deciduous canopy — riverine *Arjuna* (*Terminalia arjuna*), *Pilkhan* (*Ficus virens*), *Jamun* (*Syzygium cumini*), *Sheesham* (*Dalbergia sissoo*), wild *Khajoor* (*Phoenix sylvestris*), bamboo clumps, and mossy quartzite boulders.
   - A tucked-away **Nullah-Bend Shiva/Hanuman Peepal Shrine (`c8_0`)** sits beside a shaded mossy rock pool/nullah crossing, echoing the real small Shiva shrine near Hathni Kund.

4. **Eastern Ravines & Jaigarh Approach Shoulder (`c9_0`, `c9_1`, `c9_2`):**
   - `c9_0` and `c9_1` are rugged east-draining ravines (`103–206 m`, 20°–40° slopes) separating Nahargarh's north woods from the Jaigarh ridge (`z03`).
   - `c9_2` rises onto a broad, gently sloping eastern shoulder plateau (`166–209 m`, `avgSlope 7.6°`) right against `z03` (*Jaigarh Fort Crown*) and `z07` (*Khazana Valley*).
   - Houses a weathered **18th-century Kacchawa Shikargah Stone Watchpost / Ruined Hunting Chhatri (`c9_2`)** built in Aravalli buff sandstone, marking the old royal hunting-preserve perimeter below Jaigarh's western walls.

---

## 2. Aravalli Dry Deciduous Forest Ecology & Catalog Mapping

Nahargarh Wildlife Sanctuary is classified as **Northern Tropical Dry Deciduous Forest** dominated by **Dhok** (*Anogeissus pendula*), **Khair** (*Senegalia catechu*), **Kikar / Babool** (*Vachellia nilotica*), **Salar** (*Boswellia serrata*) on upper rocky ridges, **Palash / Dhak** (*Butea monosperma*, Flame of the Forest) in warm mid-slope clearings, **Amaltas** (*Cassia fistula*), **Neem** (*Azadirachta indica*), **Ber** (*Ziziphus mauritiana*), and **Thor** (*Euphorbia caducifolia*) on bare quartzite crags.

Because the 5,889-object catalog provides 102 tree recipes and 20 Aravalli rock recipes, we map real ecological niches directly to authentic catalog species and District 5 (*Aravalli Forts & Lake*) variants:

| Ecological Niche | Real Aravalli Species | Catalog Objects Used | Preferred Variants |
|---|---|---|---|
| **Dry Ridges & Sun-Baked West/South Slopes** | Dhok, Khair, Kikar, Salar, Thor | `vegetation.tree.kikar.*` (`crooked`, `dry_scrub`, `umbrella`, `roadside_low`, `sapling`), `vegetation.tree.neem.dry_sparse` / `gnarled`, `vegetation.cactus.thor_*` / `prickly_*`, `vegetation.bush.ber_thorny` / `wild_low` / `dry_winter` | `pre_monsoon_dry`, `dusty_olive`, `sun_stressed`, `dry_straw` |
| **Mid-Slope Woodland & Fire-Trail Margins** | Dhok-Sheesham mix, Palash, Amaltas, Deadwood | `vegetation.tree.sheesham.*`, `vegetation.tree.neem.mature` / `young`, `vegetation.tree.gulmohar.compact` / `leaning` (Palash orange-flame accent), `vegetation.tree.amaltas.mature` / `slender`, `vegetation.tree.dead.*`, `vegetation.tree.broken.*` | `dusty_olive`, `late_orange`, `warm_amber`, `charred_grey`, `sun_bleached` |
| **Shaded North-Facing Nullahs & Ravine Floors** | Arjuna, Pilkhan, Peepal, Jamun, Wild Khajoor, Bamboo | `vegetation.tree.arjuna.*`, `vegetation.tree.pilkhan.*`, `vegetation.tree.jamun.*`, `vegetation.tree.peepal.mature` / `young`, `vegetation.tree.date_palm.wild_short` / `single`, `vegetation.bamboo.mixed_clump` / `dry_clump`, `vegetation.reed.sarkanda_green` | `monsoon_deep`, `dusty_olive`, `fresh_green` (sparingly) |
| **Quartzite Outcrops & Scree** | Aravalli Quartzite & Sandstone | `vegetation.rock.boulder_crag_3m`, `boulder_large_aravalli`, `boulder_hillock`, `boulder_split_pair`, `boulder_angular`, `boulder_mossy`, `boulder_flat_sit`, `stacked_cairn`, `rubble_pile` | `aravalli_ochre`, `dusty_grey`, `iron_brown` |
| **Wilderness Shrines & Forest Chowki** | Peepal Chabutra, Hanuman/Shiva Stone Altar, Forest Guard Outpost | `vegetation.tree.peepal.sacred_hero`, `street.misc.shrine.f` / `c` / `g` / `j`, `vegetation.rock.stacked_sacred`, `street.misc.cabin.e`, `furniture.charpai.rural_weathered`, `vehicles.car.jeep.open.a`, `street.bench.stone.slab.e` | `saffron_sandstone`, `sindoor_kota`, `olive_salvage`, `lichen_grey` |

---

## 3. Theme Bible Rules (District 5 — Aravalli Wilderness)

- **Zero City Glow:** `sl = 0` — zero streetlamps, zero neon/LED signage, zero pink-city bazaar plaster. Only natural sunlight/moonlight and one unlit/warm hurricane lantern at the forest chowki.
- **Dusty Semi-Arid Foliage:** Dominant canopy tones are `dusty_olive` (`#4b6339`) and `pre_monsoon_dry` on ridges, transitioning to `monsoon_deep` only inside shaded north-facing nullahs.
- **Anti-Grid Organic Composition:** Every chunk is authored by topography (nullah vs. ridge vs. fire-trail clearing). Trees cluster naturally in multi-age groves (mature + young + sapling + bush + rock + leaf litter) with varied `rotY`, varied scales (`0.85–1.15`), and varied species/variants — never uniform spacing or repeated runs.

---

## 4. Border Stitching Plan (SPEC §8)

- **West Border (`z01 Nahargarh West Wilds`, `x = -2000`):** Exact road-module stitching along `rd0` in `c5_2` (`-2000.0, -3065.6`), `c5_1` (`-2000.0, -3288.84`), and `c5_0` (`-2000.0, -3985.8`) using `roads.seg.1l_10m_gravel_shoulder` / `roads.seg.1l_5m_plain` (`dusty_dry` / `sun_bleached`) ending within 2 m of the border line, flanked by whitewashed guard stones and trail cairns.
- **North Border (`z = -4000`, World Edge):** `c5_0 rd0` terminates cleanly within 2 m of `(-1991.87, -4000.0)`.
- **East Border (`z03 Jaigarh Fort Crown`, `x = 0`):** Zero OSM roads cross `x = 0`; continuous Aravalli woodland and quartzite outcrops feather smoothly across `c9_0`–`c9_2`, with the ruined Shikargah watchpost in `c9_2` echoing Jaigarh's buff sandstone ramparts to the east.
- **South Border (`z06 Nahargarh Upper Ridge Forest` & `z07 Khazana Valley`, `z = -2800`):** Zero OSM roads cross `z = -2800`; deep nullah vegetation in `c6_2`, `c7_2`, `c8_2` continues south into `z06`'s upper ridge valleys.
