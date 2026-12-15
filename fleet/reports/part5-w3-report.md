# Part 5 — Work Order 3 Report: The Fort Crown (`z03` Jaigarh Fort & `z07` Khazana Valley & Lake North)

- **Branch:** `part5/w3` (branched from V0.21 production `31adafc`)
- **Territory:** `z03` (Jaigarh Fort Crown, 12 chunks `c10_0..c13_2`) & `z07` (Khazana Valley & Lake North, 8 chunks `c10_3..c13_4`)
- **Exclusive Shared Catalog Assignment:** `heritage` (171 recipes in `public/assets/objects/catalog/heritage/**` + `public/assets/objects/tex/heritage/*`)
- **Status:** In Progress — Phase 1 Complete, entering Phase 2 (BEFORE Visual Baseline Capture)

---

## 1. Work Plan

1. **Phase 1 (Complete):** Environment setup (Node 22 + Playwright/Chromium SwiftShader, Next.js dev server), mandatory documentation & dossier audit, `qa_zones.py` + `qa_objects.py --category heritage` + exact `jw-height`/`jw-bake --grade` baseline.
2. **Phase 2 (BEFORE Visual Baseline):** Build `research/qa/part5-w3/capture_w3.mjs` with a comprehensive camera grid covering both `z03` and `z07` across Day (`t=10.5`), Golden (`t=17.5`), and Night (`t=22`), including 15+ Jaigarh Fort hero frames (rampart walk, Jaivana cannon, Topkhana foundry, Diya Burj, Subhat Niwas, Awani Darwaza), >=10 closeups, >=10 Part-4 in-situ debt closeups (`kitchen_bath`, `micro_details`, `market`), and >=3 outside-looking-in skylines. Capture BEFORE frames for before/after proof and defect diagnosis.
3. **Phase 3 (Heritage Catalog Rebuild — 171 Recipes):** Audit all 171 recipes and 30 textures in `heritage`. Upgrade geometry richness (plinth contacts, merlons, arch reliefs, domes, jharokhas, cannon carriage/hardware) and texture detail (sandstone grain, lime plaster aging, patinated bronze, carved lotus/kirtimukha bands, sharp jaali cutouts). Vision-verify via `/objectlab`, pass `qa_objects.py --category heritage` (0 errors) and `qa_textures.py` (0 errors), and rebuild `index.json`.
4. **Phase 4 (Ground War & World Rebuild — `z03` & `z07`):**
   - Eliminate all `1,974` (`z03`) + `592` (`z07`) `qa_zones.py` errors (stale Part-4 variant names + AABB overlaps) and all `15` warnings.
   - Fix all road slab burial/float (`centerBuried`/`centerFloat` -> `0%`, target `<= 1%`) and root burial/float (`rootBuried`/`rootFloat` -> `0%`), and add slope-adaptive short slabs + retaining walls/kerbs on Cheel ka Teela and Khazano wali ghati hairpins.
   - Enforce rampart and compound wall continuity with proper gates and bastion intervals.
   - Populate `groundOverrides` in `z03/zone.json` and `z07/zone.json` so courtyards, roads, fort plateaus, ghats, and valley bazaars sit on real stone/paver/asphalt materials instead of default dirt.
   - Upgrade night emissive density (warm 2200K fort diyas/lanterns/sodium + cool 6000K shopfront interiors along Amer Road and Lake Road).
   - Curate `z_vibes` overlays in our 20 chunks and update `z03/dossier.md` and `z07/dossier.md`.
5. **Phase 5 (Native Vision Gate):** Capture full AFTER grid, inspect every frame with native vision (`view_file`), log 1-to-1 to `fleet/part5/w3/vision-ledger.jsonl`, iterate FAIL->fix->PASS until `>= 150` distinct PASS frames (`>= 40` night, `>= 40` golden), `>= 300` total inspected frames, `>= 90%` final grid pass rate, `100%` on hard items (3, 4, 5, 12), and assemble 10 best before/after pairs.
6. **Phase 6 (Final QA Gates & PR):** Run all automated QA gates (`qa_zones.py`, `objects:index`, `qa_objects.py`, `qa_textures.py`, `tsc --noEmit`, `npm run build`, ground grade after-table), finalize report, push `part5/w3`, and open PR.

---

## 2. Baseline Measurements (V0.21 Production — BEFORE)

### 2.1 `qa_zones.py` Baseline
| Zone | Placements | Errors | Breakdown | Warnings |
| --- | ---: | ---: | --- | ---: |
| `z03` | 7,799 | 1,974 | 1,847 G1 invalid variant names, 127 G3a AABB overlaps | 0 |
| `z07` | 5,651 | 592 | 521 G1 invalid variant names, 71 G3a AABB overlaps | 15 (6 G4 road gaps, 9 G6a uniform repetition) |
| **Total** | **13,450** | **2,566** | **2,368 G1 + 198 G3a** | **15** |

### 2.2 Ground Grade Baseline (Exact `jw-height` / `jw-bake --grade` math)
*(Note: `cargo` is unavailable in this VM; `research/qa/part5-w3/grade_w3.py` implements the exact Rust `Heightfield::grade` algorithm from `rust/crates/jw-height/src/lib.rs` and `rust/crates/jw-bake/src/world.rs`.)*

| Zone | Roads | Bmid (`<-1cm`) | Bany | Ball | Fmid (`>+18cm`) | Fany | Roots | rootB (`<-12cm`) | rootF (`>+18cm`) | Worst Examples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `z03` | 682 | 16 (2.35%) | 605 | 3 | 29 (4.25%) | 621 | 2,385 | 160 (6.71%) | 80 (3.35%) | Deepest: `c13_2[189]` `-0.220m`; Highest: `c10_2[17]` `+0.520m` |
| `z07` | 1,145 | 23 (2.01%) | 871 | 0 | 34 (2.97%) | 937 | 1,034 | 28 (2.71%) | 16 (1.55%) | Deepest: `c13_3[163]` `-0.176m`; Highest: `c13_3[1310]` `+0.526m` |
| **Total** | **1,827** | **39 (2.13%)** | **1,476** | **3** | **63 (3.45%)** | **1,558** | **3,419** | **188 (5.50%)** | **96 (2.81%)** | **102 center-bad slabs (5.58%)** |

### 2.3 Heritage Catalog Baseline (`qa_objects.py --category heritage`)
- **Recipes:** 171 (`0` errors, `0` warnings)
- **Textures (`tex/heritage/`):** 30 PNGs

---

## 3. Running Log & Findings
*(Updated as phases complete.)*
