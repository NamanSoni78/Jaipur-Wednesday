# SPEC-TEXTURES.md — Texture atlas contract (v1)

> Owner: `scripts/atlas/` (agent B). Consumers: `src/engine/materials.ts` (agent C). Files land in `public/world/atlas/`. **Layout changes = spec bump.**

## 0. Sourcing rules (user's law: never a single technique)

1. **ambientCG (CC0, primary for real surfaces):** download 1K-JPG zips from `https://ambientcg.com/get?file=<AssetName>_1K-JPG.zip` (public, no login). Use for: asphalt, concrete/pavement, plaster, brick, gravel, corrugated metal, sand/dirt, grass/dry-grass, rock. Keep a provenance list (`atlas.json.sources`). If the download fails, procedural fallback MUST produce the tile anyway.
2. **Procedural PIL/numpy (Jaipur-specific):** pink sandstone facades, jharokha arches, window grids with shutters + AC units, shop shutter bands, signage strips, weathering/stains.
3. Deterministic: every generator uses a fixed seed per tile id. Re-run = identical bytes.
4. All PNGs power-of-two, saved with PIL defaults (no gamma chunks). Albedo = sRGB (engine sets colorSpace), normal/rough = linear.

## 1. Files

| File | Size | Content |
| --- | --- | --- |
| `facade_albedo.png` | 2048×2048 | 4×4 grid of 512² facade tiles (§2) |
| `facade_normal.png` | 2048×2048 | derived normals, same grid |
| `facade_rough.png` | 2048×2048 | roughness in G channel (R=255,B=0), same grid |
| `facade_emissive.png` | 2048×2048 | window-glow mask (night), same grid; warm yellows on windows, black elsewhere |
| `roof_atlas.png` + `roof_normal.png` | 1024×1024 | 2×2 grid of 512² roofs |
| `road_atlas.png` + `road_normal.png` | 1024×1024 | 2×2 grid of 512² road surfaces |
| `ground_atlas.png` + `ground_normal.png` | 1024×1024 | 2×2 grid of 512² ground surfaces |
| `water_normal.png` | 512×512 | tileable two-scale ripple normals |
| `noise_detail.png` | 512×512 | tileable grayscale detail noise |
| `atlas.json` | — | manifest (§6) |

## 2. Facade grid (4×4, tile = 512², one tile = exactly 2 floors = 6.4 m vertical, ~4 m horizontal period)

All facade tiles tile horizontally seamlessly (wrap-around) and stack vertically (floor line at v=0 and v=0.5 of each tile). Windows: 1.2×1.5 m with frames; 20–35% have shutters; a few AC boxes and drying clothes details where fitting. Baked: mild AO under lintels, vertical weathering streaks, dark grime gradient at the base 0.5 m, sun-fade variation.

| # (col,row) | id | content |
| --- | --- | --- |
| 0,0 | `pink_plain` | Jaipur pink sandstone, plain wall + punched windows |
| 1,0 | `pink_jharokha` | pink sandstone + arched jharokha balconies (Walled City hero) |
| 2,0 | `plaster_cream` | cream/ochre lime-washed plaster, Indian windows |
| 3,0 | `plaster_pastel` | pastel blue/green residential plaster |
| 0,1 | `shopfront` | plaster upper floor + ground-floor rolling shutters + signage band |
| 1,1 | `commercial` | commercial plaster + glass shopfront + painted sign strip |
| 2,1 | `office_glass` | modern concrete + glass grid (curtains visible) |
| 3,1 | `red_sandstone` | historic red sandstone with carved bands (monuments/temples) |
| 0,2 | `industrial_brick` | brick + steel windows |
| 1,2 | `ochre_residential` | ochre with terracotta accents |
| 2,2 | `weathered_white` | weathered white plaster, stained |
| 3,2 | `tin_shed` | corrugated metal + patchwork (industrial/rooftop rooms) |
| 0,3 | `pink_plain_v2` | pink variant with shutters |
| 1,3 | `shopfront_v2` | variant with awning stripes |
| 2,3 | `glass_v2` | glass variant with curtains/blinds mix |
| 3,3 | `brick_v2` | painted brick variant |

Emissive: ~35% of windows lit (warm `#ffc27a`–`#ffdf9e`), variance per tile; shopfronts glow at the shutter band.

## 3. Roof grid (2×2 of 512²): `gravel_flat`, `pink_plaster` (with parapet shadow at tile border), `sandstone_slab`, `tin_rusted`.

## 4. Road + ground grids (2×2 of 512² each)

- road: `asphalt_plain`, `asphalt_marked` (dashed white center + faded edge lines), `concrete_road` (CTC with cracks), `dirt_track`. Tile both axes; v = along road.
- ground: `dry_grass` (arid savanna), `sand_dirt`, `rock_gravel`, `forest_floor`.

## 5. Material params recorded per tile (in atlas.json): roughness base (0.55–0.95), metalness (0 for all except tin/glass rows: tin 0.85, glass 0.0 but low rough 0.08).

## 6. atlas.json (exact shape)

```json
{
  "v": 1,
  "gridPx": 2048, "tilePx": 512,
  "facades": { "images": {"albedo":"facade_albedo.png","normal":"facade_normal.png","rough":"facade_rough.png","emissive":"facade_emissive.png"},
    "tiles": { "pink_plain": {"x":0,"y":0}, "pink_jharokha": {"x":1,"y":0}, "plaster_cream": {"x":2,"y":0}, "plaster_pastel": {"x":3,"y":0},
               "shopfront": {"x":0,"y":1}, "commercial": {"x":1,"y":1}, "office_glass": {"x":2,"y":1}, "red_sandstone": {"x":3,"y":1},
               "industrial_brick": {"x":0,"y":2}, "ochre_residential": {"x":1,"y":2}, "weathered_white": {"x":2,"y":2}, "tin_shed": {"x":3,"y":2},
               "pink_plain_v2": {"x":0,"y":3}, "shopfront_v2": {"x":1,"y":3}, "glass_v2": {"x":2,"y":3}, "brick_v2": {"x":3,"y":3} } },
  "roofs":   { "images": {"albedo":"roof_atlas.png","normal":"roof_normal.png"}, "gridPx": 1024, "tiles": {"gravel_flat":{"x":0,"y":0},"pink_plaster":{"x":1,"y":0},"sandstone_slab":{"x":0,"y":1},"tin_rusted":{"x":1,"y":1}} },
  "roads":   { "images": {"albedo":"road_atlas.png","normal":"road_normal.png"}, "gridPx": 1024, "tiles": {"asphalt_plain":{"x":0,"y":0},"asphalt_marked":{"x":1,"y":0},"concrete_road":{"x":0,"y":1},"dirt_track":{"x":1,"y":1}} },
  "ground":  { "images": {"albedo":"ground_atlas.png","normal":"ground_normal.png"}, "gridPx": 1024, "tiles": {"dry_grass":{"x":0,"y":0},"sand_dirt":{"x":1,"y":0},"rock_gravel":{"x":0,"y":1},"forest_floor":{"x":1,"y":1}} },
  "water": { "normal": "water_normal.png" },
  "noise": { "file": "noise_detail.png" },
  "params": { "floorsPerTile": 2, "floorM": 3.2, "facadeTileWorldWidthM": 4.0 },
  "sources": [ {"asset":"Asphalt007","url":"https://ambientcg.com/get?file=Asphalt007_1K-JPG.zip","license":"CC0"} ]
}
```

Engine usage (fixed): building wall UVs = (perimeter/4 m → u in tile, floors/2 → v in tile); u offset per building from seed so windows don't align across buildings.

## 7. QA (to `research/qa/atlas/`)
- `contact.png` contact sheet with all tiles labeled.
- seam report: for every tileable direction, mean |edge_a - edge_b| < 8/255.
- sizes report; visual pass notes.
