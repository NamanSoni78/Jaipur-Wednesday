# tools/textures — object texture pipeline (Task C)

Python toolchain that turns **prompts** and **hand-written SVGs** into small
power-of-2 object textures (16/32/64/128 px) for the placeable-object
recipes (Part 1 city rebuild). 22 authoring agents use these four CLIs;
nothing here needs Node.

Final textures land in `public/assets/objects/tex/{category}/{name}.png` and
are referenced from object recipes as `tex:{category}/{name}`.

## Setup

Python 3.12 with `Pillow` and `cairosvg` (the repo sandbox already has both).

```bash
python3 -c "import PIL, cairosvg"        # should print nothing (OK)
# if cairosvg is missing, the svg2png tool tries to pip-install it itself,
# or install manually:  pip install cairosvg
```

## npm scripts (preferred entry points)

```bash
npm run tex:gen     -- --prompt "..." --out doors/teak_panel_a   # AI generation
npm run tex:svg     -- --svg src.svg --out windows/jaali_a      # SVG rasterization
npm run tex:resize  -- --in raw.png --out doors/x --final 32    # finalize a raw image
npm run tex:qa      --                                          # QA gate (run before done)
```

Every script also runs directly: `python3 tools/textures/<tool>.py --help`.

## SVG vs AI generation — pick the right source

| Use SVG (`tex:svg`) when | Use AI (`tex:gen`) when |
| --- | --- |
| crisp geometric patterns: jaali screens, tile grids, grills, grilles | organic materials: wood, plaster, fabric, marble, rust, leather |
| text and signage (shop boards, number plates) | painting/art (miniature paintings, posters, photos) |
| road markings, zebra crossings, lane dashes | weathered/dirty surfaces where noise matters |
| anything that must repeat *exactly* (SVG is deterministic) | one-off variety where a hand-drawn SVG would be slower |
| cutouts with real alpha (`*_cutout`) | |

Rule of thumb: if a 10-year-old could draw it with a ruler, use SVG. If it
needs photographic grain, use the API. **SVG costs no API quota — prefer it
whenever it works.**

## AI generation (`pollinations.py`)

### Single texture

```bash
npm run tex:gen -- \
  --prompt "weathered teak wood door panel, flat texture map, front view, even lighting, no perspective, no shadows of objects, seamless tileable, photorealistic, high detail" \
  --out doors/teak_panel_a --final-size 64 --seed 42
```

What happens: generate at 768x768 (API minimum — smaller sizes are rejected
upstream) -> downscale with Lanczos + gentle unsharp -> save the final
64px PNG -> the 768px raw is cached under `tools/textures/.cache/raw/` so
you NEVER need to regenerate it.

### Batch (checkpointed, auto-paced)

Write a jobs file (see `examples/samples.jobs.json` for a real one):

```json
[
  {"prompt": "cracked pink lime plaster wall, ...", "out": "walls/plaster_pink_a", "final": 64, "seed": 4212},
  {"prompt": "rusted corrugated metal sheet, ...", "out": "metal/rust_a",        "final": 64, "seed": 4214}
]
```

```bash
python3 tools/textures/pollinations.py --jobs jobs.json
# [1/60] walls/plaster_pink_a OK (flash, 15.8s, final 64px)
```

- Already-generated finals are skipped (re-run freely after a crash)
- A failed job does not stop the batch; failures are summarized at the end
- Exit code is 1 only if ALL jobs fail

### Useful flags

| flag | meaning |
| --- | --- |
| `--final-size 16\|32\|64\|128` | final power-of-2 size (default 64; `--final` alias) |
| `--model auto\|flash\|flux\|turbo\|<full>` | `auto` (default) = flash first, fallback on 429/5xx |
| `--seed N` | reproducible results (keep per-texture seeds; log them) |
| `--ref path.png` (repeatable) | reference image for style consistency — local files are uploaded as base64 data URIs, URLs pass through. Verified live: max 5 refs on flash, 10 on flux |
| `--fit tile\|stretch` | tile (default) center-crops to square; stretch maps the whole image |
| `--use-cache` | reuse the cached 768px raw instead of calling the API (re-finalize for a different size) |
| `--keep-alpha` | keep alpha in the final PNG (only for `*_cutout` names) |
| `--no-fallback` | never switch models; wait for the chosen model's bucket |

Known limitation (verified): `background: transparent` (the `--transparent`
flag) is rejected HTTP 400 by all three default models — **make cutouts with
SVG**, not the API.

### Prompt engineering for object textures

Always start from this boilerplate and add your material in front:

> `<MATERIAL DESCRIPTION>, flat texture map, front view, even lighting, no
> perspective, no shadows of objects, seamless tileable, photorealistic,
> high detail`

- `flat texture map, front view, even lighting, no perspective` — kills the
  "photo of a door" look; you want a surface, not an object
- `no shadows of objects` — AI loves adding drop shadows; they bake badly
- `seamless tileable` — for repeating surfaces (walls, floors, fabric)
- be SPECIFIC: color, age, region, wear level. "wood" -> "weathered teak
  wood, warm brown, 30 years old, hairline cracks"
- name the subject as a MATERIAL/SURFACE, not an object ("teak door panel
  texture" not "a beautiful door in Jaipur")

Category-specific starters (all proven, seeds logged in the manifest):

| material | prompt core |
| --- | --- |
| wood | `weathered teak wood door panel, warm brown carved grain, ...` |
| plaster | `cracked pink lime plaster wall, Jaipur pink facade, subtle hairline cracks, ...` |
| painting/art | `small Rajasthani miniature painting artwork, royal court scene, ornate floral border, gold vermilion palette, flat scan of a painting, no frame, ...` |
| rusty metal | `rusted corrugated metal sheet, orange brown oxidation streaks, ...` |
| fabric | `handwoven cotton dhurrie fabric, indigo and madder stripes, coarse weave, ...` |
| marble | `white Makrana marble with grey veins, honed surface, ...` |

### Reference images for family consistency

When a category needs one consistent look (e.g. 6 door panels from the same
wood), generate the first one, then use its raw as a reference:

```bash
npm run tex:gen -- --prompt "same weathered teak wood, slightly darker aged stain, ..." \
  --out doors/teak_panel_b --ref tools/textures/.cache/raw/doors/teak_panel_a.png
```

## SVG rasterization (`svg2png.py`)

```bash
npm run tex:svg -- --svg tools/textures/examples/jaali_lattice_cutout.svg \
  --out windows/jaali_lattice_cutout --final 64

# batch a whole directory (out id = file stem):
python3 tools/textures/svg2png.py --batch --dir svg/ --out-category signage --final 64
```

- Rasterizes at 4x the final size with cairosvg, then Lanczos downscale ->
  crisp antialiasing (change with `--ss 2..8`)
- Alpha: kept automatically when the name ends in `_cutout`, flattened onto
  white otherwise; `--keep-alpha` forces it on

Three ready examples (each is a working, seam-free 512px SVG):

| example | what it demonstrates |
| --- | --- |
| `examples/jaali_lattice_cutout.svg` | star-and-cross jaali lattice as a real alpha cutout (Rajasthani screen) |
| `examples/tile_floor_grid_a.svg` | Jaipur sandstone floor tiles: grout, border band, diamond inlay, 2x2 grid |
| `examples/road_zebra_a.svg` | worn zebra crossing: stripes, tonal patches, cracks |

Rasterize all three exactly like the QA samples:

```bash
for f in jaali_lattice_cutout tile_floor_grid_a road_zebra_a; do
  python3 tools/textures/svg2png.py --svg tools/textures/examples/$f.svg \
    --out samples/$f --final 64
done
```

SVG tips: use a square viewBox (512 is comfortable); put your pattern in
`<defs>` and tile it with `<pattern>` so edges wrap; test by rendering —
if left/right edge columns differ, it will not tile.

## Finalizing raw images (`resize.py`)

You rarely need this — `tex:gen` finalizes automatically. It matters when
re-deriving finals from the raw cache at a different size:

```bash
python3 tools/textures/resize.py --in tools/textures/.cache/raw/doors/teak_panel_a.png \
  --out doors/teak_panel_a --final 32          # 64 -> 32 for LOD
python3 tools/textures/resize.py --dir tools/textures/.cache/raw/doors/ \
  --final 32 --out-category doors               # batch a whole raw folder
```

Pipeline: center-crop to square (`--fit tile`, default) or stretch ->
Lanczos -> gentle unsharp (radius 1.0, percent 60, threshold 2) -> PNG.
Alpha is flattened onto white unless `--keep-alpha`.

## QA gate (`qa_textures.py`) — run before you call a texture done

```bash
npm run tex:qa                     # whole tree
npm run tex:qa -- --category doors # one category
npm run tex:qa -- --fix-warn       # apply safe auto-fixes, then re-scan
```

| check | error | warning |
| --- | --- | --- |
| size not power-of-2 (16/32/64/128) | E-POW2 | — |
| 256px+ (unless `--allow-large`) | E-HUGE | W-HUGE with `--allow-large` |
| 128px | — | W-128 (prefer 64 for most maps) |
| file >= 200KB | E-BIGFILE | — |
| every channel stddev < 4.0 | E-FLAT (blank/failed generation) | — |
| alpha without `_cutout` in name, or `_cutout` without alpha | — | W-ALPHA |
| bad snake_case name, wrong folder depth, non-png file | E-NAME / E-NEST / E-TYPE | — |

`--fix-warn` auto-fixes the safe ones: downscales oversize to <=128
power-of-2, flattens alpha on non-cutout files, recompresses fat files.
E-FLAT and naming errors are never auto-fixed — regenerate or rename.

Exit code 0 = clean (warnings allowed); 1 = errors remain. **Treat it as a
hard gate: no texture ships with errors.**

## Naming conventions

- `{category}/{name}.png`, all lowercase snake_case (`[a-z0-9_]+`)
- categories: object families — `doors`, `windows`, `furniture`, `roads`,
  `signage`, `trees`, `props`, `walls`, `metal`, `fabric`, `art`, ...
- variants: `_a`, `_b`, `_c` suffixes (`teak_panel_a`, `teak_panel_b`)
- `*_cutout` = the PNG carries alpha (only SVGs should produce these)
- one texture = exactly one use; do not overload names

## Rate limits and quota discipline

- `mai-image-2.7-flash` (primary, best quality): **12 requests/min**;
  `flux.2-klein-4b` and `z-image-turbo`: 60/min
- The tool enforces this client-side with a shared token-bucket file
  (`tools/textures/.cache/ratelimit.json`, flock-protected) — all agents and
  all CLI invocations share the budget automatically
- `--model auto` (default): flash first; when flash's bucket is empty it
  falls through to flux, then turbo; when ALL buckets are empty it waits
  (preferring flash if it frees within ~30 s). Batch jobs therefore pace
  themselves — just run the batch
- Retries: 3 attempts per model, exponential backoff (2 s, 4 s) on 5xx and
  network errors; a 429 falls back to the next model
- **Save quota: use SVG for everything geometric; generate AI only for
  organic material. Batch your AI work into one jobs.json instead of
  many single calls.** The raw cache means re-deriving a size never costs a
  request.

## Files

| path | purpose |
| --- | --- |
| `config.py` | key, model chain, rate limits, size rules, path helpers |
| `pollinations.py` | AI generation CLI + library (`generate_one`, `run_jobs`) |
| `resize.py` | downscale/finalize CLI + library (`finalize`) |
| `svg2png.py` | SVG rasterization CLI + library (`rasterize`) |
| `qa_textures.py` | QA gate |
| `examples/` | 3 example SVGs + `samples.jobs.json` batch example |
| `.cache/raw/{category}/{name}.png` | cached 768px generations (never commit) |
| `.cache/manifest.jsonl` | one JSON line per generated texture (prompt, model, seed, out, time) |
| `.cache/ratelimit.json` | shared token buckets |
