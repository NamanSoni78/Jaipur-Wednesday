# FLEET SHARED RULES — Jaipur Wednesday (V0.11.1)

> READ THIS ENTIRE FILE after cloning, BEFORE touching anything.
> It contains the contracts, ownership boundaries, tools, QA gates and PR
> protocol that keep 14 parallel agents from destroying each other's work.

---

## 1. The project in 60 seconds

**Jaipur Wednesday** is a GTA-6-class open world — a 1:1 scale, real-data
Jaipur (Rajasthan) rendered in a browser tab. Stack: **Next.js 16 + React 19 +
TypeScript + Three.js 0.187**, world streamed as **400 gzipped-JSON chunks
(20×20 grid of 400 m)** by a plain-JS web worker, textures from a **PBR atlas
(CC0 + procedural)**, terrain from a **1024² uint16 heightmap** (Copernicus
GLO-30 DEM), buildings from **Overture Maps (106,253 footprints)**. Center of
the 8×8 km tilted square: Nahargarh Fort. Current version **V0.11.1**.

Read order in the repo: `README.md` → `PLANV1.md` → `worklog.md` (top entry) →
`FILESTRUCTURE.md` → `Bugfix.md` → `docs/SPEC-WORLD-DATA.md` +
`docs/SPEC-ENGINE.md` (contracts) → this file.

**The bar:** the user wants 1:1 GTA-6-class graphics. The current build has
real data + correct streaming, but on a real GPU it still reads as "boxes with
plain textures, bad lighting, bad night, 20 FPS". Your work exists to close
that gap. NEVER ship anything you have not seen with your own screenshot QA.

## 2. Fleet structure and ownership (THE LAW)

| Agent | Branch | Owns (files you may create/modify) |
| --- | --- | --- |
| W1..W10 (area `aN`, N=agent number) | `fleet/wN` | `public/world/chunks/c*.json.gz` **for chunks listed in your area only** · `scripts/pipeline/areas/aN_rules.json` · `scripts/pipeline/areas/aN_*.py` (your own helper scripts) · `public/world/heroes/aN.json` + `public/world/heroes/aN_*.glb` · `fleet/reports/wN-*.md` · `research/qa/areas/` |
| W11 ground/placement/water | `fleet/w11` | `public/workers/chunkWorker.js` (ground/building-base/water sections ONLY) · `src/engine/water.ts` · `src/engine/heightfield.ts` · `scripts/pipeline/01_process.py`/`02_chunks.py` (placement data fixes) · `fleet/reports/w11-*.md` |
| W12 sky/atmosphere/materials | `fleet/w12` | `src/engine/sky.ts` · `src/engine/materials.ts` · `scripts/atlas/**` · `public/world/atlas/**` · `fleet/reports/w12-*.md` |
| W13 performance | `fleet/w13` | `src/engine/chunkStreamer.ts` · `src/engine/engine.ts` (loop/scheduling/dispose) · `public/workers/chunkWorker.js` (LOD/budget sections) · `src/components/GameShell.tsx` (stats/settings) · `fleet/reports/w13-*.md` |
| W14 lighting/bloom/shadows | `fleet/w14` | `src/engine/postfx.ts` · `src/engine/engine.ts` (light values) · `src/components/GameShell.tsx` (postfx settings UI) · `fleet/reports/w14-*.md` |

**Absolute rules:**
1. Area agents (W1–W10) NEVER edit `src/**`, `public/workers/**`, `scripts/pipeline/0*.py` (except your own `aN_*.py`), or another area's chunks. Check `public/world/areas.json` — every chunk belongs to exactly one area.
2. Nobody edits `worklog.md`, `Bugfix.md`, `FILESTRUCTURE.md`, `PLANV1.md` (14-way merge conflicts). Your reports go to `fleet/reports/wN-*.md`. The orchestrator consolidates at merge.
3. `chunkWorker.js` is touched by W11 AND W13 — keep edits surgical to your named sections; expect the orchestrator to resolve at merge.
4. `package.json` — do NOT add dependencies without a report note justifying it (keep the bundle lean).
5. Never commit secrets (the PAT stays in your prompt / `.git` config only). Never push to `main`. Never merge your own PR.

## 3. Chunk data contract (what you may write into chunk JSON)

Full schema: `docs/SPEC-WORLD-DATA.md §4`. Building record ops you can set
(validated against `public/world/atlas/atlas.json`):

| op | meaning |
| --- | --- |
| `t` | forced facade tile (one of atlas `facades.tiles`: brick_v2, commercial, glass_v2, industrial_brick, ochre_residential, office_glass, pink_jharokha, pink_plain, pink_plain_v2, plaster_cream, plaster_pastel, red_sandstone, shopfront, shopfront_v2, tin_shed, weathered_white) |
| `g` | **street-level floor tile** — floor 0 uses a DIFFERENT tile (shopfronts/arcades). This is the #1 lever for GTA-style street reads. |
| `rt` | forced roof tile (gravel_flat, pink_plaster, sandstone_slab, tin_rusted) |
| `c` / `rc` | wall / roof RGB 0-255 |
| `f` | floors (drives per-floor strips, 3.2 m each) |
| `rf` | 2 = gabled roof |
| `ch` / `cr` | chhatri count / crenellated parapet |
| `r` | role (0 residential 1 commercial 2 shop 3 civic 4 religious 5 industrial 6 monument) |
| `h` / `hSet` / `hAdd` / `mh` | height cm (absolute) / set / add meters / min-height |
| `hx` / `up` | hero-injected / upgraded-monument markers — NEVER delete these records |

Other chunk arrays (edit with your own `aN_*.py` helper if needed): `rd`
roads, `wa` water, `zn` zones, `tr` trees `[x,y,scale,kind]` (kind 0
broadleaf, 1 palm, 2 scrub, 3 pine; cap 400/chunk), `sl` streetlights (cap
120/chunk), `tk` rooftop tanks.

**Known data facts (measured):**
- Walled City: 99% of buildings are role `0` in Overture and bazaar streets
  are road class **5–6**, not 1–3. Street-front rules must match by
  `nearRoad` distance (~12 m, all classes), NOT by role.
- Heights: only ~3% real Overture heights; the rest are seeded fallbacks —
  you may retune per-district height distributions via rules.

## 4. The tool: `scripts/pipeline/07_area_overrides.py` (area agents)

```bash
# explore your area FIRST (roles, heights, floors, effective tiles, roads, landmarks):
python3 scripts/pipeline/07_area_overrides.py --stats aN

# dry-run your rules (no writes):
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/aN_rules.json --dry-run

# apply for real:
python3 scripts/pipeline/07_area_overrides.py --rules scripts/pipeline/areas/aN_rules.json
```

Rules JSON schema + an example: `scripts/pipeline/areas/a3_rules.example.json`.
Matchers: `chunk, worldRect, role, minH/maxH, floors, minAreaM2/maxAreaM2,
tile (effective tile), nm (name substring), nearRoad {maxM, classes}, inZone
{type}, p (seeded probability), ovAbsent (only un-marked buildings)`.
Every matched building gets `ov = <rule id>` — use `ovAbsent: true` in rules
you want re-runnable. Deterministic per-building seed = worker-identical
`round(cx*100+cz*100)`.
`suppress: [{xy, radius}]` deletes generic buildings (never `hx`/`up`) — use
to clear the site before placing a hero GLB.
Tile names are validated against atlas.json — typos abort before writing.
Report lands in `research/qa/areas/aN-report.json` (commit it).

## 5. Hero GLB system (area agents)

1. Build a mesh with **`tools/mech3d_v10_studio.html`** (the user's photo→3D
   studio; export GLB) or Blender; keep it **under ~300 k triangles**.
2. Save as `public/world/heroes/aN_<name>.glb` (your prefix = your area).
3. Add an entry to `public/world/heroes/aN.json`:
   `{"v":1,"items":[{"name":"Hawa Mahal Screen","file":"a3_hawa_screen.glb","x":1359.6,"z":1476.9,"ry":0,"s":1}]}`
   (x/z are world meters, same frame as landmarks.json; `y` optional, default =
   ground − 0.4 m).
4. `suppress` the generic buildings that overlap the site (see §4), so the
   GLB doesn't fight box geometry.

## 6. How to run + QA gates (EVERY PR, no exceptions)

```bash
npm install
npx tsc --noEmit                 # type check MUST be clean
node --check public/workers/chunkWorker.js   # worker syntax MUST be clean
node scripts/qa/test_worker_uvs.js           # 400/400 chunks MUST PASS
npm run dev                     # port 3000
```

QA lab URLs (params: `?t=hour&pr=pixelRatio&rd=renderDist&fog=&ao=&bloom=&shadows=&spawn=NAME&pos=x,z&alt=&heading=deg&auto=1`).
Example: `http://localhost:3000/?t=17.5&pr=0.5&rd=1200&spawn=Hawa%20Mahal`.
Take BEFORE screenshots (clean checkout) and AFTER screenshots at the SAME
camera/time for every claim you make. The sandbox renders on software GL
(~0.2–1 fps, slow but usable; wait for `STREAM: n UP / 0 Q` then a few extra
seconds). Save shots under `research/qa/areas/wN-*.png` or
`research/qa/wN-*.png` and reference them in your report.

**Reproducibility:** everything under `public/world/` must be regenerable by
`scripts/pipeline/` — chunk edits via `07_area_overrides.py` rules files are
part of the record; raw manual chunk edits are FORBIDDEN for W1–W10 (write a
rule or an `aN_*.py` helper script instead).

**Bug discipline:** found a bug? Log it in YOUR report as
`BUG-XXXX (proposed)` with repro + root cause guess. Do NOT append to
Bugfix.md directly (merge conflict across 14 PRs) — the orchestrator
consolidates. Number your proposals sequentially from the highest existing
BUG id in Bugfix.md at your branch point.

## 7. PR protocol

```bash
git checkout -b fleet/wN
# ...work, QA-gate, commit (small commits, clear messages)...
git push https://x-access-token:<PAT>@github.com/NamanSoni78/Jaipur-Wednesday.git fleet/wN

curl -s -X POST \
  -H "Authorization: Bearer <PAT>" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/repos/NamanSoni78/Jaipur-Wednesday/pulls \
  -d '{"title":"[FLEET W{N}] <what you delivered>","head":"fleet/wN","base":"main","body":"<summary + QA evidence + files touched + risks>"}'
```

PR body must contain: (1) what changed and why, (2) QA evidence (which shots,
which params), (3) every file touched, (4) open risks / follow-ups. The PAT is
in your prompt file — never commit it, never log it.

## 8. Style bar (what "good" means here)

- **No repetition, ever.** Adjacent buildings must differ in at least one of:
  wall color (palette + jitter), facade tile, roof treatment (tile/parapet/
  gable), street floor (shopfront), height profile. A street of identical
  boxes = failed work.
- **Real Jaipur, not generic India.** Pink City = terracotta-pink range
  (#c58f70..#e2b49a) with cream accents; bazaars get `shopfront`/`shopfront_v2`
  ground floors; monuments = red_sandstone + chhatris + crenellations;
  industrial NW = tin + rust; colonial quarters = weathered white + gabled
  roofs + trees.
- **Believable height profiles.** Walled City 2–4 floors, commercial strips
  3–5, modern SE 4–8, industrial 1–2 sheds.
- Reference frames to match (study them): GTA 6 trailer daytime Vice City
  streets, golden-hour Johari Bazaar photos, Nahargarh-at-dusk photos.
- No emojis in any UI text or document. English in code/docs.

## 9. Environment notes

- Sandbox: 2 CPU / 4 GB RAM, headless. `npm install` is fast; dev server on
  :3000; the headless software GL is SLOW (~0.2–1 fps) — be patient with
  screenshots (poll HUD until streaming settles).
- Python 3.12 with numpy/pandas/shapely available in `tools/venv-pipeline`
  for pipeline scripts; `07_area_overrides.py` needs stdlib only.
- Pollinations key for AI texture/reference art is in your prompt if your
  track needs it (model `microsoft/mai-image-2.7-flash`) — save outputs under
  `research/` or your owned dirs, never commit the key.
- If the sandbox dies mid-work: your branch is local — commit EARLY, commit
  OFTEN, push at milestones (even WIP). Uncommitted work is lost work
  (this already bit the project once — BUG-0007 note in worklog).
