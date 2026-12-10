# PART 1 — WORK ORDER 17 OF 22 — Stairs, Railings, Balconies, Chajjas & Pergolas

> **You are GEMINI agent instance 17 of 22.** 10 GLM instances (work1–10) + 12 Gemini instances
> (work11–22) are working IN PARALLEL, each in a fresh chat with no shared context. The orchestrator
> (who wrote this order) will review and merge all 22 PRs at the end. **Do not communicate with other
> agents; your work order is your complete world.**

## 0) THE MISSION (read this twice)

The game "Jaipur Wednesday" (GTA-6-grade 1:1 Jaipur, 8×8 km) has a working world (v0.16) but the
owner rejected the current look: broken house clusters, missing roads, "GTA San Andreas colors".
The rebuild is planned in 2 parts:

- **PART 1 (THIS WORK — you):** build THE PLACEABLE OBJECT LIBRARY — thousands of optimized,
  reusable, rectangular-sized, color-variant, textured, PBR, LOD'd 3D objects ("placeables") that
  Part-2 agents will use to rebuild the entire city properly: every house, every road, every tree,
  every interior — placed one by one, quality over quantity.
- **PART 2 (later):** the full city rebuild using this library, with unique interiors everywhere.

Your category: **Stairs, Railings, Balconies, Chajjas & Pergolas** — exclusive folder `stairs_balconies`. Every object you ship must be good enough
that a Part-2 agent can grab it and the scene instantly looks like real Jaipur at GTA 6 quality.

## 1) PROJECT & ACCESS

- **Repository: https://github.com/NamanSoni78/Jaipur-Wednesday** (v0.16.0 baseline commit 60ca8ef)
- **PAT (use for clone / push / PR):** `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`
  ```
  git clone https://NamanSoni78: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@github.com/NamanSoni78/Jaipur-Wednesday.git
  cd Jaipur-Wednesday
  git checkout -b part1/w17
  ```
- Push your branch, open **ONE PR**: `Part1 W17: stairs_balconies — <object count> objects`. **NEVER merge
  your PR. NEVER push to main.** If main moves while you work: `git fetch origin && git rebase origin/main`, re-run the gates, keep going.

## 2) MANDATORY FIRST STEPS (in this order)

1. Clone and **read**: `README.md`, `docs/PART1-OBJECT-SPEC.md` (**THE LAW — every rule of the
   recipe format**), `tools/textures/README.md` (texture pipeline), latest entry of `worklog.md`.
2. Study the **14 gold-standard samples** in `public/assets/objects/catalog/samples/` — read the
   JSONs fully; these define the quality bar. The door + wall + auto-rickshaw + neem tree are the
   canonical patterns.
3. `npm install` then `npm run dev`, open **http://localhost:3000/objectlab** — click through
   every sample object under DAY/GOLDEN/NIGHT lighting, try the LOD/variant/batch controls. Your
   objects will be QA'd here.
4. Read your exclusive scope (§4) and plan your family coverage.

## 3) AI IMAGE GENERATION — UNRESTRICTED (owner's explicit instruction)

The owner has supplied the Pollinations API key and instructed: use it **without any restriction**.
It is already embedded in `tools/textures/config.py`.

- **Key:** `sk_FBjarEC2Nu8NN1g7nB8CCOTWmydkFB2V`
- **Models:** primary `microsoft/mai-image-2.7-flash` (best quality, 12 requests/min — the tool
  auto-paces and falls back), fallbacks `black-forest-labs/flux.2-klein-4b` and `tongyi-mai/z-image-turbo` (60 RPM).
- **Always generate ≥768px (automatic), downscale to 16/32/64/128 (the tool does it).**

```bash
# single texture
npm run tex:gen -- --prompt "weathered teak wood door panel, flat texture map, front view, even lighting, no perspective, seamless tileable, photorealistic, high detail" --out stairs_balconies/teak_a --final-size 64 --seed 42
# batch (recommended — checkpointed, auto-paced)
python3 tools/textures/pollinations.py --jobs my_jobs.json
# crisp geometric patterns (jaali, tiles, markings, TEXT) — SVG is BETTER and free
npm run tex:svg -- --svg my.svg --out stairs_balconies/pattern_a --final 64
# reference images for style consistency
npm run tex:gen -- --prompt "..." --out stairs_balconies/x_a --ref tools/textures/.cache/raw/stairs_balconies/style_base.png
```

**Prompt boilerplate for material textures:** *"flat texture map, front view, even lighting, no
perspective, no shadows of objects, seamless tileable, photorealistic, high detail"* + your subject.
**SVG for anything geometric/crisp (patterns, text, road markings, grills, tiles); AI for organic
materials (wood, plaster, fabric, rust, art).** Transparency is SVG-only (AI models here don't do
alpha — `_cutout` files must come from SVG). Use the API freely — also for ART (paintings, posters,
sign backgrounds). Check every generated texture (open it!) — regenerate bad ones with a new seed.

## 4) YOUR EXCLUSIVE SCOPE

**You own (nobody else may write here, and you may not write anywhere else):**
- Object recipes: `public/assets/objects/catalog/stairs_balconies/*.json` (id prefix `stairs_balconies.`)
- Textures: `public/assets/objects/tex/stairs_balconies/*.png` (+ you may reference existing `samples/*` textures)
- QA evidence: `research/qa/part1-stairs_balconies/`

**Object families to cover (the brief — minimum viable coverage, add your own ideas freely):**

- **Stairs** (structure + finish, railings separate): straight flights (open, closed stringers, with mid-landings for dog-leg + quarter-turn), spiral (compact pole sets — indoor + outdoor), concrete cast (with nosing + worn steps), marble-clad (chequered!), wood (open riser?), steel (industrial grill steps), stone slab (heritage thick), step-well inspired wide sets?, terrace access stairs (with room shell)
- **Railings & balustrades**: SS pipe (with glass!), cast iron geometric patterns (circles, arcs — Jaipur-style!), wooden (colored panels), concrete (precast jali!), rope/chain (temple-style), brick+jali, safety mesh, stainless steel tension wire, balcony grills (geometric patterns 10+ variants — the classic 'safety grill' with curves!), child-proof spacing (visual), rail brackets + anchors
- **Balconies**: projecting residential (6+ sizes with parapet grill variants — the FAMOUS Indian balcony grill!), cantilever without support, with jharokha parapet, corner wrap, flower-box fitted, drying-line fitted, terrace-edge balustrade runs, AC-fitted balcony sets (cooler + clothes + plants — complete 'lived-in' bundles 5+)
- **Jharokha (heritage)**: the grand Rajput projecting balcony — ornate parapets (mini dome tops), brackets (elephant, peacock, scalloped), with hanging lamps?, royal vs bazaar grades, corner jharokhas
- **Chajjas (sunshades)**: straight (1m modules + corners), angled, with support brackets (wooden struts, concrete), decorative dentil edges (heritage), iron sheet chajjas on pipes, arched over windows (heritage), continuous runs
- **Pergolas & arbors**: steel (angles + wires), concrete (classic Jaipur circular-section!), wooden, with climbing plant suggestion (with W6 crossover creepers on wire), bench-fitted arbors
- **Ramps & access**: wheelchair ramps (with rails), vehicle ramps (kerb cuts from W11 — coordinate), loading ramps (steel), boat ramps?; handrails standalone (wall-mounted sets, double-height)


**Volume target: ≥ 150 objects (stretch 220).** Quality > quantity — a bad object is worse
than no object; a copy-paste variant family with real variation is better than 50 near-duplicates.
Class mix guidance: ~60% `class:default`, ~30% `class:detail`/`class:vegetation` as fits, `class:hero`
only where justified in `notes`.

Precision tiling: stair flights must stack to exact floor heights (document riser/tread in notes: e.g. 16 risers × 15cm = 2.4m). Balcony grills = the silhouette of Jaipur housing — 10+ patterns with real geometric beauty (SVG for pattern textures, extrude for relief).

## 5) QUALITY BAR — what "GTA 6 level" means for every object

1. **Real reference first.** Find a real photo (India/Jaipur context) before modeling each family;
   note real dimensions + the reference in `notes`. No invented fantasy props.
2. **Lived-in wear.** Fresh AND weathered variants. Dust, faded paint, chipped edges, stains.
   A flat single-color surface = REJECTED.
3. **Color variety.** 3–6 variants per colorable object from the real palette (Jaipur pink
   #d97b8f–#e8a0ac, marigold, indigo, chuna white, rust, teal, mustard...).
4. **Silhouette first.** If the LOD2 silhouette doesn't read as the object, the shape is wrong.
5. **Everything connects.** Parts must visually join — no floating geometry.
6. **Honest bboxes.** The bbox is a promise to Part-2 agents — geometry must fit (QA enforces ±2cm).
7. **Verified visually.** Every object seen at DAY/GOLDEN/NIGHT × LOD0/LOD2 in /objectlab before commit.

## 6) WORKFLOW — repeat for every object

1. Real reference → note dimensions.
2. Author `{cat}.{family}.{variant}.json` (start from a gold-standard sample).
3. Textures (SVG first for geometric, API for organic).
4. `python3 tools/objects/build_lods.py --category stairs_balconies` (auto-LODs) — hand-polish if needed.
5. `npm run objects:qa` → fix EVERY error/warning (your category must be 0/0).
6. `npm run tex:qa` → 0 errors.
7. `/objectlab` visual check (deep links: `?object=stairs_balconies.xxx&light=day&lod=0`).
8. Commit early and often: `W17(stairs_balconies): add {family} set ({count} objects)`.
**Workflow note:** work systematically family by family, deepest quality first — your instance is valued for precision, not volume. If you have subagent capacity, use it for texture generation batches while you author geometry.

## 7) GATES BEFORE THE PR (all must be green)

```bash
npm run objects:qa          # 0 errors, 0 warnings for stairs_balconies
npm run tex:qa              # 0 errors for stairs_balconies textures
python3 tools/objects/build_index.py
npx tsc --noEmit            # 0 errors
npm run build               # success
```
Plus: ≥10 screenshots in `research/qa/part1-stairs_balconies/` (day/golden/night × lod0/lod2 + at least one
batch-16 view; the repo has a capture pattern in `research/qa/part1-objectlab/capture_objectlab.mjs`
— reuse it; GPU-less sandboxes can use SwiftShader WebGL like previous agents did).

## 8) PR PROTOCOL

- Branch `part1/w17`, **one PR**: `Part1 W17: stairs_balconies — <count> objects`
- PR description (also saved as `fleet/reports/part1-w17-report.md`):
  - [ ] gates checklist (all green, with outputs)
  - [ ] object count by family (table) + total
  - [ ] tri stats: avg/max per LOD, class mix
  - [ ] texture count + method split (SVG vs API) + rate-limit notes
  - [ ] 10 best screenshots
  - [ ] bugs found in shared tools/spec (report, don't fix)
- **DO NOT merge. DO NOT push to main.**

## 9) FORBIDDEN (merge blockers)

- Touching `src/engine/**`, `src/components/**`, `src/app/**` (except nothing — /objectlab exists),
  `public/world/**`, `public/workers/**`, `scripts/pipeline/**`, `docs/PART1-OBJECT-SPEC.md`,
  `tools/**`, `package.json`, or ANY other agent's category folders.
- Editing shared markdowns (PLANV1.md, FILESTRUCTURE.md, worklog.md) — your report file is your voice.
- Merging your own PR, force-pushing main, or 'fixing' the gold-standard samples.
- Flat single-box objects, placeholder colors, unverified objects, missing LODs.
- Committing files >200KB (textures are 64px for a reason) or build artifacts (.next/, node_modules/).

## 10) DISCIPLINE

- Baseline is v0.16.0; your PR merges into v0.17 (orchestrator handles versioning).
- Commit prefix: `W17(stairs_balconies): ...`
- If a shared tool has a bug: report it in your PR; if it blocks you entirely, implement a local
  workaround in YOUR files only and document it.
- Work patiently — the owner gives you (near) infinite time for QUALITY. Do not rush the last 30%.
