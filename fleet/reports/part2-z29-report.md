# Part 2 — Work Order 29 Report: Z29 (Sanganer & Airport South)

**Zone ID:** `z29` (`rect: [5, 17, 9, 19]`, `x ∈ [-2000, 0]`, `z ∈ [2800, 4000]`)  
**Chunks (15 × 400 m):** `c5_17`, `c5_18`, `c5_19`, `c6_17`, `c6_18`, `c6_19`, `c7_17`, `c7_18`, `c7_19`, `c8_17`, `c8_18`, `c8_19`, `c9_17`, `c9_18`, `c9_19`  
**Branch / PR:** `part2/z29` — PR #48 (`https://github.com/NamanSoni78/Jaipur-Wednesday/pull/48`)  
**Quality Pass:** Pass 4 (GTA-6 Level 1:1 Overhaul — Hero Landmarks, Unbroken Sloped Roads & Living Streetscapes)

---

## 1. Executive Summary

Zone `z29` was rebuilt across 4 full passes into **26,285 deliberately authored, collision-free placements** across 15 chunks (up from 15,732 in Pass 3 — **+10,553 new placements** across sloped 5m road splits and 5 concurrent street-builder clusters), fully documented in `public/world/part2/z29/dossier.md`.

### Pass 4 Structural Upgrades
1. **Pillar 1 — High-Detail Hero Landmarks & Vernacular Architecture (`handmade_z29`, 33/33 PASS, 0 errors, 0 warnings):**
   - **Amrapali Museum** (`c8_18`, `[-615.3, 51.31, 3269.9]`, **2,960 tris**): 2-tier Makrana marble plinth, carved pink sandstone pilasters, Rajput Pol gateway with brass-studded teak doors & flanking lamps, twin corbelled jharokhas with 4 slender columns each, merlon battlements, and 4 open-columned corner marble chhatris with brass kalash finials.
   - **Sevyam - Dr BRC Hospital Jaipur** (`c6_19`, `[-1348.1, 47.018, 3710.3]`, **1,748 tris**): Vertical sun-breaker fins, steel-railing ward balconies, wheelchair/stretcher ramp with stainless handrails, lit ambulance canopy with red fascia strip, curtain-wall lobby mullions, rooftop HVAC chillers + twin water tanks, and framed red-cross emblem.
   - **Sagar Lake, Jaipur** (`c7_18`, `[-997.2, 48.149, 3543.2]`, **1,712 tris**): 3-tier descending stone ghat stairs, central lotus pedestal in olive tank water, carved balustrade piers + arched diya lamp niches, brass aarti stands, and twin 4-pillar Makrana marble chhatris.
   - **Real Connect Church** (`c7_18`, `[-912.6, 52.259, 3349.3]`, `rotY=275°`, **1,108 tris**): Gothic stepped buttresses, framed lancet stained-glass windows with tracery mullions on all 4 facades, radial rose window, stepped entrance stairs + iron handrails, and multi-tier louvered bell tower with 4 corner pinnacles & brass cross spire.
   - **Full Gospel Church** (`c9_17`, `[-60.6, 50.201, 3150.1]`, **860 tris**): Pink sandstone plinth, 4-column classical portico + marble step, framed lancet windows, Mangalore pitched roof, and twin-tier belfry gable with hanging brass bell & cross.
   - **Upgraded Vernacular `class:detail` Archetypes:** Added wrought-iron baluster railings, ribbed rolling shutter hoods, and split-AC outdoor condensers to `print_karkhana_2f` (808 tris), `artisan_rowhouse_2f` (608 tris), `cscheme_bungalow_2f` (872 tris), `modern_flat_3f` (1,200 tris), and `mohalla_house_2f` (624 tris).
2. **Pillar 2 — Unbroken Sloped Asphalt Roads:**
   - Subdivided **3,210 sloped 10m road segments** (terrain delta `> 0.12m` across endpoints) into **6,420 terrain-following 5m segments** snapped to their own midpoints.
   - Lifted road segments by `+0.08m` above `heightAt(cx, cz)` (strictly inside `SNAP_HI = 0.30m`) to prevent bare dirt bleed-through on undulating terrain, and resolved every resulting `G3a` overlap cleanly (`0` errors).
3. **Pillar 3 — Living Jaipur Streetscapes (+8,386 Hand-Authored Placements via 5 Concurrent Clusters):**
   - **C5 (`c5_17..c5_19`, +1,657):** Sanganer block-printing karkhana lanes — dhobi & dupatta/saree drying lines, 100L/200L blue dye drums, cloth bolt stacks, bori piles, Tata Aces, cargo thelas, workshop compound walls, overhead power poles & wires, and Airport South transit shelters.
   - **C6 (`c6_17..c6_19`, +1,687):** Sevyam Hospital compound walls, globe lamp pillars, sliding iron gate, parked 108 ambulances, medical/doctor signage, pharmacy awnings, patient auto stand & bus shelter, pyau kiosk, waiting benches, and Sanganer Central bazaar life.
   - **C7 (`c7_17..c7_19`, +1,709):** Sagar Lake Ghat sacred promenade (stone benches, chhatri & globe lamps, marigold flowerbeds & bunting, flower garland/coconut/chai carts, sacred peepal trees, pyau kiosk, roadside shrines) and Real Connect Church compound enclosure (lime-white/sandstone walls, globe lamp pillars, iron gates, bougainvillea trellises, parked Ambassadors/sedans).
   - **C8 (`c8_17..c8_19`, +1,679):** Amrapali Museum K-14/B Ashok Marg heritage enclave (pink sandstone & ashlar compound walls, heritage brass lamp pillars, Mughal/haveli jaali gates, sandstone bougainvillea planters, tactile paver footpaths & pink kerbs, twin-globe lamps, jewellers/textiles arches, gulmohar/amaltas boulevard canopies) plus Panch Batti traffic signals, Jaipur city buses, and festive fairy lights.
   - **C9 (`c9_17..c9_19`, +1,654):** Full Gospel Church walled sanctuary compound (pink/lime-white compound walls, globe lamp pillars, arched iron gates, bougainvillea planters, garden benches) plus bustling MI Road / Chameliwala Market frontages (bazaar arches, jalebi/chaat/pavbhaji/paan/bangle carts, 11kV/LT power pole bundles & transformers, sodium lamps, parked autos/Enfields/Ambassadors).

---

## 2. Hard Gate Verification Results

| Gate | Command | Result | Details |
| :--- | :--- | :--- | :--- |
| **Object QA** | `python3 tools/objects/qa_objects.py --category handmade_z29` | **PASS (0 errors, 0 warnings)** | All 33 recipes (`lod0/lod1/lod2`) within strict `PART1-OBJECT-SPEC` tri budgets |
| **Zone QA (G0–G6)** | `python3 tools/part2/qa_zones.py --zone z29` | **PASS (0 errors)** | `26,285` placements; `G0=0`, `G1=0`, `G2=0`, `G3=0`, `G4=0`, `G5=0 (0 warn)`, `G6=0 (0 warn)` |
| **Production Build** | `npm run build` (Node 22, Next.js 16.5.1 Turbopack) | **PASS (exit 0)** | Compiled & static-prerendered cleanly with zero TypeScript errors |
| **Visual QA Captures** | Playwright Chromium + SwiftShader (`1280×720`) | **PASS (12/12, 0 pageErrors)** | 12 unobstructed eye-level & elevated day, golden-hour, and night shots across all 5 heroes & districts |

---

## 3. Pass 4 Visual QA Gallery (`research/qa/part2-z29/`)

- `01-c8_18-amrapali-eye-day.png` — Amrapali Museum front colonnade, heritage lamp pillars & bougainvillea forecourt (eye-level day)
- `02-c8_18-amrapali-golden-aerial.png` — Amrapali Museum & Panch Batti corridor with wrought-iron balconies, classic Ambassadors & gulmohar trees (golden hour)
- `03-c7_18-sagar-lake-eye-day.png` — Sagar Lake promenade, wrought-iron balconies, hanging streetlamps & green ghat surround (eye-level day)
- `04-c7_18-sagar-lake-night.png` — Sagar Lake & C-Scheme night illumination
- `05-c7_18-real-connect-church-day.png` — Real Connect Church compound walls, globe lamp pillars, garden benches, bougainvillea planters & street life (day)
- `06-c6_19-sevyam-hospital-day.png` — Sevyam - Dr BRC Hospital steel balconies, red cross emblem, ambulance portico, 108 ambulances & CNG autos (day)
- `07-c9_17-full-gospel-church-golden.png` — Full Gospel Church 4-column portico, lancet windows, belfry cross, pink compound walls & globe lamp pillars (golden hour)
- `08-c9_17-mi-road-chameli-night.png` — MI Road & Chameliwala Market warm window glow & balconies (night)
- `09-c9_17-mi-road-chameli-day.png` — MI Road & Chameliwala Market dense bazaar skyline (elevated day)
- `10-c5_18-hasanpura-craft-eye-day.png` — Hasanpura Sanganer block-printing karkhanas, dye drums & craft lanes (eye-level day)
- `11-c5_18-hasanpura-craft-aerial.png` — Hasanpura artisan quarter, continuous 5m dashed roads & bazaar stalls (golden elevated)
- `12-c9_18-ahinsa-circle-golden.png` — Ahinsa Circle & C-Scheme East bungalows (golden elevated)

---

## 4. Honest Notes on Remaining Non-Blocking Warnings

- **`G2` Demolition Warnings (102 across 15 chunks):** Intentional small-shed clearances to open road rights-of-way, hero landmark forecourts (Amrapali, Sagar Lake, Sevyam Hospital), and tight alley setbacks, documented in `dossier.md`.
- **`G4` Border Gap Warnings (22):** Minor road-stub distances along outer zone boundaries awaiting neighbor zone stitching (`z23`, `z26`, `z27`, `z28`, `z30`); all internal road networks are 98–100% continuous.
- **Uncommitted Index Files:** Per `PART2-WORLD-SPEC.md §5`, `public/world/part2/zones.json`, `public/assets/objects/index.json`, and `package-lock.json` were reverted prior to commit so only exclusive `z29` paths are touched.
