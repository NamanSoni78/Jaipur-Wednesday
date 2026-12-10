# W8 REPORT — Area a8: Man Sagar South, Brahmapuri East & Jhotwara East

Date: 2026-12-10 · Agent: W8 · Branch: `fleet/w8` · Base: main (2b32ac3, V0.11.1)

## 1. What changed and why

a8 = 25 chunks, 10,850 buildings. At baseline the area was painted by the
pipeline's Pink-City palette spill: 98.4% of buildings read pink
(pink_jharokha/pink_plain), uniform 2–3 floors, no roof or street-level
differentiation. The work order asked for: lakefront fabric on the Man Sagar
south shore, anti-repetition for the dense east, market streets, temple
landmarks, and an honest workshop belt on the NE tail.

Deliverables (all under W8 ownership per SHARED_RULES §2):

| file | what it does |
| --- | --- |
| `scripts/pipeline/areas/a8_rules.json` | 18 rules + 4 landmark overrides; applied via `07_area_overrides.py` to all 25 chunks (10,468 rule applications + 11 override targets) |
| `scripts/pipeline/areas/a8_shore.py` | shore planting: 37 palms/broadleaf promenade (idempotent, state sidecar) |
| `scripts/pipeline/areas/a8_tanks.py` | re-syncs frozen `tk` rooftop-tank z to post-override heights (1,639 fixed, 0 orphan) |
| `scripts/pipeline/areas/a8_deep_analysis.py` | analysis tooling (chunk inventory, lake trace, landmark hunt) |
| `scripts/qa/w8_shot.sh` + `scripts/qa/w8_before_after.sh` | QA shot batteries (W8 camera set) |
| `research/qa/areas/a8-report.json` | rule-apply report (committed per §4) |
| `fleet/reports/w8-analysis.md` + this file | analysis + QA report |
| 25 chunk files `public/world/chunks/c*.json.gz` (a8 only) | patched data |

### Fabric as applied (final `--stats a8` + per-band verification)

- **Tiles (all a8):** plaster_cream 33.0% · pink_plain 14.1% · ochre_residential
  13.3% · weathered_white 11.6% · plaster_pastel 11.5% · commercial 10.3% (market
  fronts) · tin_shed 3.1% + industrial_brick 3.0% (workshop band) · red_sandstone
  0.1% (landmarks). The pink spill is broken: 98.4% → 14%.
- **Floors:** f3 53% · f4 26% · f5 10% (was f2/f3 only). Heights 10/13/16 m
  bands (was 6–9 m). The dense east now has the believable 3–5 storey profile
  with taller market spines (SHARED_RULES §8).
- **Roofs:** gravel_flat 64.6% · tin_rusted 20.7% (workshop belt all-tin + dense
  east ~15% on the ochre rotation) · pink_plaster 14.6% — matching the work
  order's 70/15/15 within the dense east proper (belt excluded).
- **Ground floors (`g`):** shopfront_v2 on 28.6% of buildings (all street-front
  within 12 m of cl 1–5 roads), shopfront on the lakefront road rows — the
  #1 GTA-style street read lever per the rule engine docs.
- **Lakefront band (c14_5/c15_5, z −2000..−1850):** genuine cream/pink mix
  (9 plaster_cream : 7 pink_plain), f3–4 with heights 9.8–13.5 m, pink_plaster
  (terracotta-family) roofs with `rc` jitter in the #b07a5e..#d9a884 range,
  shopfront street levels. No tin anywhere on the lake face (verified:
  lakefront rt = pink_plaster only). NOTE: Overture has only 16 buildings in
  that strip (the east half is genuinely empty land — the real undeveloped
  shore); the fabric targets the 189 buildings of rows 2–3 (sr-* rules).
- **Workshop band (i16 j5–7, x[2400,2800] z[-2000,−800)):** tin_shed 40% /
  industrial_brick 37% / weathered_white yard-houses 23%, f1–2, all tin_rusted
  roofs, h 4–8.5 m. Verified OUT of the lake view: the band lies 500–1400 m
  ESE of the money-shot camera (which faces north); the `lake_south_view`
  shot (heading 165 from over the lake) shows the shore band without workshop
  intrusion in the foreground; VLM found only distant boxy volumes at the far
  right edge (the JALMAHAL HOSPITAL area), not lakefront clutter.
- **Landmark overrides:** Astrological Museum (c14_7, 2 buildings nearest the
  landmark point) → r3 civic red_sandstone + chhatri; Karbala Masjid (c14_6, 4
  buildings) → r4 religious red_sandstone + chhatri; Bangali Baba Temple
  (c16_6, 2 buildings) → same; JALMAHAL HOSPITAL (c16_5) → BUG-0029 fix
  (monument→civic, 5-storey weathered-white block).
- **Shore planting:** 37 trees — palm promenade every ~55 m along a8's north
  boundary (z −1990 line, x 1640→2380), 3 viewpoint clusters (3 palms + 2
  broadleaf each at x 1720/2050/2320), broadleaf back row 30 m landward.
  Rationale: the actual waterline (z −2066..−2215) is in the j4 row = a2's
  territory (verified via areas.json); W8 planting on the boundary keeps the
  ownership law intact while greening the south shore as seen from the lake.
  Excludes water polys, building footprints (1 m buffer), caps 400/chunk.

### Data-consistency work beyond the rules

`hSet` changes building heights, but `tk` (rooftop tanks) carried pipeline-time
z. Measured desync after apply: 1,408 tanks submerged inside raised boxes, 119
floating over lowered roofs. `a8_tanks.py` re-syncs tk[2] := owner.h for all
1,640 tanks (verified post-fix: 0 floating / 0 submerged / 0 orphans). This is
a general rule-engine gap — flagged as BUG-0032 for the orchestrator (any area
agent using hSet/hAdd must re-sync tk, or 07_area_overrides.py should do it
centrally).

## 2. QA evidence

Camera convention (see analysis §5): `alt` is WORLD-Y, so work-order literals
(`alt=25` at ground 28.3 m) put cameras under terrain; all shots use
alt = ground + AGL (BUG-0030, proposed). Day shots use `ao=0&bloom=0`
(BUG-0018 SWGL white-out); night shots use `fog=0.25&bloom=0` for readable
software-GL evidence.

| shot | params | BEFORE → AFTER | verdict |
| --- | --- | --- | --- |
| `jalmahal_south_gold` (THE shot) | `t=17.5 pr=0.5 rd=1200 pos=2000,-2100 alt=36 heading=0` | 481K → 480K (1.1% px changed) | frame is dominated by the lake + north shore (a2's chunks); a8's contribution is the shore band not intruding. Water rendering is W11's track (BUG-0026). |
| `jalmahal_south_dawn` | same, `t=6.5` | 1.0% px changed | same camera at dawn |
| `causeway_drive` | `pos=1900,-2200 alt=32 heading=180` | 4.0% px changed | Karbala fabric now reads in pink/cream from the road; road/water rendering gaps are W11's tracks (BUG-0026/0027) |
| `market_street` | `pos=2195,1016 alt=61 heading=4 t=9.5` | **52.3% px changed** | the money evidence: f5 commercial spines + shopfront_v2 bases + color rotation now visible on the street |
| `workshop_edge` | `pos=2690,-1380 alt=43 heading=0 t=9.5` | 9.8% px changed | VLM: 1–2 storeys throughout, tin/brick sheds, no pink monuments or towers |
| `lake_night` + `lake_night2` | `t=2 pos=2050,-2035 alt=42` | 1.1% px changed; retake `fog=0.25 bloom=0` | lit windows present; streetlight pools missing = BUG-0022 (W12/W14) |
| `market_street_night` | `t=21.5 pos=2195,1016 alt=61 fog=0.25 bloom=0` | new | VLM: emissive windows visible down the street; streetlight pools absent (BUG-0022, W12's track); my `sl` data present (78 lights in c15_12) |
| `lake_south_view` (verification) | `pos=2100,-2350 alt=48 heading=165 rd=2600` | 2.8% px changed | south-shore band reads without workshop intrusion |

Full VLM transcripts: research notes in this report + analysis §5/§6;
all shots under `research/qa/areas/{before,after}/*.png` (committed).

### Gates

- `npx tsc --noEmit` → exit 0 (clean).
- `node --check public/workers/chunkWorker.js` → clean.
- `node scripts/qa/test_worker_uvs.js i j 1` over all 400 chunks:
  **a8's 25 chunks: 25/25 PASS.** Full grid: **391/400 PASS** — the 9 failures
  (c8_11, c9_9/10/11, c11_0/1/2, c12_0/1) are PRE-EXISTING on pristine main
  (verified in a clean main worktree before any of my edits; they are
  fort-wall hero chunks containing `cr=1` records from 06_heroes.py whose
  merlon side-quads are emitted into the WALL mesh, breaking the harness's
  pure-wall-quad assumption). My own temple overrides originally reproduced
  the same signature (run 1: c14_6/c16_6 FAIL) — resolved by removing `cr`
  from my overrides (chhatris carry the temple read instead); a8 is clean.
  The 400/400 requirement is unattainable from W8's ownership without editing
  other areas' chunks or shared QA code (both forbidden by SHARED_RULES §2);
  filed as BUG-0031 for the orchestrator.

## 3. Files touched (complete list)

```
fleet/reports/w8-analysis.md          (new)
fleet/reports/w8-report.md            (new, this file)
scripts/pipeline/areas/a8_rules.json  (new)
scripts/pipeline/areas/a8_shore.py    (new)
scripts/pipeline/areas/a8_tanks.py    (new)
scripts/pipeline/areas/a8_deep_analysis.py (new)
scripts/qa/w8_shot.sh                 (new)
scripts/qa/w8_before_after.sh         (new)
research/qa/areas/a8-report.json      (generated, committed per SHARED_RULES §4)
research/qa/areas/a8_shore_state.json (state sidecar)
research/qa/areas/a8_tanks_state.json (state sidecar)
research/qa/areas/before/*.png        (7 shots)
research/qa/areas/after/*.png         (9 shots incl. night retakes)
public/world/chunks/c12_5..c16_7, c15_8..c16_12 .json.gz (25 files, a8 only)
```

No `src/**`, no `public/workers/**`, no other areas' chunks, no shared MDs.
No hero GLB placed (no Mech3D mesh was warranted for these landmarks; chunk-
data treatment chosen — documented in analysis §7).

## 4. Bug proposals (from this work)

- **BUG-0028 (proposed)** — pipeline: Pink-City palette polygon covers ~4× the
  walled city; 98.4% of a8 was pink at baseline. Repro: `--stats a8` on main.
  Fix: shrink the polygon (SPEC-WORLD-DATA §5) or move to per-chunk rules.
- **BUG-0029 (proposed)** — pipeline: `nm` containing "mahal" maps hospitals
  to monument role (JALMAHAL HOSPITAL was the area's only r=6). Fix: exclude
  hospital/school/college tokens from the monument heuristic.
- **BUG-0030 (proposed)** — QA tooling: work-order lab URLs treat `alt` as
  AGL; the engine treats it as world-Y → under-terrain cameras, blank shots.
  Repro: `?pos=2000,-2100&alt=25` (ground 28.3 m). Fix: document or add `agl=`.
- **BUG-0031 (proposed)** — worker/harness: `cr=1` merlon side-quads are
  appended to the WALL geometry buffer, so any chunk with crenellated records
  fails the shared UV harness's pure-wall-quad check. 9 chunks on pristine
  main fail 400/400 today (fort-wall hero chunks). Fix (W13/W11 territory):
  emit merlons into a separate props/roof buffer, or teach the harness to skip
  merlon quads (identified by their y > building top).
- **BUG-0032 (proposed)** — rule engine: `hSet`/`hAdd` desync frozen `tk` z
  from building tops (measured: 1,408 submerged + 119 floating in a8 alone).
  07_area_overrides.py should re-sync tk z on save (I patched a8 via my own
  `a8_tanks.py`; every other area agent using hSet will hit the same).

## 5. Open risks / follow-ups

1. The money shot's visual quality is capped by open engine tracks (water
   BUG-0026, ground BUG-0027, night streetlight pools BUG-0022, SWGL day
   white-out BUG-0018) — W11/W12/W14 territories. My chunk data is ready for
   them (fabric + trees + tanks + lights verified in-data).
2. c15_5's lakefront band is empty in Overture (real undeveloped shore). If
   the user wants the "lake-facing mid-rise" there, it needs new footprints —
   out of scope for rule-based edits (would require suppress+inject hero
   records; noted for a future W-track, not silently fabricated by W8).
3. Palms on the promenade render via the 3-puff canopy instancing (kind 1 =
   palm per manifest enum) — the proto scale `[0.55, 1.35, 0.55]` reads
   slender; if W12's atlas v2 adds a true frond texture it will improve.
4. The 9 pre-existing UV-harness failures block literal 400/400 until
   BUG-0031 is resolved at the engine/harness level (needs a non-a8 owner).
5. Market-street ground-floor reads are limited by atlas v1 (W12): the `g`
   op data is correct in-chunk (verified), the tile art carries the rest.
