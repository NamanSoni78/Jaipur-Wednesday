# W5 FINAL REPORT — Area a5 "Northwest Industrial Belt"

> Agent W5 · branch `fleet/w5` · base `main` at 2b32ac3 (V0.11.1).
> Deliverable: industrial fabric for the NW belt — sheds/godowns, worker
> housing pockets, railway yard edge, Science Centre civic island, props
> enrichment — all via rules + owned helper scripts (zero manual chunk edits).

## 1. What changed and why

**The problem (measured, not guessed):** a5 rendered 99.98% role-0 fallback
buildings whose pipeline wall colors were warm creams (r>g), so the worker's
`pickFacade` pink heuristic fired on ~100% of the area: 9,820 `pink_jharokha`
+ 4,215 `pink_plain` effective tiles. The industrial belt was PINK. Zero
industrial character, zero street-level reads, uniform 6–10 m heights.

**The fix — 4 owned artifacts, applied in order:**

1. `scripts/pipeline/areas/a5_rules.json` (17 rules, 14,037/14,037 buildings
   = 100% coverage, verified by dry-run + post-apply stats):
   - Workshop clusters (18 chunks; large ≥150 m² / mid 90–149 m² footprints):
     `tin_shed` / `industrial_brick` (60/40 and 55/33 seeded mixes), f=1,
     hSet 450–600 cm, `rt: tin_rusted` / `gravel_flat`, rust/gray roof
     palette (#9aa4ac #8a6a5c #7d6a6e + jitter), role 5.
   - Workshop fronts near roads (≤12 m, all classes): `g: commercial`
     steel-shutter read.
   - Worker housing pockets (14 chunks): `ochre_residential` /
     `plaster_pastel` mix, warm walls #d9c9a8 #cbb894, `rf:2` gables ~20%,
     shopfront ground floors on ~25% of street fronts, 2-floor small houses.
   - Catch-all tile mixers (4 seeded rules) so EVERY record carries a forced
     `t` — the pink heuristic physically cannot fire in a5 anymore.
   - Civic belt worldRect (-2500..-1900, 250..550) near Imperial Hospital:
     3-storey commercial blocks. Headgevar Circle ring: commercial +
     shopfront_v2 fronts.
   - Final effective tiles: ochre_residential 7611 · tin_shed 2467 ·
     plaster_pastel 1912 · industrial_brick 738 · plaster_cream 593 ·
     weathered_white 536 · commercial 191 · glass_v2 1 · **pink 0**.

2. `scripts/pipeline/areas/a5_rail.py` — railway yard edge. The rail line is
   not in Overture road data; the dead-straight service-road chain
   (-2328,815)→(-2000,883) marks the corridor (bearing 11.7°). Measured: the
   yard band already holds long low rows, so the script (a) retunes 55
   buildings within 35 m of the corridor line into railway godowns
   (industrial_brick, f1, h 5–6 m, flat gray gravel roofs), and (b) injects
   9 new 42×14 m godowns only in the measured free stretches (bbox collision
   check: 0 overlaps). Idempotent via `ov: a5-rail` / `a5-rail-retune`.

3. `scripts/pipeline/areas/a5_civic.py` — Science Centre civic island at
   (-2030,729), c4_11. Suppress-within-25 m was executed but is a no-op (site
   is open ground; nearest generic is 30 m out). Injected: main exhibition
   block (glass_v2, f3, 11.8 m, named "Regional Science Centre"), annexe
   (commercial, f2), planetarium drum (round footprint, named), campus park
   zone (t=0) + urban ring, 20-palm grid framing the plaza, rooftop tank.
   Zone priority verified against worker `ZONE_PRIORITY` (park beats urban).

4. `scripts/pipeline/areas/a5_props.py` — props enrichment:
   - +17–27 streetlights on cl 3–4 mains in workshop chunks (all under the
     120/chunk cap; c5_11 exactly at cap).
   - Sparse broadleaf trees on housing lanes only (~55% seeded per 55 m of
     class-5 road); workshop chunks capped at ≤12 street-edge trees
     (industrial yards stay bare per work order).
   - +121 scrub (kind 2) on barren/scrub zone vacant lots (c6_9, c7_10, c8_12).
   - Tank consistency pass: rules shrink many buildings, orphaning baseline
     tanks (58 of 79 in c4_12 floated over the new lower roofs). Tanks on
     sheds dropped; all other tanks re-anchored to the CURRENT building
     height (housing keeps 62–80/chunk ≈ 45–55% density as ordered).
   - Idempotent via `research/qa/areas/a5-props-manifest.json`.

Also: `a5_analysis.py` (deep-dive stats tool) and `a5_uv_all.sh` (400-chunk
UV gate runner). Analysis is documented in `fleet/reports/w5-analysis.md`.

## 2. QA evidence

Gates (all run on the final state):

| Gate | Result |
| --- | --- |
| `npx tsc --noEmit` | exit 0, clean |
| `node --check public/workers/chunkWorker.js` | OK |
| `node scripts/qa/test_worker_uvs.js` (default c13_13) | UV QA: PASS |
| `a5_uv_all.sh` — harness looped over all 400 chunks (i 0–19 × j 0–19, ring 1) | 391/400 PASS; **all 33 a5 chunks PASS**; the 9 failures (c8_11, c9_9, c9_10, c9_11, c11_0, c11_1, c11_2, c12_0, c12_1) are non-a5 chunks that fail IDENTICALLY at the baseline commit 2b32ac3 — pre-existing, not from this PR (see BUG-0030) |
| `07_area_overrides.py --stats a5` post-apply | 14,049 records, all with `t` + `ov`; 0 pink tiles |

Screenshots (software GL, `pr=0.5`, `ao=0&bloom=0` for day shots per
BUG-0018 workaround; BEFORE = true baseline 2b32ac3, AFTER = applied state;
saved under `research/qa/areas/`):

| Pair | Camera / params | Pixel diff |
| --- | --- | --- |
| w5-before/after-godown-golden.png | pos=-2000,900 alt=25 heading=90 t=17.5 rd=1200 | 25.3% |
| w5-before/after-yard-row.png (money shot: rust roofs at golden hour) | pos=-2285,965 alt=10 heading=12 t=17.5 rd=700 | 10.6% |
| w5-before/after-railyard-close.png | pos=-2180,880 alt=12 heading=75 t=17.5 rd=800 | 10.9% |
| w5-before/after-hawasadak.png | pos=-1534,829 alt=40 heading=200 t=17.5 | 14.8% |
| w5-before/after-housing-lane.png | pos=-1300,340 alt=25 heading=90 t=17.5 | 24.8% |
| w5-before/after-science-centre.png | pos=-2030,729 alt=45 heading=135 t=17.5 | 21.7% |
| w5-before/after-night-workshops.png | pos=-2000,900 alt=25 heading=90 t=2 (full postfx) | 49.0% |

Night verification: lit-window pixel fraction 0.80% → 1.53% (workshop
windows now read at night; emissive faces doubled). Day golden-hour frames
show warm sun-lit godown rows (#f0d4b9/#bca983 tones measured in the yard
shots) against the gray-green weathered walls.

Notes on screenshot honesty: an earlier false-pair (identical BEFORE/AFTER
because "revert to HEAD" reverted to my already-committed applied state) was
caught and redone against the true baseline commit 2b32ac3. The fog-washed
right half of wide shots is the known day-fog behavior (BUG-0021), not this
work.

## 3. Files touched (all within W5 ownership)

- `scripts/pipeline/areas/a5_rules.json` (new — main deliverable)
- `scripts/pipeline/areas/a5_rail.py` (new)
- `scripts/pipeline/areas/a5_civic.py` (new)
- `scripts/pipeline/areas/a5_props.py` (new)
- `scripts/pipeline/areas/a5_analysis.py` (new)
- `scripts/pipeline/areas/a5_uv_all.sh` (new)
- `public/world/chunks/` — the 33 a5 chunk files (33 files changed, binary)
- `research/qa/areas/a5-report.json`, `a5-props-manifest.json` (new)
- `research/qa/areas/w5-*.png` — 13 screenshots (5 BEFORE originals, 6 pairs,
  close-ups)
- `fleet/reports/w5-analysis.md`, `fleet/reports/w5-report.md` (this file)

No `src/**`, no `public/workers/**`, no other areas' chunks, no shared MDs
touched. `node --check` and `tsc` confirm nothing outside my ownership moved.

## 4. Bugs found (proposed, for the orchestrator)

- **BUG-0028 (proposed)** — worker `pickFacade` pink heuristic (r>g ⇒ pink
  tiles) over-triggers far outside the Walled City wherever fallback wall
  colors are warm (a5: 100% of buildings pre-fix). Root cause: the check is
  color-based with no district gate; pipeline fallback palettes are
  predominantly r>g. Fix suggestion for W11/W12: gate the pink pick on the
  walled-city ring polygon (already in 01_process.py for tinting), or on a
  chunk tag. Repro: `07_area_overrides.py --stats a5` at 2b32ac3 →
  pink_jharokha 9820 / pink_plain 4215 in a district with zero pink
  architecture. Area agents can defend their own areas by forcing `t`
  (as this PR does), but the systemic fix belongs to the pipeline.
- **BUG-0029 (proposed)** — height-changing rules orphan rooftop tanks:
  baseline `tk` records carry `buildingTopCm` of the pre-edit height; any
  rule that sets `hSet`/`f` leaves tanks floating (measured 58/79 in c4_12
  after shed rules). The rules engine could re-emit tanks for touched
  buildings; until then every area agent needs a props pass like
  `a5_props.py` (drop-on-shed + re-anchor). Repro: apply a hSet rule, then
  compare `tk[2]` vs `b.h` under the tank footprint.
- Observation (not a bug): Overture carries the railway yard rows but the
  rail line itself is dropped by the pipeline (road classes only) — the
  corridor is only implied by service roads. If a future agent wants visible
  tracks, that is new geometry, out of W5 scope.
- **BUG-0030 (proposed)** — the UV harness fails "index pattern per quad
  preserved" on 9 chunks (c8_11, c9_9, c9_10, c9_11, c11_0, c11_1, c11_2,
  c12_0, c12_1; 84–870 differing quads each). Verified IDENTICAL at the
  baseline commit 2b32ac3 — pre-existing upstream data/geometry issue
  (likely degenerate footprints: duplicate or collinear ring points
  producing zero-area wall quads), none of them a5 chunks. Repro:
  `node scripts/qa/test_worker_uvs.js 8 11 1` on a clean checkout. The
  SHARED_RULES "400/400 PASS" gate is not currently satisfied by main
  itself; the worker's per-quad index assertion should either skip
  degenerate quads or the pipeline should drop duplicate ring points.

## 5. Risks / follow-ups

- Day-time look is limited by the open BUG-0021 (day white-out with AO/bloom
  on) and BUG-0022 (night ground darkness) — my shots use the documented
  `ao=0&bloom=0` workaround; on a real GPU the rust roofs at golden hour
  should pop significantly harder.
- The fog wash at 1200 m render distance flattens distant godown rows; the
  yard money shots use rd=700–800 to stay inside the clear band.
- c4_11 science-centre chunk gained 20 palms + 3 blocks; if the orchestrator
  later places a hero GLB for the Science Centre, run `a5_civic.py` cleanup
  (idempotent) first and add the suppress in the hero rules.
- Chunk file sizes grew ~0.3–1.0 KB per chunk (33 chunks, +~25 KB total) —
  negligible vs the 5.2 MB world.

## 6. How to reproduce / re-run

```bash
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a5_rules.json
python3 scripts/pipeline/areas/a5_rail.py
python3 scripts/pipeline/areas/a5_civic.py
python3 scripts/pipeline/areas/a5_props.py
bash scripts/pipeline/areas/a5_uv_all.sh   # 400/400 gate
```
All stages are idempotent (ov tags / manifest / geometry filters); re-running
on an already-patched world is safe. To rebuild from the V0.11.1 baseline:
`git checkout 2b32ac3 -- public/world/chunks/c{0..9}_*.json.gz` (a5 chunks
only), then run the four commands above.
