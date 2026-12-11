# Part 2 — Work Order 22 (`z22`: MI Road & Ram Niwas East) — v3 True-3D Enclosed Report

## Executive Summary
Zone **Z22** (`c14_12` through `c16_14`) has been rebuilt to **v3 True-3D Enclosed Architecture**:
- **Total Placements:** **55,244** across 9 chunks
- **Building Coverage (G2):** **8,352 / 8,352 (100.0%)**
- **Road Coverage (G4):** **100.0%** across all polylines, border-stitched to all neighboring zones
- **Cache-Safe Master Palette:** **424** unique catalog refs zone-wide (strictly below `part2Loader.ts` `GEO_CACHE_MAX = 512`)
- **Catalog Categories:** **22 / 23** non-sample categories represented
- **Lazy `walls_gates.wall.*` Substitutes:** **0**
- **Enclosed Walkable Shop Interiors:** **70** true 3-walled + roofed ground-floor rooms (`place_enclosed_shop_room`)
- **Bespoke `handmade_z22` Catalog Objects:** **16** new recipes authored in `public/assets/objects/catalog/handmade_z22/` (`qa_objects.py --category handmade_z22`: **0 errors, 0 warnings**)
- **Hard Gates:**
  - `python3 tools/part2/qa_zones.py --zone z22` → **PASS (0 errors, 1 minor G6c warning)**
  - `python3 tools/objects/qa_objects.py --category handmade_z22` → **PASS (16 recipes, 0 errors, 0 warnings)**
  - `npm run build` (Next.js 16.5.1 Turbopack + TypeScript) → **PASS (exit 0)**

## Per-Chunk v3 Metrics
| Chunk | Placements | Unique Refs | Categories | Solid Roof Slabs | `walls_gates.wall.*` | G2 Buildings | G4 Roads | QA Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `c14_12` | 6,560 | 256 | 21/23 | 1,079 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c14_13` | 6,300 | 247 | 22/23 | 1,077 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c14_14` | 6,353 | 222 | 22/23 | 1,129 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c15_12` | 5,968 | 199 | 22/23 | 1,120 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c15_13` | 6,595 | 316 | 22/23 | 1,138 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c15_14` | 6,243 | 258 | 21/23 | 1,046 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c16_12` | 5,311 | 336 | 22/23 | 819 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c16_13` | 4,906 | 218 | 22/23 | 773 | 0 | 100.0% | 100.0% | PASS (0E) |
| `c16_14` | 7,008 | 246 | 22/23 | 1,671 | 0 | 100.0% | 100.0% | PASS (0E) |

## Hero Landmarks & Precincts
- **Shri Siddh Ganesh Mandir (`c16_12`, `x=2672.9, z=949.7`):** 80-piece complex with multi-tiered Nagara shikhara, ribbed dome, 8-pillared mandapa, 4 corner chhatris, cusped entrance torana, marble courtyard, sanctum interior, hanging bell frame, deep stambh, sacred kund, and Peepal/Neem groves.
- **Gulzar Masjid (`c16_14`, `x=2530.7, z=1870.8`):** 84-piece complex with 12-slab chequered marble Sahn courtyard & Liwan hall, carved Mihrab, triple-arched Liwan, central onion dome, flanking ribbed domes, gilded finials, monumental east pishtaq portal, twin 10.2m west minarets, wudu hauz, and jaali screens.
- **Ramganj Chaupar Hub (`c15_13`, `x=2228.8, z=1456.4`):** 6-piece central Chaupar monument anchoring the Ramganj Bazaar commercial spine and 10 enclosed walkable shop interiors.

## Visual QA & Limitations
- **ObjectLab 3D Renders:** Verified live Three.js rendering (`http://localhost:3016/objectlab`) for bespoke `handmade_z22` hero objects (`objectlab_ganesh_sanctum.png`, `objectlab_gulzar_pishtaq.png`, `objectlab_mi_road_70s.png`, `objectlab_ram_niwas_bandstand.png`).
- **3D Isometric AABB Audits:** Generated `v3_iso_*.png` multi-wall + solid-roof 3D structural audits for `c15_13`, `c16_12`, `c16_14`, and `c14_14`.
- **Headless SwiftShader Full-World Limitation:** Full-world Chromium SwiftShader (`w14_capture.py`) timed out at Chrome's 10s renderer-screenshot IPC budget under software WebGL, so live in-game verification was split between live Three.js ObjectLab captures and 3D AABB isometric audits.
