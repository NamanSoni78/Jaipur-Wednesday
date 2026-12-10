# PART 1 — WORK ORDER 9 OF 22 — Kitchen & Bath

> **You are GLM agent instance 9 of 22.** 10 GLM instances (work1–10) + 12 Gemini instances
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

Your category: **Kitchen & Bath** — exclusive folder `kitchen_bath`. Every object you ship must be good enough
that a Part-2 agent can grab it and the scene instantly looks like real Jaipur at GTA 6 quality.

## 1) PROJECT & ACCESS

- **Repository: https://github.com/NamanSoni78/Jaipur-Wednesday** (v0.16.0 baseline commit 60ca8ef)
- **PAT (use for clone / push / PR):** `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`
  ```
  git clone https://NamanSoni78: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@github.com/NamanSoni78/Jaipur-Wednesday.git
  cd Jaipur-Wednesday
  git checkout -b part1/w9
  ```
- Push your branch, open **ONE PR**: `Part1 W9: kitchen_bath — <object count> objects`. **NEVER merge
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
npm run tex:gen -- --prompt "weathered teak wood door panel, flat texture map, front view, even lighting, no perspective, seamless tileable, photorealistic, high detail" --out kitchen_bath/teak_a --final-size 64 --seed 42
# batch (recommended — checkpointed, auto-paced)
python3 tools/textures/pollinations.py --jobs my_jobs.json
# crisp geometric patterns (jaali, tiles, markings, TEXT) — SVG is BETTER and free
npm run tex:svg -- --svg my.svg --out kitchen_bath/pattern_a --final 64
# reference images for style consistency
npm run tex:gen -- --prompt "..." --out kitchen_bath/x_a --ref tools/textures/.cache/raw/kitchen_bath/style_base.png
```

**Prompt boilerplate for material textures:** *"flat texture map, front view, even lighting, no
perspective, no shadows of objects, seamless tileable, photorealistic, high detail"* + your subject.
**SVG for anything geometric/crisp (patterns, text, road markings, grills, tiles); AI for organic
materials (wood, plaster, fabric, rust, art).** Transparency is SVG-only (AI models here don't do
alpha — `_cutout` files must come from SVG). Use the API freely — also for ART (paintings, posters,
sign backgrounds). Check every generated texture (open it!) — regenerate bad ones with a new seed.

## 4) YOUR EXCLUSIVE SCOPE

**You own (nobody else may write here, and you may not write anywhere else):**
- Object recipes: `public/assets/objects/catalog/kitchen_bath/*.json` (id prefix `kitchen_bath.`)
- Textures: `public/assets/objects/tex/kitchen_bath/*.png` (+ you may reference existing `samples/*` textures)
- QA evidence: `research/qa/part1-kitchen_bath/`

**Object families to cover (the brief — minimum viable coverage, add your own ideas freely):**

- **Gas systems**: cylinders (14.2kg domestic, 19kg commercial, 5kg, rusty variants, with regulators, safety caps, on trolleys), stoves (2/3/4-burner gas, glass-top, kerosene wick, chulha mud + brick, induction), chimneys (hoods), gas pipes + regulators sets, cylinder + stove complete corner sets
- **Cookware (steel = India!)**: patila, kadhai (deep frying), tawa (flat), griddle pans, pressure cookers (all sizes + whistles!), handi, dekchi sets (stacked!), serving bowls (katori), plates (thali! steel, melamine, leaf), spoons set stands, ladle stands, tea kettles, tea pans, dabara-tumbler (filter coffee!), bottles, jugs, flasks
- **Storage**: masala dabba (7-pot round!), masala jars (rows, glass, plastic, steel), grain canisters, oil dispensers, flour containers, pickle jars, water matkas (earthen!) + stands, steel drum stacks, refrigerator organizers?
- **Kitchen furniture**: platform counters (with granite/marble tops + tile splash), sink units (steel single/double, ceramic), kitchen racks (wall, corner, multi-tier), trolleys, baskets (veg, market plastic!), onion-potato mesh bags, water filters (old candle type!), RO units
- **Bath**: commodes (western + Indian squat! both age variants), washbasins (pedestal, counter, standalone), health faucets, showers (overhead, handheld + rails), taps (long-body, pillar, swan-neck, wall mixer), buckets (ALL colors + lids), bath mugs, soap cases (wall, ledge), towel rails + towels, bath mirrors (here small), toilet brushes, wipers (floor squeegee), buckets-in-corner sets, washing stones?, geyser (see W8) here pipes + valves, drains covers, non-slip mats
- **Utility**: brooms (phool jhadu, kilawala!), mops + buckets, dustbins small (pedal, swing), coir scrubbers, drying racks small, cloth clips bags?, water drums (200L blue), mug-chains at water tanks


**Volume target: ≥ 280 objects (stretch 400).** Quality > quantity — a bad object is worse
than no object; a copy-paste variant family with real variation is better than 50 near-duplicates.
Class mix guidance: ~60% `class:default`, ~30% `class:detail`/`class:vegetation` as fits, `class:hero`
only where justified in `notes`.

Steel MUST look like steel: metalness 0.85, roughness 0.3, slight brush texture. Matkas = terracotta red-brown with water stain rings. The squat toilet + bucket + mug is THE Indian bathroom triad — build it as a set too. Chulha with ash rings.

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
4. `python3 tools/objects/build_lods.py --category kitchen_bath` (auto-LODs) — hand-polish if needed.
5. `npm run objects:qa` → fix EVERY error/warning (your category must be 0/0).
6. `npm run tex:qa` → 0 errors.
7. `/objectlab` visual check (deep links: `?object=kitchen_bath.xxx&light=day&lod=0`).
8. Commit early and often: `W9(kitchen_bath): add {family} set ({count} objects)`.
**SUBAGENT POWER (use it!):** you may spawn up to 5 parallel subagents. Split your families across them (e.g. one per family group above). Give EACH subagent: this work order + the spec + their family list + the gold standards. You personally review every object in /objectlab before it enters a commit — a subagent never commits directly.

## 7) GATES BEFORE THE PR (all must be green)

```bash
npm run objects:qa          # 0 errors, 0 warnings for kitchen_bath
npm run tex:qa              # 0 errors for kitchen_bath textures
python3 tools/objects/build_index.py
npx tsc --noEmit            # 0 errors
npm run build               # success
```
Plus: ≥10 screenshots in `research/qa/part1-kitchen_bath/` (day/golden/night × lod0/lod2 + at least one
batch-16 view; the repo has a capture pattern in `research/qa/part1-objectlab/capture_objectlab.mjs`
— reuse it; GPU-less sandboxes can use SwiftShader WebGL like previous agents did).

## 8) PR PROTOCOL

- Branch `part1/w9`, **one PR**: `Part1 W9: kitchen_bath — <count> objects`
- PR description (also saved as `fleet/reports/part1-w9-report.md`):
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
- Commit prefix: `W9(kitchen_bath): ...`
- If a shared tool has a bug: report it in your PR; if it blocks you entirely, implement a local
  workaround in YOUR files only and document it.
- Work patiently — the owner gives you (near) infinite time for QUALITY. Do not rush the last 30%.
