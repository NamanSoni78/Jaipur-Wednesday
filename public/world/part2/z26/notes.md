# Zone Z26 Working Notes — Ajmer Road & Science Park (V0.20 Rework)

- **Branch:** `part2/z26-rework` (branched from `origin/main` V0.19.0 `e639295`).
- **Locked chunks:** `c0_14..c4_16` (15 chunks, 2,919 procedural buildings, 653 OSM road polylines, 25 named streets).
- **Preserved hero landmarks (from V0.19.0):**
  - `c2_16`: बस्सी के बाग वाले बालाजी (`-3146.9, 52.06, 2743.2`) — preserved & enriched with garland/flower stalls, footwear rack, handpump, devotees' scooters, heritage chhatri lamp.
  - `c3_14`: Kanvar Kanan Park (`-2487.9, 62.02, 1902.1`) — preserved & enriched with kulfi tricycle, morning chai stall, triple-globe heritage lamps, bougainvillea trellis, benches.
  - `c0_14`: Jaipur Metro Orange Line (u/c) viaduct piers (`rd12`) — preserved & framed by newly re-laned 4-lane Sikar Road / Jhotwara Road flyover / Nirwan Marg.
- **Rework upgrades verified:**
  - `255` 4-lane divided arterial segments (`roads.seg.4l_14m_*`) + `13` overhead highway gantries + `12` highmast towers across `41` distinct road refs (eliminating the V0.19 41% `1l_5m_plain` mono-culture).
  - `11,056` multi-part building placements covering `2,919 / 2,919 (100.0%)` footprints (`3,759` upper-floor stacks, `2,601` rooftop crowns, `1,777` facade accents) with individualized per-building `why`s naming real streets, dimensions, and typologies.
  - `7,116` `"new"` street-life placements (`1,184` vehicles, `666` bazaar/market stalls & carts, `579` streetlamps, `525` trees, `117` power/utility, `33` signage, `16` transit shelters, `3,884` colony/kerbside life).
  - `2,048` distinct catalog refs across `22,620` total placements.
- **QA Gates:** `python3 tools/part2/qa_zones.py --zone z26` → **PASS (0 errors, 2 minor G4 warnings)**.
