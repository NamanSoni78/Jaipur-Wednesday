# TASK C — Texture Pipeline Tools — Report

Agent: tex-pipeline-c | Repo: NamanSoni78/Jaipur-Wednesday | Status: **DONE, verified live**
Scope touched: `tools/textures/**` (new), `public/assets/objects/tex/samples/` (new), `package.json` (scripts block only), this report. Nothing committed (orchestrator owns commits).

## 1. Files built (all under `tools/textures/`)

| file | purpose |
| --- | --- |
| `config.py` | embedded API key (env `POLLINATIONS_API_KEY` / `--key` override), model chain `flash -> flux -> turbo`, RPM map (12/60/60), 768px generation minimum, allowed finals {16,32,64,128}, path constants, `tex_dir()/tex_path()/raw_path()/parse_out_id()` helpers (slug-validated) |
| `pollinations.py` | generation CLI + library (`generate_one`, `run_jobs`): 768px generate -> auto-downscale; per-model token bucket in `.cache/ratelimit.json` (flock, shared across processes); retries 3x exponential backoff (2s/4s) on 5xx/network; 429 -> penalty stamp + fallback; 120s hard timeout; batch `--jobs jobs.json` with checkpointing, `[i/n]` progress, per-job failure tolerance, summary, exit 1 only if ALL jobs fail; `--ref` (repeatable, local file -> base64 data URI, URL passthrough) via the API's documented `image` param; `--seed`, `--use-cache`, `--model auto|flash|flux|turbo|<full>`, `--fit tile|stretch`, `--keep-alpha`, `--no-fallback`; manifest line per success in `.cache/manifest.jsonl` |
| `resize.py` | downscale + finalize CLI + library (`finalize`): power-of-2 enforcement, `--fit tile` (center-crop square, default) / `stretch`, Lanczos, gentle unsharp (r=1.0, p=60, t=2), `--keep-alpha` else flatten-on-white, batch `--dir` mode with skip-if-final-exists |
| `svg2png.py` | SVG -> PNG CLI + library (`rasterize`): cairosvg at 4x final (supersample `--ss`, default 4), proportional render + center-crop + Lanczos for crisp AA; auto-keeps alpha iff name ends `_cutout`; auto-installs cairosvg if missing; batch `--batch --dir` mode |
| `qa_textures.py` | QA gate: E-POW2/E-HUGE (256+ error unless `--allow-large`; 128 warns), E-BIGFILE (>=200KB), E-FLAT (all channel stddev < 4.0), W-ALPHA (alpha iff `*_cutout`), E-NAME/E-NEST/E-TYPE (snake_case, folder depth 1, png only); `--category` filter; `--fix-warn` safe auto-fixes (downscale oversize to <=128 pow2, flatten non-cutout alpha, recompress) then re-scan; table + summary + exit 1 on errors |
| `README.md` | the agent guide: quickstarts, SVG-vs-AI decision table, prompt-engineering boilerplate + category starters, naming rules, rate-limit strategy, flags reference |
| `examples/jaali_lattice_cutout.svg` | star-and-cross jaali, 8-point stars (R=128/r=64 on 256px period) + strength bridges; transparent openings (real alpha cutout) |
| `examples/tile_floor_grid_a.svg` | Jaipur sandstone courtyard floor: 2x2 tiles, maroon grout, terracotta band, diamond inlay, corner motifs, bevel highlight |
| `examples/road_zebra_a.svg` | worn zebra crossing: 4 stripes (80px/128px pitch), asphalt tonal patches, wear gouges, cracks |
| `examples/samples.jobs.json` | real, working batch example (the 4 verification textures) |
| `.gitignore` | ignores `.cache/` |

`package.json` scripts added: `tex:gen`, `tex:resize`, `tex:svg`, `tex:qa` (all verified working through npm).

## 2. API verification evidence (all commands actually run)

Endpoint: `POST https://gen.pollinations.ai/v1/images/generations`, Bearer key (embedded as default in `config.py`). Environment verified first: Python 3.12.16, Pillow 11.3.0, `import cairosvg` OK.

| # | test | command (abridged) | result |
| --- | --- | --- | --- |
| 1 | basic generation | curl POST, model `microsoft/mai-image-2.7-flash`, 768x768 | HTTP 200 in 19.4s; `data[0].b64_json` (media_type reported `image/jpeg`), 211,488 bytes decoded to a valid 768x768 image |
| 2 | `output_format: "png"` | curl POST with output_format png | HTTP 200 but still `image/jpeg` — **pipeline decodes with PIL and re-saves PNG locally**, so this is handled |
| 3 | reference images | `"image": ["data:image/png;base64,..."]` on /v1/images/generations | HTTP 200 (data-URI refs work on flash; local files are embedded this way by `--ref`). Spec source: `/openapi.json` -> `CreateImageRequest.image`: "Reference image URL(s) for image-to-image generation (Pollinations extension)"; `reference_images`/`reference_videos` are explicitly forbidden by the schema (`"not": {}`), so `image` is THE documented param on generations |
| 4 | seed | `"seed": 11` | accepted (integer -1..2147483647) |
| 5 | **4 real textures** | `npm run tex:gen -- --jobs tools/textures/examples/samples.jobs.json` | `[1/4] samples/teak_panel_a OK (flash, 19.5s, final 64px)` ... `[4/4] samples/rust_metal_a OK (flash, 15.7s, final 64px)`; `Batch summary: 4 ok, 0 skipped, 0 failed / 4 total`, exit 0 |
| 6 | checkpointing | same command re-run | `0 ok, 4 skipped, 0 failed`, exit 0 |
| 7 | raw-cache reuse | `npm run tex:gen -- --prompt "..." --out samples/teak_panel_a --seed 4211 --use-cache` | `reusing cached raw teak_panel_a.png` -> `wrote .../teak_panel_a.png (64px, cache, 0.1s)` — zero API cost |
| 8 | CLI `--ref` end-to-end | `npm run tex:gen -- --prompt "same weathered teak ... darker aged stain ..." --out samples/teak_panel_b --seed 4215 --ref tools/textures/.cache/raw/samples/teak_panel_a.png` | `wrote .../teak_panel_b.png (64px, flash, 20.2s)`; variant avg RGB (132,87,56) vs base (120,84,55) — same wood family, darker, as prompted |
| 9 | `--transparent` probe | `--model flash --no-fallback` + `background: transparent` | **HTTP 400: "Transparent backgrounds are not supported by microsoft/mai-image-2.7-flash"** (turbo rejects too; the auto chain fell through flash -> flux -> turbo and surfaced the last error). Documented in README: use SVG for cutouts |
| 10 | SVG examples | `python3 tools/textures/svg2png.py --svg tools/textures/examples/<3 SVGs> --out samples/<name> --final 64` | 3 PNGs written, `jaali_lattice_cutout.png` RGBA with real alpha, others RGB |
| 11 | QA gate | `npm run tex:qa` | 8/8 `ok`, `Summary: 8 file(s), 0 errors, 0 warnings`, exit 0 (the 7 required demo assets — 4 API + 3 SVG — plus `teak_panel_b` from the ref test) |
| 12 | QA error paths | scratch category with 256px flat, 48px alpha, `BadName.PNG` | correctly flagged E-HUGE, E-POW2, E-FLAT, E-ALPHA, E-NAME; exit 1; `--fix-warn` then fixed `resized 48x48->32x32; flattened alpha` and `resized 256x256->128x128`, re-scanned clean of structural errors |
| 13 | rate limiter (synthetic, no API) | fill all buckets with 55s-old stamps, call `_acquire` | `[flash] all buckets full, waiting 5.0s` -> acquired after 5.0s wait (prefers flash while its wait <= 30s) |
| 14 | 429 fallback (synthetic) | monkeypatched `_post_generation`: flash -> 429, flux -> 200 | model used `flux.2-klein-4b`, call order `[flash, flux]` |
| 15 | batch failure tolerance | jobs: 1 bad-ref + 1 skip | job 1 `FAILED: reference image not found...`, job 2 `skipped`, exit 0; all-fail batch (2 bad refs) -> exit 1 |

Prompt/quality spot-check (avg RGB): teak (120,84,55) warm brown; plaster_pink (212,143,134) Jaipur pink; miniature_painting (143,101,78) gold/vermilion; rust_metal (117,87,61) oxidized orange-brown. All plausible.

Sample assets delivered (all 64px, QA-clean) in `public/assets/objects/tex/samples/`:
`teak_panel_a.png`, `teak_panel_b.png`, `plaster_pink_a.png`, `miniature_painting_a.png`, `rust_metal_a.png`, `jaali_lattice_cutout.png`, `tile_floor_grid_a.png`, `road_zebra_a.png`.

## 3. Rate-limit behavior

- Client-side sliding-window token bucket per model, state file `tools/textures/.cache/ratelimit.json`, guarded by `flock` on `.cache/ratelimit.lock` — all CLI invocations and all 22 agents share one budget per model
- flash 12 RPM, flux 60 RPM, turbo 60 RPM (from config; `rpm_for()` defaults 60 for unknown models)
- `--model auto` (default): tries buckets in chain order without waiting; busy model -> next model; ALL busy -> waits for flash if it frees within 30s else for the earliest-free bucket (synthetic test: waited 5.0s for flash)
- 429 response -> penalty stamp recorded locally + immediate fallback (auto) or wait-and-retry up to 3 rate-waits (explicit)
- 5xx/network/parse -> up to 3 attempts per model, backoff 2s/4s, then fallback (auto)
- other 4xx -> fatal for that model (logged), fallback in auto mode
- Batch mode is naturally paced by the bucket; agents should batch, not loop singles

## 4. Exact agent-facing commands

```bash
# AI texture (single)
npm run tex:gen -- --prompt "weathered teak wood door panel, flat texture map, front view, even lighting, no perspective, no shadows of objects, seamless tileable, photorealistic, high detail" --out doors/teak_panel_a --final-size 64 --seed 42

# AI textures (batch, checkpointed) — preferred for volume
python3 tools/textures/pollinations.py --jobs my_jobs.json     # schema: examples/samples.jobs.json + README

# SVG texture
npm run tex:svg -- --svg my_jaali.svg --out windows/jaali_a --final 64
python3 tools/textures/svg2png.py --batch --dir svg/ --out-category signage

# Re-derive a final at another size from the raw cache (no API cost)
npm run tex:resize -- --in tools/textures/.cache/raw/doors/teak_panel_a.png --out doors/teak_panel_a --final 32

# QA gate — mandatory before calling textures done
npm run tex:qa
npm run tex:qa -- --category doors
npm run tex:qa -- --fix-warn
```

Prompt boilerplate (full guidance + per-category starters in `tools/textures/README.md`):
`"<material>, flat texture map, front view, even lighting, no perspective, no shadows of objects, seamless tileable, photorealistic, high detail"`

Naming: `{category}/{name}.png` lowercase snake_case, `_a`/`_b` variants, `*_cutout` = alpha (SVG only — the API's transparent background is rejected with HTTP 400 on all three default models).

Manifest of every generated texture: `tools/textures/.cache/manifest.jsonl` (prompt, revised_prompt, model, seed, out, sizes, paths, elapsed).
