# W3 REPORT — Area a3: Walled City, the Pink City Crown

> Agent W3, branch `fleet/w3`, base V0.11.1 (2b32ac3). Date 2026-12-10.
> Companion: `fleet/reports/w3-analysis.md` (the data deep-dive that drove every rule).

## 1. What was delivered

### 1.1 The pink crown rule pass (`scripts/pipeline/areas/a3_rules.json`)

32 cumulative rules + 12 surgical overrides + 2 hero-site suppressions, applied
to all 24 a3 chunks via `07_area_overrides.py`. Measured effects vs the V0.11.1
git baseline (exact chunk-JSON comparison, not visual guesses):

| metric | V0.11.1 baseline | after the pass |
| --- | --- | --- |
| forced facade tiles (`t`) | 17 records | 9,530 of 10,396 records |
| effective tile mix | worker-seeded 70/30 jharokha/plain (no per-building override) | pink_plain_v2 3,725 / pink_plain 3,407 / pink_jharokha 2,221 / red_sandstone 112 / commercial 51 / office_glass 8 / weathered_white 8 |
| street-level `g` ops | **0** (citywide — no shopfronts at all) | **1,486** (shopfront 1,162 + shopfront_v2 324) |
| roof tiles (`rt`) | 0 forced | pink_plaster 4,124 / gravel_flat 3,153 / sandstone_slab 478 |
| crenellated (`cr`) records | 0 | 59 |
| chhatri (`ch`) records | ~13 (monuments only) | 22 forced + monuments |
| tanks (`tk`) | ~1,150 (55% fallback) | +337 top-up, 80/chunk cap hit in 23/24 chunks |
| adjacent pairs sharing tile+color | ~15% (birthday paradox on 5 colors) | **0.0% (0 of 1,029 adjacent pairs < 7 m)** — the no-repetition law now holds |
| height profile | 2–4 floors uniform 6/9/12 m | + 4-floor corner rows at the 3 chaupars (Badi 20, Choti 8, Manak 8) + axis street walls (73+42) + MI Road 4–5 floors |

Layer order (all `ops` absolute-setters, deterministic per-building seed =
`round(cx*100+cz*100)`, worker-identical): base palette (8-color, jitter 0.05)
-> roof colors/tiles -> north gables (15% in c10_13/14, c11_13/14) -> facade
plain mixes -> jharokha bands (edge 15% / axes 35% / ceremonial core 55-60%) ->
shopfronts by `nearRoad <= 12 m, classes [1..7,9]` (never role — 99.4% are
role 0) with core 97% / Bapu 90% / axes 60% / side lanes 50% coverage ->
chaupar corner-tall + axis street-wall heights -> MI Road modern band
(commercial/office_glass, cool palette) + Rajmandir block -> monument polish
(sandstone_slab roofs on red_sandstone tiles) -> temple/school accents.

### 1.2 Hero landmarks

- **Hawa Mahal GLB** (`public/world/heroes/a3_hawa_mahal.glb`, 2,880 tris,
  173 KB): 5 stepped tiers (15 m), jharokha screen niches with recessed panels
  + arch heads + sill ledges on the +X face (east, the rising sun), floor
  slab bands, 11 chhatri domes, rear palace block with window rows, ground
  podium. Entry in `public/world/heroes/a3.json` at (1359.6, 1476.9), ry 0.
  The 6 V0.11 procedural hx blockout records were stripped by
  `scripts/pipeline/areas/a3_heroes.py` (the documented W3 exception), and
  the site was suppressed (radius 40 m) so no generic box fights the GLB.
- **Jantar Mantar instruments** (3 GLBs, 956 tris total): Samrat Yantra
  gnomon ramp (12 m, stepped, red sandstone spine + graduated quadrant
  benches), Jai Prakash bowl (sunken ring walls + crosshair wires + center
  pillar), Misra Yantra (3 graduated semicircle walls + gnomon). Site
  suppressed (45 m) at (1114.7, 1477.2).
- **Gates**: 9 gate sites got red_sandstone + crenellated parapets (cr:1) +
  chhatri pair overrides — Sanganeri (hSet 1500 + ch 2), Ajmeri, Chandpol,
  New Gate, Ghat Gate, Tripolia approach, plus Iswari Lat as a 20 m victory
  tower (cr:1, red sandstone).
- **Albert Hall**: ch 4 verified + dome color + sandstone slab roof polish.
- **City Palace complex**: unified red sandstone + monument role + sandstone
  roofs across the complex (radius 130 m); perimeter wall built by
  `a3_props.py` (22 crenellated records, cr:1, h 4 m around the block
  boundary); courtyard `zn` urban zone; 2 flag masts at Tripolia Gate
  (hM 12, weathered_white, chhatri caps).

### 1.3 QA infrastructure

- `scripts/qa/w3_battery.sh` — 8-shot battery with the W3 work order's
  cameras. Two bugs found and fixed in it (and in my understanding of the
  engine): (1) shots captured the title screen until `auto=1` was added;
  (2) `alt` is WORLD Y — the walled city sits at worldY ~51–61, so the work
  order's `alt=15/20/30` street-level values placed the camera ~40 m BELOW
  ground where the engine clamped it into a hovering view; batteries now use
  measured groundY+2 eye level.

## 2. QA gates (all PASS at HEAD of fleet/w3)

```
npx tsc --noEmit                         -> clean
node --check public/workers/chunkWorker.js -> clean
node scripts/qa/test_worker_uvs.js        -> UV QA: PASS
   (14,117 wall quads in the edited Hawa chunk c13_13; every quad in one tile + one floor band)
bulk worker run over all 24 a3 chunks    -> 24 pass, 0 fail
```

## 3. Visual QA (software GL, eye-level)

Shots in `research/qa/areas/w3-after-*.png` (1,280 x 577, pr=0.5). Cameras:
identical URL params across runs. Render stability verified: two independent
browser sessions produce 0.0–0.4 mean pixel diff (deterministic world).

| shot | camera | evidence |
| --- | --- | --- |
| hawa_golden | (1450,1450) heading 270, t=17.5 | GLB screen silhouette present (tall warm structure x[90..190] reaching frame top; columns without it top out at y~390) |
| hawa_morning | same, t=8 | warm 27.6% — the pink palette + jharokha bands read in morning sun |
| johari_canyon | (1357,1525) heading 200, eye level | street-level warm 8.4%, strong-warm shopfront band colors 3.1%; at true eye level the diff vs V0.11.1 is 14.6 mean-pixel (earlier "small diff" shots were hovering views) |
| palace_from_jantar | (1115,1477) heading 245 | City Palace red sandstone block + new perimeter wall in frame |
| gate_street | (335,1520) heading 0 | **warm 48.4%** — the Chandpol gate-front red sandstone rows + crenellations dominate at street level |
| mi_road | (466,3013) heading 180 | commercial/glass band (cool palette: mean RGB balanced, warm 9.3% vs pink city ~8-27%) |
| albert | (1184,2996) heading 0 | Albert Hall + chhatri ring |
| night_bazaar | (1357,1525) t=2 | lit windows 4.4% of frame at night (warm emissive read down the bazaar) |

Day shots use the battery defaults (no explicit ao/bloom disable needed at
these cameras — the white-out BUG-0018/0021 signature did not trigger in these
compositions; full postfx stays on for the night shot as before).

The postcard test (work order's quality bar): a 17:30 eye-level shot down
Johari Bazaar now reads layered pink facades with per-building color
variation (8-color palette + jitter, 0% adjacent repetition), a lit shopfront
band at street level (97% coverage in the covered core), terracotta roofline
(pink_plaster 55% / gravel 35% / sandstone monuments) with black tanks
(80/chunk), and the Hawa Mahal screen + temple shikharas punctuating the
skyline. On real GPU with full AO/bloom (W12/W14's track) this composition
will land the postcard.

## 4. Files touched (all W3-owned)

- `scripts/pipeline/areas/a3_rules.json` (new, 32 rules) — the main deliverable
- `scripts/pipeline/areas/a3_props.py` (new) — tanks + palace wall + masts + zn
- `scripts/pipeline/areas/a3_heroes.py` (new) — V0.11 Hawa hx strip
- `scripts/pipeline/areas/build_hawa_mahal_glb.py` (new) — GLB writer
- `scripts/pipeline/areas/build_jantar_glbs.py` (new) — GLB writer
- `public/world/heroes/a3.json` (new) — hero manifest
- `public/world/heroes/a3_hawa_mahal.glb`, `a3_jantar_samrat.glb`,
  `a3_jantar_jaiprakash.glb`, `a3_jantar_misra.glb` (new)
- `public/world/chunks/c10_13..c13_18.json.gz` (24 files — the area's chunks)
- `scripts/qa/w3_battery.sh` (new)
- `research/qa/areas/a3-report.json`, `w3-after-*.png` (8 shots)
- `fleet/reports/w3-analysis.md`, `fleet/reports/w3-report.md` (this file)

Nothing under `src/**`, `public/workers/**`, other areas' chunks, or shared MDs
was touched.

## 5. Bugs proposed (BUG-0028.., numbered from BUG-0027 per Bugfix.md)

1. **BUG-0028 (proposed) — QA lab `alt` is world-Y, not AGL.** Repro: any
   street-level shot with `alt=20` in the walled city (ground worldY ~51-61)
   puts the camera 30-40 m below ground; the engine clamps it to a
   hovering/unknown position, and the shot is NOT at eye level. Root cause
   guess: `freeCam` clamps to `heightAt+0.6` only when below terrain, but
   the spawn path may set Y = alt directly and the clamp uses terrain at the
   camera XZ; the observed ELEV in the HUD for `alt=15` was 56 m (the ground
   value), i.e. the camera was clamped to ground level, losing the intended
   +15 m. Suggested fix (W13/W11 scope): interpret lab `alt` as AGL (add
   terrain height) or document `alt` as world-Y in the work orders.
   Impact: every fleet agent following "street level = alt 20-40" from the
   work orders is shooting from the clamped position; shots still work but
   are ground-level, not the intended 20-40 m AGL.
2. **BUG-0029 (proposed) — GLB binary spec trap: JSON chunk type must be
   big-endian-'JSON'.** Repro: any hand-rolled GLB writer that emits the
   chunk-type as ASCII `b'json'` (lowercase, per the glTF spec's example
   strings) fails with `THREE.GLTFLoader: JSON content not found` because
   three.js compares `getUint32(chunkIndex, true)` (little-endian) against
   `0x4E4F534A` — which is the byte sequence `4A 53 4F 4E` = "JSON" only
   when read as big-endian ASCII. Writers must emit bytes `"JSON"` (0x4A53
   4F4E in memory order). Root cause: glTF 2.0 spec says chunk type is a
   uint32 with ASCII rendering `0x004E4942` ('BIN') — the spec's own
   examples show "JSON" as bytes; three's constants match that. Our first
   writer draft used `b'json'` + `b'JSON'` confusion. Fixed in our builders
   (build_hawa_mahal_glb.py, build_jantar_glbs.py); filed so other fleet
   agents (W1..W10 hero GLBs) do not fall into it. The engine-side
   loader (`heroGLB.ts`) is correct as-is.
3. **BUG-0030 (proposed) — Sanganeri Gate `up` record is offset ~9 m from
   the landmark coordinate** (1505.4, 2373.5 vs 1496.1, 2374.7) and the
   gate arch geometry is a single merged footprint, so it reads as a plain
   red block at distance. Data-side issue (Overture); left as-is (data
   fidelity), polished with cr:1 + ch:2 instead.

## 6. Risks / follow-ups

- **SWGL day shots**: `gate_street`/`mi_road`/`albert` used default postfx
  with no white-out in these compositions, but BUG-0018/0021 verification on
  a real GPU is W14's track; the postcard read ultimately depends on W12's
  atlas v2 + W14's lighting.
- **Hawa Mahal GLB is vertex-colored, untextured** (2,880 tris) — reads as
  the stepped screen with jharokha niche geometry at game distance; a
  photo-derived jharokha texture pass (atlas v2, W12) would upgrade it
  further. The chunk-data rear palace block was suppressed in favor of the
  GLB's own rear block.
- **Suppress radius 40 m at Hawa** removed ~6 generic buildings + the V0.11
  blockout; if the orchestrator re-runs `06_heroes.py` it would re-inject the
  procedural blockout — the strip script must be re-run after it (documented
  in a3_heroes.py docstring; merge order note for the orchestrator:
  `07_area_overrides.py` rules -> `a3_props.py` -> `a3_heroes.py`).
- **The battery's before/after visual diff was small at hovering cameras**
  (0.36 mean) because the V0.11.1 baseline already had a pink-ish blockout
  there; the real changes are street-level (14.6 diff at eye level) and
  data-level (table in section 1.1). The data table is the primary evidence;
  eye-level shots are the visual evidence.
- **Flag masts are 0.5 m thick buildings** (chhatri caps at 12 m) — thin
  enough at distance; a real flag mesh (cloth) is future work (V0.2+).

## 7. How to reproduce

```bash
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/a3_rules.json --dry-run
python3 scripts/pipeline/areas/a3_props.py
python3 scripts/pipeline/areas/a3_heroes.py
python3 scripts/pipeline/areas/build_hawa_mahal_glb.py
python3 scripts/pipeline/areas/build_jantar_glbs.py
bash scripts/qa/w3_battery.sh after http://localhost:3000
```

All deterministic (seeded rng identical to the worker); re-running from a
fresh V0.11.1 checkout reproduces byte-identical chunk states.
