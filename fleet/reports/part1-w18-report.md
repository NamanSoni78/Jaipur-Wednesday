# Part 1 W18 — `heritage` (Temple & Heritage Architecture) — 171 objects

## Gates Checklist

- [x] `npm run objects:qa` -> **185 recipes — PASS (0 errors), 0 warning(s)** (`heritage`: 171 objects, 0 errors, 0 warnings; `samples`: 14 objects, 0 errors, 0 warnings)
- [x] `npm run tex:qa -- --category heritage` -> **Summary: 30 file(s), 0 errors, 0 warnings**
- [x] `python3 tools/objects/build_index.py` -> Verified clean (`heritage`: 171 objects; `index.json` reverted per `fleet/part1/README.md` so orchestrator regenerates after all 22 merges)
- [x] `npx tsc --noEmit` -> **0 errors**
- [x] `npm run build` -> **Next.js 16.5.1 production build succeeded** (`/`, `/_not-found`, `/objectlab`)
- [x] `/objectlab` visual QA -> **14 screenshots** in `research/qa/part1-heritage/` (DAY / GOLDEN / NIGHT × LOD0 / LOD2 + `batch=16` instancing at 70 FPS / 8 draw calls; **0 console/page errors**)

## Object Count by Family

| Family | Key Object Types | Count |
|---|---|---:|
| 1. Temple Structure (`heritage.temple.*`) | Curvilinear Nagara shikharas (grand/medium/small + modular base/mid/top tiers), amalaka+kalash & lotus/trishul finials, ribbed/smooth domes, ornate garbhagriha doors, 4/8 mandapa pillar sets, jagati plinths & steps, pradakshina paths, grand/small toranas, subsidiary shrines & wall niches, mini-shikhara parapets, dhwaja stambha & flag brackets, deep stambh lamp towers, Nandi mandap, temple bells & chains, jali/chain railings | 41 |
| 2. Pillars, Arches & Brackets (`heritage.pillar.*`, `heritage.arch.*`, `heritage.bracket.*`) | Rajput fluted pillars (full + modular base/shaft/capital), Mughal tapering & double pillars, carved wooden haveli pillars, Jaipur 9-foil & 11-foil cusped/scalloped arches, twin-bay & wide bazaar arcades, Bangladar ogee, Mughal 4-centered pointed & horseshoe arches, chhajja corbels, elephant, peacock, makara, lotus, geometric & carved wood brackets | 29 |
| 3. Chhatris & Pavilions (`heritage.chhatri.*`) | 4-pillar & 8-pillar domed chhatris, 12-pillar baradari, cenotaph plinths, garden & bench pavilions, square & octagonal jali-walled chhatris, open columned mandaps, rooftop small & Bangladar chhatris, rooftop cluster, hanging pavilion lantern | 17 |
| 4. Fort Elements (`heritage.fort.*`) | Merlon runs & corners (with arrow slits), round & square bastions (full + modular base/top), spiked gate doors & Amer/Jaigarh fort gate frames, kill-hole galleries, watchtower tops, sentry boxes, ramp slopes, wall sections, Jaivana-style cannon, flagpole | 23 |
| 5. Water Heritage (`heritage.water.*`) | Panna Meena criss-cross & straight baoli steps, baoli arch walls, landings & corner towers, Jal Mahal water-palace bays, corner chhatris, piers & balustrades, ghat steps, platforms, chhatris & night aarti poles, kund walls, entryways & gomukh spouts, lotus fountains, open & covered pulley wells | 20 |
| 6. Haveli Details (`heritage.haveli.*`) | Grand, twin, octagonal, small & carved wooden jharokhas, carved facade panels & mirror-work reliefs, Shekhawati fresco frames, painted arches & eaves, courtyard arcades, balconies, corners & checkered floors, pol gateways, diya niches, jali parapets, Jaipur/lotus/fresco wall bands | 23 |
| 7. Mosque Elements (`heritage.mosque.*`) | Modular octagonal base, fluted tapering shaft, cantilevered muqarnas+girih balcony ring, summit cupola crown & full Johari Bazaar Jama Masjid minaret, pointed & triple-arch sanctuary arcades, monumental pishtaq portal, glowing qibla mihrab niche, onion/ribbed/small domes with crescent finials, heavy 12-point Islamic girih jalis, octagonal wudu hauz tank, rooftop guldasta pinnacles | 18 |
| **Total** | | **171** |

## Triangle Stats & Class Mix

| Metric | Value |
|---|---|
| **LOD0 Triangles** | avg **265.3** / max **1,618** (`heritage.temple.shikhara.grand.a`) / min **36** |
| **LOD1 Triangles** | avg **81.3** / max **222** / min **8** |
| **LOD2 Triangles** | avg **50.3** / max **158** / min **8** |
| **Class Mix** | `class:default`: **107** (62.6%) · `class:detail`: **55** (32.2%) · `class:hero`: **9** (5.3%, all justified in `notes`) |
| **Color Variants** | 3–5 Jaipur-authentic variants per recipe (`jaipur_pink`, `buff_sandstone`, `red_sandstone`, `makrana_marble`, `chuna_white`, `aged_weathered`, `shekhawati_ochre`, `weathered_granite`, `brass`/`bronze`/`copper`) |

## Textures (`public/assets/objects/tex/heritage/*.png`)

- **Total:** **30 textures** (all 64×64 PNG, `< 12 KB` each, 0 errors / 0 warnings in `tex:qa`).
- **SVG Procedural (12 textures):** `carved_kirtimukha_band_a`, `carved_lotus_band_a`, `door_ornate_brass_a`, `fresco_border_a`, `jaali_floral_cutout` (RGBA+A), `jaali_islamic_heavy_cutout` (RGBA+A), `jaali_mughal_cutout` (RGBA+A), `jaali_rajput_cutout` (RGBA+A), `merlon_slit_a`, `railing_chain_cutout` (RGBA+A), `tile_court_a`, `wall_band_jaipur_a`.
- **Pollinations AI (18 textures):** `brass_gilded_a`, `bronze_patina_a`, `dome_plaster_fluted_a`, `fabric_saffron_a`, `fort_rubble_a`, `fresco_shekhawati_a`, `lime_plaster_aged_a`, `marble_carved_a`, `marble_makrana_a`, `mosaic_mirror_a`, `sandstone_buff_a`, `sandstone_pink_a`, `sandstone_red_a`, `shikhara_stone_a`, `stepwell_stone_a`, `temple_granite_a`, `terracotta_relief_a`, `wood_carved_haveli_a`.
- **Visual Check & Rate-Limit Notes:** All 30 textures were visually inspected via contact sheet; 2 early AI outputs (`fort_rubble_a`, `shikhara_stone_a`) showed sky borders and were regenerated cleanly. `microsoft/mai-image-2.7-flash` hit HTTP 429 rate limits during batch runs and auto-fell back to `black-forest-labs/flux.2-klein-4b`.

## `/objectlab` QA Screenshots (`research/qa/part1-heritage/`)

1. `01-temple-shikhara-grand-day-lod0.png` — Grand Nagara Shikhara (DAY, LOD0, 3,238 scene tris)
2. `02-temple-shikhara-grand-day-lod2.png` — Grand Nagara Shikhara hand-polished LOD2 silhouette (DAY, LOD2, 318 scene tris)
3. `03-temple-nandi-mandap-golden-lod0.png` — Nandi Mandap Pavilion (GOLDEN, LOD0)
4. `04-temple-deep-stambh-night-lod0.png` — Deep Stambh Lamp Tower with glowing diyas (NIGHT, LOD0)
5. `05-temple-torana-grand-golden-lod0.png` — Grand Temple Torana Gateway (GOLDEN, LOD0)
6. `06-arch-cusped-single-day-lod0.png` — Jaipur 9-Foil Cusped Arch Frame (DAY, LOD0, open convex-wedge spandrels)
7. `07-chhatri-dome8-golden-lod0.png` — 8-Pillar Rajput Chhatri Pavilion (GOLDEN, LOD0)
8. `08-chhatri-dome8-day-lod2.png` — 8-Pillar Rajput Chhatri hand-polished LOD2 with pillars preserved (DAY, LOD2)
9. `09-fort-gate-frame-day-lod0.png` — Amer/Jaigarh Fort Gate Frame with merlons (DAY, LOD0)
10. `10-water-baoli-steps-day-lod0.png` — Panna Meena Criss-Cross Baoli Steps (DAY, LOD0)
11. `11-haveli-jharokha-grand-golden-lod0.png` — Grand Haveli Jharokha with jaali & bangladar roof (GOLDEN, LOD0)
12. `12-mosque-minaret-full-day-lod0.png` — Complete Jama Masjid Minaret (DAY, LOD0)
13. `13-mosque-mihrab-niche-night-lod0.png` — Carved Marble Mihrab Niche with glowing lamp (NIGHT, LOD0)
14. `14-batch16-arch-cusped-golden-lod1.png` — 16× Instanced Cusped Arches (`batch=16`, GOLDEN, LOD1, 70 FPS, 8 draw calls)

## Bugs / Quirks Found in Shared Tools (Reported, Not Modified)

1. **`tools/textures/pollinations.py` (line 158 — `http.client.IncompleteRead`)**: `body = resp.read()` does not catch `http.client.IncompleteRead` when the Pollinations chunked response terminates early, causing batch runs to abort instead of retrying/falling back cleanly.
2. **`tools/objects/build_lods.py` (LOD2 pillar/finial culling)**: Thin cylinders/boxes (`r < 0.25m`, such as chhatri pillars and shikhara finials) can be culled at LOD2 while keeping the upper dome, leaving floating roofs at LOD2. Hand-polished 16 chhatris, mandaps, and shikharas in `heritage` to retain clean LOD2 silhouettes within budget.
3. **`src/game/objects/interpreter.ts` (`extrude` triangulation)**: `extrude` caps use fan triangulation from vertex 0, which assumes convex polygons and self-intersects on concave arch openings. Solved cleanly in `heritage` recipes by decomposing all cusped, pointed, horseshoe, and multifoil arch spandrels into convex triangular wedges.
