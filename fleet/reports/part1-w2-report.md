# Part 1 W2: Doors & Door Hardware (`doors`) — 300 Objects

**Branch:** `part1/w2` (baseline `v0.16.0` / `60ca8ef`)  
**Exclusive Scope:** `public/assets/objects/catalog/doors/`, `public/assets/objects/tex/doors/`, `research/qa/part1-doors/`, `fleet/reports/part1-w2-report.md`

---

## 1. Gates Checklist

- [x] `npm run objects:qa` — **PASS: 300 recipes in `doors`, 0 errors, 0 warnings** (314 total incl. 14 samples, 0/0)
- [x] `npm run tex:qa` — **PASS: 40 textures in `doors`, 0 errors** (3 justified `W-128` warnings on SVG text nameplates `nameplate_brass_a`, `nameplate_acrylic_a`, `nameplate_marble_a` for legibility, documented in recipe `notes` per gold standard `samples/shop_sign_a`)
- [x] `python3 tools/objects/build_index.py` — **PASS: 314 objects in 2 categories (0 skipped)**
- [x] `npx tsc --noEmit` — **PASS: 0 errors**
- [x] `npm run build` — **PASS: Next.js 16.5.1 production build succeeded**
- [x] `/objectlab` Visual QA — **14 screenshots captured** in `research/qa/part1-doors/` (DAY/GOLDEN/NIGHT × LOD0/LOD2 + batch-16 instanced view; all verified visually, 0 console/page errors, all files < 200 KB)

---

## 2. Object Count by Family

| Family | ID Prefix | Sub-families Covered | Objects |
| --- | --- | --- | ---: |
| **Flush Doors** | `doors.flush.*` | Commercial ply (14), Sunmica/laminate (14), Worn Jaipur painted (14), PVC/WPC (10) | 52 |
| **Panel Doors** | `doors.panel.*` | 2-panel (8), 4-panel (10), 6-panel (10), Carved Rajasthani haveli (12), Glass-panel (10), Arched-top (10) | 60 |
| **Special Doors** | `doors.special.*` | Sliding wood (7), Collapsible steel concertina (7), Wood jaali lattice (8), Dutch/batwing half-doors (6), Barn/godown planks (6), Steel mesh/grill security (8), Fire-exit & commercial (6) | 48 |
| **Frames & Trims** | `doors.frame.*` | Wooden chaukhat (10), Jaipur sandstone/marble jambs (8), Steel/metal frames (6), Architraves (7), Marble/granite/teak thresholds (8), Stops & jamb strips (5) | 44 |
| **Door Hardware** | `doors.hw.*` | Handles (12), Locks & Indian aldrops (10), Padlocks (7), Hinges (7), Brass/iron knockers (5), Doorbells (5), Peepholes/chains/kickplates/closers/stoppers (10) | 56 |
| **Indian Specifics** | `doors.indian.*` | Torans — beaded/bandhani/marigold/mango (8), Nameplates — brass/acrylic/marble/LED (8), Protective steel shoes (6), Red tikka marks (4), Shubh Labh/Ganesh/nimbu-mirchi decals (6), Kundi hasps & traditional fasteners (8) | 40 |
| **Total** | **`doors.*`** | **35 sub-families** | **300** |

---

## 3. Triangle Stats & Class Mix

| Metric | LOD0 (`parts`) | LOD1 | LOD2 |
| --- | ---: | ---: | ---: |
| **Average Tris** | 315.0 | 84.1 | 37.1 |
| **Min Tris** | 8 | 2 | 2 |
| **Max Tris** | 1,304 | 276 | 116 |

| Class | Count | Share | Notes |
| --- | ---: | ---: | --- |
| `class:default` | 187 | 62.3% | Standard single doors, frames, hardware, plaques |
| `class:detail` | 105 | 35.0% | Double doors, carved panels, concertina gates, jaali doors, sandstone surrounds, lion/elephant knockers, festive torans |
| `class:hero` | 8 | 2.7% | Grand carved Jaipur haveli double portals, arched double doors with wickets & brass bosses (each justified in recipe `notes`) |

- **Color/Finish Variants:** 3–6 per object (avg 4.1) using authentic Jaipur palettes (Jaipur pink `#d97b8f`–`#e8a0ac`, teal, indigo, marigold, chuna white, aged teak/sheesham, antique brass, hammered iron).
- **Min parts per recipe:** 2 (zero flat single-box placeholders).

---

## 4. Textures Summary (40 Textures, 100% Used)

- **Total textures in `public/assets/objects/tex/doors/`:** 40 (all 40 referenced by recipes; 0 unused; 0 QA errors; max file size 11.2 KB).
- **Method split:**
  - **Pollinations AI (`tools/textures/pollinations.py`):** 22 organic/material 64×64 textures (`teak_weathered_a`, `teak_dark_a`, `sheesham_wood_a`, `deodar_wood_a`, `ply_flush_a`, `ply_laminate_a`, `wood_carved_a`, `wood_carved_b`, `paint_peeling_a`, `paint_wear_handle_a`, `pvc_door_a`, `stone_jamb_a`, `stone_buff_a`, `marble_makrana_a`, `granite_black_a`, `brass_aged_a`, `iron_forged_a`, `steel_painted_a`, `toran_fabric_a`, `toran_marigold_a`, `barn_planks_a`, `glass_frosted_a`).
  - **SVG (`tools/textures/svg2png.py`):** 18 geometric, alpha-cutout (`*_cutout`), and text/decal textures (15 at 64×64, 3 nameplates at 128×128).
- **Rate-limit & regeneration notes:** During the 21-texture batch, `microsoft/mai-image-2.7-flash` hit 429 on several slots and `pollinations.py` cleanly fell back to `black-forest-labs/flux.2-klein-4b` (21/21 succeeded). Visual contact-sheet inspection caught 5 textures with white margins or baked borders (`pvc_door_a`, `stone_jamb_a`, `toran_fabric_a`, `wood_carved_a`, `paint_wear_handle_a`) plus 1 low-contrast `E-FLAT` retry on `pvc_door_a`; all were regenerated cleanly with full-bleed prompts and passed `tex:qa` with 0 errors.

---

## 5. Best Visual QA Screenshots (`research/qa/part1-doors/`)

1. `01_day_haveli_portal_lod0.png` — Grand Carved Haveli Double Portal (`class:hero`, DAY, LOD0, bbox + 1m ref cube, 2,146 tris)
2. `02_golden_haveli_portal_lod0.png` — Grand Carved Haveli Double Portal (GOLDEN, LOD0)
3. `03_night_haveli_portal_lod0.png` — Grand Carved Haveli Double Portal (NIGHT, LOD0)
4. `04_lod2_haveli_portal.png` — Grand Carved Haveli Double Portal (DAY, LOD2 — 74 tris, strong silhouette retention)
5. `05_day_flush_painted_worn.png` — Jaipur Worn Painted Flush Door with handle-height wear grime (DAY, LOD0)
6. `06_golden_special_collapsible.png` — Heavy Johari Collapsible Steel Concertina Gate (GOLDEN, LOD0, crisp scissor-lattice shadows)
7. `07_day_special_jaali_mughal.png` — Mughal-Arch Wood Jaali Double Door (DAY, LOD0, alpha cutout casting lattice shadow)
8. `08_day_special_fire_exit.png` — Steel Fire-Exit Door with panic push bar, closer & EXIT plate (DAY, LOD0)
9. `09_golden_frame_sandstone.png` — Carved Jaipur Red Sandstone Haveli Frame with bracket capitals (GOLDEN, LOD0)
10. `10_day_hw_knocker_lion.png` — Sculpted Brass Lion-Head Door Knocker (`class:detail`, DAY, LOD0)
11. `11_day_hw_aldrop_brass.png` — Iconic Indian Heavy Brass Aldrop Sliding Latch (DAY, LOD0)
12. `12_golden_indian_toran_marigold.png` — Fresh Marigold & Mango-Leaf Festive Toran (GOLDEN, LOD0)
13. `13_night_indian_nameplate_led.png` — Backlit LED Villa Nameplate ("VERMA B-18", NIGHT, emissive glow)
14. `14_batch16_flush_golden.png` — Batch-16 Instanced Doors (GOLDEN, LOD1 — 16 instances in 8 draw calls @ 58 FPS)

---

## 6. Bugs / Observations in Shared Tools & Spec

- No blocking bugs found in `qa_objects.py`, `build_index.py`, `pollinations.py`, `svg2png.py`, or `/objectlab`.
- Minor observation: `public/assets/objects/index.json` is shared across all 22 parallel Part-1 PRs; when the orchestrator merges all 22 branches, `python3 tools/objects/build_index.py` should be re-run after merge to produce the unified catalog index.
