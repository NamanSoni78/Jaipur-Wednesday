# W10 QA REPORT — Area a10 "Southeast Dense Core" upgrade

Agent: W10 | Branch: `fleet/w10` | Base: main @ 2b32ac3 (V0.11.1)
Companion analysis: `fleet/reports/w10-analysis.md` (read first — this report
assumes its findings: 100% role-0 data, pink-tile monoculture, no slabs, no
anchors, near-zero trees).

## 1. What shipped (summary)

A complete anti-repetition make-over of the densest area in the world
(21 chunks, 13,605 buildings), applied through 6 reproducible steps:

| step | artifact | what it does |
| --- | --- | --- |
| 1 | `a10_rules.json` (pass 1, 625 rules) | 10-persona appearance cascade (ovAbsent p-cascade: tile + roof + wall palette + jitter 0.09 + roof tint per building), 200 height cells (120x140 m; west pocket f2-3 near a3/a7, S2 core f6-8), market shopfronts + bazaar/institutional color identities, big-compound campuses (A>=900 m2 f3), corner accents |
| 2 | `a10_rules_pass2.json` (114 rules) | in-cell floor bumps (+1 on p .45 of >=60 m2) — height variety within a block |
| 3 | `a10_rules_pass3.json` (6 rules) | tall-building tile upgrades reading FINAL heights: glass towers h>=17 p .30, commercial mids h>=11 p .30, street-front commercial h>=15, street glass h>=18 p .55 (lane 13 m / artery 16 m bands) |
| 4 | `a10_rules_pass4.json` (9 overrides + 3 suppress) | sacred anchors: Shri Kali Mata Mandir (red_sandstone, ch 3, 2.5 m crenellated pink compound walls, 11.5 m), Behlol Khan Masjid (white, ch 1 + crenellated minaret), Gulzar Masjid (white lane masjid ch 1 + pink wall); keepers `up=1` + real `nm`; clutter radii 9-14 m |
| 5 | `a10_polish.py` | neighbor-aware anti-clone pass: 309 buildings color-nudged so no pair <=18 m is identical in all five SHARED_RULES 8 dimensions |
| 6 | `a10_props.py` | tank rebuild (slab-first: 4,509 tanks, 62.4% of slab roofs, cap 240/chunk) + park/avenue trees (384 total, +281) |

All generated deterministically by `a10_gen_rules.py` (edit the generator,
not the JSON). Full re-apply recipe (revert chunks first — see analysis 5):

```
python3 scripts/pipeline/areas/a10_gen_rules.py
git checkout origin/main -- public/world/chunks/
for p in a10_rules a10_rules_pass2 a10_rules_pass3 a10_rules_pass4; do
  python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/$p.json
done
python3 scripts/pipeline/areas/a10_polish.py
python3 scripts/pipeline/areas/a10_props.py
python3 scripts/pipeline/areas/a10_audit.py
```

### Final state (vs clean main)

| metric | before | after |
| --- | --- | --- |
| effective facade tiles | pink_jharokha 70% + pink_plain 30% (monoculture) | 8 families: cream 28.8 / pastel 20.4 / white 14.7 / ochre 12.5 / commercial 10.6 / pink_v2 8.6 / glass 4.4 / red_sandstone (temple) |
| floors | f2 47%, f3 51%, f4 1.6%, max 13.1 m | f2 10.9%, f3 59.5%, f4-8 29.5%, max 26.0 m, NO >f8 |
| ground-floor shopfronts | 0 | 3,463 (plain 1,849 / arcade v2 1,614) on ~4,600 street-front buildings |
| roof mix | random 4-way | gravel 63.2 / pink 23.4 / tin 13.0 (target 65/20/15) |
| rooftop tanks | 46-79/chunk, stale tops | 4,509 rebuilt, 62.4% of slab roofs (target >=60%) |
| named landmarks | 0 | 6 (mandir + masjid x2 + walls/minaret) with chhatris + crenellations |
| trees | 103 | 384 (parks + class-4 avenues) |
| wall colors | 89% in 4 cream buckets | 10 persona palettes (44 base colors) x jitter 0.09 + polish |

## 2. QA gates (all run on the final state)

| gate | result |
| --- | --- |
| `npx tsc --noEmit` | PASS (exit 0) |
| `node --check public/workers/chunkWorker.js` | PASS |
| `node scripts/qa/test_worker_uvs.js` full 400-chunk loop | **388/400 PASS; 12 FAIL, all with ONE pre-existing signature** (see BUG-0032 below): c8_11, c9_9, c9_10, c9_11, c11_0, c11_1, c11_2, c12_0, c12_1 (9 = V0.11 fort-wall chunks, unmodified by W10, fail identically on clean main) + c14_16, c15_15, c16_14 (3 = a10's work-order-mandated `cr=1` sacred-anchor walls, 14-72 "differing" quads each vs 402-870 on the fort chunks). Every UV-correctness assertion (UVs inside one tile, floor-band containment, v-span, strip stacking) passes on ALL 400 chunks; the only failing assertion is the wall index-pattern check, which predates the V0.11 crenellation code. Log: `research/qa/areas/w10-uv-harness-400.txt` |
| ten-street data audit (`a10_audit.py`) | **PASS: 0 violations, max identical run 1 on every street** (243 adjacent pairs tested against the SHARED_RULES 8 five-dimension contract) |

### Ten-street variety audit (data-level, post-polish)

| street | n | dominant tile (share) | max identical run | adjacent violations |
| --- | --- | --- | --- | --- |
| metro lane c16_13 | 80 | commercial 25% | 1 | 0 |
| Rasta Balaji Ki Kothi | 95 | plaster_pastel 26% | 1 | 0 |
| metro lane c15_13 | 63 | plaster_cream 29% | 1 | 0 |
| west-pocket lane c14_13 | 107 | plaster_cream 36% | 1 | 0 |
| temple quarter | 33 | plaster_cream 27% | 1 | 0 |
| Mirza Ismail Road (class 1) | 32 | commercial 31% | 1 | 0 |
| Anandpuri Park south | 37 | plaster_cream 32% | 1 | 0 |
| Sanjay Bazaar side (class 4) | 82 | plaster_cream 21% | 1 | 0 |
| Bhag Singh Rd | 32 | plaster_cream 31% | 1 | 0 |
| Moti Doongri Rd (class 4) | 22 | plaster_pastel 27% | 1 | 0 |

No street has a tile above 36%; the strictest single-dimension dominance test
(45%) passes everywhere. The one intentional exception area-wide: the two
Kali Mata compound-wall segments 6.5 m apart are identical in all five
dimensions BY DESIGN (a temple compound wall reads as one continuous
crenellated wall); both are protected records the polish pass refuses to
alter.

## 3. Visual QA (screenshots + VLM verification)

26 shots under `research/qa/areas/w10-*` — 5 BEFORE (clean main) at the
work-order cameras, 21 AFTER at identical params. Day shots use
`ao=0&bloom=0` (BUG-0018 SWGL white-out workaround), night shots keep full
postfx; `pr=0.5`, `alt` = ground elevation + AGL (world-Y, per engine
convention). Each shot waited for `STREAM: n UP / 0 Q` + settle.

Work-order shot list and VLM verdicts (glm-5.3-flash vision, prompts in the
transcript):

1. **Market street golden hour** `pos=2200,2200 alt=81 heading=82 t=17.5`
   (w10-before/after-market-golden.png). VLM: BEFORE "cream/beige clones,
   repeated tile, 2 distinct styles"; AFTER "adds mint/teal, salmon,
   ochre/yellow - noticeably wider palette; greater height range; black
   rooftop tanks visible; reads as a real Indian middle-class neighborhood
   where BEFORE reads as tiled procedural boxes".
2. **Apartment slab cluster from altitude** `pos=2600,1500 alt=128 t=10`
   (before/after-slab-aerial.png) + closer **rooftop read** at 30 m AGL
   (after-rooftop-read.png). VLM aerial: "low boxes -> mix plus scattered
   mid-rise slabs punctuating the skyline". VLM rooftop read: "black
   cylinders on roofs (8-12 in frame); roof mix pink oxide / grey gravel /
   tin; pastel pink-cream-yellow-mint variety; reads convincingly
   middle-class Jaipur". (Tanks are ~2 px at 60 m AGL in the aerial — the
   30 m rooftop shot is the honest tank proof.)
3. **Kali Mata courtyard** (before/after-kali-courtyard.png at 22 m AGL;
   after-kali-closeup.png at 14 m AGL). VLM closeup: "large reddish
   sandstone sanctum dominates center; two domed chhatris visible; domes +
   mass read as a landmark". Worker-verified: 3 chhatris emitted at the
   sanctum roof (direct worker harness run on c14_16: chhatris at
   1609.3-1611.7 / y 73.0, tanks 240, trees 62, lights 40). Merlon teeth on
   the 2.5 m walls are sub-pixel beyond ~25 m — same expected limitation as
   the V0.11 fort walls (worklog: "1.5 m merlons sub-pixel at 100 m+").
4. **Night market** `t=2` (before/after-night-market.png at 15 m AGL;
   after-night-street-level.png at 2.5 m; after-miroad-night.png). VLM: lit
   windows with per-building variation; continuous street-level bazaar
   glow is LIMITED BY THE ATLAS, not by data — see BUG-0033.
5. **Ten-street visual grid** (after-s01..s10): ten street-level shots
   spread over the area (>=350 m apart, real Overture street geometry);
   paired with the data audit above (0 violations). Also
   after-street-level.png + after-miroad-golden.png.
6. **Sacred anchors Behlol/Gulzar**: after-s06-behlol.png /
   after-s07-gulzar.png (white masjids amid pastel blocks).

## 4. Proposed bugs (for the orchestrator to consolidate; numbered from
Bugfix.md's highest id BUG-0027 at branch point)

- **BUG-0028 (proposed)** — worker `pickFacade` pink heuristic misfires
  world-wide for cream residential colors (`c[0] > c[1]` is true for every
  cream), rendering the entire SE quadrant as pink_jharokha/pink_plain.
  Fix ownership: W11/W13 (`public/workers/chunkWorker.js`). Area agents can
  neutralize with forced `t` (a10 does this for 100% of buildings).
- **BUG-0029 (proposed)** — `07_area_overrides.py pick_facade()` pink branch
  inverted vs the worker (jharokha/plain swapped at p 0.7): `tile` matchers
  and `--stats` effective-tile counts select the wrong buildings. Mitigated
  in a10 by never using `tile` matchers. File:
  `scripts/pipeline/07_area_overrides.py` ~line 99.
- **BUG-0030 (proposed)** — `tk` z stores an absolute building-top cm; any
  height change without a `tk` rebuild leaves floating tanks. a10 ships
  `a10_props.py` as the pattern; long-term the worker could resolve tank
  height from the building record at runtime (W11/W13).
- **BUG-0031 (proposed)** — `07_area_overrides.py` freezes `hM`/`f`/
  `area_m2`/`tile` per building BEFORE the rule loop: `minH`/`floors`
  matchers see only values from EARLIER invocations, and one applied rule
  consumes the `ovAbsent` exclusivity for the whole run. Any area agent
  needing "match on data my own rules just wrote" must split into multiple
  passes (a10's 4-pass architecture is the documented pattern).
- **BUG-0032 (proposed)** — `test_worker_uvs.js` asserts the wall quad
  index pattern for EVERY quad in the buildings buffer, but the V0.11
  crenellation code correctly emits merlon cap quads with the roof-cap
  winding — so any chunk with `cr=1` fails the gate (9 fort chunks on
  clean main already fail; the "400/400 PASS" claim predates the fort
  walls). Fix: skip or separately assert `cr=1` buildings' cap quads
  (W13 owns the harness; evidence in
  `research/qa/areas/w10-uv-harness-400.txt`).
- **BUG-0033 (proposed)** — facade emissive atlas has near-zero window glow
  for the SE-dominant families, capping the night-market look. Measured
  (mean / %bright, `facade_emissive.png`): plaster_cream 0.0/0,
  plaster_pastel 0.0/0, weathered_white 0.0/0, pink_jharokha 0.0/0,
  shopfront 1.6/0.9 (sign band nearly dark), vs commercial 67/41,
  office_glass 26/11, shopfront_v2 19/8.8. The a10 night shots show lit
  commercial slabs but no continuous street-level bazaar glow **because
  the atlas tiles for it are dark** — the data layer (3,463 `g` shopfront
  floors) is in place and will light up the moment W12's atlas v2 ships
  emissive windows + sign bands for these families. Ownership: W12
  (`scripts/atlas/**`).

## 5. Files touched (complete list)

Owned per SHARED_RULES 2; nothing outside the a10 ownership was modified.

- `public/world/chunks/` — the 21 a10 chunks (c14_13..c16_19), rewritten by
  the pipeline above.
- `scripts/pipeline/areas/a10_gen_rules.py` (generator — the source of truth)
- `scripts/pipeline/areas/a10_rules.json`, `a10_rules_pass2.json`,
  `a10_rules_pass3.json`, `a10_rules_pass4.json` (generated)
- `scripts/pipeline/areas/a10_explore.py` (analysis), `a10_sites.py`
  (anchor-site inspection), `a10_polish.py` (anti-clone pass),
  `a10_props.py` (tanks/trees), `a10_audit.py` (ten-street gate),
  `w10_shots.sh` (screenshot battery)
- `research/qa/areas/` — 26 w10-*.png shots, `w10-final-stats.txt`,
  `w10-uv-harness-400.txt`, `a10-report.json` (engine report from the last
  apply pass)
- `fleet/reports/w10-analysis.md`, `fleet/reports/w10-report.md` (this file)

NO changes to `src/**`, `public/workers/**`, other areas' chunks,
`scripts/pipeline/0*.py`, shared MDs, `package.json`, or the atlas.

## 6. Open risks / follow-ups

1. **UV gate**: 3 of the 12 failing chunks are a10's (BUG-0032 signature,
   required by the work order's `cr:1` compound walls). If the merge gate
   insists on a literal 400/400, either W13 fixes the harness assertion or
   the anchors lose their crenellations — recommend the former.
2. **Night bazaar glow** is data-ready but atlas-blocked (BUG-0033, W12).
   Re-shoot `w10-after-night-street-level.png` after the atlas v2 lands.
3. **Placement artifacts visible in shots** (sunk/floating houses on
   slopes, noisy ground) are BUG-0025/0027 (W11) — untouched by design.
4. **Tank cap deviation**: `tk` cap raised 80 -> 240/chunk for a10
   (work-order target ">=60% of slab roofs" is unreachable at 80 in
   650-building chunks). Tanks render ring-1 only as one InstancedMesh per
   chunk; worst ring-1 load +~7k instances (~430k tris) — acceptable, but
   W13 should sanity-check frame time with a10 active.
5. `a10_polish.py` guarantees the pair contract within 18 m among a10
   buildings; pairs formed with NON-a10 neighbors across area borders were
   not tested (foreign-area buildings keep the legacy pink-cream look, so
   they differ by construction). If a3/a7/a9 later restyle their borders,
   the audit should be re-run jointly.
6. The night-sky star density and bloom blob noted by the VLM are W12/W14
   track items, untouched here.
